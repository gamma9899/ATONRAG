"""Automated Ingest & Knowledge Graph Quality Gate (P0-W4).

Audits extracted A-path facts, ontology concepts/edges, supersedes integrity,
B-path draft quarantine, golden_hint hygiene, and hub degree concentration.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.rules import is_valid_concept_label, validate_edge

_UNIT_NUM_RE = re.compile(
    r"(?<![0-9.,])([+-]?\d{1,3}(?:,\d{3})*(?:\.\d+)?|[+-]?\d+(?:\.\d+)?)\s*"
    r"(억원|조원|천만원|백만원|만원|USD/kg|MWh|%p|%)"
)


def _norm_num_val(raw: str) -> str | None:
    try:
        v = float(str(raw).replace(",", "").strip())
    except ValueError:
        return None
    if v.is_integer():
        return str(int(v))
    return f"{v:g}"


def _audit_vector_quality(index_db: Any, b_chunks: list[dict[str, Any]], sup_doc_names: set[str]) -> dict[str, Any]:
    """Compute vector self-retrieval recall@3, embedding collapse rate, and chunk boundary integrity."""
    out: dict[str, Any] = {
        "vector_self_retrieval_recall": None,
        "embedding_collapse_rate": 0.0,
        "vector_sample_count": 0,
    }
    if index_db is None:
        return out

    active_chunks = [
        ch
        for ch in b_chunks
        if Path(str(ch.get("source_doc", ""))).name not in sup_doc_names and str(ch.get("text", "")).strip()
    ]
    sample_chunks = active_chunks[:15]
    hits = 0
    tested = 0
    if sample_chunks and hasattr(index_db, "search_hybrid"):
        for ch in sample_chunks:
            cid = str(ch.get("chunk_id", ""))
            txt = str(ch.get("text", "")).strip()
            snippet = " ".join(txt.split()[:16])[:120]
            if not cid or len(snippet) < 4:
                continue
            tested += 1
            res = index_db.search_hybrid(snippet, limit=3, excluded_source_docs=sup_doc_names)
            if any(str(r.get("chunk_id", "")) == cid for r in res):
                hits += 1
        if tested > 0:
            out["vector_self_retrieval_recall"] = round(hits / tested, 4)
            out["vector_sample_count"] = tested

    # Embedding collapse check across entity_vectors & prose_chunks
    collapse_count = 0
    total_vecs = 0
    seen_hashes: dict[tuple[float, ...], str] = {}
    if hasattr(index_db, "_connect") and hasattr(index_db, "_close"):
        import json as _json

        conn = index_db._connect()
        try:
            for tbl, id_col, txt_col in (
                ("prose_chunks", "chunk_id", "text"),
                ("entity_vectors", "entity_id", "text"),
            ):
                try:
                    rows = conn.execute(f"SELECT {id_col}, {txt_col}, embedding_json FROM {tbl} LIMIT 200").fetchall()
                except Exception:
                    continue
                for r in rows:
                    raw_emb = r["embedding_json"] or ""
                    if not raw_emb:
                        continue
                    try:
                        vec = _json.loads(raw_emb)
                    except Exception:
                        collapse_count += 1
                        total_vecs += 1
                        continue
                    if not isinstance(vec, list) or not vec:
                        collapse_count += 1
                        total_vecs += 1
                        continue
                    total_vecs += 1
                    norm = math.sqrt(sum(float(x) * float(x) for x in vec))
                    if norm < 1e-8:
                        collapse_count += 1
                        continue
                    sig = tuple(round(float(x), 4) for x in vec[:16])
                    txt_norm = re.sub(r"\s+", " ", str(r[txt_col] or "")).strip().lower()[:120]
                    prev_txt = seen_hashes.get(sig)
                    if prev_txt is not None and prev_txt != txt_norm:
                        collapse_count += 1
                    else:
                        seen_hashes[sig] = txt_norm
        finally:
            index_db._close(conn)
    if total_vecs > 0:
        out["embedding_collapse_rate"] = round(collapse_count / total_vecs, 4)
    return out


def run_ingest_kg_quality_gate(
    a_facts: list[dict[str, Any]],
    a_tables: list[dict[str, Any]],
    b_chunks: list[dict[str, Any]],
    store: OntologyStore,
    index_db: Any = None,
    *,
    rejected_candidates: list[dict[str, Any]] | None = None,
    superseded_source_docs: list[str] | set[str] | None = None,
    max_degree_ratio_warn: float = 0.45,
    normalized_docs: dict[str, str] | None = None,
    qualitative_clauses: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compute quantitative ingest, KG, vector, and source-loss hygiene metrics and return audit report."""
    # 1. Fact hygiene (garbage keys & zero-truncation check)
    garbage_facts: list[dict[str, Any]] = []
    for fact in a_facts:
        key = str(fact.get("key", "") or "")
        num = fact.get("numeric_value")
        val = str(fact.get("value", "") or "")
        exp = str(fact.get("exp", "") or "")
        if not is_valid_concept_label(key):
            garbage_facts.append({"node_id": fact.get("node_id"), "key": key, "reason": "invalid_key"})
            continue
        if num == 0.0 and re.search(r"[1-9]", val):
            garbage_facts.append({"node_id": fact.get("node_id"), "key": key, "reason": "zero_truncation", "exp": exp[:60]})

    # 2. Concept node hygiene
    all_nodes = store.list_nodes()
    node_by_id = {n["node_id"]: n for n in all_nodes}
    garbage_concepts = [
        {"node_id": n["node_id"], "label": n.get("label", "")}
        for n in all_nodes
        if n.get("kind") == "concept" and not is_valid_concept_label(str(n.get("label", "")))
    ]

    # 3. Edge schema validation + false supersedes check + golden_hint hygiene + degree stats
    all_edges = store.list_edges()
    edge_schema_violations: list[dict[str, Any]] = []
    false_supersedes: list[dict[str, Any]] = []
    superseded_ids: set[str] = set()
    degree: dict[str, int] = {}

    for edge in all_edges:
        s_id, d_id = edge["src"], edge["dst"]
        degree[s_id] = degree.get(s_id, 0) + 1
        degree[d_id] = degree.get(d_id, 0) + 1
        src_n = node_by_id.get(s_id)
        dst_n = node_by_id.get(d_id)
        if not src_n or not dst_n:
            edge_schema_violations.append({"src": s_id, "dst": d_id, "relation": edge["relation"], "reason": "dangling_node"})
            continue
        ok, reason = validate_edge(src_n["kind"], dst_n["kind"], edge)
        if not ok:
            edge_schema_violations.append({"src": s_id, "dst": d_id, "relation": edge["relation"], "reason": reason})
        if edge["relation"] == "supersedes":
            superseded_ids.add(d_id)
            s_pl = src_n.get("payload") or {}
            d_pl = dst_n.get("payload") or {}
            if (
                s_pl.get("entity_scope") != d_pl.get("entity_scope")
                or s_pl.get("measure_type") != d_pl.get("measure_type")
                or str(s_pl.get("as_of", "")) != str(d_pl.get("as_of", ""))
            ):
                false_supersedes.append(
                    {
                        "src": s_id,
                        "dst": d_id,
                        "src_key": s_pl.get("key"),
                        "dst_key": d_pl.get("key"),
                        "src_dims": (s_pl.get("entity_scope"), s_pl.get("measure_type"), s_pl.get("as_of")),
                        "dst_dims": (d_pl.get("entity_scope"), d_pl.get("measure_type"), d_pl.get("as_of")),
                    }
                )

    golden_hint_to_superseded = [
        {"src": e["src"], "dst": e["dst"]}
        for e in all_edges
        if e["relation"] == "golden_hint" and e["dst"] in superseded_ids
    ]

    # 4. B-path draft leak count in IndexDB
    sup_doc_names = {Path(str(d)).name for d in (superseded_source_docs or []) if str(d).strip()}
    b_path_draft_leak_count = 0
    if index_db is not None and sup_doc_names:
        if hasattr(index_db, "count_active_chunks_for_sources"):
            b_path_draft_leak_count = int(index_db.count_active_chunks_for_sources(sup_doc_names))

    # 5. Degree concentration stats
    total_nodes = len(all_nodes)
    max_node_degree = max(degree.values(), default=0)
    max_node_degree_ratio = round(max_node_degree / total_nodes, 3) if total_nodes else 0.0

    # 6. Source-to-AI-ready information loss metrics (NO placebo 1.0!)
    source_numeric_recall: float | None = None
    source_section_coverage: float | None = None
    total_source_chars = sum(len(re.sub(r"\s+", "", str(ch.get("text", "")))) for ch in b_chunks)
    if normalized_docs:
        active_doc_texts: dict[str, str] = {}
        for d_name, d_txt in normalized_docs.items():
            base_n = Path(str(d_name)).name
            if base_n not in sup_doc_names:
                active_doc_texts[base_n] = str(d_txt or "")
        total_source_chars = max(
            total_source_chars,
            sum(len(re.sub(r"\s+", "", t)) for t in active_doc_texts.values()),
        )
        # Source numeric recall across active non-superseded docs
        src_nums: set[str] = set()
        for t in active_doc_texts.values():
            for m in _UNIT_NUM_RE.finditer(t):
                nv = _norm_num_val(m.group(1).lstrip("+-"))
                if nv:
                    src_nums.add(nv)
        if src_nums:
            extracted_pool: set[str] = set()
            for f in a_facts:
                if Path(str(f.get("source_doc", ""))).name in sup_doc_names:
                    continue
                for fld in ("numeric_value", "prev_numeric_value", "canonical_numeric_value"):
                    nv = _norm_num_val(str(f.get(fld))) if f.get(fld) is not None else None
                    if nv:
                        extracted_pool.add(nv)
            for ch in b_chunks:
                if Path(str(ch.get("source_doc", ""))).name in sup_doc_names:
                    continue
                for m in _UNIT_NUM_RE.finditer(str(ch.get("text", ""))):
                    nv = _norm_num_val(m.group(1).lstrip("+-"))
                    if nv:
                        extracted_pool.add(nv)
            for tb in a_tables:
                for st in (tb.get("summary_stats") or {}).values():
                    if isinstance(st, dict):
                        for v in st.values():
                            nv = _norm_num_val(str(v))
                            if nv:
                                extracted_pool.add(nv)
            source_numeric_recall = round(len(src_nums & extracted_pool) / len(src_nums), 4)

        if active_doc_texts:
            represented_docs = {
                Path(str(n.get("source_doc", ""))).name
                for n in all_nodes
                if n.get("source_doc") and n.get("kind") in ("a_fact", "a_table", "clause", "b_chunk")
            }
            covered = sum(1 for dn in active_doc_texts if dn in represented_docs)
            source_section_coverage = round(covered / len(active_doc_texts), 4)

    # 7. Vector quality & chunk boundary integrity
    vec_audit = _audit_vector_quality(index_db, b_chunks, sup_doc_names)
    good_chunks = sum(
        1
        for ch in b_chunks
        if len(str(ch.get("text", "")).strip()) >= 12
        or str(ch.get("chunk_kind", "")) in ("footnote", "title")
    )
    chunk_boundary_integrity = round(good_chunks / len(b_chunks), 4) if b_chunks else None

    # 8. Graph collapse guard: substantive corpus must produce multi-node connected graph
    graph_collapse = bool(total_source_chars >= 80 and (total_nodes <= 1 or len(all_edges) == 0))
    vec_sr = vec_audit["vector_self_retrieval_recall"]
    vec_gate_ok = vec_sr is None or vec_sr >= 0.70

    gate_pass = (
        len(garbage_facts) == 0
        and len(garbage_concepts) == 0
        and len(false_supersedes) == 0
        and b_path_draft_leak_count == 0
        and len(golden_hint_to_superseded) == 0
        and len(edge_schema_violations) == 0
        and not graph_collapse
        and vec_gate_ok
    )

    warnings: list[str] = []
    if max_node_degree_ratio > max_degree_ratio_warn:
        warnings.append(
            f"max_node_degree_ratio ({max_node_degree_ratio}) exceeds target {max_degree_ratio_warn}"
        )
    if graph_collapse:
        warnings.append(f"graph_collapse detected: substantive corpus ({total_source_chars} chars) produced {total_nodes} nodes and {len(all_edges)} edges")
    if not vec_gate_ok:
        warnings.append(f"vector_self_retrieval_recall ({vec_sr}) below target 0.70")

    clause_count = len(qualitative_clauses) if qualitative_clauses is not None else sum(1 for n in all_nodes if n.get("kind") == "clause")

    return {
        "gate_pass": gate_pass,
        "a_facts_count": len(a_facts),
        "a_tables_count": len(a_tables),
        "b_chunks_count": len(b_chunks),
        "clauses_count": clause_count,
        "total_nodes": total_nodes,
        "total_edges": len(all_edges),
        "garbage_fact_count": len(garbage_facts),
        "garbage_facts": garbage_facts,
        "garbage_concept_count": len(garbage_concepts),
        "garbage_concepts": garbage_concepts,
        "false_supersedes_count": len(false_supersedes),
        "false_supersedes": false_supersedes,
        "b_path_draft_leak_count": b_path_draft_leak_count,
        "golden_hint_to_superseded_count": len(golden_hint_to_superseded),
        "edge_schema_violations": len(edge_schema_violations),
        "edge_schema_violation_details": edge_schema_violations,
        "max_node_degree": max_node_degree,
        "max_node_degree_ratio": max_node_degree_ratio,
        "rejected_candidates_count": len(rejected_candidates or []),
        "source_numeric_recall": source_numeric_recall,
        "source_section_coverage": source_section_coverage,
        "vector_self_retrieval_recall": vec_sr,
        "embedding_collapse_rate": vec_audit["embedding_collapse_rate"],
        "chunk_boundary_integrity": chunk_boundary_integrity,
        "graph_collapse": graph_collapse,
        "warnings": warnings,
    }
