"""§18.3 invariant tests — T1, T3, T4 for Phase A.

T1: no_embedding_l1_structured — structured slot code path has 0 embedding search calls
T3: derive_no_llm — derive phase has 0 LLM client calls
T4: check_no_llm — check/scorecard has 0 LLM calls
"""

import ast
import inspect
import pytest


class TestT1NoEmbeddingL1Structured:
    """T1: structured slot filling must NOT use embedding/index search."""

    def test_extract_no_embedding_import(self):
        """extract.py must not import from index or embedding modules."""
        import doc_insight_agent.extract as mod
        source = inspect.getsource(mod)
        # Must not import index_tool or embedding
        assert "doc_index_tool" not in source
        assert "embedding" not in source.lower()
        assert "vector_search" not in source.lower()
        assert "search_prose_hits" not in source

    def test_lookup_no_embedding_for_structured(self):
        """lookup.py must not use embedding for structured slots."""
        import doc_insight_agent.lookup as mod
        source = inspect.getsource(mod)
        assert "doc_index_tool" not in source
        assert "embedding" not in source.lower()
        assert "search_prose_hits" not in source

    def test_parse_gate_no_embedding(self):
        """parse_gate routes structured to grid only, no embedding."""
        import doc_insight_agent.parse_gate as mod
        source = inspect.getsource(mod)
        assert "embedding" not in source.lower()
        assert "index" not in source.lower()


class TestT3DeriveNoLLM:
    """T3: derive phase must have ZERO LLM client calls."""

    def test_derive_no_llm_calls(self):
        """derive.py source must not reference LLM/OpenAI."""
        import doc_insight_agent.derive as mod
        source = inspect.getsource(mod)
        assert "LLMClient" not in source
        assert "openai" not in source.lower()
        assert "llm_client" not in source
        assert "chat(" not in source

    def test_derive_compute_no_mock_llm(self):
        """compute_derived must work without any LLM mock."""
        from doc_insight_agent.derive import compute_derived
        from doc_insight_agent.schema import coerce_datum, coerce_method, coerce_slot

        methods = [coerce_method({"id": "m1", "kind": "compute", "op": "sum", "args": {}})]
        slots = [coerce_slot({
            "id": "s_derived", "kind": "derived", "name": "Total",
            "method_id": "m1", "inputs": ["s_a", "s_b"],
        })]
        accepted = {
            "s_a": [coerce_datum({"slot_id": "s_a", "value": 10})],
            "s_b": [coerce_datum({"slot_id": "s_b", "value": 20})],
        }
        derived, warnings = compute_derived([], methods, accepted, slots)
        assert derived[0]["value"] == 30
        assert len(warnings) == 0


class TestT4CheckNoLLM:
    """T4: check/scorecard must have ZERO LLM calls."""

    def test_scorecard_no_llm_calls(self):
        """scorecard.py source must not reference LLM/OpenAI."""
        import doc_insight_agent.scorecard as mod
        source = inspect.getsource(mod)
        assert "LLMClient" not in source
        assert "openai" not in source.lower()
        assert "llm_client" not in source
        assert "chat(" not in source

    def test_scorecard_runs_without_llm(self):
        """slot_scorecard must produce result without any LLM involvement."""
        from doc_insight_agent.scorecard import slot_scorecard
        from doc_insight_agent.schema import coerce_datum, coerce_slot

        plan = {
            "slots": [coerce_slot({
                "id": "s1", "kind": "structured", "name": "M",
                "required": True, "phase_id": "p1",
            })],
            "outline": [],
        }
        accepted = {"s1": [coerce_datum({"slot_id": "s1", "value": 42, "anchor": "g1"})]}
        pipeline = {"phases": [{"id": "p1", "required": True}], "quality": {"min_cell_rate": 1.0}}

        sc = slot_scorecard(plan, accepted, [], pipeline)
        assert sc["summary"]["quality_pass"] is True
