"""Tests for ATON-RAG v2.1 Hybrid Filesystem Inspection (FileInspectTool) & OGDA Data Caveats."""

from __future__ import annotations

from pathlib import Path

import yaml
from doc_index_tool.index_db import IndexDB
from doc_insight_agent.agentic.executor import run_agentic_workflow
from doc_insight_agent.agentic.tools import FileInspectTool
from doc_insight_agent.config import Budget, Config
from doc_ontology_tool.graph_store import OntologyStore

from eval.batch_ingest import run_dual_track_ingest
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_file_inspect_path_traversal_blocked(tmp_path: Path) -> None:
    norm_dir = tmp_path / "normalized_docs"
    norm_dir.mkdir()
    (norm_dir / "safe.docx.md").write_text("[loc: body]\n안전한 본문 내용\n", encoding="utf-8")

    secret_file = tmp_path / "secret.md"
    secret_file.write_text("SECRET_TOKEN_DO_NOT_LEAK\n", encoding="utf-8")
    symlink_path = norm_dir / "escape.md"
    try:
        symlink_path.symlink_to(secret_file)
    except OSError:
        pass

    tool = FileInspectTool()
    res = tool.run(
        normalized_docs_dir=norm_dir,
        query="SECRET_TOKEN",
        mode="grounded_read",
        allowed_source_docs=["../secret.md", "/etc/passwd", "escape.md", "escape"],
    )
    assert res["hits"] == []
    assert res["inspected_files"] == []


def test_file_inspect_grounded_read_excludes_superseded_and_finds_footnote(tmp_path: Path) -> None:
    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml",
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "v2_out",
    )

    tool = FileInspectTool()
    res = tool.run(
        normalized_docs_dir=summary["normalized_docs_dir"],
        query="ApexAuto 계약의 UL9540A 인증 지연 관련 각주 단서조항은?",
        mode="grounded_read",
        allowed_source_docs=[
            "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "2026_1Q_경영실적_초안_v1.pptx",
        ],
        excluded_source_docs=["2026_1Q_경영실적_초안_v1.pptx"],
    )
    assert res["audit_mode"] == "grounded_read"
    assert res["inspected_files"] == ["2026_2Q_경영전략_및_수주전망_회의록.docx"]
    assert "2026_1Q_경영실적_초안_v1.pptx" in res["excluded_superseded_docs"]
    assert len(res["hits"]) >= 1
    combined_excerpt = "\n".join(h["excerpt"] for h in res["hits"])
    assert "UL9540A" in combined_excerpt
    assert "6월 15일" in combined_excerpt
    assert "15%" in combined_excerpt


def test_file_inspect_fallback_grep_long_tail_and_excludes_superseded(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DIA_USE_LLM", "0")
    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    pipeline_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"
    playbook_cfg = yaml.safe_load(pipeline_path.read_text(encoding="utf-8"))
    playbook_text = (REPO_ROOT / "playbooks" / "neovolt.md").read_text(encoding="utf-8")

    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=pipeline_path,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "v2_out",
    )

    # Add an unindexed addendum normalized doc to verify pure fallback_grep escalation
    norm_dir = Path(summary["normalized_docs_dir"])
    (norm_dir / "2026_설비검수_추록.docx.md").write_text(
        "# Source Document: 2026_설비검수_추록.docx\ntags: addendum\n\n"
        "[loc: appendix_1]\n"
        "신규 도입 티타늄코팅 건조로(Model-XK9) 열처리 온도는 420도 기준이며 보증기간은 36개월이다.\n",
        encoding="utf-8",
    )

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    cfg = Config.from_env()
    cfg.use_llm = False

    # 1. Grounded footnote read on ontology-verified NeoVolt strategy doc
    res_foot = run_agentic_workflow(
        "코마츠테크 장비 납기 일정은?",
        store,
        index_db,
        config=cfg,
        budget=Budget.from_config(cfg),
        playbook_config=playbook_cfg,
        playbook_text=playbook_text,
        normalized_docs_dir=norm_dir,
    )
    assert res_foot["scorecard"]["summary"]["quality_pass"] is True
    assert "5월 10일" in res_foot["final_answer"]
    assert len(res_foot["file_inspect_results"]) >= 1

    # 2. Pure unindexed long-tail query triggers fallback_grep and still excludes superseded docs
    events_seen: list[tuple[str, dict]] = []
    res_lt = run_agentic_workflow(
        "티타늄코팅 건조로 보증기간은?",
        store,
        index_db,
        config=cfg,
        budget=Budget.from_config(cfg),
        playbook_config=playbook_cfg,
        playbook_text=playbook_text,
        on_event=lambda ev, data: events_seen.append((ev, data)),
        normalized_docs_dir=norm_dir,
    )
    store.close()
    index_db.close()

    assert res_lt["scorecard"]["summary"]["quality_pass"] is True
    fi_results = res_lt["file_inspect_results"]
    assert len(fi_results) >= 1
    assert any(r["mode"] == "fallback_grep" for r in fi_results)
    assert any(
        "2026_1Q_경영실적_초안_v1.pptx" in r["excluded_superseded_docs"]
        for r in fi_results
    )
    assert "36개월" in res_lt["final_answer"]
    fi_events = [data for ev, data in events_seen if ev == "file_inspect"]
    assert len(fi_events) >= 1
    assert fi_events[0]["hits_count"] >= 1


def test_ontology_data_caveats_generated(tmp_path: Path) -> None:
    files = generate_neovolt_fixtures(tmp_path / "neovolt")
    summary = run_dual_track_ingest(
        agent_id="neovolt",
        manifest_path=files["manifest"],
        golden_set_path=files["golden_set"],
        pipeline_path=REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml",
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "v2_out",
    )
    ont = summary["ontology"]
    caveats = ont["data_caveats"]
    assert len(caveats) >= 2
    assert any(c["severity"] == "pitfall" for c in caveats)
    assert any(c["severity"] == "verified" for c in caveats)
    assert "2026_1Q_경영실적_초안_v1.pptx" in ont["superseded_source_docs"]
