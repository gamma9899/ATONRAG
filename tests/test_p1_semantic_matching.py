"""P1 Acceptance Tests — Pluggable Embedder & Entity Vectors, QueryFrame & Abstention,
RRF Key-Cluster Matcher, Weighted Traversal, Enhanced TabularQueryTool,
Cold-Start Ontology Induction (Zero-YAML / Zero-Golden), and Synthetic Silver Probes.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import yaml
from doc_index_tool.embedder import (
    LocalHashEmbedder,
    OpenAICompatibleEmbedder,
    create_embedder,
)
from doc_index_tool.index_db import IndexDB
from doc_insight_agent.agentic.executor import run_agentic_workflow
from doc_insight_agent.agentic.query_frame import evaluate_abstention, parse_query_frame
from doc_insight_agent.agentic.tools import TabularQueryTool
from doc_insight_agent.config import Budget, Config
from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.inductor import induce_ontology_from_corpus, verify_evidence_span
from doc_ontology_tool.matcher import build_key_clusters, match_query_to_clusters

from eval.batch_ingest import run_dual_track_ingest
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures
from eval.synthetic_probes import generate_synthetic_probes

REPO_ROOT = Path(__file__).resolve().parents[1]


# --- P1-W1: Pluggable Embedder & Unified Entity Vectors ---


def test_embedder_factory_openai_mock_and_mismatch_degradation(caplog) -> None:
    # 1. LocalHashEmbedder class & instance compatibility
    v_cls = LocalHashEmbedder.embed("매출액 성장 분석")
    v_inst = LocalHashEmbedder().embed("매출액 성장 분석")
    assert len(v_cls) == 128
    assert v_cls == v_inst
    assert LocalHashEmbedder().embed_batch(["a", "b"])

    # 2. Factory defaults to hash
    emb_default = create_embedder()
    assert emb_default.embedder_id == "local_hash_128"

    # 3. Mocked OpenAICompatibleEmbedder
    fake_payload = json.dumps(
        {
            "data": [
                {"index": 1, "embedding": [0.0, 1.0, 0.0, 0.0]},
                {"index": 0, "embedding": [1.0, 0.0, 0.0, 0.0]},
            ]
        }
    ).encode("utf-8")

    class _FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return fake_payload

    oai = OpenAICompatibleEmbedder(base_url="http://mock.local/v1", api_key="k", model="mock-emb-4")
    with patch("urllib.request.urlopen", return_value=_FakeResp()):
        vecs = oai.embed_batch(["first", "second"])
    assert vecs == [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]
    assert oai.dim == 4

    # 4. Entity vectors + in-memory cache invalidation + mismatch BM25 safe degradation
    db = IndexDB(":memory:", embedder=LocalHashEmbedder())
    db.add_prose_chunk("C-1", "네오볼트 매출액 4250억원 확정 보고서", "final.pptx")
    db.upsert_entity_vectors_batch(
        [
            {"entity_id": "CL-REV", "entity_kind": "concept_cluster", "text": "매출액 revenue sales"},
            {"entity_id": "CL-YLD", "entity_kind": "concept_cluster", "text": "수율 yield defect"},
        ]
    )
    assert db.entity_vector_count() == 2
    hits_ok = db.search_entity_vectors("revenue 매출액", entity_kinds=["concept_cluster"], limit=2)
    assert hits_ok and hits_ok[0]["entity_id"] == "CL-REV"

    # Cache invalidates after new write
    db.upsert_entity_vector("CL-CAP", "concept_cluster", "연간 CAPEX 설비투자")
    assert db.entity_vector_count() == 3
    hits_new = db.search_entity_vectors("CAPEX 설비투자", entity_kinds=["concept_cluster"], limit=2)
    assert hits_new and hits_new[0]["entity_id"] == "CL-CAP"

    # Swap embedder to mismatched 4-dim embedder -> warns & degrades safely to BM25-only (no crash/0-silencing)
    class _AltEmbedder:
        embedder_id = "alt_dim_4"
        dim = 4

        def embed(self, text: str) -> list[float]:
            return [0.5, 0.5, 0.5, 0.5]

        def embed_batch(self, texts: list[str]) -> list[list[float]]:
            return [[0.5, 0.5, 0.5, 0.5] for _ in texts]

    db.embedder = _AltEmbedder()
    with caplog.at_level("WARNING"):
        degraded = db.search_hybrid("매출액 확정", limit=5)
    assert db.last_embedder_mismatch is True
    assert any("mismatch" in rec.message.lower() for rec in caplog.records)
    assert degraded and degraded[0]["vector_score"] == 0.0
    assert degraded[0].get("embedder_mismatch") is True
    assert db.search_entity_vectors("매출액") == []
    db.close()


# --- P1-W2: QueryFrame Parser & Post-Search Abstention Gate ---


def test_query_frame_and_post_search_abstention(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DIA_USE_LLM", "0")
    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    pipeline_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"
    playbook_cfg = yaml.safe_load(pipeline_path.read_text(encoding="utf-8"))

    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=pipeline_path,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "v2_out",
    )
    norm_dir = Path(summary["normalized_docs_dir"])
    (norm_dir / "2026_설비검수_추록.docx.md").write_text(
        "# Source Document: 2026_설비검수_추록.docx\ntags: addendum\n\n"
        "[loc: appendix_1]\n"
        "신규 도입 티타늄코팅 건조로(Model-XK9) 보증기간은 36개월이다.\n",
        encoding="utf-8",
    )

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    cfg = Config.from_env()
    cfg.use_llm = False

    try:
        # 1. Parse intents, time_scopes, agg_op, simple flag
        f_simple = parse_query_frame("네오볼트 2026년 1분기 확정 매출액은?", store=store, playbook_config=playbook_cfg)
        assert f_simple["is_simple_fact_lookup"] is True
        assert f_simple["time_scopes"] == ["2026Q1"]
        assert f_simple["measure_types"] == ["actual"]

        f_causal = parse_query_frame(
            "2026년 1분기 수익성 하락 원인과 공장별 평균 수율을 비교해줘",
            store=store,
            playbook_config=playbook_cfg,
        )
        assert "causal_diagnosis" in f_causal["intents"]
        assert "tabular_agg" in f_causal["intents"]
        assert f_causal["agg_op"] == "mean"
        assert f_causal["is_simple_fact_lookup"] is False

        # 2. Non-existent year MUST abstain without dumping unrelated 2026 metrics
        events_yr: list[str] = []
        res_yr = run_agentic_workflow(
            "2030년 4분기 매출액은?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_cfg,
            normalized_docs_dir=norm_dir,
            on_event=lambda ev, _d: events_yr.append(ev),
        )
        assert res_yr["abstained"] is True
        assert res_yr["stop_reason"] == "no_matching_evidence"
        assert res_yr["scorecard"]["summary"]["abstained"] is True
        assert "abstention" in events_yr
        assert "4,250" not in res_yr["final_answer"] and "4250" not in res_yr["final_answer"]

        # 3. Non-existent facility MUST abstain cleanly
        res_ent = run_agentic_workflow(
            "화성공장 2026년 1분기 수율은?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_cfg,
            normalized_docs_dir=norm_dir,
        )
        assert res_ent["abstained"] is True
        assert res_ent["stop_reason"] == "no_matching_evidence"
        assert "84.5" not in res_ent["final_answer"]

        # 4. Unindexed addendum hit via fallback_grep MUST NOT abstain!
        res_add = run_agentic_workflow(
            "티타늄코팅 건조로 보증기간은?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_cfg,
            normalized_docs_dir=norm_dir,
        )
        assert res_add["abstained"] is False
        assert "36개월" in res_add["final_answer"]

        # Direct unit check on evaluate_abstention preserving file_inspect hits
        ab_ok = evaluate_abstention(
            {"raw_query": "보증기간은?", "strict_constraints": {}},
            {"active_a_facts": [], "b_chunks": [], "tabular_results": [], "file_inspect_results": [{"mode": "fallback_grep", "hits": [{"excerpt": "보증기간 36개월"}]}]},
        )
        assert ab_ok["abstained"] is False
    finally:
        store.close()
        index_db.close()


# --- P1-W3: Key-Cluster RRF Matcher, Weighted Traverse, 1-Hop Precision, Enhanced TabularQueryTool ---


def test_rrf_matcher_single_hop_precision_and_enhanced_tabular(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DIA_USE_LLM", "0")
    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    pipeline_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"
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

    try:
        # 1. Key-Cluster persistence & 3-signal RRF score breakdown (accepted + rejected)
        clusters = build_key_clusters(store, playbook_config=playbook_cfg, index_db=index_db)
        assert len(clusters) >= 5
        m_res = match_query_to_clusters("2026년 1분기 매출액 revenue", store, index_db=index_db, playbook_config=playbook_cfg, top_k=3)
        assert m_res["matched_clusters"]
        top_c = m_res["matched_clusters"][0]
        assert set(top_c["scores"].keys()) == {"alias", "bm25", "dense", "rrf"}
        assert top_c["scores"]["rrf"] > 0
        assert isinstance(m_res["rejected_clusters"], list)

        # 2. Single-metric precision: 1 Hop, <= 15 visited nodes, NO 2026Q2 guidance (4600) leaked into active facts
        events: list[str] = []
        res_simple = run_agentic_workflow(
            "네오볼트 2026년 1분기 확정 매출액은?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_cfg,
            on_event=lambda ev, _d: events.append(ev),
        )
        assert "query_frame" in events
        assert "key_cluster_match" in events
        assert len(res_simple["hops"]) == 1
        assert res_simple["scorecard"]["summary"]["visited_nodes"] <= 15
        assert "4250" in res_simple["final_answer"].replace(",", "")
        assert "4600" not in res_simple["final_answer"].replace(",", "")

        # 3. Enhanced TabularQueryTool: multi-column filters & agg_op on CSV + parameterized SQLite
        tool = TabularQueryTool()
        csv_meta = {
            "node_id": "A-TBL-CSV",
            "table_name": "production_lines",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": f"csv://{files['csv']}",
        }
        r_sum = tool.run(
            table_meta=csv_meta,
            filters={"plant": "울산2공장", "yield_pct": {"lt": 90.0}},
            agg_op="sum",
        )
        assert r_sum["agg_op"] == "sum"
        assert r_sum["matched_rows"] > 0
        assert any(k.startswith("sum_") for g in r_sum["groups"].values() for k in g.keys())

        # Parameterized read-only SQLite query
        sqlite_path = files["sqlite"]
        conn = sqlite3.connect(str(sqlite_path))
        tbl_name = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone()[0]
        conn.close()
        sql_meta = {
            "node_id": "A-TBL-SQL",
            "table_name": tbl_name,
            "source_doc": sqlite_path.name,
            "query_ref": f"sqlite://{sqlite_path}::{tbl_name}",
        }
        r_sql = tool.run(
            table_meta=sql_meta,
            filters={"plant": ["울산1공장", "청주공장"]},
            agg_op="min",
        )
        assert r_sql["agg_op"] == "min"
        assert r_sql["matched_rows"] > 0
        assert r_sql["total_rows"] >= r_sql["matched_rows"]
        assert r_sql["breakdown_by_filter"] is not None
        assert "울산1공장" in r_sql["breakdown_by_filter"]
    finally:
        store.close()
        index_db.close()


# --- P1-W4: Cold Start (Zero-YAML / Zero-Golden) Induction & Synthetic Probes ---


def test_evidence_span_verifier_blocks_hallucinated_llm_edge() -> None:
    src = "Summary: profitability decline was caused by lithium price surge."
    assert verify_evidence_span("profitability decline was caused by lithium price surge", src) is True
    assert verify_evidence_span("hallucinated exchange rate shock", src) is False

    bad_llm = SimpleNamespace(
        chat_json=lambda *_a, **_kw: [
            {"effect": "수익성", "cause": "환율 충격", "quote": "fabricated quote not in document"}
        ]
    )
    res = induce_ontology_from_corpus(
        [],
        [],
        [{"chunk_id": "B-1", "source_doc": "r.pdf", "loc": "p0", "text": src}],
        llm_client=bad_llm,
    )
    assert any(r["reason"] == "evidence_span_unverified" for r in res["rejected_induced_edges"])
    assert not any(e["cause"] == "환율 충격" for e in res["induced_causal_edges"])


def test_cold_start_induction_and_synthetic_probes_neovolt(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DIA_USE_LLM", "0")
    files = generate_neovolt_fixtures(tmp_path / "neovolt")

    # Cold Start: NO pipeline YAML and NO golden set!
    summary = run_dual_track_ingest(
        agent_id="neovolt_cold",
        manifest_path=files["manifest"],
        golden_set_path=None,
        pipeline_path=None,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "v2_cold",
        run_preflight=True,
    )
    gate = summary["quality_gate"]
    assert gate["gate_pass"] is True, f"Cold-start gate failed: {gate}"
    assert gate["false_supersedes_count"] == 0
    assert gate["edge_schema_violations"] == 0
    assert gate["b_path_draft_leak_count"] == 0

    induced = summary["ontology"]["induced_summary"]
    ind_aliases = induced["induced_aliases"]
    assert any("Lithium Price" in v for v in ind_aliases.values()), f"Missing cross-lang merge: {ind_aliases}"
    assert induced["induced_causal_edges_added"] >= 2, f"Expected >=2 induced causal edges: {induced}"
    assert induced["induced_part_of_edges_added"] >= 2, f"Expected >=2 additive part_of edges: {induced}"

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    cfg = Config.from_env()
    cfg.use_llm = False
    try:
        # Every induced caused_by edge must carry a non-empty evidence_span
        for edge in store.list_edges(relation="caused_by"):
            if edge.get("origin") == "induced":
                span = (edge.get("metadata") or {}).get("evidence_span") or {}
                assert span.get("source_doc") and span.get("quote")

        # Flagship multi-hop query works Cold-Start WITHOUT fallback_grep
        res_flag = run_agentic_workflow(
            "2026년 1분기 재무성과가 전분기 대비 어떻게 변했고, 특히 수익성 변화의 핵심 원인이 뭐야?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=None,
            normalized_docs_dir=summary["normalized_docs_dir"],
        )
        assert res_flag["scorecard"]["summary"]["fallback_used"] is False
        assert "4250" in res_flag["final_answer"].replace(",", "")

        # Synthetic silver probes & preflight report (6 types)
        probes = generate_synthetic_probes(store, index_db=index_db, normalized_docs_dir=summary["normalized_docs_dir"])
        p_types = {p["type"] for p in probes}
        assert len(p_types) == 6, f"Expected 6 probe types, got {p_types}"

        preflight = summary["preflight"]
        assert preflight is not None
        assert Path(preflight["report_file"]).exists()
        assert preflight["total_probes"] == 6
        assert preflight["pass_rate"] >= 0.8, f"Preflight pass_rate too low: {preflight}"
    finally:
        store.close()
        index_db.close()
