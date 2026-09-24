"""Test pipeline YAML loading, params apply, question gating."""

import pytest
from doc_insight_agent.pipeline import (
    load_pipeline,
    apply_pipeline_params,
    apply_question_gating,
    get_scenario,
    get_outline_ids,
)


class TestLoadPipeline:
    def test_loads_valid_yaml(self, minimal_pipeline_yaml):
        p = load_pipeline(minimal_pipeline_yaml)
        assert "scenarios" in p
        assert "outline" in p
        assert "slots" in p
        assert len(p["scenarios"]) == 2
        assert len(p["outline"]) == 4

    def test_coerces_slots(self, minimal_pipeline_yaml):
        p = load_pipeline(minimal_pipeline_yaml)
        slot = p["slots"][0]
        assert slot["id"] == "slot_authoritative_total"
        assert slot["kind"] == "structured"
        assert slot["status"] == "empty"  # coerce default

    def test_defaults_filled(self, minimal_pipeline_yaml):
        p = load_pipeline(minimal_pipeline_yaml)
        assert "phases" in p
        assert "golden_cells" in p
        assert "quality" in p


class TestApplyParams:
    def test_does_not_mutate_original(self, minimal_pipeline_yaml):
        original = load_pipeline(minimal_pipeline_yaml)
        copy = apply_pipeline_params(original, {"time_scope": "2099Q8"})
        assert copy["params_hint"]["time_scope"] == "2099Q8"
        assert original["params_hint"]["time_scope"] == "2099Q9"


class TestQuestionGating:
    def test_scenario_locks_outline(self, minimal_pipeline_yaml):
        p = load_pipeline(minimal_pipeline_yaml)
        p = apply_question_gating(p, {"scenario_id": "scenario_post_summary"})
        outline_ids = get_outline_ids(p)
        assert outline_ids == ["sec_conclusion", "sec_authoritative", "sec_authoritative_bridge"]

    def test_preview_gates_authoritative(self, minimal_pipeline_yaml):
        p = load_pipeline(minimal_pipeline_yaml)
        p = apply_question_gating(p, {
            "scenario_id": "scenario_pre_release_estimate",
            "materialization_phase": "preview",
        })
        # Authoritative slots should be non-required in preview
        for slot in p["slots"]:
            if slot.get("phase_id") == "authoritative":
                assert slot["required"] is False

    def test_no_scenario_no_change(self, minimal_pipeline_yaml):
        p = load_pipeline(minimal_pipeline_yaml)
        before_ids = get_outline_ids(p)
        p = apply_question_gating(p, {})
        after_ids = get_outline_ids(p)
        assert before_ids == after_ids
