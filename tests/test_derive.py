"""Test §19.4 derive OPS — all operations, div-by-zero, no LLM spy (T3)."""

from unittest.mock import patch, MagicMock

import pytest

from doc_insight_agent.derive import OPS, compute_derived
from doc_insight_agent.schema import coerce_datum, coerce_method, coerce_slot


class TestOPSRegistry:
    """Test all §19.4 operations."""

    def test_sum(self):
        assert OPS["sum"]([1, 2, 3], {}) == 6

    def test_mean(self):
        assert OPS["mean"]([2, 4, 6], {}) == 4.0

    def test_median(self):
        assert OPS["median"]([1, 3, 5], {}) == 3

    def test_trimmed_mean(self):
        result = OPS["trimmed_mean"]([1, 2, 3, 4, 100], {"trim": 1})
        assert result == 3.0  # trim top/bottom 1

    def test_diff(self):
        assert OPS["diff"]([10, 3], {}) == 7

    def test_ratio(self):
        assert OPS["ratio"]([50, 200], {}) == 25.0  # default scale=100
        assert OPS["ratio"]([50, 200], {"scale": 1}) == 0.25

    def test_yoy(self):
        result = OPS["yoy"]([120, 100], {})
        assert result == pytest.approx(20.0)

    def test_qoq_pct(self):
        result = OPS["qoq_pct"]([110, 100], {})
        assert result == pytest.approx(10.0)

    def test_qoq_delta(self):
        assert OPS["qoq_delta"]([110, 100], {}) == 10

    def test_scale(self):
        assert OPS["scale"]([50], {"factor": 2}) == 100

    def test_allocate_by_share(self):
        result = OPS["allocate_by_share"]([1000, 30], {"scale": 100})
        assert result == 300.0

    def test_allocate_by_share_ratio_scale(self):
        result = OPS["allocate_by_share"]([1000, 0.3], {"scale": 1})
        assert result == pytest.approx(300.0)


class TestOPSEdgeCases:
    """Division by zero, empty inputs."""

    def test_ratio_div_zero(self):
        assert OPS["ratio"]([10, 0], {}) is None

    def test_yoy_div_zero(self):
        assert OPS["yoy"]([10, 0], {}) is None

    def test_qoq_pct_div_zero(self):
        assert OPS["qoq_pct"]([10, 0], {}) is None

    def test_sum_empty(self):
        assert OPS["sum"]([], {}) is None

    def test_mean_empty(self):
        assert OPS["mean"]([], {}) is None

    def test_diff_single(self):
        assert OPS["diff"]([5], {}) is None

    def test_allocate_zero_scale(self):
        assert OPS["allocate_by_share"]([100, 30], {"scale": 0}) is None

    def test_scale_empty(self):
        assert OPS["scale"]([], {"factor": 2}) is None


class TestComputeDerived:
    def test_basic_derivation(self):
        methods = [coerce_method({"id": "m_qoq", "kind": "compute", "op": "qoq_pct", "args": {}})]
        slots = [
            coerce_slot({"id": "slot_cur", "kind": "structured", "name": "Current"}),
            coerce_slot({"id": "slot_base", "kind": "structured", "name": "Base"}),
            coerce_slot({
                "id": "slot_qoq",
                "kind": "derived",
                "name": "QoQ",
                "method_id": "m_qoq",
                "inputs": ["slot_cur", "slot_base"],
            }),
        ]
        accepted = {
            "slot_cur": [coerce_datum({"slot_id": "slot_cur", "value": 110})],
            "slot_base": [coerce_datum({"slot_id": "slot_base", "value": 100})],
        }
        derived, warnings = compute_derived([], methods, accepted, slots)
        assert len(derived) == 1
        assert derived[0]["value"] == pytest.approx(10.0)
        assert derived[0]["confidence"] == "confirmed"
        assert len(warnings) == 0

    def test_missing_input_skips(self):
        methods = [coerce_method({"id": "m_diff", "kind": "compute", "op": "diff", "args": {}})]
        slots = [
            coerce_slot({
                "id": "slot_result",
                "kind": "derived",
                "name": "Result",
                "method_id": "m_diff",
                "inputs": ["slot_a", "slot_b"],
            }),
        ]
        derived, warnings = compute_derived([], methods, {}, slots)
        assert len(derived) == 0
        assert len(warnings) == 1
        assert "missing_input" in warnings[0]["reason"]


class TestDeriveNoLLM:
    """§18.3 T3: derive phase must have ZERO LLM client calls."""

    def test_no_llm_import_in_derive(self):
        """Verify derive module does not import or call LLM client."""
        import doc_insight_agent.derive as derive_mod
        source = open(derive_mod.__file__).read()
        assert "llm_client" not in source.lower()
        assert "LLMClient" not in source
        assert "openai" not in source.lower()
