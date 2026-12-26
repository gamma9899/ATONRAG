"""Verify GitHub Pages runtime bundle export keeps backward compatibility and passes P0 KG quality gate."""

from __future__ import annotations

import json
from pathlib import Path

from eval.export_pages_bundle import export_bundle


def test_pages_bundle_export_passes_p0_quality_gate(tmp_path: Path) -> None:
    paths = export_bundle(tmp_path)
    assert paths["json"].exists()
    assert paths["js"].exists()

    bundle = json.loads(paths["json"].read_text(encoding="utf-8"))
    for key in (
        "agent_id",
        "entity",
        "playbook",
        "tool_registry",
        "a_facts",
        "a_tables",
        "b_chunks",
        "ontology",
        "tabular_rows",
        "golden_set",
        "raw_sources",
        "normalized_docs",
        "data_caveats",
        "superseded_source_docs",
        "batch_summary",
        "ingest_kg_audit",
        "eval_summary",
        "reconciliation_preview",
        "improvement_lessons",
        "harness_version",
    ):
        assert key in bundle, f"Missing bundle key: {key}"

    audit = bundle["ingest_kg_audit"]
    assert audit["gate_pass"] is True, f"Bundle KG audit failed: {audit}"
    assert audit["garbage_fact_count"] == 0
    assert audit["garbage_concept_count"] == 0
    assert audit["false_supersedes_count"] == 0
    assert audit["b_path_draft_leak_count"] == 0
    assert audit["golden_hint_to_superseded_count"] == 0
    assert audit["edge_schema_violations"] == 0
    assert bundle["eval_summary"]["gates_pass"] is True
    assert bundle["reconciliation_preview"]["summary"]["total_checked"] >= 1
