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

        f_path = Path(local_path) if local_path else Path(rel_path)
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
        "block_count": len(blocks),
        "line_count": len(lines),
    }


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
) -> dict[str, Any]:
    """Run v2 Dual-Track ingest (A-path JSON+exp & B-path RAG) + 2nd-stage Ontology build."""
    import yaml
    from doc_index_tool.index_db import IndexDB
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

    index_db_path = out_dir / "index.sqlite"
    ontology_db_path = out_dir / "ontology.sqlite"
    if index_db_path.exists():
        index_db_path.unlink()
    if ontology_db_path.exists():
        ontology_db_path.unlink()

    index_db = IndexDB(index_db_path)
    ontology_store = OntologyStore(ontology_db_path)

    # Seed aliases into IndexDB
    for canonical, alias_list in (playbook_config.get("aliases") or {}).items():
        if isinstance(alias_list, list):
            for al in alias_list:
                index_db.add_alias(str(canonical), str(al), source="playbook")

    all_a_facts: list[dict[str, Any]] = []
    all_a_tables: list[dict[str, Any]] = []
    all_b_chunks: list[dict[str, Any]] = []

    norm_docs_dir = out_dir / "normalized_docs"
    if norm_docs_dir.exists():
        for stale in norm_docs_dir.glob("*.md"):
            stale.unlink()
    norm_docs_dir.mkdir(parents=True, exist_ok=True)
    mirror_records: list[dict[str, Any]] = []

    for entry in manifest_data.get("files", []):
        rel_path = entry.get("rel_path", "")
        local_path = entry.get("local_path", "")
        tags = entry.get("tags", [])
        f_path = Path(local_path) if local_path else Path(rel_path)
        if not f_path.exists():
            continue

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
        mirror_records.append(
            _write_normalized_doc_mirror(norm_docs_dir, f_path.name, blocks, tags)
        )
        dt = route_dual_track(
            blocks,
            source_doc=f_path.name,
            source_path=str(f_path),
            entity_hint=entity_hint,
            tags=tags,
            llm_client=llm_client,
        )
        all_a_facts.extend(dt["a_facts"])
        all_a_tables.extend(dt["a_tables"])
        all_b_chunks.extend(dt["b_chunks"])

    (norm_docs_dir / "manifest.json").write_text(
        json.dumps({"agent_id": agent_id, "documents": mirror_records}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    for chunk in all_b_chunks:
        index_db.add_prose_chunk(
            chunk_id=chunk["chunk_id"],
            text=chunk["text"],
            source_path=chunk.get("source_path", chunk["source_doc"]),
            source_tag=chunk.get("source_tag", ""),
            page=chunk.get("page"),
            loc=chunk.get("loc", ""),
            linked_a_nodes=chunk.get("linked_a_nodes"),
        )

    ont_summary = build_ontology_graph(
        ontology_store,
        all_a_facts,
        all_a_tables,
        all_b_chunks,
        golden_set=golden_set,
        playbook_config=playbook_config,
        llm_client=llm_client,
    )

    a_path_file = out_dir / "a_path.json"
    a_path_file.write_text(
        json.dumps({"a_facts": all_a_facts, "a_tables": all_a_tables}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return {
        "agent_id": agent_id,
        "a_facts_count": len(all_a_facts),
        "a_tables_count": len(all_a_tables),
        "b_chunks_count": len(all_b_chunks),
        "ontology": ont_summary,
        "a_path_file": str(a_path_file),
        "index_db_path": str(index_db_path),
        "ontology_db_path": str(ontology_db_path),
        "normalized_docs_dir": str(norm_docs_dir),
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
