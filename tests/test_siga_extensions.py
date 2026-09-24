"""Tests for Phase B extensions: IndexDB, alias_bridge, atomic_store, decompose, retrieval.

Validates:
- SQLite-based IndexDB operations (pure keyword/BM25, no embeddings).
- Alias bridge synchronization from lexicon to IndexDB.
- Atomic prose store chunking and search.
- Rule-based query decomposition for open questions (L3).
- L2 narrative slot retrieval without touching L1 structured slots.
"""

from __future__ import annotations

import pytest
from doc_index_tool.index_db import IndexDB, _tokenize
from doc_insight_agent.alias_bridge import (
    bridge_query,
    expand_aliases,
    resolve_alias,
    sync_lexicon_aliases,
)
from doc_insight_agent.atomic_store import AtomicProseStore, _split_text, ingest_prose, query_prose
from doc_insight_agent.decompose import _rule_based_decompose, decompose_open_question_rule
from doc_insight_agent.retrieval import fill_narrative_slots, search_prose_hits
from doc_insight_agent.schema import coerce_datum, coerce_plan, coerce_slot


# =====================================================================
# 1. IndexDB Tests
# =====================================================================


def test_index_db_alias_operations() -> None:
    db = IndexDB(":memory:")
    assert db.alias_count() == 0

    db.add_alias(canonical="revenue", alias="매출")
    db.add_alias(canonical="revenue", alias="sales")
    db.add_aliases_batch([
        ("operating_profit", "영업이익", "lexicon"),
        ("operating_profit", "op", "lexicon"),
    ])

    assert db.alias_count() == 4

    resolved = db.resolve_alias("매출")
    assert "revenue" in resolved

    expanded = db.expand_term("operating_profit")
    assert "영업이익" in expanded
    assert "op" in expanded

    all_aliases = db.get_all_aliases()
    assert len(all_aliases) == 4

    db.clear()
    assert db.alias_count() == 0


def test_index_db_prose_operations_and_search() -> None:
    db = IndexDB(":memory:")
    assert db.chunk_count() == 0

    db.add_prose_chunk(
        chunk_id="chunk_1",
        text="2099Q9 총매출은 1,234억원으로 전분기 대비 12.2% 성장했습니다.",
        source_path="/docs/earnings.pdf",
        source_tag="authoritative",
        page=1,
        block_id="b1",
    )
    db.add_prose_chunk(
        chunk_id="chunk_2",
        text="해외 사업 부문 신규 수주로 인한 성장이 기대됩니다.",
        source_path="/docs/news.txt",
        source_tag="news",
        page=2,
        block_id="b2",
    )

    assert db.chunk_count() == 2

    # Single chunk lookup
    c1 = db.get_chunk("chunk_1")
    assert c1 is not None
    assert c1["chunk_id"] == "chunk_1"
    assert "1,234억원" in c1["text"]

    # Source lookup
    by_src = db.get_chunks_by_source("/docs/earnings.pdf")
    assert len(by_src) == 1

    # Search with keyword matching
    hits = db.search_prose("총매출", limit=5)
    assert len(hits) >= 1
    assert hits[0]["chunk_id"] == "chunk_1"
    assert hits[0]["score"] > 0

    # Search with alias integration in IndexDB
    db.add_alias(canonical="성장", alias="growth")
    hits_alias = db.search_prose("growth", limit=5)
    assert len(hits_alias) >= 1

    # Filter by source_tags
    hits_filtered = db.search_prose("성장", source_tags=["news"])
    assert len(hits_filtered) == 1
    assert hits_filtered[0]["chunk_id"] == "chunk_2"

    db.clear()
    assert db.chunk_count() == 0


def test_tokenize_korean_and_latin() -> None:
    tokens = _tokenize("2099Q9 총매출 12.2% growth!")
    assert "2099q9" in tokens
    assert "총매출" in tokens
    assert "growth" in tokens
    # Empty string case
    assert _tokenize("") == []


# =====================================================================
# 2. Alias Bridge Tests
# =====================================================================


def test_alias_bridge_sync_and_query() -> None:
    db = IndexDB(":memory:")
    synthetic_lexicon = {
        "surfaces": {
            "총매출": ["매출액", "매출", "revenue"],
            "영업이익": ["영익", "op"],
        },
        "slot_hints": {
            "slot_authoritative_total": ["총매출"],
            "slot_authoritative_profit": ["영업이익"],
        },
    }

    synced_count = sync_lexicon_aliases(synthetic_lexicon, db)
    assert synced_count > 0
    assert db.alias_count() > 0

    # Resolve alias
    resolved = resolve_alias("revenue", db)
    assert "총매출" in resolved
    assert "revenue" in resolved

    # Expand alias
    expanded = expand_aliases("총매출", db)
    assert "매출액" in expanded or "매출" in expanded

    # Bridge query expansion
    bridge_tokens = bridge_query("2099Q9 매출액 현황", db)
    assert "매출액" in bridge_tokens
    # canonical or alias should be expanded
    assert "총매출" in bridge_tokens or "매출" in bridge_tokens


def test_alias_bridge_none_db_safety() -> None:
    assert sync_lexicon_aliases({}, None) == 0
    assert resolve_alias("word", None) == ["word"]
    assert expand_aliases("word", None) == ["word"]
    assert bridge_query("test query", None) == ["test", "query"]


# =====================================================================
# 3. Atomic Prose Store Tests
# =====================================================================


def test_atomic_prose_store_ingest_and_query() -> None:
    db = IndexDB(":memory:")
    store = AtomicProseStore(db)

    blocks = [
        {
            "id": "blk_1",
            "type": "text",
            "text": "경영진은 이번 분기 실적에 대해 긍정적인 평가를 내렸습니다. 신제품 출시가 성공적이었습니다.",
            "page": 1,
        },
        {
            "id": "blk_grid",
            "type": "grid",  # Non-text block should be skipped
            "headers": ["a", "b"],
            "rows": [],
        },
        {
            "id": "blk_2",
            "type": "text",
            "text": "다음 분기 전망은 글로벌 시장 여건 개선으로 인해 추가적인 상승이 예상됩니다.",
            "page": 2,
        },
    ]

    ingested = store.ingest(
        blocks,
        source_path="/docs/commentary.pdf",
        source_tag="commentary",
        chunk_size=100,
        chunk_overlap=20,
    )
    assert ingested == 2
    assert store.size == 2

    # Query store
    hits = store.query("신제품 출시", limit=5)
    assert len(hits) >= 1
    assert "신제품" in hits[0]["text"]
    assert hits[0]["anchor"].startswith("prose:")
    assert hits[0]["source_tag"] == "commentary"

    # Convenience wrappers
    assert ingest_prose(blocks, index_db=None) == 0
    assert query_prose("신제품", index_db=None) == []


def test_split_text_sentence_boundary() -> None:
    long_text = "첫 번째 문장입니다. 두 번째 문장도 있습니다. 세 번째 문장이 이어집니다. 마지막 문장입니다."
    chunks = _split_text(long_text, chunk_size=30, overlap=5)
    assert len(chunks) >= 2
    assert all(len(c) > 0 for c in chunks)


# =====================================================================
# 4. Decompose Tests (L3 Open Questions)
# =====================================================================


def test_rule_based_decompose_conjunctions() -> None:
    q1 = "2099Q9 실적은 어떻게 되나요? 그리고 향후 신사업 전망은 어떠한가요?"
    parts1 = _rule_based_decompose(q1, budget_cap=3)
    assert len(parts1) == 2
    assert "2099Q9 실적은 어떻게 되나요" in parts1[0]
    assert "향후 신사업 전망은 어떠한가요" in parts1[1]

    q2 = "해외 매출 추이 및 주요 고객사 현황"
    parts2 = _rule_based_decompose(q2, budget_cap=3)
    assert len(parts2) == 2
    assert "해외 매출 추이" in parts2[0]
    assert "주요 고객사 현황" in parts2[1]

    q3 = "1. 첫번째 과제 분석 2. 두번째 과제 대응전략"
    parts3 = _rule_based_decompose(q3, budget_cap=3)
    assert len(parts3) == 2


def test_decompose_open_question_rule_plan_update() -> None:
    plan = coerce_plan({
        "scenario_id": "seed",
        "objective": "Test open query",
        "outline": [{"id": "sec_root", "title": "Root", "form": "text"}],
        "slots": [],
    })

    compound_query = "이번 분기 실적 요약; 향후 위험 요인 분석"
    updated_plan = decompose_open_question_rule(compound_query, plan, budget_cap=2)

    # Verify slots added
    assert len(updated_plan["slots"]) == 2
    for s in updated_plan["slots"]:
        assert s["kind"] == "unstructured"
        assert s["required"] is False
        assert s["id"].startswith("slot_decomposed_")

    # Verify outline updated
    assert len(updated_plan["outline"]) == 3
    # Verify gaps flagged
    assert any("decomposed:" in gap for gap in updated_plan.get("gaps", []))


# =====================================================================
# 5. Retrieval & Narrative Slots Tests
# =====================================================================


def test_search_prose_hits() -> None:
    db = IndexDB(":memory:")
    db.add_prose_chunk(
        chunk_id="chk_narrative_1",
        text="사업보고서에 따르면 연구개발비 투자가 15% 증가했습니다.",
        source_path="/docs/report.pdf",
        source_tag="r_and_d",
    )

    hits = search_prose_hits("연구개발비", index_db=db, limit=3)
    assert len(hits) == 1
    assert hits[0]["chunk_id"] == "chk_narrative_1"

    # None db safety
    assert search_prose_hits("query", index_db=None) == []


def test_fill_narrative_slots_preserves_structured_and_confirmed() -> None:
    db = IndexDB(":memory:")
    db.add_prose_chunk(
        chunk_id="chunk_rnd",
        text="당 분기 R&D 투자 확대 전략이 공식 발표되었습니다.",
        source_path="/docs/rnd.pdf",
        source_tag="press",
    )

    slots = [
        coerce_slot({
            "id": "slot_revenue",
            "kind": "structured",  # Must NOT be touched!
            "name": "총매출",
            "required": True,
        }),
        coerce_slot({
            "id": "slot_already_confirmed",
            "kind": "unstructured",
            "name": "기존 코멘트",
            "required": False,
        }),
        coerce_slot({
            "id": "slot_narrative_target",
            "kind": "unstructured",
            "name": "투자 전략",
            "synonyms": ["R&D"],
            "required": False,
        }),
    ]

    accepted = {
        "slot_already_confirmed": [
            coerce_datum({
                "slot_id": "slot_already_confirmed",
                "value": "확인된 내용",
                "confidence": "confirmed",
            })
        ]
    }

    new_datums = fill_narrative_slots(
        slots,
        accepted,
        query="투자 전략",
        index_db=db,
        limit_per_slot=2,
    )

    # L1 structured slot MUST NOT be filled
    assert "slot_revenue" not in new_datums

    # Already confirmed slot MUST NOT be touched
    assert "slot_already_confirmed" not in new_datums

    # Unstructured unconfirmed slot should be filled
    assert "slot_narrative_target" in new_datums
    narrative_results = new_datums["slot_narrative_target"]
    assert len(narrative_results) >= 1
    assert narrative_results[0]["confidence"] == "unclear"
    assert narrative_results[0]["reason"] == "l2_prose_retrieval"
    assert "R&D" in narrative_results[0]["text"]
