"""Tests for Phase 1: format-agnostic normalization, Dual-Track A/B routing + exp, and hybrid IndexDB."""

from __future__ import annotations

from pathlib import Path

import pytest
from doc_index_tool.index_db import IndexDB, LocalHashEmbedder, cosine_similarity
from doc_normalize_tool.dual_track import generate_exp, route_dual_track
from doc_normalize_tool.normalize import extract_inline_metrics, normalize_file

from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures


@pytest.fixture
def neovolt_files(tmp_path: Path) -> dict[str, Path]:
    return generate_neovolt_fixtures(tmp_path / "neovolt")


def test_format_agnostic_normalization_all_types(neovolt_files: dict[str, Path], tmp_path: Path) -> None:
    cache_dir = tmp_path / "cache"

    # PPTX: grid table + narrative text
    pptx_blocks = normalize_file(neovolt_files["pptx"], cache_dir=cache_dir)
    assert any(b["type"] == "grid" for b in pptx_blocks)
    assert any(b["type"] == "text" for b in pptx_blocks)

    # XLSX (pure stdlib OOXML fallback): provisional grid
    xlsx_blocks = normalize_file(neovolt_files["xlsx"], cache_dir=cache_dir)
    assert any(b["type"] == "grid" and len(b["rows"]) == 3 for b in xlsx_blocks)

    # DOCX: Korean table + narrative paragraphs
    docx_blocks = normalize_file(neovolt_files["docx"], cache_dir=cache_dir)
    assert any(b["type"] == "grid" for b in docx_blocks)
    assert any("울산2공장" in b.get("text", "") for b in docx_blocks if b["type"] == "text")

    # Large CSV (120 rows): flagged large_table=True
    csv_blocks = normalize_file(neovolt_files["csv"], cache_dir=cache_dir)
    assert csv_blocks[0]["type"] == "grid"
    assert csv_blocks[0]["large_table"] is True
    assert csv_blocks[0]["row_count"] == 120

    # SQLite RDB: emitted as table_meta
    rdb_blocks = normalize_file(neovolt_files["sqlite"], cache_dir=cache_dir)
    assert rdb_blocks[0]["type"] == "table_meta"
    assert rdb_blocks[0]["table_name"] == "line_performance"
    assert rdb_blocks[0]["row_count"] == 120


def test_dual_track_routing_and_exp_generation(neovolt_files: dict[str, Path], tmp_path: Path) -> None:
    cache_dir = tmp_path / "cache"

    # 1. PPTX produces confirmed APathFacts with exp + BPathChunks linked to same source_doc
    pptx_blocks = normalize_file(neovolt_files["pptx"], cache_dir=cache_dir)
    pptx_dt = route_dual_track(
        pptx_blocks,
        source_doc=neovolt_files["pptx"].name,
        source_path=str(neovolt_files["pptx"]),
        entity_hint="네오볼트",
    )
    assert len(pptx_dt["a_facts"]) >= 3
    assert len(pptx_dt["b_chunks"]) >= 1

    rev_facts = [f for f in pptx_dt["a_facts"] if f["key"] == "매출액"]
    assert rev_facts
    assert rev_facts[0]["numeric_value"] == 4250.0
    assert rev_facts[0]["status"] == "confirmed"
    assert "확정" in rev_facts[0]["exp"]
    assert neovolt_files["pptx"].name in rev_facts[0]["exp"]

    # B-path chunks must point back to A-path nodes in the same file
    assert set(pptx_dt["b_chunks"][0]["linked_a_nodes"]) >= {f["node_id"] for f in pptx_dt["a_facts"]}

    # 2. XLSX provisional sheet produces provisional facts
    xlsx_blocks = normalize_file(neovolt_files["xlsx"], cache_dir=cache_dir)
    xlsx_dt = route_dual_track(
        xlsx_blocks,
        source_doc=neovolt_files["xlsx"].name,
        source_path=str(neovolt_files["xlsx"]),
        entity_hint="네오볼트",
    )
    prov_rev = [f for f in xlsx_dt["a_facts"] if f["numeric_value"] == 4120.0]
    assert prov_rev
    assert prov_rev[0]["status"] == "provisional"
    assert "잠정" in prov_rev[0]["exp"]

    # 3. Large CSV produces APathTableMeta (not 120 individual facts)
    csv_blocks = normalize_file(neovolt_files["csv"], cache_dir=cache_dir)
    csv_dt = route_dual_track(
        csv_blocks,
        source_doc=neovolt_files["csv"].name,
        source_path=str(neovolt_files["csv"]),
        entity_hint="네오볼트",
    )
    assert len(csv_dt["a_tables"]) == 1
    assert len(csv_dt["a_facts"]) == 0
    assert csv_dt["a_tables"][0]["row_count"] == 120
    assert "yield_pct" in csv_dt["a_tables"][0]["columns"]


def test_inline_metrics_and_generate_exp_fallback() -> None:
    text = "울산2공장 수율이 84.5%로 하락하고 리튬 단가가 +18.0% 급등하였다."
    metrics = extract_inline_metrics(text, "sample.docx", "section_1")
    assert any(m["value"] == "84.5" and m["unit"] == "%" for m in metrics)

    exp_str = generate_exp(
        {
            "record_type": "fact",
            "source_doc": "report.pptx",
            "loc": "slide_1",
            "key": "영업이익",
            "value": "340억원",
            "unit": "억원",
            "as_of": "2026Q1",
            "status": "confirmed",
            "entity": "테스트기업",
        },
        "1분기 확정 실적",
    )
    assert "테스트기업" in exp_str
    assert "2026Q1" in exp_str
    assert "확정" in exp_str
    assert "340억원" in exp_str


def test_index_db_hybrid_search_and_linked_a_nodes() -> None:
    v1 = LocalHashEmbedder.embed("울산2공장 수율 저하로 제조원가 상승")
    v2 = LocalHashEmbedder.embed("울산 2공장 수율 하락 원인")
    v3 = LocalHashEmbedder.embed("신규 사옥 임대료 계약")
    assert cosine_similarity(v1, v2) > cosine_similarity(v1, v3)

    db = IndexDB(":memory:")
    db.add_prose_chunk(
        chunk_id="B-1",
        text="1분기 수익성 악화는 리튬 단가 급등과 울산2공장 초기 가동 수율 저하 때문이다.",
        source_path="doc1.docx",
        loc="section_1",
        linked_a_nodes=["A-101", "A-102"],
    )
    db.add_prose_chunk(
        chunk_id="B-2",
        text="본사 사옥 시설 보수 공사 일정 안내문입니다.",
        source_path="doc2.txt",
        loc="page_1",
        linked_a_nodes=[],
    )

    hits = db.search_hybrid("울산2공장 수율 원인", limit=5)
    assert hits
    assert hits[0]["chunk_id"] == "B-1"
    assert hits[0]["linked_a_nodes"] == ["A-101", "A-102"]
    assert hits[0]["loc"] == "section_1"
