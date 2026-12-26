"""Layer 1 Evaluation — Ingest & Knowledge Graph Hygiene (P2-W2)."""

from __future__ import annotations

from typing import Any


def evaluate_l1_ingest(
    audit_report: dict[str, Any] | None,
    *,
    expected_fact_count: int | None = None,
) -> dict[str, Any]:
    """Compute L1 ingest/KG quality metrics from run_ingest_kg_quality_gate output."""
    if not audit_report:
        return {
            "extraction_recall": 0.0,
            "garbage_rate": 0.0,
            "false_supersedes_rate": 0.0,
            "b_draft_leak_rate": 0.0,
            "hub_degree_max_ratio": 0.0,
            "gate_pass": False,
        }

    a_facts_count = int(audit_report.get("a_facts_count", 0) or 0)
    b_chunks_count = int(audit_report.get("b_chunks_count", 0) or 0)
    total_nodes = int(audit_report.get("total_nodes", 0) or 0)
    total_edges = int(audit_report.get("total_edges", 0) or 0)
    garbage_fact_count = int(audit_report.get("garbage_fact_count", 0) or 0)
    garbage_concept_count = int(audit_report.get("garbage_concept_count", 0) or 0)
    false_supersedes_count = int(audit_report.get("false_supersedes_count", 0) or 0)
    b_draft_leak_count = int(audit_report.get("b_path_draft_leak_count", 0) or 0)

    if expected_fact_count is not None and expected_fact_count > 0:
        extraction_recall: float | None = round(min(1.0, a_facts_count / expected_fact_count), 4)
    elif audit_report.get("source_numeric_recall") is not None:
        extraction_recall = round(float(audit_report["source_numeric_recall"]), 4)
    else:
        extraction_recall = None

    garbage_rate = round(
        (garbage_fact_count + garbage_concept_count) / max(1, a_facts_count + total_nodes),
        4,
    )
    false_supersedes_rate = round(false_supersedes_count / max(1, total_edges), 4) if false_supersedes_count else 0.0
    b_draft_leak_rate = round(b_draft_leak_count / max(1, b_chunks_count), 4) if b_draft_leak_count else 0.0
    hub_degree_max_ratio = round(float(audit_report.get("max_node_degree_ratio", 0.0) or 0.0), 4)

    return {
        "extraction_recall": extraction_recall,
        "source_numeric_recall": audit_report.get("source_numeric_recall"),
        "source_section_coverage": audit_report.get("source_section_coverage"),
        "vector_self_retrieval_recall": audit_report.get("vector_self_retrieval_recall"),
        "embedding_collapse_rate": audit_report.get("embedding_collapse_rate", 0.0),
        "chunk_boundary_integrity": audit_report.get("chunk_boundary_integrity"),
        "graph_collapse": bool(audit_report.get("graph_collapse", False)),
        "garbage_rate": garbage_rate,
        "false_supersedes_rate": false_supersedes_rate,
        "b_draft_leak_rate": b_draft_leak_rate,
        "hub_degree_max_ratio": hub_degree_max_ratio,
        "gate_pass": bool(audit_report.get("gate_pass", False)),
    }
