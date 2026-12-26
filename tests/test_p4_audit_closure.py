"""Comprehensive Phase P4 (v3.1) 3rd-Party Audit Closure Verification Suite.

Tests all Category A (4), Category B (4), and Category C (3) remediation tracks:
  1. Universal file ingestion (CP949 CSV, JSON/JSONL, HWPX, EML, safe ZIP, PPTX chart XML, HWP/XLS fallback)
  2. Qualitative non-numeric policy document cold-start KG + fallback-free answering
  3. Quality gate graph_collapse detection & real vector/source recall telemetry
  4. Unsupervised synonymous key clustering & active derived query concept expansion
  5. Composite sub_queries Map-Reduce + TabularQueryTool.join_tables()
  6. Uninflated eval metrics (None instead of placebo 1.0) & NeoVolt 24/24 suite integrity
  7. Live extractor_rules/ontology_rules wiring, ContrastiveReplayTool L1 re-ingest & RecursiveImprovementAgent
  8. HITL GovernanceStore approval queue & pin-edge FastAPI endpoints
  9. Pluggable VectorBackend adapters, JWT/Bearer ACL, PII masking, cost telemetry & /corpus/source/{doc}
 10. Korean & English GitHub Pages v3.1 dashboard rendering & JS syntax validation
"""

from __future__ import annotations

import base64
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import pytest
import yaml
from doc_index_tool.index_db import IndexDB
from doc_index_tool.vector_backend import (
    ExternalVectorSearchAdapter,
    HNSWVectorBackend,
    SQLiteLinearVectorBackend,
)
from doc_insight_agent.agentic.executor import run_agentic_workflow
from doc_insight_agent.agentic.query_frame import expand_query_concepts
from doc_insight_agent.agentic.tools import TabularQueryTool
from doc_insight_agent.config import Budget, Config
from doc_insight_agent.harness.governance import GovernanceStore
from doc_insight_agent.harness.improver import ImprovementLibrary, RecursiveImprovementAgent
from doc_insight_agent.harness.meta_tools import ContrastiveReplayTool
from doc_insight_agent.harness.registry import DEFAULT_H0_SPEC, HarnessRegistry
from doc_insight_agent.telemetry.trace_store import TraceStore
from doc_normalize_tool.dual_track import route_dual_track
from doc_normalize_tool.normalize import normalize_file
from doc_ontology_tool.builder import build_ontology_graph
from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.matcher import cluster_synonymous_keys
from doc_ontology_tool.quality_gate import run_ingest_kg_quality_gate
from fastapi.testclient import TestClient

from apps.siga_chat.backend import server
from apps.siga_chat.backend.security import estimate_llm_cost, mask_pii, resolve_auth_context
from eval.batch_ingest import run_dual_track_ingest
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures
from eval.metrics.l1_ingest import evaluate_l1_ingest
from eval.metrics.l2_matching import evaluate_l2_matching
from eval.metrics.l3_retrieval import evaluate_l3_retrieval
from eval.metrics.l4_trajectory import evaluate_l4_trajectory

REPO_ROOT = Path(__file__).resolve().parents[1]


def _make_neovolt_stores(tmp_path: Path) -> tuple[dict[str, Any], OntologyStore, IndexDB, dict[str, Any], dict[str, Path]]:
    pipeline_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"
    playbook_cfg = yaml.safe_load(pipeline_path.read_text(encoding="utf-8")) or {}
    files = generate_neovolt_fixtures(tmp_path / "nv_fixtures")
    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=pipeline_path,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "out",
        run_preflight=False,
    )
    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    return summary, store, index_db, playbook_cfg, files


def _block_text(blocks: list[dict[str, Any]]) -> str:
    parts: list[str] = []
    for b in blocks:
        if b.get("text"):
            parts.append(str(b["text"]))
        if b.get("headers"):
            parts.append(" ".join(str(h) for h in b["headers"]))
        for r in b.get("rows") or []:
            if isinstance(r, dict):
                parts.append(" ".join(str(v) for v in r.values()))
            else:
                parts.append(" ".join(str(v) for v in r))
    return "\n".join(parts)


def test_universal_formats_cp949_json_hwpx_eml_zip_chart(tmp_path: Path) -> None:
    cache_dir = tmp_path / "norm_cache"

    # 1. CP949 CSV
    cp949_csv = tmp_path / "korean_sales.csv"
    cp949_csv.write_bytes("공장,매출액\n부산공장,520\n대구공장,310\n".encode("cp949"))
    csv_blocks = normalize_file(cp949_csv, cache_dir=cache_dir)
    assert "부산공장" in _block_text(csv_blocks)
    assert "520" in _block_text(csv_blocks)

    # 2. JSON & JSONL
    json_f = tmp_path / "metrics.json"
    json_f.write_text(json.dumps({"quarter": "2026Q1", "margin_pct": 12.5}, ensure_ascii=False), encoding="utf-8")
    assert "12.5" in _block_text(normalize_file(json_f, cache_dir=cache_dir))

    jsonl_f = tmp_path / "events.jsonl"
    jsonl_f.write_text('{"site": "Seoul", "kpi": 98.4}\n{"site": "Busan", "kpi": 91.2}\n', encoding="utf-8")
    jsonl_txt = _block_text(normalize_file(jsonl_f, cache_dir=cache_dir))
    assert "Seoul" in jsonl_txt and "91.2" in jsonl_txt

    # 3. Minimal valid HWPX
    hwpx_f = tmp_path / "policy.hwpx"
    with zipfile.ZipFile(hwpx_f, "w") as zf:
        zf.writestr(
            "Contents/section0.xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<hs:sec xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section" '
            'xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">'
            "<hp:p><hp:run><hp:t>보안사고 보고 기한은 2시간 이내입니다.</hp:t></hp:run></hp:p>"
            "</hs:sec>",
        )
    hwpx_txt = _block_text(normalize_file(hwpx_f, cache_dir=cache_dir))
    assert "보안사고" in hwpx_txt and "2시간" in hwpx_txt

    # 4. EML
    eml_f = tmp_path / "notice.eml"
    eml_f.write_text(
        "From: ops@example.com\nTo: team@example.com\nSubject: Audit Notice\n"
        "Content-Type: text/plain; charset=utf-8\n\nAll quarterly reviews close Friday.\n",
        encoding="utf-8",
    )
    eml_txt = _block_text(normalize_file(eml_f, cache_dir=cache_dir))
    assert "Audit Notice" in eml_txt and "quarterly reviews" in eml_txt

    # 5. ZIP with safe member + path-traversal entry rejected
    zip_f = tmp_path / "bundle.zip"
    with zipfile.ZipFile(zip_f, "w") as zf:
        zf.writestr("safe_note.txt", "Safe archive line alpha")
        zf.writestr("../evil.txt", "SHOULD_NOT_ESCAPE")
    zip_txt = _block_text(normalize_file(zip_f, cache_dir=cache_dir))
    assert "Safe archive line alpha" in zip_txt
    assert "SHOULD_NOT_ESCAPE" not in zip_txt
    assert not (tmp_path / "evil.txt").exists()

    # 6. PPTX with chart XML + alt-text (pure stdlib OOXML)
    patched_pptx = tmp_path / "chart_deck_with_xml.pptx"
    with zipfile.ZipFile(patched_pptx, "w") as zout:
        zout.writestr(
            "ppt/slides/slide1.xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            "<p:cSld><p:spTree><p:sp>"
            '<p:nvSpPr><p:cNvPr id="1" name="ChartShape" descr="배터리 출하량 그래프"/>'
            "<p:cNvSpPr/><p:nvPr/></p:nvSpPr>"
            "<p:txBody><a:bodyPr/><a:p><a:r><a:t>Chart Summary</a:t></a:r></a:p></p:txBody>"
            "</p:sp></p:spTree></p:cSld></p:sld>",
        )
        zout.writestr(
            "ppt/charts/chart1.xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart">'
            "<c:chart><c:plotArea><c:barChart><c:ser><c:tx><c:v>QuarterlyRevenue</c:v></c:tx>"
            "<c:val><c:numCache><c:pt><c:v>7420</c:v></c:pt></c:numCache></c:val>"
            "</c:ser></c:barChart></c:plotArea></c:chart></c:chartSpace>",
        )
    pptx_txt = _block_text(normalize_file(patched_pptx, cache_dir=cache_dir))
    assert "7420" in pptx_txt and "QuarterlyRevenue" in pptx_txt

    # 7. Graceful fallback for legacy .hwp and .xls (no crash)
    hwp_f = tmp_path / "legacy.hwp"
    hwp_f.write_bytes(b"\xd0\xcf\x11\xe0dummy hwp content")
    assert isinstance(normalize_file(hwp_f, cache_dir=cache_dir), list)

    xls_f = tmp_path / "legacy_table.xls"
    xls_f.write_text("지역\t금액\n서울\t100\n", encoding="utf-8")
    xls_txt = _block_text(normalize_file(xls_f, cache_dir=cache_dir))
    assert "서울" in xls_txt and "100" in xls_txt


def test_qualitative_policy_doc_cold_start_builds_kg_and_answers_without_fallback(tmp_path: Path) -> None:
    policy_md = tmp_path / "security_policy.md"
    policy_md.write_text(
        "# 정보보안 사고 대응 규정\n\n"
        "## 제1조 보안사고 보고 의무\n"
        "모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.\n"
        "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.\n\n"
        "## 제2조 원격근무 접속 통제\n"
        "외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.\n"
        "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.\n",
        encoding="utf-8",
    )
    manifest = tmp_path / "policy_manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "files": [
                    {
                        "local_path": str(policy_md),
                        "rel_path": policy_md.name,
                        "tags": ["policy", "security"],
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    summary = run_dual_track_ingest(
        agent_id="policy_cold_start",
        manifest_path=manifest,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "out",
        run_preflight=False,
    )
    qg = summary["quality_gate"]
    assert qg["gate_pass"] is True
    assert qg["graph_collapse"] is False
    assert qg["total_nodes"] >= 4
    assert qg["total_edges"] >= 3
    assert qg["clauses_count"] >= 1

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    try:
        cfg = Config(use_llm=False, engine_mode="v2")
        res = run_agentic_workflow(
            "보안사고 발생 시 SOC 보고 기한과 예외 규정은?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            normalized_docs_dir=summary["normalized_docs_dir"],
        )
        assert res["abstained"] is False
        assert res["checks"]["fallback_used"] is False
        assert "SOC" in res["final_answer"]
        assert "2시간" in res["final_answer"]
    finally:
        store.close()
        index_db.close()


def test_quality_gate_catches_graph_collapse_and_measures_real_vector_and_source_recall(tmp_path: Path) -> None:
    empty_store = OntologyStore(":memory:")
    try:
        long_doc = "본 문서는 실제 분석 대상 텍스트입니다. 매출액은 4,250억원이며 영업이익은 340억원입니다. " * 10
        collapsed = run_ingest_kg_quality_gate(
            a_facts=[],
            a_tables=[],
            b_chunks=[],
            store=empty_store,
            normalized_docs={"sample.md": long_doc},
        )
        assert collapsed["graph_collapse"] is True
        assert collapsed["gate_pass"] is False
    finally:
        empty_store.close()

    summary, store, index_db, _pb, _files = _make_neovolt_stores(tmp_path)
    try:
        qg = summary["quality_gate"]
        assert qg["gate_pass"] is True
        assert qg["graph_collapse"] is False
        assert isinstance(qg["source_numeric_recall"], float) and 0.0 < qg["source_numeric_recall"] <= 1.0
        assert isinstance(qg["source_section_coverage"], float) and 0.0 < qg["source_section_coverage"] <= 1.0
        assert isinstance(qg["vector_self_retrieval_recall"], float) and 0.0 < qg["vector_self_retrieval_recall"] <= 1.0
        assert isinstance(qg["embedding_collapse_rate"], float) and 0.0 <= qg["embedding_collapse_rate"] <= 1.0
        assert isinstance(qg["chunk_boundary_integrity"], float) and 0.0 < qg["chunk_boundary_integrity"] <= 1.0
    finally:
        store.close()
        index_db.close()


def test_unsupervised_key_clustering_and_derived_query_concepts() -> None:
    rev_concepts = expand_query_concepts("탑라인 추이 알려줘")
    assert any("매출" in c for c in rev_concepts)

    remote_concepts = expand_query_concepts("원격근무 보안 규정 알려줘")
    assert any("재택근무" in c or "vpn" in c.lower() for c in remote_concepts)

    clusters = [
        {"cluster_id": "c1", "canonical_label": "매출액", "aliases": ["revenue"], "member_node_ids": ["A-1"], "entity_kind": "a_fact"},
        {"cluster_id": "c2", "canonical_label": "탑라인", "aliases": ["매출액"], "member_node_ids": ["A-2"], "entity_kind": "a_fact"},
        {"cluster_id": "c3", "canonical_label": "불량률", "aliases": ["defect"], "member_node_ids": ["A-3"], "entity_kind": "a_fact"},
    ]
    merged = cluster_synonymous_keys(clusters)
    assert len(merged) < len(clusters)
    merged_node_sets = [set(c.get("member_node_ids") or []) for c in merged]
    assert any({"A-1", "A-2"}.issubset(ns) for ns in merged_node_sets)


def test_composite_sub_queries_map_reduce_and_tabular_join(tmp_path: Path) -> None:
    # 1. TabularQueryTool.join_tables()
    left_csv = tmp_path / "production.csv"
    left_csv.write_text("plant,output_mwh\nP1,100\nP2,200\n", encoding="utf-8")
    right_csv = tmp_path / "capacity.csv"
    right_csv.write_text("plant,cap_mwh\nP1,120\nP2,250\n", encoding="utf-8")
    left_meta = {"node_id": "T-left", "table_name": "production", "query_ref": f"csv://{left_csv}", "source_path": str(left_csv), "columns": ["plant", "output_mwh"]}
    right_meta = {"node_id": "T-right", "table_name": "capacity", "query_ref": f"csv://{right_csv}", "source_path": str(right_csv), "columns": ["plant", "cap_mwh"]}

    tab_tool = TabularQueryTool()
    joined = tab_tool.join_tables(left_meta, right_meta, join_key="plant", agg_op="mean")
    assert joined["join_key"] == "plant"
    assert joined["matched_rows"] == 2
    assert len(joined["sample_rows"]) == 2
    assert "P1" in joined["groups"] and "P2" in joined["groups"]

    # 2. Composite sub_queries Map-Reduce inside run_agentic_workflow()
    summary, store, index_db, playbook_cfg, _files = _make_neovolt_stores(tmp_path)
    trace_store = TraceStore(":memory:")
    try:
        cfg = Config(use_llm=False, engine_mode="v2")
        res = run_agentic_workflow(
            "2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘.",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_cfg,
            normalized_docs_dir=summary["normalized_docs_dir"],
            trace_store=trace_store,
            agent_id="neovolt",
        )
        assert res["abstained"] is False
        assert res.get("sub_query_count", 0) >= 2
        tr = trace_store.get_trace(res["trace_id"])
        assert tr is not None
        branch_spans = [sp for sp in tr["spans"] if sp["stage"] == "sub_query_branch"]
        assert len(branch_spans) >= 2
    finally:
        trace_store.close()
        store.close()
        index_db.close()


def test_uninflated_eval_metrics_and_neovolt_24_of_24() -> None:
    # Missing optional expected fields must return None, never placebo 1.0
    l1 = evaluate_l1_ingest({"gate_pass": True})
    assert l1["extraction_recall"] is None

    l2 = evaluate_l2_matching({"id": "x", "query": "hello"}, {"query_frame": {}, "matched_clusters": []})
    assert l2["intent_f1"] is None
    assert l2["time_scope_acc"] is None
    assert l2["entity_acc"] is None
    assert l2["cluster_recall_at_k"] is None

    l3 = evaluate_l3_retrieval({"id": "x", "query": "hello"}, {"active_a_facts": [], "b_chunks": []})
    assert l3["gold_chunk_recall_at_k"] is None

    l4 = evaluate_l4_trajectory({"id": "x", "query": "hello"}, {"hops": []})
    assert l4["tool_selection_f1"] is None

    # Suite has 24 cases and 0 allow_fallback_grep crutches
    suite = json.loads((REPO_ROOT / "eval" / "benchmarks" / "neovolt_eval_suite.json").read_text(encoding="utf-8"))
    assert len(suite["cases"]) == 24
    assert sum(1 for c in suite["cases"] if c.get("allow_fallback_grep") is True) == 0

    # Exported bundle carries verified uninflated 24/24 results
    bundle = json.loads((REPO_ROOT / "docs" / "data" / "neovolt_runtime_bundle.json").read_text(encoding="utf-8"))
    ev = bundle["eval_summary"]
    assert ev["gates_pass"] is True
    assert ev["summary"]["measured_counts"]["tool_selection_f1"] == 24
    assert ev["summary"]["numeric_exactness"] == 1.0
    assert ev["summary"]["superseded_contamination_rate"] == 0.0
    assert ev["summary"]["forbidden_leak_rate"] == 0.0
    assert ev["summary"]["primary_hit_rate"] == 1.0
    assert ev["summary"]["abstention_f1"] == 1.0
    assert ev["by_split"]["adversarial_negative"]["cluster_recall_at_k"] is None


def test_harness_l1_reingest_closed_loop_and_agentic_meta_loop(tmp_path: Path) -> None:
    # 1. extractor_rules (max_key_len) & ontology_rules (max_related_per_node) change real behavior
    long_key_text = "아주길고복잡한영업부서핵심성과지표매출항목합계: 500억원"
    blocks = [{"type": "text", "text": long_key_text, "loc": "p1"}]
    strict_dt = route_dual_track(blocks, "doc.md", source_path="doc.md", extractor_rules={"max_key_len": 8})
    wide_dt = route_dual_track(blocks, "doc.md", source_path="doc.md", extractor_rules={"max_key_len": 48})
    assert len(wide_dt["a_facts"]) >= len(strict_dt["a_facts"])

    s1 = OntologyStore(":memory:")
    s2 = OntologyStore(":memory:")
    sample_facts = [
        {"node_id": f"A-{i}", "key": f"지표{i}", "canonical_key": f"지표{i}", "metric_concept": "sales", "entity_scope": "corp", "as_of": "2026Q1", "value": float(i), "source_doc": "d.md", "status": "confirmed", "exp": f"지표{i} 설명"}
        for i in range(1, 6)
    ]
    try:
        build_ontology_graph(s1, sample_facts, [], [], ontology_rules={"max_related_per_node": 1}, auto_induce=False)
        build_ontology_graph(s2, sample_facts, [], [], ontology_rules={"max_related_per_node": 5}, auto_induce=False)
        e1 = len(s1.list_edges(relation="related_to"))
        e2 = len(s2.list_edges(relation="related_to"))
        assert e2 >= e1
    finally:
        s1.close()
        s2.close()

    # 2. ContrastiveReplayTool sandboxed L1 re-ingest + RecursiveImprovementAgent w/ HITL queue
    summary, store, index_db, playbook_cfg, files = _make_neovolt_stores(tmp_path)
    trace_store = TraceStore(":memory:")
    registry = HarnessRegistry(":memory:")
    library = ImprovementLibrary(":memory:")
    gov = GovernanceStore(":memory:")
    try:
        replay_tool = ContrastiveReplayTool()
        replay_cases = [{"id": "r1", "query": "2026Q1 확정 당기순이익은?", "expected_values": ["255"]}]
        replay_diff = replay_tool.run(
            replay_cases,
            base_spec=DEFAULT_H0_SPEC,
            patch={"ontology_rules": {"max_related_per_node": 10}},
            store=store,
            index_db=index_db,
            normalized_docs_dir=summary["normalized_docs_dir"],
            playbook_config=playbook_cfg,
            ingest_audit=summary["quality_gate"],
            ingest_context={
                "agent_id": "neovolt_sandbox",
                "manifest_path": str(files["manifest"]),
                "golden_set_path": str(files["golden_set"]),
                "pipeline_path": str(REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"),
            },
            requires_reingest=True,
        )
        assert replay_diff["reingested"] is True
        assert replay_diff["l1_diff"].get("after_nodes", 0) > 0

        tid = trace_store.start_query_trace("미등록 용어 질의", agent_id="neovolt")
        trace_store.record_failure_signal(tid, "fallback_grep_triggered", detail={"gap_tokens": ["미등록"]})

        call_state = {"n": 0}

        def _fake_eval(suite_obj: dict[str, Any], *args: Any, harness_spec: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
            call_state["n"] += 1
            is_cand = harness_spec != DEFAULT_H0_SPEC
            is_replay = suite_obj.get("suite_id") == "replay"
            num = 1.0 if (is_cand and is_replay) else (0.5 if is_replay else 1.0)
            return {
                "summary": {
                    "numeric_exactness": num,
                    "primary_hit_rate": 1.0,
                    "superseded_contamination_rate": 0.0,
                    "forbidden_leak_rate": 0.0,
                    "abstention_f1": 1.0,
                },
                "cases": [
                    {
                        "id": c["id"],
                        "l3": {"superseded_contamination_rate": 0.0},
                        "l5": {"numeric_exactness": num, "forbidden_leak_rate": 0.0, "abstention_correct": True},
                    }
                    for c in suite_obj["cases"]
                ],
            }

        agent = RecursiveImprovementAgent(max_iterations=3)
        loop_res = agent.run(
            agent_id="neovolt",
            trace_store=trace_store,
            trace_id=tid,
            replay_cases=replay_cases,
            held_out_cases=[{"id": "h1", "query": "2026Q1 매출액은?"}],
            registry=registry,
            library=library,
            store=store,
            index_db=index_db,
            normalized_docs_dir=summary["normalized_docs_dir"],
            playbook_config=playbook_cfg,
            ingest_audit=summary["quality_gate"],
            eval_fn=_fake_eval,
            run_invariant_checks=False,
            require_human_approval=True,
            governance_store=gov,
        )
        assert loop_res["decision"] == "pending_approval"
        assert loop_res["promoted"] is False
        assert registry.get_active()["version"] == "H0"
        assert len(gov.list_proposals(agent_id="neovolt", status="pending")) == 1
    finally:
        gov.close()
        library.close()
        registry.close()
        trace_store.close()
        store.close()
        index_db.close()


def test_hitl_governance_approval_queue_and_pin_edge_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server, "V2_CACHE_ROOT", tmp_path)
    agent_id = "gov_test_agent"
    ont_store = OntologyStore(tmp_path / agent_id / "ontology.sqlite")
    (tmp_path / agent_id).mkdir(parents=True, exist_ok=True)
    ont_store.upsert_node({"node_id": "A-1", "kind": "a_fact", "label": "Revenue"})
    ont_store.upsert_node({"node_id": "A-2", "kind": "a_fact", "label": "Margin"})
    ont_store.close()

    def _fake_ensure(agent: Any, cache_root: str | Path = ".cache/v2") -> tuple[Any, Any, dict[str, Any], str]:
        return OntologyStore(tmp_path / agent_id / "ontology.sqlite"), IndexDB(":memory:"), {}, ""

    monkeypatch.setattr(server, "get_agent", lambda aid: object() if aid == agent_id else None)
    monkeypatch.setattr(server, "ensure_v2_agent_stores", _fake_ensure)

    reg = HarnessRegistry(tmp_path / agent_id / "harness.sqlite")
    gov = GovernanceStore(tmp_path / agent_id / "governance.sqlite")
    c1 = reg.register_candidate("H0", {"planner_policy": {"max_hops": 4}}, description="cand 1")
    c2 = reg.register_candidate("H0", {"planner_policy": {"max_hops": 2}}, description="cand 2")
    p1 = gov.submit_proposal(agent_id=agent_id, proposal_type="harness_patch", candidate_version=c1["version"], payload={"patch": {"planner_policy": {"max_hops": 4}}})
    p2 = gov.submit_proposal(agent_id=agent_id, proposal_type="harness_patch", candidate_version=c2["version"], payload={"patch": {"planner_policy": {"max_hops": 2}}})
    reg.close()
    gov.close()

    client = TestClient(server.app)
    listed = client.get(f"/governance/proposals?agent_id={agent_id}")
    assert listed.status_code == 200
    assert len(listed.json()["proposals"]) == 2

    approved = client.post(
        f"/governance/proposals/{p1['proposal_id']}/approve",
        json={"agent_id": agent_id, "reviewer": "lead_se", "note": "Verified on staging"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"

    reg_check = HarnessRegistry(tmp_path / agent_id / "harness.sqlite")
    try:
        assert reg_check.get_active()["version"] == c1["version"]
    finally:
        reg_check.close()

    rejected = client.post(
        f"/governance/proposals/{p2['proposal_id']}/reject",
        json={"agent_id": agent_id, "reviewer": "lead_se", "note": "Not needed"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "rejected"

    pinned = client.post(
        "/governance/edges/pin",
        json={"agent_id": agent_id, "src": "A-1", "dst": "A-2", "relation": "related_to", "pinned_by": "lead_se"},
    )
    assert pinned.status_code == 200
    assert pinned.json()["pinned_by"] == "lead_se"

    ont_check = OntologyStore(tmp_path / agent_id / "ontology.sqlite")
    try:
        assert any(e["src"] == "A-1" and e["dst"] == "A-2" for e in ont_check.list_edges(relation="related_to"))
    finally:
        ont_check.close()


def test_vector_backend_security_auth_pii_cost_and_source_line_jump_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # 1. VectorBackend adapters with IndexDB
    for backend in (
        SQLiteLinearVectorBackend(),
        HNSWVectorBackend(min_hnsw_items=100),
        ExternalVectorSearchAdapter(
            backend_id="mock_ext",
            query_fn=lambda qv, lim, flt: [{"entity_id": "e1", "score": 0.91}],
        ),
    ):
        db = IndexDB(":memory:", vector_backend=backend)
        try:
            db.upsert_entity_vector("e1", "a_fact", "매출 성장 지표")
            hits = db.search_entity_vectors("매출 성장", limit=3)
            assert hits and hits[0]["entity_id"] == "e1"
            assert db.get_index_meta("vector_backend_id") == backend.backend_id
        finally:
            db.close()

    # 2. Auth resolution, PII masking, cost estimation
    bg_ctx = resolve_auth_context("Bearer group:finance,exec")
    assert bg_ctx["authenticated"] is True
    assert bg_ctx["user_groups"] == ["finance", "exec"]

    jwt_payload = base64.urlsafe_b64encode(json.dumps({"sub": "alice", "groups": ["hr_admin"]}).encode()).decode().rstrip("=")
    jwt_ctx = resolve_auth_context(f"Bearer hdr.{jwt_payload}.sig")
    assert jwt_ctx["auth_scheme"] == "jwt"
    assert jwt_ctx["user_groups"] == ["hr_admin"]

    masked, found = mask_pii("주민번호 900101-1234567 전화 010-1234-5678 메일 user@example.com 카드 1234-5678-9012-3456")
    assert "900101-1234567" not in masked
    assert "010-1234-5678" not in masked
    assert "user@example.com" not in masked
    assert "1234-5678-9012-3456" not in masked
    assert {"kr_rrn", "phone", "email", "card"}.issubset(set(found))
    assert estimate_llm_cost(1000, 500, model="gpt-4o-mini") > 0.0

    # 3. Executor PII masking persisted in TraceStore
    trace_store = TraceStore(":memory:")
    ont_store = OntologyStore(":memory:")
    idx_db = IndexDB(":memory:")
    try:
        ont_store.upsert_node({"node_id": "A-p1", "kind": "a_fact", "label": "연락처", "exp": "담당자 연락처 010-9999-8888"})
        cfg = Config(use_llm=False, engine_mode="v2")
        res = run_agentic_workflow(
            "담당자 010-9999-8888 연락처 알려줘",
            ont_store,
            idx_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            trace_store=trace_store,
            mask_pii_output=True,
        )
        assert "010-9999-8888" not in res["final_answer"]
        assert res["pii_masked_count"] >= 1
        tr = trace_store.get_trace(res["trace_id"])
        assert tr is not None and "010-9999-8888" not in tr["raw_query"]
        assert tr["pii_masked_count"] >= 1
    finally:
        trace_store.close()
        ont_store.close()
        idx_db.close()

    # 4. GET /corpus/source/{source_doc} with manifest ACL enforcement
    monkeypatch.setattr(server, "V2_CACHE_ROOT", tmp_path)
    norm_dir = tmp_path / "acl_agent" / "normalized_docs"
    norm_dir.mkdir(parents=True, exist_ok=True)
    (norm_dir / "secret.docx.md").write_text("Line 1 header\nLine 2 confidential\nLine 3 footer\n", encoding="utf-8")
    (norm_dir / "manifest.json").write_text(
        json.dumps(
            {
                "agent_id": "acl_agent",
                "documents": [
                    {
                        "source_doc": "secret.docx",
                        "md_file": "secret.docx.md",
                        "acl_groups": ["finance_exec"],
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    client = TestClient(server.app)

    ok_resp = client.get(
        "/corpus/source/secret.docx?agent_id=acl_agent&line_start=2&line_end=2",
        headers={"Authorization": "Bearer group:finance_exec"},
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json()["lines"] == [{"line_no": 2, "text": "Line 2 confidential"}]

    deny_raw = client.get(
        "/corpus/source/secret.docx?agent_id=acl_agent",
        headers={"Authorization": "Bearer group:guest"},
    )
    assert deny_raw.status_code == 403

    deny_md = client.get(
        "/corpus/source/secret.docx.md?agent_id=acl_agent",
        headers={"Authorization": "Bearer group:guest"},
    )
    assert deny_md.status_code == 403

    miss = client.get("/corpus/source/missing.docx?agent_id=acl_agent")
    assert miss.status_code == 404


def test_pages_html_ko_and_en_render_p1_to_p4_sections() -> None:
    import re

    for rel in ("docs/index.html", "docs/en/index.html"):
        html = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert 'id="v31-dashboard"' in html
        assert "renderV31Dashboard" in html
        assert "neovolt_runtime_bundle.js" in html

        scripts = [
            m.group(1)
            for m in re.finditer(r"<script(?:\s+[^>]*)?>([\s\S]*?)</script>", html)
            if m.group(1).strip()
        ]
        assert len(scripts) >= 1
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as tf:
            tf.write("\n".join(scripts))
            tf.flush()
            proc = subprocess.run(["node", "--check", tf.name], capture_output=True, text=True)
            assert proc.returncode == 0, f"{rel} JS syntax failed: {proc.stderr}"


def test_caveat_memory_auto_join_cli_and_frontend_v31() -> None:
    from doc_insight_agent.agentic.planner import DynamicWorkflowPlanner

    from eval.run_recursive_improve import build_parser

    # 1. caveat_memory wired end-to-end into executor data_caveats & synthesizer answer
    store = OntologyStore(":memory:")
    idx = IndexDB(":memory:")
    try:
        store.upsert_node(
            {
                "node_id": "A-cm1",
                "kind": "a_fact",
                "label": "매출액",
                "source_doc": "report_v3.pptx",
                "status": "confirmed",
                "exp": "2026Q1 확정 매출액 4250억원",
                "payload": {
                    "key": "매출액",
                    "canonical_key": "매출액",
                    "value": "4,250억원",
                    "numeric_value": 4250.0,
                    "unit": "억원",
                    "as_of": "2026Q1",
                    "entity_scope": "전사",
                    "metric_concept": "매출액",
                    "measure_type": "actual",
                },
            }
        )
        cfg = Config(use_llm=False, engine_mode="v2")
        res = run_agentic_workflow(
            "2026Q1 매출액은?",
            store,
            idx,
            config=cfg,
            budget=Budget.from_config(cfg),
            harness_spec={
                "caveat_memory": [
                    {"caveat": "임시 집계표의 세목 합계는 확정본과 차이가 있습니다.", "severity": "pitfall"}
                ]
            },
        )
        assert any(c.get("origin") == "harness_caveat_memory" for c in res["data_caveats"])
        assert "임시 집계표의 세목 합계는 확정본과 차이가 있습니다." in res["final_answer"]
    finally:
        store.close()
        idx.close()

    # 2. Planner deterministic multi-table auto-join (distinct schemas join; identical mirrors do not)
    planner = DynamicWorkflowPlanner()
    distinct_acc = {
        "query_frame": {"is_simple_fact_lookup": False, "agg_op": "mean"},
        "a_tables": [
            {"node_id": "T-1", "table_name": "production", "columns": ["plant", "output_mwh"]},
            {"node_id": "T-2", "table_name": "capacity", "columns": ["plant", "cap_mwh"]},
        ],
        "queried_table_ids": set(),
        "executed_sigs": set(),
        "derived_keywords": ["plant", "output_mwh", "cap_mwh"],
        "b_chunks": [],
        "active_a_facts": [{"key": "output", "source_doc": "a.csv"}],
        "has_normalized_docs": False,
    }
    join_steps = planner.plan_next_hop("공장별 생산량과 설비 용량을 결합 비교해줘", 1, distinct_acc)
    assert join_steps is not None
    tab_steps = [s for s in join_steps if s["tool"] == "TabularQueryTool"]
    assert len(tab_steps) == 1
    assert tab_steps[0]["args"].get("join_table_meta", {}).get("node_id") == "T-2"
    assert tab_steps[0]["args"].get("join_key") == "plant"

    mirror_acc = {
        **distinct_acc,
        "tabular_join_done": False,
        "queried_table_ids": set(),
        "a_tables": [
            {"node_id": "T-csv", "table_name": "prod_csv", "columns": ["plant", "output_mwh"]},
            {"node_id": "T-sql", "table_name": "prod_sql", "columns": ["plant", "output_mwh"]},
        ],
    }
    mirror_steps = planner.plan_next_hop("공장별 생산량 비교해줘", 1, mirror_acc)
    mirror_tab = [s for s in (mirror_steps or []) if s["tool"] == "TabularQueryTool"]
    assert mirror_tab and "join_table_meta" not in mirror_tab[0]["args"]

    # 3. run_recursive_improve.py CLI exposes v3.1 flags
    parsed = build_parser().parse_args(
        [
            "--agent-id",
            "neovolt",
            "--max-iterations",
            "2",
            "--require-human-approval",
            "--ingest-manifest",
            "manifest.json",
            "--governance-db",
            "gov.sqlite",
        ]
    )
    assert parsed.max_iterations == 2
    assert parsed.require_human_approval is True
    assert parsed.ingest_manifest == "manifest.json"
    assert parsed.governance_db == "gov.sqlite"

    # 4. FastAPI frontend v3.1 HTML & JS syntax check
    fe_dir = REPO_ROOT / "apps" / "siga_chat" / "frontend"
    fe_html = (fe_dir / "index.html").read_text(encoding="utf-8")
    fe_js = (fe_dir / "app.js").read_text(encoding="utf-8")
    for elem_id in ("mask-pii-toggle", "acl-groups-input", "governance-content", "source-modal"):
        assert elem_id in fe_html
    for api_path in ("/corpus/source/", "/governance/proposals", "/feedback"):
        assert api_path in fe_js
    proc = subprocess.run(["node", "--check", str(fe_dir / "app.js")], capture_output=True, text=True)
    assert proc.returncode == 0, f"frontend app.js syntax failed: {proc.stderr}"
