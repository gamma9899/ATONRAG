"""Phase P2 Tests — TraceStore, Measured Scorecard, Trace APIs, and 5-Layer ATON-Eval (24-case NeoVolt)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from doc_index_tool.index_db import IndexDB
from doc_insight_agent.agentic.tools import CrossCheckTool
from doc_insight_agent.telemetry.trace_store import TraceStore
from doc_ontology_tool.graph_store import OntologyStore
from starlette.testclient import TestClient

from apps.siga_chat.backend.server import app
from eval.batch_ingest import run_dual_track_ingest
from eval.eval_harness import run_eval_suite
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures
from eval.metrics.l5_answer import evaluate_l5_answer

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_trace_store_five_tables_and_negative_feedback() -> None:
    ts = TraceStore(":memory:")
    try:
        ing_id = ts.record_ingest_run(
            "demo",
            harness_version="H0",
            embedder_id="hash:128",
            manifest_hash="abc123",
            quality_gate={"gate_pass": True},
        )
        assert ts.get_latest_ingest_run("demo")["ingest_run_id"] == ing_id

        tid = ts.start_query_trace("sample query", agent_id="demo", ingest_run_id=ing_id)
        ts.append_span(tid, "query_frame", hop_index=0, latency_ms=1.2, output_data={"intents": ["fact_lookup"]})
        ts.record_candidate_decisions(
            tid,
            [
                {"cluster_id": "C1", "canonical_label": "Revenue", "decision": "accepted", "rrf_score": 0.03, "alias": 1.0, "bm25": 1.0, "dense": 0.5},
                {"cluster_id": "C2", "canonical_label": "Noise", "decision": "rejected", "rrf_score": 0.002, "reason_code": "below_min_rrf"},
            ],
            hop_index=1,
        )
        ts.finish_query_trace(tid, final_answer="4250", stop_reason="sufficient_evidence", total_latency_ms=12.5)
        ts.update_eval_scores(tid, {"l5": {"numeric_exactness": 1.0}})

        fb = ts.record_feedback(tid, rating=-1, thumbs_down=True, comment="wrong period")
        assert fb is not None and fb["failure_signal_id"] is not None
        assert ts.record_feedback("missing_trace", thumbs_down=True) is None

        hydrated = ts.get_trace(tid)
        assert hydrated is not None
        assert hydrated["ingest_run"]["ingest_run_id"] == ing_id
        assert len(hydrated["spans"]) == 1
        assert len(hydrated["candidate_decisions"]) == 2
        assert any(c["decision"] == "rejected" for c in hydrated["candidate_decisions"])
        assert any(s["signal_type"] == "user_thumbs_down" for s in hydrated["failure_signals"])

        failures = ts.list_traces(agent_id="demo", only_failures=True)
        assert len(failures) == 1 and failures[0]["trace_id"] == tid
    finally:
        ts.close()


def test_crosscheck_tool_real_measured_failures() -> None:
    tool = CrossCheckTool()
    res = tool.run(
        active_a_facts=[
            {"node_id": "A1", "key": "Revenue", "value": "100", "numeric_value": 100.0, "as_of": "2026Q1", "entity_scope": "ALL", "metric_concept": "Revenue", "measure_type": "actual"},
            {"node_id": "A2", "key": "Revenue", "value": "150", "numeric_value": 150.0, "as_of": "2026Q1", "entity_scope": "ALL", "metric_concept": "Revenue", "measure_type": "actual"},
            {"node_id": "A3", "key": "Guidance", "value": "200", "numeric_value": 200.0, "as_of": "2026Q2", "entity_scope": "ALL", "metric_concept": "Guidance", "measure_type": "guidance"},
        ],
        superseded_a_facts=[
            {"node_id": "S1", "key": "Revenue", "value": "370", "numeric_value": 370.0, "source_doc": "draft.pptx"},
        ],
        b_chunks=[
            {"chunk_id": "B1", "source_doc": "note.docx", "text": "Old draft said 370 and total was 13700."},
        ],
        time_scopes=["2026Q1"],
    )
    assert res["cross_check_pass"] is False
    assert len(res["conflicting_active_facts"]) == 1
    assert res["period_errors"] == 1
    assert len(res["superseded_b_leaks"]) == 1
    assert res["superseded_b_leaks"][0]["value"] == "370"


def test_trace_and_feedback_api_endpoints(monkeypatch: Any) -> None:
    monkeypatch.setenv("DIA_USE_LLM", "0")
    generate_neovolt_fixtures(REPO_ROOT / "eval" / "fixtures" / "neovolt")
    client = TestClient(app)

    chat_res = client.post(
        "/chat",
        json={"message": "2026년 1분기 네오볼트 확정 매출액은 얼마야?", "agent_id": "neovolt"},
    )
    assert chat_res.status_code == 200
    cdata = chat_res.json()
    trace_id = cdata.get("trace_id", "")
    assert trace_id.startswith("tr_")

    list_res = client.get("/traces?agent_id=neovolt&limit=10")
    assert list_res.status_code == 200
    assert any(t["trace_id"] == trace_id for t in list_res.json()["traces"])

    get_res = client.get(f"/traces/{trace_id}?agent_id=neovolt")
    assert get_res.status_code == 200
    hydrated = get_res.json()
    assert hydrated["trace_id"] == trace_id
    assert len(hydrated["spans"]) >= 3
    assert len(hydrated["candidate_decisions"]) >= 1

    fb_res = client.post(
        f"/traces/{trace_id}/feedback",
        json={"agent_id": "neovolt", "rating": -1, "thumbs_down": True, "comment": "test check"},
    )
    assert fb_res.status_code == 200
    assert fb_res.json()["failure_signal_id"] is not None

    assert client.get("/traces/nonexistent_id?agent_id=neovolt").status_code == 404
    assert client.post("/traces/nonexistent_id/feedback", json={"agent_id": "neovolt", "thumbs_down": True}).status_code == 404


def test_neovolt_24_case_eval_harness_passes_p2_gates(tmp_path: Path) -> None:
    files = generate_neovolt_fixtures(tmp_path / "fx")
    pb_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"
    playbook_cfg = yaml.safe_load(pb_path.read_text(encoding="utf-8")) or {}
    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=pb_path,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "out",
    )
    assert summary["ingest_run_id"].startswith("ing_")

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    trace_store = TraceStore(summary["trace_db_path"])
    try:
        report = run_eval_suite(
            REPO_ROOT / "eval" / "benchmarks" / "neovolt_eval_suite.json",
            store,
            index_db,
            normalized_docs_dir=summary["normalized_docs_dir"],
            playbook_config=playbook_cfg,
            ingest_audit=summary["quality_gate"],
            trace_store=trace_store,
            agent_id="neovolt",
            ingest_run_id=summary["ingest_run_id"],
        )
        assert report["total_cases"] == 24
        assert set(report["by_split"].keys()) == {"dev_replay", "held_out_regression", "adversarial_negative"}
        assert report["l1_ingest"]["gate_pass"] is True
        failing = [c for c in report["cases"] if not c["case_passed"]]
        assert report["gates_pass"] is True, f"P2 gates failed: {json.dumps(report['gates'], ensure_ascii=False)} | failing={[{'id': c['id'], 'q': c['query'], 'l3': c['l3'], 'l5': c['l5']} for c in failing]}"

        traces = trace_store.list_traces(agent_id="neovolt", limit=50)
        assert len(traces) == 24
        sample = trace_store.get_trace(traces[0]["trace_id"])
        assert sample is not None
        assert len(sample["spans"]) >= 2
        assert sample["eval_scores"] != {}
    finally:
        trace_store.close()
        store.close()
        index_db.close()


def test_l5_llm_judge_and_ragas_fallback() -> None:
    class _FakeLLM:
        def chat_json(self, _msgs: list[dict[str, str]], **_kwargs: Any) -> dict[str, float]:
            return {
                "faithfulness": 0.91,
                "answer_relevancy": 0.88,
                "context_precision": 0.85,
                "context_recall": 0.94,
            }

    case = {
        "query": "What is revenue?",
        "expected_values": ["4250"],
        "forbidden_values": ["4180"],
    }
    res = {
        "final_answer": "> ※ 배제: 초안 4,180억원\n확정 매출액은 4,250억원 (`final.pptx`)",
        "abstained": False,
        "active_a_facts": [{"key": "매출액", "value": "4,250억원", "numeric_value": 4250.0, "source_doc": "final.pptx"}],
    }
    out = evaluate_l5_answer(case, res, llm_client=_FakeLLM(), use_ragas=True)
    assert out["numeric_exactness"] == 1.0
    assert out["forbidden_leak_rate"] == 0.0
    assert out["ragas_mode"] == "llm_judge"
    assert out["faithfulness"] == 0.91
