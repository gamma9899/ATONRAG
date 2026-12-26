"""Layer 3 Evaluation — Grounded Retrieval & Quarantine Hygiene (P2-W2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _norm(val: Any) -> str:
    return str(val or "").strip().lower().replace(",", "").replace(" ", "")


def evaluate_l3_retrieval(case: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    """Evaluate gold node/chunk recall, MRR, superseded contamination, primary hit, and fallback dependence."""
    active_facts = result.get("active_a_facts") or []
    b_chunks = result.get("b_chunks") or []
    tabular_results = result.get("tabular_results") or []
    file_inspect_results = result.get("file_inspect_results") or []
    superseded_facts = result.get("superseded_facts") or []
    summary = (result.get("scorecard") or {}).get("summary") or {}

    expect_abstain = bool(case.get("expect_abstain", False))
    abstained = bool(result.get("abstained", False))

    # Build ordered active evidence list for recall & MRR
    ordered_evidence: list[dict[str, str]] = []
    for f in active_facts:
        ordered_evidence.append(
            {
                "node_id": str(f.get("node_id", "")),
                "source_doc": Path(str(f.get("source_doc", ""))).name,
                "text": f"{f.get('key', '')} {f.get('value', '')} {f.get('exp', '')} {f.get('attributes', '')}",
                "rollup_stale": str(bool(f.get("rollup_stale", False))),
            }
        )
    for tr in tabular_results:
        ordered_evidence.append(
            {
                "node_id": str(tr.get("node_id", "")),
                "source_doc": Path(str(tr.get("source_doc", ""))).name,
                "text": f"{tr.get('table_name', '')} {tr.get('applied_filter', '')} {tr.get('groups', '')} {tr.get('breakdown_by_filter', '')}",
                "rollup_stale": "False",
            }
        )
    for ch in b_chunks:
        ordered_evidence.append(
            {
                "node_id": str(ch.get("chunk_id", "")),
                "source_doc": Path(str(ch.get("source_doc", "") or ch.get("source_path", ""))).name,
                "text": str(ch.get("text", "")),
                "rollup_stale": "False",
            }
        )
    for fi in file_inspect_results:
        for h in fi.get("hits") or []:
            ordered_evidence.append(
                {
                    "node_id": f"{h.get('source_doc', '')}:{h.get('line_start', 0)}",
                    "source_doc": Path(str(h.get("source_doc", ""))).name,
                    "text": str(h.get("excerpt", "")),
                    "rollup_stale": "False",
                }
            )

    active_docs = {ev["source_doc"] for ev in ordered_evidence if ev["source_doc"]}
    all_ev_blob = _norm(" ".join(ev["text"] for ev in ordered_evidence))

    # Gold node recall@k
    exp_docs = [Path(str(d)).name for d in (case.get("expected_source_docs") or []) if str(d).strip()]
    exp_concepts = [str(c).strip() for c in (case.get("expected_concepts") or []) if str(c).strip()]
    if expect_abstain:
        gold_node_recall: float | None = 1.0 if abstained else 0.0
    elif exp_docs or exp_concepts:
        total_targets = len(exp_docs) + len(exp_concepts)
        hits = sum(1 for d in exp_docs if d in active_docs)
        hits += sum(1 for c in exp_concepts if _norm(c) in all_ev_blob)
        gold_node_recall = round(hits / max(1, total_targets), 4)
    else:
        gold_node_recall = None

    # Gold chunk recall@k
    exp_b_docs = [Path(str(d)).name for d in (case.get("expected_b_docs") or []) if str(d).strip()]
    exp_kws = [str(k).strip() for k in (case.get("expected_keywords") or []) if str(k).strip()]
    chunk_docs = {
        Path(str(ch.get("source_doc", "") or ch.get("source_path", ""))).name for ch in b_chunks
    } | {
        Path(str(h.get("source_doc", ""))).name
        for fi in file_inspect_results
        for h in (fi.get("hits") or [])
    }
    chunk_blob = _norm(
        " ".join(str(ch.get("text", "")) for ch in b_chunks)
        + " "
        + " ".join(str(h.get("excerpt", "")) for fi in file_inspect_results for h in (fi.get("hits") or []))
    )
    if expect_abstain:
        gold_chunk_recall: float | None = 1.0 if abstained else 0.0
    elif exp_b_docs or exp_kws:
        total_c = len(exp_b_docs) + len(exp_kws)
        hits_c = sum(1 for d in exp_b_docs if d in chunk_docs)
        hits_c += sum(1 for kw in exp_kws if _norm(kw) in chunk_blob or _norm(kw) in all_ev_blob)
        gold_chunk_recall = round(hits_c / max(1, total_c), 4)
    else:
        gold_chunk_recall = None

    # MRR
    exp_values = [_norm(v) for v in (case.get("expected_values") or []) if _norm(v)]
    if expect_abstain:
        mrr = 1.0 if abstained else 0.0
    else:
        mrr = 0.0
        for rank, ev in enumerate(ordered_evidence, start=1):
            ev_txt = _norm(ev["text"])
            doc_hit = bool(exp_docs) and ev["source_doc"] in exp_docs
            val_hit = bool(exp_values) and any(v in ev_txt for v in exp_values)
            if doc_hit or val_hit or (not exp_docs and not exp_values):
                mrr = round(1.0 / rank, 4)
                break

    # Superseded contamination rate across active retrieved items
    forbidden_docs = {Path(str(d)).name for d in (case.get("forbidden_source_docs") or []) if str(d).strip()}
    superseded_ids = {str(sf.get("node_id", "")) for sf in superseded_facts if sf.get("node_id")}
    contaminated = 0
    for ev in ordered_evidence:
        if (
            (forbidden_docs and ev["source_doc"] in forbidden_docs)
            or ev["rollup_stale"] == "True"
            or (ev["node_id"] and ev["node_id"] in superseded_ids)
        ):
            contaminated += 1
    superseded_contamination_rate = round(contaminated / max(1, len(ordered_evidence)), 4) if contaminated else 0.0

    # Primary hit & fallback dependence
    fallback_used = bool(summary.get("fallback_used", False))
    primary_cov = bool(summary.get("primary_coverage_pass", False))
    allow_fallback = bool(case.get("allow_fallback_grep", False))

    if expect_abstain:
        primary_hit_rate = 1.0 if abstained else 0.0
    else:
        primary_hit_rate = 1.0 if (primary_cov and (not fallback_used or allow_fallback)) else 0.0

    return {
        "gold_node_recall_at_k": gold_node_recall,
        "gold_chunk_recall_at_k": gold_chunk_recall,
        "mrr": mrr,
        "superseded_contamination_rate": superseded_contamination_rate,
        "primary_hit_rate": primary_hit_rate,
        "fallback_dependence_rate": 1.0 if fallback_used else 0.0,
    }
