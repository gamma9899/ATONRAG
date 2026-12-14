"""Tests for Phase 2: Search-oriented lightweight ontology, supersedes, incomplete golden sets."""

from __future__ import annotations

from pathlib import Path

import yaml
from doc_index_tool.index_db import IndexDB
from doc_ontology_tool.builder import build_ontology_graph
from doc_ontology_tool.expander import expand_keywords_and_traverse
from doc_ontology_tool.graph_store import OntologyStore

from eval.batch_ingest import run_dual_track_ingest
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_ontology_build_with_empty_and_incomplete_golden_set(tmp_path: Path) -> None:
    a_facts = [
        {
            "node_id": "A-CONF",
            "source_doc": "report_v3_최종본.pptx",
            "loc": "slide_1",
            "key": "매출액",
            "value": "4,250억원",
            "numeric_value": 4250.0,
            "unit": "억원",
            "as_of": "2026Q1",
            "status": "confirmed",
            "exp": "테스트기업 2026Q1 확정 매출액 4,250억원",
        },
        {
            "node_id": "A-PROV",
            "source_doc": "sheet_임시.xlsx",
            "loc": "sheet_1",
            "key": "매출액",
            "value": "4120",
            "numeric_value": 4120.0,
            "unit": "억원",
            "as_of": "2026Q1",
            "status": "provisional",
            "exp": "테스트기업 2026Q1 잠정 매출액 4120억원",
        },
    ]
    b_chunks = [
        {
            "chunk_id": "B-1",
            "source_doc": "report_v3_최종본.pptx",
            "loc": "slide_2",
            "text": "1분기 매출액은 4,250억원으로 성장하였으나 원가 상승이 있었다.",
            "linked_a_nodes": ["A-CONF"],
        }
    ]
    playbook_cfg = {
        "concept_expansions": {"재무성과": ["매출액", "영업이익"]},
        "aliases": {"매출액": ["revenue", "sales"]},
    }

    # 1. No golden set (None)
    store1 = OntologyStore(":memory:")
    res1 = build_ontology_graph(store1, a_facts, [], b_chunks, golden_set=None, playbook_config=playbook_cfg)
    assert res1["supersedes_edges"] == 1
    assert res1["golden_hint_edges"] == 0

    # 2. Incomplete/malformed golden set (missing paths, missing answers, None values)
    incomplete_golden = [
        {"id": "g1", "question": "확정 매출액은?", "source_paths": ["report_v3_최종본.pptx"]},
        {"id": "g2", "question": "원가 이유?"},
        {"id": "g3", "question": None, "source_paths": None},
    ]
    store2 = OntologyStore(tmp_path / "ont.sqlite")
    res2 = build_ontology_graph(
        store2, a_facts, [], b_chunks, golden_set=incomplete_golden, playbook_config=playbook_cfg
    )
    assert res2["supersedes_edges"] == 1
    assert res2["golden_hint_edges"] >= 1

    # Verify supersedes edge points from confirmed -> provisional
    sup_edges = store2.list_edges(relation="supersedes")
    assert len(sup_edges) == 1
    assert sup_edges[0]["src"] == "A-CONF"
    assert sup_edges[0]["dst"] == "A-PROV"


def test_keyword_expansion_and_network_traversal_on_neovolt(tmp_path: Path) -> None:
    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    pipeline_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"

    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=pipeline_path,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "v2_out",
    )

    assert summary["a_facts_count"] >= 6
    assert summary["a_tables_count"] >= 2  # CSV (120 rows) + SQLite table
    assert summary["b_chunks_count"] >= 3

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    playbook_cfg = yaml.safe_load(pipeline_path.read_text(encoding="utf-8"))

    result = expand_keywords_and_traverse(
        "2026년 1분기 재무성과가 어떻게 변했고 수익성 변화 원인이 뭐야?",
        store,
        index_db=index_db,
        playbook_config=playbook_cfg,
        max_hops=2,
    )

    assert "재무성과" in result["query_keywords"]
    assert "수익성" in result["query_keywords"]
    assert "매출액" in result["derived_keywords"]
    assert "영업이익" in result["derived_keywords"]
    assert any("리튬" in kw or "수율" in kw for kw in result["derived_keywords"])

    active_keys = {f["key"] for f in result["active_a_facts"]}
    assert "매출액" in active_keys
    assert "영업이익" in active_keys

    # Confirmed 4,250 must be active; provisional 4,120 & draft 4,180 must both be superseded (3-way conflict)
    active_rev_vals = [f["numeric_value"] for f in result["active_a_facts"] if f["key"] == "매출액"]
    sup_rev_vals = [f["numeric_value"] for f in result["superseded_a_facts"] if f["key"] == "매출액"]
    assert 4250.0 in active_rev_vals
    assert 4120.0 in sup_rev_vals
    assert 4180.0 in sup_rev_vals

    # Large tables and B chunks must be reachable via the ontology network
    assert len(result["a_tables"]) >= 1
    assert len(result["b_chunks"]) >= 1
    assert len(result["network_trace"]["nodes"]) > 0
    assert len(result["network_trace"]["edges"]) > 0

    # Specific plant/metric queries must also yield non-empty derived_keywords
    for specific_q in ("청주공장 수율 현황", "영업이익 변화", "ApexAuto 수주 리스크"):
        sp_res = expand_keywords_and_traverse(
            specific_q, store, index_db=index_db, playbook_config=playbook_cfg, max_hops=2
        )
        assert len(sp_res["derived_keywords"]) > 0, f"Empty derived_keywords for: {specific_q}"
