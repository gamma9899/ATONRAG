"""Tests for Phase 3: Dynamic Multi-Hop Agentic Workflow, TabularQueryTool, CrossCheckTool, and derive.OPS."""

from __future__ import annotations

from pathlib import Path

import yaml
from doc_index_tool.index_db import IndexDB
from doc_insight_agent.agentic.executor import run_agentic_workflow
from doc_insight_agent.config import Budget, Config
from doc_ontology_tool.graph_store import OntologyStore

from eval.batch_ingest import run_dual_track_ingest
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_agentic_single_hop_and_multi_hop_neovolt(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DIA_USE_LLM", "0")
    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    pipeline_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"
    playbook_text = (REPO_ROOT / "playbooks" / "neovolt.md").read_text(encoding="utf-8")
    playbook_cfg = yaml.safe_load(pipeline_path.read_text(encoding="utf-8"))

    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=pipeline_path,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "v2_out",
    )

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    cfg = Config.from_env()
    cfg.use_llm = False

    # 1. Simple single-metric query
    res_simple = run_agentic_workflow(
        "네오볼트 2026년 1분기 확정 매출액은?",
        store,
        index_db,
        config=cfg,
        budget=Budget.from_config(cfg),
        playbook_config=playbook_cfg,
        playbook_text=playbook_text,
    )
    assert res_simple["scorecard"]["summary"]["quality_pass"] is True
    assert "4250" in res_simple["final_answer"].replace(",", "")

    # 2. Complex Multi-Hop query NOT in Golden Set
    events_seen: list[str] = []
    res_multi = run_agentic_workflow(
        "2026년 1분기 재무성과가 전분기 대비 어떻게 변했고, 특히 수익성 변화의 핵심 원인이 뭐야?",
        store,
        index_db,
        config=cfg,
        budget=Budget.from_config(cfg),
        playbook_config=playbook_cfg,
        playbook_text=playbook_text,
        on_event=lambda ev, _data: events_seen.append(ev),
    )

    # Multi-hop dynamically executed >= 2 hops
    assert len(res_multi["hops"]) >= 2
    assert "keyword_expand" in events_seen
    assert "ontology_network" in events_seen
    assert "hop_result" in events_seen
    assert "cross_check" in events_seen

    # Derived keywords expanded from 재무성과 & 수익성
    assert "매출액" in res_multi["derived_keywords"]
    assert "영업이익" in res_multi["derived_keywords"]

    # Superseded provisional record audited
    assert any(s.get("numeric_value") == 4120.0 for s in res_multi["superseded_facts"])

    # Deterministic derive.OPS calculations verified
    dm_by_key = {m["key"]: m for m in res_multi["derived_metrics"]}
    assert dm_by_key["매출액"]["current"] == 4250.0
    assert dm_by_key["매출액"]["qoq_pct"] == 5.2
    assert dm_by_key["영업이익"]["current"] == 340.0
    assert dm_by_key["영업이익"]["qoq_pct"] == -17.1
    assert dm_by_key["영업이익률"]["current"] == 8.0

    # TabularQueryTool queried the large table & filtered to 울산2공장
    assert len(res_multi["tabular_results"]) >= 1
    tab = res_multi["tabular_results"][0]
    assert tab["applied_filter"] == {"plant": "울산2공장"}
    assert tab["groups"]["2026Q1"]["avg_yield_pct"] == 84.5

    # Final answer contains all critical figures, causes, and source citations
    ans_plain = res_multi["final_answer"].replace(",", "")
    assert "4250" in ans_plain
    assert "340" in ans_plain
    assert "+5.2%" in ans_plain
    assert "-17.1%" in ans_plain
    assert "울산2공장" in res_multi["final_answer"]
    assert "18" in res_multi["final_answer"]
    assert "2026_1Q_경영실적_최종본_v3.pptx" in res_multi["final_answer"]


def test_tabular_query_tool_multi_entity_comparison(tmp_path: Path) -> None:
    from doc_insight_agent.agentic.tools import TabularQueryTool

    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    tool = TabularQueryTool()
    res = tool.run(
        table_meta={
            "node_id": "A-TBL-01",
            "table_name": "production_lines",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": f"csv://{files['csv']}",
        },
        context_terms=["울산1공장", "울산2공장", "청주공장"],
    )
    assert res["matched_rows"] == 120
    assert res["applied_filter"] == {"plant": ["울산1공장", "울산2공장", "청주공장"]}
    assert res["breakdown_by_filter"]["울산1공장"]["2026Q1"]["avg_yield_pct"] == 94.0
    assert res["breakdown_by_filter"]["울산2공장"]["2026Q1"]["avg_yield_pct"] == 84.5
    assert res["breakdown_by_filter"]["청주공장"]["2026Q1"]["avg_yield_pct"] == 93.2
