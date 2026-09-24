"""Phase A gate test — the critical tests that must pass.

1. Grid slot 1 confirmed (test_grid_slot_confirmed)
2. DIA_USE_LLM=0 smoke plan (test_smoke_plan_no_llm)
"""

import os
import pytest
from pathlib import Path

from doc_insight_agent.config import Config, Budget
from doc_insight_agent.extract import extract_from_blocks
from doc_insight_agent.evaluate import evaluate_datums
from doc_insight_agent.plan import seed_plan_from_pipeline
from doc_insight_agent.pipeline import load_pipeline, apply_pipeline_params, apply_question_gating
from doc_insight_agent.schema import coerce_slot


class TestGridSlotConfirmed:
    """Gate: 1 synthetic grid fixture → plan → extract → gate → slot confirmed."""

    def test_grid_slot_confirmed(self, minimal_pipeline_yaml, synthetic_grid_blocks):
        """Core Phase A gate: structured slot reaches 'confirmed' via grid extract."""
        pipeline = load_pipeline(minimal_pipeline_yaml)
        pipeline = apply_pipeline_params(pipeline, {"time_scope": "2099Q9"})
        pipeline = apply_question_gating(pipeline, {"scenario_id": "scenario_post_summary"})

        plan = seed_plan_from_pipeline(pipeline, "2099Q9 전체 실적 요약", {"time_scope": "2099Q9"})

        # Extract from synthetic grid
        grid_blocks = [b for b in synthetic_grid_blocks if b.get("type") == "grid"]
        assert len(grid_blocks) > 0, "Must have grid blocks"

        # Get structured slots
        structured_slots = [s for s in plan["slots"] if s["kind"] == "structured"]
        assert len(structured_slots) > 0, "Must have structured slots"

        # Extract
        datums = extract_from_blocks(
            grid_blocks,
            structured_slots,
            source_path="/test/authoritative_report.pdf",
            source_tag="authoritative_structured",
        )

        assert len(datums) > 0, "Must extract at least one datum from grid"

        # Gate
        slot = structured_slots[0]
        accepted, rejected = evaluate_datums(datums, slot)

        # At least one datum must pass gate
        assert len(accepted) > 0, (
            f"At least one datum must be accepted for slot '{slot['id']}'. "
            f"Rejected reasons: {[r[1] for r in rejected]}"
        )

        # Verify datum has expected properties
        d = accepted[0]
        assert d["confidence"] == "confirmed"
        assert d["anchor"] is not None


class TestSmokePlanNoLLM:
    """Gate: DIA_USE_LLM=0 → plan without error."""

    def test_smoke_plan_no_llm(self, env_no_llm, minimal_pipeline_yaml):
        """Seed plan must work without any LLM calls."""
        config = Config.from_env()
        assert config.use_llm is False

        pipeline = load_pipeline(minimal_pipeline_yaml)
        pipeline = apply_pipeline_params(pipeline, {"time_scope": "2099Q9"})

        plan = seed_plan_from_pipeline(pipeline, "Test query", {"time_scope": "2099Q9"})

        assert plan["question"] == "Test query"
        assert len(plan["slots"]) > 0
        assert len(plan["outline"]) > 0
        assert plan["confidence"] == "draft"  # seed is always draft

    def test_smoke_plan_with_scenario(self, env_no_llm, minimal_pipeline_yaml):
        """Seed plan with scenario gating works without LLM."""
        pipeline = load_pipeline(minimal_pipeline_yaml)
        pipeline = apply_pipeline_params(pipeline, {"time_scope": "2099Q9"})
        pipeline = apply_question_gating(pipeline, {"scenario_id": "scenario_post_summary"})

        plan = seed_plan_from_pipeline(
            pipeline, "2099Q9 실적 요약", {"time_scope": "2099Q9"}
        )

        # Outline should be gated to scenario's outline_ids
        outline_ids = [s["id"] for s in plan["outline"]]
        assert "sec_conclusion" in outline_ids
        assert "sec_authoritative" in outline_ids
