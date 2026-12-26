"""P0 Integrity Gate Tests — clean inline extraction, 4-axis ontology dimensions,
B-path draft quarantine, FileInspectTool de-masking, locked-table LLM verifier,
OOXML footnotes/notes/banner parsing, and portable manifest resolution.
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from doc_index_tool.index_db import IndexDB
from doc_insight_agent.agentic.executor import run_agentic_workflow
from doc_insight_agent.agentic.synthesizer import synthesize_answer, verify_answer_fidelity
from doc_insight_agent.config import Budget, Config
from doc_normalize_tool.normalize import extract_inline_metrics_with_audit, normalize_file
from doc_ontology_tool.graph_store import OntologyStore
from shared_doc_kit.units import canonicalize_unit_value

from eval.batch_ingest import run_dual_track_ingest
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_shared_unit_canonicalization() -> None:
    assert canonicalize_unit_value(1.2, "조원") == (12000.0, "억원")
    assert canonicalize_unit_value(4250.0, "억 원") == (4250.0, "억원")
    assert canonicalize_unit_value(500.0, "백만원") == (5.0, "억원")
    assert canonicalize_unit_value(84.5, "percent") == (84.5, "%")
    assert canonicalize_unit_value(14.75, "usd/kg") == (14.75, "USD/kg")


def test_inline_metric_extraction_eliminates_comma_truncation_and_fragments() -> None:
    samples = [
        "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.",
        "영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
        "유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.",
        "글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.",
        "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
        "[각주 1 - 계약 단서조항] UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연된다.",
    ]
    bad_keys = {"04", "41", "50", "에서", "up yield decline to", "15일까지 지연될 경우 3분기 초도 물량의"}
    for text in samples:
        accepted, _rejected = extract_inline_metrics_with_audit(text, "sample.docx", "sec_1")
        for item in accepted:
            assert item["key"] not in bad_keys, f"Garbage key leaked: {item}"
            assert not item["key"].isdigit(), f"Numeric-only key leaked: {item}"
            if item["value"] in ("0", "0.0"):
                raise AssertionError(f"Zero truncation leaked: {item}")


def test_neovolt_p0_ingest_quality_gate_and_4axis_separation(tmp_path: Path) -> None:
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

    gate = summary["quality_gate"]
    assert gate["gate_pass"] is True, f"Quality gate failed: {gate}"
    assert gate["garbage_fact_count"] == 0
    assert gate["garbage_concept_count"] == 0
    assert gate["false_supersedes_count"] == 0
    assert gate["b_path_draft_leak_count"] == 0
    assert gate["golden_hint_to_superseded_count"] == 0
    assert gate["edge_schema_violations"] == 0
    assert Path(summary["audit_file"]).exists()

    ont = summary["ontology"]
    assert "2026_1Q_경영실적_초안_v1.pptx" in ont["superseded_source_docs"]
    assert "2026_사업부별_매출집계_임시.xlsx" in ont["superseded_source_docs"]
    assert ont["quarantined_docs_detail"]["2026_사업부별_매출집계_임시.xlsx"] == "provisional_rollup_superseded"

    store = OntologyStore(summary["ontology_db_path"])
    index_db = IndexDB(summary["index_db_path"])
    try:
        # 1. Verify EV셀/ESS 매출 are NOT falsely superseded as 전사 매출액 and have part_of edges
        all_nodes = {n["node_id"]: n for n in store.list_nodes()}
        sup_edges = store.list_edges(relation="supersedes")
        for se in sup_edges:
            s_key = (all_nodes[se["src"]].get("payload") or {}).get("key", "")
            d_key = (all_nodes[se["dst"]].get("payload") or {}).get("key", "")
            assert "EV셀" not in d_key and "ESS" not in d_key, f"False supersedes on segment: {s_key} -> {d_key}"
            assert "목표" not in d_key or "목표" in s_key, f"False supersedes across measure_type: {s_key} -> {d_key}"

        part_of_edges = store.list_edges(relation="part_of")
        assert len(part_of_edges) >= 2

        # Segment facts keep rollup_stale caveat without losing their own keys
        seg_nodes = [
            n for n in all_nodes.values() if n["kind"] == "a_fact" and n["payload"].get("key") in ("EV셀 매출", "ESS 매출")
        ]
        assert len(seg_nodes) == 2
        for sn in seg_nodes:
            assert sn["payload"].get("rollup_stale") is True
            assert "Pitfall" in str(sn["payload"].get("caveat", ""))

        # No a_fact key should contain parentheses or suffer particle over-stripping
        for n in all_nodes.values():
            if n["kind"] == "a_fact":
                fk = str(n["payload"].get("key", ""))
                assert "(" not in fk and ")" not in fk, f"Paren leaked into a_fact key: {fk}"
                assert not fk.endswith("리튬 단"), f"Over-stripped key leaked: {fk}"

        # 2. Verify B-path draft isolation in IndexDB hybrid search
        hits = index_db.search_hybrid("2026년 1분기 매출액 영업이익 실적", limit=5)
        assert hits
        for h in hits:
            assert "초안_v1" not in h["source_path"], f"Draft chunk leaked into B-path search: {h}"
    finally:
        store.close()
        index_db.close()


def test_file_inspect_demasking_flagship_vs_unindexed_long_tail(tmp_path: Path, monkeypatch) -> None:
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
        # Flagship query must be answered by primary KG + A/B + Tabular WITHOUT fallback_grep!
        res_flag = run_agentic_workflow(
            "2026년 1분기 재무성과가 전분기 대비 어떻게 변했고, 특히 수익성 변화의 핵심 원인이 뭐야?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_cfg,
            playbook_text=playbook_text,
            normalized_docs_dir=norm_dir,
        )
        assert res_flag["scorecard"]["summary"]["primary_coverage_pass"] is True
        assert res_flag["scorecard"]["summary"]["fallback_used"] is False
        ans = res_flag["final_answer"]
        sec2_marker = "#### 2. 원인 및 맥락 분석"
        assert sec2_marker in ans, f"Section 2 missing from flagship answer: {ans}"
        sec2_body = ans.split(sec2_marker, 1)[1].split("#### 3.", 1)[0].strip()
        assert sec2_body, "Section 2 body must be non-empty"
        assert "초안_v1" not in sec2_body, f"Draft chunk leaked into Section 2: {sec2_body}"

        # Unindexed long-tail query MUST trigger fallback_grep & emit kg_coverage_gap
        events: list[str] = []
        res_lt = run_agentic_workflow(
            "티타늄코팅 건조로 보증기간은?",
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_cfg,
            playbook_text=playbook_text,
            on_event=lambda ev, _data: events.append(ev),
            normalized_docs_dir=norm_dir,
        )
        assert res_lt["scorecard"]["summary"]["fallback_used"] is True
        assert res_lt["scorecard"]["summary"]["primary_coverage_pass"] is False
        assert "kg_coverage_gap" in events
        assert "36개월" in res_lt["final_answer"]
    finally:
        store.close()
        index_db.close()


def test_live_llm_synthesizer_locked_table_and_fidelity_fallback() -> None:
    accumulated = {
        "active_a_facts": [
            {
                "node_id": "A-1",
                "key": "매출액",
                "value": "4,250억원",
                "numeric_value": 4250.0,
                "canonical_numeric_value": 4250.0,
                "unit": "억원",
                "as_of": "2026Q1",
                "status": "confirmed",
                "source_doc": "final_v3.pptx",
                "loc": "slide_1",
            }
        ],
        "superseded_a_facts": [
            {
                "node_id": "A-OLD",
                "key": "매출액",
                "value": "4,180억원",
                "numeric_value": 4180.0,
                "unit": "억원",
                "as_of": "2026Q1",
                "status": "provisional",
                "source_doc": "draft_v1.pptx",
                "loc": "slide_1",
            }
        ],
        "b_chunks": [],
        "tabular_results": [],
        "file_inspect_results": [],
    }
    cross_result = {
        "derived_metrics": [
            {
                "key": "매출액",
                "as_of": "2026Q1",
                "prev_as_of": "2025Q4",
                "current": 4250.0,
                "previous": 4040.0,
                "unit": "억원",
                "qoq_pct": 5.2,
                "qoq_delta": 210.0,
                "source_doc": "final_v3.pptx",
                "loc": "slide_1",
                "status": "confirmed",
            }
        ]
    }
    cfg = Config.from_env()
    cfg.use_llm = True

    # 1. Corrupting LLM tries to assert superseded draft number 4,180억원 -> must fall back safely!
    bad_llm = SimpleNamespace(chat=lambda *_a, **_kw: "확정 매출액은 4,180억원입니다.")
    ans_bad, rep_bad = synthesize_answer("매출액은?", accumulated, cross_result, config=cfg, llm_client=bad_llm)
    assert rep_bad["fidelity_pass"] is False
    assert "4,180억원" in rep_bad["superseded_leaks"]
    assert rep_bad["fallback_to_deterministic"] is True
    assert "| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** |" in ans_bad

    # 2. Faithful LLM commentary gets locked table prepended verbatim
    good_llm = SimpleNamespace(chat=lambda *_a, **_kw: "매출액은 4,250억원으로 전분기 대비 5.2% 증가했습니다.")
    ans_good, rep_good = synthesize_answer("매출액은?", accumulated, cross_result, config=cfg, llm_client=good_llm)
    assert rep_good["fidelity_pass"] is True
    assert rep_good["fallback_to_deterministic"] is False
    assert "| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** |" in ans_good
    assert "전분기 대비 5.2% 증가" in ans_good

    # Direct verifier sanity: exclusion clause mentioning draft number is allowed
    v_ok = verify_answer_fidelity(
        "초안 문서의 4,180억원은 배제하고 확정 4,250억원을 채택했습니다.",
        accumulated["active_a_facts"],
        accumulated["superseded_a_facts"],
        cross_result["derived_metrics"],
    )
    assert v_ok["fidelity_pass"] is True


def test_ooxml_footnotes_speaker_notes_and_xlsx_banner_header(tmp_path: Path) -> None:
    cache_dir = tmp_path / "cache"

    # 1. DOCX with word/footnotes.xml
    docx_p = tmp_path / "with_fn.docx"
    with zipfile.ZipFile(docx_p, "w") as zf:
        zf.writestr(
            "word/document.xml",
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body><w:p><w:r><w:t>본문 요약</w:t></w:r></w:p></w:body></w:document>",
        )
        zf.writestr(
            "word/footnotes.xml",
            '<w:footnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:footnote w:id="0" w:type="separator"><w:p><w:r><w:t>---</w:t></w:r></w:p></w:footnote>'
            '<w:footnote w:id="1"><w:p><w:r><w:t>실제 OOXML 각주 단서조항</w:t></w:r></w:p></w:footnote>'
            "</w:footnotes>",
        )
    d_blocks = normalize_file(docx_p, cache_dir=cache_dir)
    assert any(b.get("loc") == "footnote_1" and "OOXML 각주" in b.get("text", "") for b in d_blocks)

    # 2. PPTX with speaker notesSlide1.xml
    pptx_p = tmp_path / "with_notes.pptx"
    with zipfile.ZipFile(pptx_p, "w") as zf:
        zf.writestr(
            "ppt/slides/slide1.xml",
            '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
            ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            "<p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>슬라이드 제목</a:t></a:r></a:p></p:txBody></p:sp>"
            "</p:spTree></p:cSld></p:sld>",
        )
        zf.writestr(
            "ppt/notesSlides/notesSlide1.xml",
            '<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
            ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            "<p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>발표자 핵심 메모</a:t></a:r></a:p></p:txBody></p:sp>"
            "</p:spTree></p:cSld></p:notes>",
        )
    p_blocks = normalize_file(pptx_p, cache_dir=cache_dir)
    assert any(b.get("loc") == "slide_1/notes" and "발표자 핵심 메모" in b.get("text", "") for b in p_blocks)

    # 3. XLSX with single-cell banner row above headers
    xlsx_p = tmp_path / "banner.xlsx"
    with zipfile.ZipFile(xlsx_p, "w") as zf:
        zf.writestr(
            "xl/workbook.xml",
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
            ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="요약" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        zf.writestr(
            "xl/worksheets/sheet1.xml",
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
            '<row r="1"><c r="A1" t="inlineStr"><is><t>2026년 1분기 현황 보고서</t></is></c></row>'
            '<row r="2"><c r="A2" t="inlineStr"><is><t>항목</t></is></c><c r="B2" t="inlineStr"><is><t>값</t></is></c></row>'
            '<row r="3"><c r="A3" t="inlineStr"><is><t>매출액</t></is></c><c r="B3" t="inlineStr"><is><t>100</t></is></c></row>'
            "</sheetData></worksheet>",
        )
    x_blocks = normalize_file(xlsx_p, cache_dir=cache_dir)
    assert any(b["type"] == "text" and "현황 보고서" in b.get("text", "") for b in x_blocks)
    grids = [b for b in x_blocks if b["type"] == "grid"]
    assert grids and grids[0]["headers"] == ["항목", "값"]


def test_manifest_missing_all_files_raises(tmp_path: Path) -> None:
    manifest = tmp_path / "broken_manifest.json"
    manifest.write_text(
        json.dumps({"agent_id": "broken", "files": [{"rel_path": "ghost.pptx", "local_path": "/nonexistent/ghost.pptx"}]}),
        encoding="utf-8",
    )
    with pytest.raises(FileNotFoundError):
        run_dual_track_ingest(
            agent_id="broken",
            manifest_path=manifest,
            cache_dir=tmp_path / "cache",
            output_dir=tmp_path / "out",
        )
