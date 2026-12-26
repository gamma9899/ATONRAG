"""Batch ingest — executes corpus ingestion, normalization, and quality classification.

§3.2: 12-step ingest flow per manifest entry.
§3.3: Per-file ingest classification (pdf_normalized_grid, pdf_fallback, etc.) + structural QA.
§5.2: Ingest status written to ingest_quality_{agent_id}.json.
§18.2 Row C Gate: strict=1 exits 0 when valid, exits 1 on fallback or structural QA failure.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any

from doc_normalize_tool.normalize import normalize_file
from parse_harness.parse_client import parse_pdf_to_dir

logger = logging.getLogger(__name__)

PERIOD_PATTERNS = [
    r"\d{4}[qQ]\d+",
    r"\d{4}[-/.]\d{1,2}",
    r"\d{4}년",
    r"\d+분기",
    r"qoq",
    r"yoy",
    r"전년",
    r"전분기",
    r"당기",
    r"전기",
    r"quarter",
    r"period",
]


def grid_has_period_headers(grid: dict[str, Any]) -> bool:
    """Check if grid headers contain recognizable financial/period identifiers (§3.3)."""
    headers = grid.get("headers", [])
    for h in headers:
        h_lower = str(h).lower()
        if any(re.search(p, h_lower) for p in PERIOD_PATTERNS):
            return True
    return False


def needs_structural_check(tags: list[str], ext: str, n_grid: int) -> bool:
    """Determine if a file needs structural period header QA (§3.3)."""
    if "authoritative_structured" in tags and ext == ".pdf" and n_grid > 0:
        return True
    return False


def classify_file_ingest(
    ext: str,
    parsed_dir: Path | None,
    blocks: list[dict[str, Any]],
) -> str:
    """Classify file ingestion status (§3.3).

    Returns one of:
        - pdf_normalized_grid
        - pdf_normalized_text
        - pdf_fallback
        - pdf_text_only
        - native_grid
        - native_text
        - empty / error
    """
    if not blocks:
        return "empty"

    n_grid = sum(1 for b in blocks if b.get("type") == "grid")
    n_text = sum(1 for b in blocks if b.get("type") == "text")

    if ext == ".pdf":
        if parsed_dir and parsed_dir.exists():
            return "pdf_normalized_grid" if n_grid > 0 else "pdf_normalized_text"
        if n_grid == 0 and n_text > 0:
            return "pdf_text_only"
        return "pdf_fallback"

    if ext in (".xlsx", ".xls", ".csv", ".tsv"):
        return "native_grid" if n_grid > 0 else "native_text"

    return "native_text" if n_text > 0 else "native_grid"


def _resolve_manifest_file(
    entry: dict[str, Any],
    manifest_path: str | Path | None = None,
) -> Path | None:
    """Resolve a manifest entry to an existing local file path portably."""
    rel_path = str(entry.get("rel_path", "") or "").strip()
    local_path = str(entry.get("local_path", "") or "").strip()
    candidates: list[Path] = []
    if local_path:
        candidates.append(Path(local_path))
    if rel_path:
        candidates.append(Path(rel_path))
    if manifest_path is not None:
        base = Path(manifest_path).resolve().parent
        if local_path:
            lp = Path(local_path)
            if not lp.is_absolute():
                candidates.append(base / lp)
            candidates.append(base / lp.name)
        if rel_path:
            rp = Path(rel_path)
            if not rp.is_absolute():
                candidates.append(base / rp)
            candidates.append(base / rp.name)
    seen: set[str] = set()
    for cand in candidates:
        key = str(cand)
        if key in seen:
            continue
        seen.add(key)
        if cand.exists() and cand.is_file():
            return cand
    return None


def run_batch_ingest(
    agent_id: str,
    *,
    manifest_data: dict[str, Any] | None = None,
    manifest_path: str | Path | None = None,
    cache_dir: str | Path = ".cache/normalize",
    output_dir: str | Path = "eval",
    index_db: Any = None,
    strict: bool = False,
) -> dict[str, Any]:
    """Run batch ingest for an agent (§3.2 / §5.2).

    Args:
        agent_id: Identifier of the agent/tenant.
        manifest_data: Manifest dict with 'files' list.
        manifest_path: Path to manifest.json file.
        cache_dir: Base cache directory.
        output_dir: Directory to write ingest_quality_{agent_id}.json.
        index_db: Optional IndexDB instance to index prose.
        strict: If True (or CORPUS_SYNC_STRICT=1), validate failure conditions.

    Returns:
        Summary dict of ingest quality.
    """
    strict_mode = strict or (os.environ.get("CORPUS_SYNC_STRICT", "0") == "1")

    if manifest_data is None and manifest_path is not None:
        p = Path(manifest_path)
        if p.exists():
            manifest_data = json.loads(p.read_text(encoding="utf-8"))
        else:
            manifest_data = {"agent_id": agent_id, "files": []}
    elif manifest_data is None:
        manifest_data = {"agent_id": agent_id, "files": []}

    files = manifest_data.get("files", [])
    file_records: list[dict[str, Any]] = []
    classification_counts: dict[str, int] = {}
    has_critical_failure = False

    c_dir = Path(cache_dir)
    c_dir.mkdir(parents=True, exist_ok=True)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for entry in files:
        rel_path = entry.get("rel_path", "")
        local_path = entry.get("local_path", "")
        tags = entry.get("tags", [])

        resolved = _resolve_manifest_file(entry, manifest_path)
        f_path = resolved if resolved is not None else (Path(local_path) if local_path else Path(rel_path))
        ext = f_path.suffix.lower()

        parsed_dir = None
        # PDF handling: pre-parse to parsed_dir if PDF (§3.2)
        if ext == ".pdf" and f_path.exists():
            pdf_parsed_dir = c_dir / "parsed" / f_path.stem
            try:
                parse_pdf_to_dir(f_path, pdf_parsed_dir)
                parsed_dir = pdf_parsed_dir
            except Exception as e:
                logger.warning("Parse harness failed for %s: %s", f_path, e)

        # Normalize file (cache-first)
        blocks = normalize_file(
            f_path,
            cache_dir=c_dir,
            tags=tags,
            parsed_dir=str(parsed_dir) if parsed_dir else None,
        )

        n_grid = sum(1 for b in blocks if b.get("type") == "grid")
        n_text = sum(1 for b in blocks if b.get("type") == "text")

        status = classify_file_ingest(ext, parsed_dir, blocks)
        classification_counts[status] = classification_counts.get(status, 0) + 1

        # Structural QA check
        structural_pass = True
        if needs_structural_check(tags, ext, n_grid):
            # Verify grid has period headers
            grid_blocks = [b for b in blocks if b.get("type") == "grid"]
            structural_pass = any(grid_has_period_headers(g) for g in grid_blocks)

        if not structural_pass:
            status = "incomplete"
            classification_counts["incomplete"] = classification_counts.get("incomplete", 0) + 1

        # Index prose if IndexDB available
        if index_db is not None:
            for b in blocks:
                if b.get("type") == "text":
                    cid = b.get("id", f"{f_path.name}_{b.get('page', 0)}")
                    text = b.get("text", "")
                    if text.strip():
                        index_db.add_prose_chunk(
                            chunk_id=cid,
                            text=text,
                            source_path=str(f_path),
                            source_tag=tags[0] if tags else "",
                            page=b.get("page"),
                        )

        # Failure detection for strict mode (§3.3)
        if status in ("pdf_fallback", "incomplete", "error", "empty"):
            if "authoritative_structured" in tags or status == "pdf_fallback":
                has_critical_failure = True

        file_records.append({
            "rel_path": rel_path,
            "status": status,
            "n_blocks": len(blocks),
            "n_grid": n_grid,
            "n_text": n_text,
            "structural_pass": structural_pass,
        })

    incomplete_total = classification_counts.get("incomplete", 0) + classification_counts.get("pdf_fallback", 0)
    tenants_failed = 1 if has_critical_failure else 0

    report = {
        "agent_id": agent_id,
        "total_files": len(files),
        "classifications": classification_counts,
        "files": file_records,
        "incomplete_total": incomplete_total,
        "tenants_failed": tenants_failed,
    }

    report_path = out_dir / f"ingest_quality_{agent_id}.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info("Ingest quality report saved to %s", report_path)

    if strict_mode and has_critical_failure:
        logger.error("Strict mode validation failed: critical fallback or structural failure detected.")
        raise SystemExit(1)

    return report


def _write_normalized_doc_mirror(
    norm_docs_dir: Path,
    source_doc: str,
    blocks: list[dict[str, Any]],
    tags: list[str],
    *,
    large_table_threshold: int = 50,
    acl_groups: list[str] | None = None,
) -> dict[str, Any]:
    """Write a read-only normalized markdown mirror preserving loc & full text/footnotes."""
    lines: list[str] = [
        f"# Source Document: {source_doc}",
        f"tags: {', '.join(tags) if tags else 'none'}",
        "",
    ]
    for blk in blocks:
        b_type = blk.get("type", "text")
        loc = blk.get("loc") or (f"page_{blk.get('page')}" if blk.get("page") is not None else "body")
        if b_type == "text":
            txt = str(blk.get("text", "")).strip()
            if txt:
                lines.append(f"[loc: {loc}]")
                lines.extend(txt.splitlines())
                lines.append("")
        elif b_type == "grid":
            headers = [str(h) for h in blk.get("headers", [])]
            rows = blk.get("rows", [])
            if len(rows) > large_table_threshold:
                lines.append(f"[loc: {loc}] (Large Table: {len(rows)} rows — query via TabularQueryTool)")
                if headers:
                    lines.append("| " + " | ".join(headers) + " |")
                    for row in rows[:3]:
                        vals = (
                            [str(row.get(h, "")) for h in headers]
                            if isinstance(row, dict)
                            else [str(c) for c in row]
                        )
                        lines.append("| " + " | ".join(vals) + " |")
                lines.append("")
            else:
                lines.append(f"[loc: {loc}]")
                if headers:
                    lines.append("| " + " | ".join(headers) + " |")
                    lines.append("| " + " | ".join("---" for _ in headers) + " |")
                for row in rows:
                    if isinstance(row, dict):
                        vals = [str(row.get(h, "")) for h in headers]
                    else:
                        vals = [str(c) for c in row]
                    lines.append("| " + " | ".join(vals) + " |")
                lines.append("")

    md_name = f"{Path(source_doc).name}.md"
    out_file = norm_docs_dir / md_name
    out_file.write_text("\n".join(lines), encoding="utf-8")
    return {
        "source_doc": source_doc,
        "md_file": md_name,
        "tags": list(tags),
        "acl_groups": list(acl_groups or []),
        "block_count": len(blocks),
        "line_count": len(lines),
    }


def _compute_entry_sha256(file_path: Path, tags: list[str], acl_groups: list[str]) -> str:
    import hashlib

    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    meta = json.dumps({"tags": sorted(tags), "acl_groups": sorted(acl_groups)}, ensure_ascii=False, sort_keys=True)
    h.update(meta.encode("utf-8"))
    return h.hexdigest()


def run_dual_track_ingest(
    agent_id: str,
    *,
    manifest_data: dict[str, Any] | None = None,
    manifest_path: str | Path | None = None,
    golden_set_path: str | Path | None = None,
    pipeline_path: str | Path | None = None,
    cache_dir: str | Path = ".cache/normalize",
    output_dir: str | Path = ".cache/v2",
    entity_hint: str = "",
    llm_client: Any = None,
    run_preflight: bool = True,
    incremental: bool = False,
    rebuild: bool = False,
    harness_version: str = "H0",
    harness_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run v2/v3 Dual-Track ingest (A-path JSON+exp & B-path RAG) + 2nd-stage Ontology build.

    Supports SHA-256 `incremental=True` mode using `file_state` and `doc_extract_cache/`
    guaranteeing full graph/quarantine equivalence with `rebuild=True`.
    """
    import hashlib

    import yaml
    from doc_index_tool.index_db import IndexDB
    from doc_insight_agent.telemetry.trace_store import TraceStore
    from doc_normalize_tool.dual_track import route_dual_track
    from doc_ontology_tool.builder import build_ontology_graph
    from doc_ontology_tool.graph_store import OntologyStore

    if manifest_data is None and manifest_path is not None:
        p = Path(manifest_path)
        manifest_data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"agent_id": agent_id, "files": []}
    elif manifest_data is None:
        manifest_data = {"agent_id": agent_id, "files": []}

    playbook_config: dict[str, Any] = {}
    if pipeline_path and Path(pipeline_path).exists():
        playbook_config = yaml.safe_load(Path(pipeline_path).read_text(encoding="utf-8")) or {}
    if not entity_hint:
        entity_hint = str(playbook_config.get("entity", ""))

    golden_set: list[dict[str, Any]] | None = None
    if golden_set_path and Path(golden_set_path).exists():
        raw_g = json.loads(Path(golden_set_path).read_text(encoding="utf-8"))
        if isinstance(raw_g, list):
            golden_set = raw_g

    out_dir = Path(output_dir) / agent_id
    out_dir.mkdir(parents=True, exist_ok=True)
    c_dir = Path(cache_dir)
    c_dir.mkdir(parents=True, exist_ok=True)
    norm_docs_dir = out_dir / "normalized_docs"
    norm_docs_dir.mkdir(parents=True, exist_ok=True)
    extract_cache_dir = out_dir / "doc_extract_cache"
    extract_cache_dir.mkdir(parents=True, exist_ok=True)

    index_db_path = out_dir / "index.sqlite"
    ontology_db_path = out_dir / "ontology.sqlite"
    audit_file = out_dir / f"ingest_kg_audit_{agent_id}.json"
    a_path_file = out_dir / "a_path.json"
    trace_db_path = out_dir / "traces.sqlite"

    use_incremental = (
        bool(incremental)
        and not bool(rebuild)
        and index_db_path.exists()
        and ontology_db_path.exists()
    )

    if not use_incremental:
        if index_db_path.exists():
            index_db_path.unlink()
        if ontology_db_path.exists():
            ontology_db_path.unlink()
        for stale in norm_docs_dir.glob("*.md"):
            stale.unlink()
        for stale_c in extract_cache_dir.glob("*.json"):
            stale_c.unlink()

    index_db = IndexDB(index_db_path)
    ontology_store = OntologyStore(ontology_db_path)

    # Seed aliases into IndexDB
    for canonical, alias_list in (playbook_config.get("aliases") or {}).items():
        if isinstance(alias_list, list):
            for al in alias_list:
                index_db.add_alias(str(canonical), str(al), source="playbook")

    entries = manifest_data.get("files", [])
    missing_files: list[str] = []
    resolved_entries: list[tuple[dict[str, Any], Path, list[str], list[str], str]] = []
    current_docs: set[str] = set()

    for entry in entries:
        rel_path = str(entry.get("rel_path", "") or "")
        local_path = str(entry.get("local_path", "") or "")
        tags = [str(t) for t in (entry.get("tags") or [])]
        acl_groups = [str(g) for g in (entry.get("acl_groups") or [])]
        f_path = _resolve_manifest_file(entry, manifest_path)
        if f_path is None:
            missing_id = str(local_path or rel_path or "<unknown>")
            missing_files.append(missing_id)
            logger.warning("Manifest file missing and skipped: %s", missing_id)
            continue
        sha = _compute_entry_sha256(f_path, tags, acl_groups)
        resolved_entries.append((entry, f_path, tags, acl_groups, sha))
        current_docs.add(f_path.name)

    if entries and not resolved_entries:
        raise FileNotFoundError(
            f"None of the {len(entries)} manifest files could be resolved for agent '{agent_id}': {missing_files[:5]}"
        )

    prev_states = ontology_store.get_file_states() if use_incremental else {}
    prev_docs = set(prev_states.keys())
    removed_docs = sorted(prev_docs - current_docs) if use_incremental else []
    added_docs: list[str] = []
    modified_docs: list[str] = []
    unchanged_docs: list[str] = []

    for _entry, f_path, _tags, _acl, sha in resolved_entries:
        doc_name = f_path.name
        if not use_incremental or doc_name not in prev_states:
            added_docs.append(doc_name)
        elif prev_states[doc_name]["sha256"] != sha:
            modified_docs.append(doc_name)
        else:
            cache_file = extract_cache_dir / f"{doc_name}.json"
            if cache_file.exists():
                unchanged_docs.append(doc_name)
            else:
                modified_docs.append(doc_name)

    if use_incremental and not added_docs and not modified_docs and not removed_docs:
        quality_gate = json.loads(audit_file.read_text(encoding="utf-8")) if audit_file.exists() else {}
        a_path_cached = json.loads(a_path_file.read_text(encoding="utf-8")) if a_path_file.exists() else {}
        graph_stats = ontology_store.to_graph_dict()["stats"]
        ts = TraceStore(trace_db_path)
        latest_ing = ts.get_latest_ingest_run(agent_id)
        ts.close()
        chunk_cnt = index_db.chunk_count()
        index_db.close()
        ontology_store.close()
        return {
            "agent_id": agent_id,
            "a_facts_count": len(a_path_cached.get("a_facts") or []),
            "a_tables_count": len(a_path_cached.get("a_tables") or []),
            "b_chunks_count": chunk_cnt,
            "missing_files": missing_files,
            "ontology": {"stats": graph_stats},
            "quality_gate": quality_gate,
            "preflight": None,
            "ingest_run_id": (latest_ing or {}).get("ingest_run_id", ""),
            "trace_db_path": str(trace_db_path),
            "audit_file": str(audit_file),
            "a_path_file": str(a_path_file),
            "index_db_path": str(index_db_path),
            "ontology_db_path": str(ontology_db_path),
            "normalized_docs_dir": str(norm_docs_dir),
            "incremental_stats": {
                "mode": "incremental",
                "added": [],
                "modified": [],
                "removed": [],
                "unchanged": unchanged_docs,
                "rebuilt_graph": False,
            },
        }

    # Remove stale documents
    for rem_doc in removed_docs:
        md_p = norm_docs_dir / f"{rem_doc}.md"
        if md_p.exists():
            md_p.unlink()
        cf_p = extract_cache_dir / f"{rem_doc}.json"
        if cf_p.exists():
            cf_p.unlink()
        index_db.delete_by_source_doc(rem_doc)
        ontology_store.delete_nodes_by_source_doc(rem_doc)
        ontology_store.delete_file_state(rem_doc)

    all_a_facts: list[dict[str, Any]] = []
    all_a_tables: list[dict[str, Any]] = []
    all_b_chunks: list[dict[str, Any]] = []
    all_qualitative_clauses: list[dict[str, Any]] = []
    all_rejected: list[dict[str, Any]] = []
    norm_doc_texts: dict[str, str] = {}
    mirror_records: list[dict[str, Any]] = []

    eff_extractor_rules = (harness_spec or {}).get("extractor_rules") if isinstance(harness_spec, dict) else None
    eff_ontology_rules = (harness_spec or {}).get("ontology_rules") if isinstance(harness_spec, dict) else None

    unchanged_set = set(unchanged_docs)
    modified_set = set(modified_docs)

    for entry, f_path, tags, acl_groups, sha in resolved_entries:
        doc_name = f_path.name
        cache_file = extract_cache_dir / f"{doc_name}.json"

        if use_incremental and doc_name in unchanged_set and cache_file.exists():
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            all_a_facts.extend(cached.get("a_facts") or [])
            all_a_tables.extend(cached.get("a_tables") or [])
            all_b_chunks.extend(cached.get("b_chunks") or [])
            all_qualitative_clauses.extend(cached.get("qualitative_clauses") or [])
            all_rejected.extend(cached.get("rejected_candidates") or [])
            m_rec = cached.get("mirror_record") or {
                "source_doc": doc_name,
                "md_file": f"{doc_name}.md",
                "tags": tags,
                "acl_groups": acl_groups,
            }
            mirror_records.append(m_rec)
            md_path = norm_docs_dir / m_rec["md_file"]
            if md_path.exists():
                norm_doc_texts[doc_name] = md_path.read_text(encoding="utf-8", errors="replace")
            continue

        if use_incremental and doc_name in modified_set:
            index_db.delete_by_source_doc(doc_name)
            ontology_store.delete_nodes_by_source_doc(doc_name)

        parsed_dir = None
        if f_path.suffix.lower() == ".pdf":
            pdf_parsed_dir = c_dir / "parsed" / f_path.stem
            try:
                parse_pdf_to_dir(f_path, pdf_parsed_dir)
                parsed_dir = pdf_parsed_dir
            except Exception as e:
                logger.warning("Parse harness failed for %s: %s", f_path, e)

        blocks = normalize_file(
            f_path,
            cache_dir=c_dir,
            tags=tags,
            parsed_dir=str(parsed_dir) if parsed_dir else None,
        )
        m_rec = _write_normalized_doc_mirror(norm_docs_dir, doc_name, blocks, tags, acl_groups=acl_groups)
        mirror_records.append(m_rec)
        md_path = norm_docs_dir / m_rec["md_file"]
        if md_path.exists():
            norm_doc_texts[doc_name] = md_path.read_text(encoding="utf-8", errors="replace")

        dt = route_dual_track(
            blocks,
            source_doc=doc_name,
            source_path=str(f_path),
            entity_hint=entity_hint,
            tags=tags,
            llm_client=llm_client,
            extractor_rules=eff_extractor_rules,
        )
        doc_a_facts = [{**dict(x), "acl_groups": list(acl_groups)} for x in dt["a_facts"]]
        doc_a_tables = [{**dict(x), "acl_groups": list(acl_groups)} for x in dt["a_tables"]]
        doc_b_chunks = [{**dict(x), "acl_groups": list(acl_groups)} for x in dt["b_chunks"]]
        doc_clauses = [{**dict(x), "acl_groups": list(acl_groups)} for x in dt.get("qualitative_clauses", [])]
        doc_rejected = list(dt.get("rejected_candidates", []))

        for chunk in doc_b_chunks:
            index_db.add_prose_chunk(
                chunk_id=chunk["chunk_id"],
                text=chunk["text"],
                source_path=chunk.get("source_path", chunk["source_doc"]),
                source_tag=chunk.get("source_tag", ""),
                page=chunk.get("page"),
                loc=chunk.get("loc", ""),
                linked_a_nodes=chunk.get("linked_a_nodes"),
                chunk_kind=chunk.get("chunk_kind", "narrative"),
                acl_groups=acl_groups,
            )

        cache_file.write_text(
            json.dumps(
                {
                    "a_facts": doc_a_facts,
                    "a_tables": doc_a_tables,
                    "b_chunks": doc_b_chunks,
                    "qualitative_clauses": doc_clauses,
                    "rejected_candidates": doc_rejected,
                    "mirror_record": m_rec,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        ontology_store.upsert_file_state(
            doc_name,
            sha,
            rel_path=str(entry.get("rel_path") or doc_name),
            tags=tags,
            acl_groups=acl_groups,
        )

        all_a_facts.extend(doc_a_facts)
        all_a_tables.extend(doc_a_tables)
        all_b_chunks.extend(doc_b_chunks)
        all_qualitative_clauses.extend(doc_clauses)
        all_rejected.extend(doc_rejected)

    (norm_docs_dir / "manifest.json").write_text(
        json.dumps({"agent_id": agent_id, "documents": mirror_records}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    if use_incremental:
        ontology_store.clear_graph()

    ont_summary = build_ontology_graph(
        ontology_store,
        all_a_facts,
        all_a_tables,
        all_b_chunks,
        golden_set=golden_set,
        playbook_config=playbook_config,
        llm_client=llm_client,
        index_db=index_db,
        normalized_docs=norm_doc_texts,
        qualitative_clauses=all_qualitative_clauses,
        ontology_rules=eff_ontology_rules,
    )

    # Register induced aliases into IndexDB (additive only)
    for canon, al_list in ((ont_summary.get("induced_summary") or {}).get("induced_aliases") or {}).items():
        for al in al_list or []:
            index_db.add_alias(str(canon), str(al), source="induced")

    # Quarantine B-path chunks & entity vectors from superseded documents in IndexDB
    index_db.mark_superseded_sources(ont_summary.get("superseded_source_docs", []))

    from doc_ontology_tool.quality_gate import run_ingest_kg_quality_gate

    quality_gate = run_ingest_kg_quality_gate(
        all_a_facts,
        all_a_tables,
        all_b_chunks,
        ontology_store,
        index_db,
        rejected_candidates=all_rejected,
        superseded_source_docs=ont_summary.get("superseded_source_docs", []),
        normalized_docs=norm_doc_texts,
        qualitative_clauses=all_qualitative_clauses,
    )
    audit_file.write_text(
        json.dumps(quality_gate, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    preflight_report: dict[str, Any] | None = None
    if run_preflight:
        from eval.synthetic_probes import run_preflight_coverage

        preflight_report = run_preflight_coverage(
            agent_id,
            ontology_store,
            index_db,
            normalized_docs_dir=norm_docs_dir,
            playbook_config=playbook_config,
            output_dir=out_dir,
        )

    a_path_file.write_text(
        json.dumps(
            {"a_facts": all_a_facts, "a_tables": all_a_tables, "rejected_candidates": all_rejected},
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    manifest_fingerprint_parts = [f"{f_path.name}:{sha}" for _e, f_path, _t, _a, sha in resolved_entries]
    manifest_hash = hashlib.sha1("\n".join(sorted(manifest_fingerprint_parts)).encode("utf-8")).hexdigest()[:16]

    trace_store = TraceStore(trace_db_path)
    try:
        ingest_run_id = trace_store.record_ingest_run(
            agent_id,
            harness_version=harness_version,
            kg_version="v3",
            embedder_id=str(getattr(getattr(index_db, "embedder", None), "embedder_id", "")),
            manifest_hash=manifest_hash,
            quality_gate=quality_gate,
            stats=ont_summary.get("stats", {}),
        )
    finally:
        trace_store.close()
        index_db.close()
        ontology_store.close()

    return {
        "agent_id": agent_id,
        "a_facts_count": len(all_a_facts),
        "a_tables_count": len(all_a_tables),
        "b_chunks_count": len(all_b_chunks),
        "missing_files": missing_files,
        "ontology": ont_summary,
        "quality_gate": quality_gate,
        "preflight": preflight_report,
        "ingest_run_id": ingest_run_id,
        "trace_db_path": str(trace_db_path),
        "audit_file": str(audit_file),
        "a_path_file": str(a_path_file),
        "index_db_path": str(index_db_path),
        "ontology_db_path": str(ontology_db_path),
        "normalized_docs_dir": str(norm_docs_dir),
        "incremental_stats": {
            "mode": "incremental" if use_incremental else "full",
            "added": added_docs,
            "modified": modified_docs,
            "removed": removed_docs,
            "unchanged": unchanged_docs,
            "rebuilt_graph": True,
        },
    }


def main() -> None:
    """CLI entry point for batch ingest."""
    parser = argparse.ArgumentParser(description="Run batch ingestion and quality classification.")
    parser.add_argument("--agent-id", required=True, help="Agent/tenant identifier")
    parser.add_argument("--manifest", required=True, help="Path to manifest JSON")
    parser.add_argument(
        "--mode",
        default="v1",
        choices=["v1", "v2"],
        help="Ingest mode (v1 legacy or v2 dual-track+ontology)",
    )
    parser.add_argument("--golden-set", default=None, help="Optional golden set JSON for v2 mode")
    parser.add_argument("--pipeline", default=None, help="Optional pipeline YAML for v2 mode")
    parser.add_argument("--strict", action="store_true", help="Enforce CORPUS_SYNC_STRICT=1")
    parser.add_argument("--preflight", action="store_true", help="Run P1 synthetic silver probe preflight")
    parser.add_argument("--incremental", action="store_true", help="Run SHA-256 incremental ingest")
    parser.add_argument("--rebuild", action="store_true", help="Force full rebuild")
    parser.add_argument("--cache-dir", default=".cache/normalize", help="Normalize cache directory")
    parser.add_argument("--output-dir", default="eval", help="Report output directory")

    args = parser.parse_args()
    try:
        if args.mode == "v2":
            summary = run_dual_track_ingest(
                agent_id=args.agent_id,
                manifest_path=args.manifest,
                golden_set_path=args.golden_set,
                pipeline_path=args.pipeline,
                cache_dir=args.cache_dir,
                output_dir=args.output_dir,
                run_preflight=args.preflight,
                incremental=args.incremental,
                rebuild=args.rebuild,
            )
            print(json.dumps(summary, indent=2, ensure_ascii=False))
            return

        run_batch_ingest(
            agent_id=args.agent_id,
            manifest_path=args.manifest,
            cache_dir=args.cache_dir,
            output_dir=args.output_dir,
            strict=args.strict,
        )
    except SystemExit as e:
        sys.exit(e.code)


if __name__ == "__main__":
    main()
