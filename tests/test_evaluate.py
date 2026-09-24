"""Test evaluate gates and §19.7 reason codes."""

import pytest

from doc_insight_agent.evaluate import (
    ALL_REASON_CODES,
    REASON_COLLECT_TAG_MISS,
    REASON_ENTITY_MISMATCH,
    REASON_NO_ANCHOR,
    REASON_PERIOD_MISMATCH,
    REASON_UNIT_MISMATCH,
    REASON_CONFLICT_LOWER_PRIORITY,
    datum_gate,
    evaluate_datums,
)
from doc_insight_agent.schema import coerce_datum, coerce_slot


class TestReasonCodes:
    def test_all_codes_are_strings(self):
        for code in ALL_REASON_CODES:
            assert isinstance(code, str)

    def test_stable_codes(self):
        """§19.7: reason codes are stable strings — verify known set."""
        expected = {
            "unit_mismatch", "period_mismatch", "source_period_mismatch",
            "collect_tag_miss", "entity_mismatch", "conflict_lower_priority",
            "no_anchor", "structured_store_miss",
        }
        assert set(ALL_REASON_CODES) == expected


class TestDatumGate:
    def test_pass_basic(self):
        datum = coerce_datum({"slot_id": "s1", "value": 100, "unit": "억원", "period": "2099Q9"})
        slot = coerce_slot({"id": "s1", "kind": "structured", "name": "X", "unit": "억원", "period": "2099Q9"})
        ok, reason = datum_gate(datum, slot)
        assert ok is True
        assert reason is None

    def test_unit_mismatch(self):
        datum = coerce_datum({"slot_id": "s1", "value": 100, "unit": "%"})
        slot = coerce_slot({"id": "s1", "kind": "structured", "name": "X", "unit": "억원"})
        ok, reason = datum_gate(datum, slot)
        assert ok is False
        assert reason == REASON_UNIT_MISMATCH

    def test_period_mismatch(self):
        datum = coerce_datum({"slot_id": "s1", "value": 100, "period": "2099Q8"})
        slot = coerce_slot({"id": "s1", "kind": "structured", "name": "X", "period": "2099Q9"})
        ok, reason = datum_gate(datum, slot)
        assert ok is False
        assert reason == REASON_PERIOD_MISMATCH

    def test_collect_tag_miss(self):
        datum = coerce_datum({"slot_id": "s1", "value": 100, "source_tag": "narrative_only"})
        slot = coerce_slot({
            "id": "s1", "kind": "structured", "name": "X",
            "collect_tags": ["authoritative_structured"],
        })
        ok, reason = datum_gate(datum, slot)
        assert ok is False
        assert reason == REASON_COLLECT_TAG_MISS

    def test_entity_mismatch(self):
        datum = coerce_datum({"slot_id": "s1", "value": 100, "entity": "PeerA"})
        slot = coerce_slot({"id": "s1", "kind": "structured", "name": "X", "entity": "DemoCorp"})
        ok, reason = datum_gate(datum, slot)
        assert ok is False
        assert reason == REASON_ENTITY_MISMATCH

    def test_anchor_required(self):
        datum = coerce_datum({"slot_id": "s1", "value": 100})
        slot = coerce_slot({"id": "s1", "kind": "structured", "name": "X"})
        ok, reason = datum_gate(datum, slot, required_anchor=True)
        assert ok is False
        assert reason == REASON_NO_ANCHOR

    def test_anchor_present(self):
        datum = coerce_datum({"slot_id": "s1", "value": 100, "anchor": "grid:g1"})
        slot = coerce_slot({"id": "s1", "kind": "structured", "name": "X"})
        ok, reason = datum_gate(datum, slot, required_anchor=True)
        assert ok is True

    def test_conflict_lower_priority(self):
        existing = coerce_datum({"slot_id": "s1", "value": 100, "source_tag": "authoritative_structured"})
        new = coerce_datum({"slot_id": "s1", "value": 99, "source_tag": "third_party_preview"})
        slot = coerce_slot({
            "id": "s1", "kind": "structured", "name": "X",
            "source_priority": ["authoritative_structured", "third_party_preview"],
        })
        ok, reason = datum_gate(new, slot, existing_datums=[existing])
        assert ok is False
        assert reason == REASON_CONFLICT_LOWER_PRIORITY


class TestEvaluateDatums:
    def test_batch_evaluate(self):
        slot = coerce_slot({
            "id": "s1", "kind": "structured", "name": "X", "unit": "억원",
        })
        datums = [
            coerce_datum({"slot_id": "s1", "value": 100, "unit": "억원"}),
            coerce_datum({"slot_id": "s1", "value": 200, "unit": "%"}),  # mismatch
        ]
        accepted, rejected = evaluate_datums(datums, slot)
        assert len(accepted) == 1
        assert len(rejected) == 1
        assert rejected[0][1] == REASON_UNIT_MISMATCH
