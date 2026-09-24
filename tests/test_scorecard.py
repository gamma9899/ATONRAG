"""Test §19.5 scorecard shape and no-LLM contract (T4)."""

import pytest

from doc_insight_agent.schema import coerce_datum, coerce_slot
from doc_insight_agent.scorecard import slot_scorecard


@pytest.fixture
def basic_plan_and_data():
    """Create a basic plan with slots and accepted datums."""
    plan = {
        "question": "Test?",
        "slots": [
            coerce_slot({
                "id": "slot_a",
                "kind": "structured",
                "name": "Metric A",
                "required": True,
                "phase_id": "authoritative",
                "min_samples": 1,
            }),
            coerce_slot({
                "id": "slot_b",
                "kind": "structured",
                "name": "Metric B",
                "required": True,
                "phase_id": "authoritative",
                "min_samples": 1,
            }),
            coerce_slot({
                "id": "slot_c",
                "kind": "unstructured",
                "name": "Commentary",
                "required": False,
            }),
        ],
        "outline": [],
    }

    accepted = {
        "slot_a": [coerce_datum({
            "slot_id": "slot_a",
            "value": 100,
            "anchor": "grid:g1",
            "source_path": "/test/file.pdf",
            "confidence": "confirmed",
        })],
        "slot_b": [coerce_datum({
            "slot_id": "slot_b",
            "value": 200,
            "anchor": "grid:g1",
            "source_path": "/test/file.pdf",
            "confidence": "confirmed",
        })],
    }

    pipeline = {
        "phases": [{"id": "authoritative", "required": True}],
        "quality": {"min_cell_rate": 1.0},
    }

    return plan, accepted, pipeline


class TestScorecardShape:
    """Verify §19.5 shape exactly."""

    def test_has_required_fields(self, basic_plan_and_data):
        plan, accepted, pipeline = basic_plan_and_data
        sc = slot_scorecard(plan, accepted, [], pipeline)

        assert "summary" in sc
        assert "rows" in sc
        assert "stop_reason" in sc

    def test_summary_fields(self, basic_plan_and_data):
        plan, accepted, pipeline = basic_plan_and_data
        sc = slot_scorecard(plan, accepted, [], pipeline)
        s = sc["summary"]

        assert "quality_pass" in s
        assert "required_total" in s
        assert "required_confirmed" in s
        assert "required_rate" in s
        assert "anchor_rate" in s
        assert "phase_pass" in s
        assert "consistency_pass" in s
        assert "cell_rate" in s
        assert "period_errors" in s

    def test_quality_pass_when_all_required_confirmed(self, basic_plan_and_data):
        plan, accepted, pipeline = basic_plan_and_data
        sc = slot_scorecard(plan, accepted, [], pipeline)
        assert sc["summary"]["quality_pass"] is True
        assert sc["summary"]["required_rate"] == 1.0
        assert sc["stop_reason"] == "quality_pass"

    def test_quality_fail_when_missing(self, basic_plan_and_data):
        plan, _, pipeline = basic_plan_and_data
        sc = slot_scorecard(plan, {}, [], pipeline)  # No accepted datums
        assert sc["summary"]["quality_pass"] is False
        assert sc["summary"]["required_confirmed"] == 0

    def test_row_fields(self, basic_plan_and_data):
        plan, accepted, pipeline = basic_plan_and_data
        sc = slot_scorecard(plan, accepted, [], pipeline)
        row = sc["rows"][0]

        assert "slot_id" in row
        assert "name" in row
        assert "kind" in row
        assert "required" in row
        assert "status" in row
        assert "n_datums" in row
        assert "min_samples" in row
        assert "sources" in row


class TestScorecardNoLLM:
    """§18.3 T4: scorecard must have ZERO LLM calls."""

    def test_no_llm_import_in_scorecard(self):
        import doc_insight_agent.scorecard as sc_mod
        source = open(sc_mod.__file__).read()
        assert "llm_client" not in source.lower()
        assert "LLMClient" not in source
        assert "openai" not in source.lower()
