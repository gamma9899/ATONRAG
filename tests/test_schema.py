"""Test §19.1 schema contracts — TypedDict shapes and coerce rules."""

import pytest

from doc_insight_agent.schema import (
    Datum,
    FileState,
    InsightPlan,
    Method,
    Section,
    Slot,
    coerce_datum,
    coerce_file_state,
    coerce_method,
    coerce_plan,
    coerce_section,
    coerce_slot,
)


class TestCoerceSection:
    def test_minimal(self):
        result = coerce_section({"id": "s1", "title": "Test"})
        assert result["id"] == "s1"
        assert result["title"] == "Test"
        assert result["form"] == "text"  # default

    def test_unknown_keys_dropped(self):
        result = coerce_section({"id": "s1", "title": "T", "bogus_field": 42})
        assert "bogus_field" not in result

    def test_empty_fills_defaults(self):
        result = coerce_section({})
        assert result["id"] == ""
        assert result["title"] == ""
        assert result["form"] == "text"


class TestCoerceSlot:
    def test_minimal(self):
        result = coerce_slot({"id": "slot_1", "kind": "structured", "name": "Revenue"})
        assert result["id"] == "slot_1"
        assert result["kind"] == "structured"
        assert result["status"] == "empty"
        assert result["min_samples"] == 1
        assert result["collect_tags"] == []
        assert result["fixed"] is False
        assert result["in_table"] is True

    def test_unknown_keys_dropped(self):
        result = coerce_slot({"id": "s", "kind": "derived", "name": "X", "alien": True})
        assert "alien" not in result

    def test_mutable_defaults_independent(self):
        r1 = coerce_slot({})
        r2 = coerce_slot({})
        r1["collect_tags"].append("foo")
        assert "foo" not in r2["collect_tags"]


class TestCoerceDatum:
    def test_full(self):
        result = coerce_datum({
            "slot_id": "s1",
            "value": 123.45,
            "unit": "억원",
            "confidence": "confirmed",
            "source_path": "/test/file.pdf",
        })
        assert result["slot_id"] == "s1"
        assert result["value"] == 123.45
        assert result["confidence"] == "confirmed"
        assert result["unit_normalized"] is False  # default
        assert result["anchor"] is None

    def test_empty_fills_defaults(self):
        result = coerce_datum({})
        assert result["slot_id"] == ""
        assert result["value"] is None
        assert result["confidence"] == "unclear"


class TestCoerceMethod:
    def test_compute(self):
        result = coerce_method({"id": "m1", "kind": "compute", "op": "sum", "args": {"trim": 1}})
        assert result["op"] == "sum"
        assert result["args"] == {"trim": 1}


class TestCoerceFileState:
    def test_defaults(self):
        result = coerce_file_state({"path": "/some/file.pdf"})
        assert result["path"] == "/some/file.pdf"
        assert result["passes"] == 0
        assert result["exhausted"] is False
        assert result["tags"] == []


class TestCoercePlan:
    def test_nested_coerce(self):
        """Verify plan coerce recursively coerces outline/slots/methods."""
        raw = {
            "question": "Test?",
            "outline": [{"id": "s1", "title": "T1", "extra": True}],
            "slots": [{"id": "sl1", "kind": "structured", "name": "N", "alien": 1}],
            "methods": [{"id": "m1", "bogus": True}],
        }
        result = coerce_plan(raw)
        assert result["question"] == "Test?"
        assert "extra" not in result["outline"][0]
        assert "alien" not in result["slots"][0]
        assert "bogus" not in result["methods"][0]
        assert result["confidence"] == "draft"
        assert result["rounds"] == 0
