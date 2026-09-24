"""Pipeline YAML loader — §19.3 shape contract.

Loads pipeline.yaml, applies params gating, validates field names.
The pipeline is the domain SSOT: outline, slots, phases, derive, scenarios.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml

from doc_insight_agent.schema import (
    Method,
    Section,
    Slot,
    coerce_method,
    coerce_section,
    coerce_slot,
)


def load_pipeline(path: str | Path) -> dict[str, Any]:
    """Load and validate a pipeline YAML file per §19.3 contract.

    Returns the pipeline dict with coerced outline/slots/methods.
    """
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Pipeline YAML must be a mapping, got {type(raw).__name__}")

    # Coerce nested types
    if "outline" in raw and isinstance(raw["outline"], list):
        raw["outline"] = [coerce_section(s) for s in raw["outline"]]
    if "slots" in raw and isinstance(raw["slots"], list):
        raw["slots"] = [coerce_slot(s) for s in raw["slots"]]
    if "methods" in raw and isinstance(raw["methods"], list):
        raw["methods"] = [coerce_method(m) for m in raw["methods"]]
    if "phases" not in raw:
        raw["phases"] = []
    if "scenarios" not in raw:
        raw["scenarios"] = []
    if "derive" not in raw:
        raw["derive"] = []
    if "golden_cells" not in raw:
        raw["golden_cells"] = {}
    if "params_hint" not in raw:
        raw["params_hint"] = {}
    if "quality" not in raw:
        raw["quality"] = {"min_cell_rate": 1.0}

    return raw


def get_scenario(pipeline: dict[str, Any], scenario_id: str) -> dict[str, Any] | None:
    """Find scenario by id."""
    for s in pipeline.get("scenarios", []):
        if s.get("id") == scenario_id:
            return s
    return None


def apply_pipeline_params(
    pipeline: dict[str, Any], params: dict[str, Any]
) -> dict[str, Any]:
    """Deep-copy pipeline and substitute params_hint values.

    Returns a new pipeline dict — original is not mutated.
    """
    p = copy.deepcopy(pipeline)

    # Merge params into params_hint
    if params:
        p.setdefault("params_hint", {}).update(params)

    return p


def apply_question_gating(
    pipeline: dict[str, Any], params: dict[str, Any]
) -> dict[str, Any]:
    """Shrink/expand outline based on scenario match + params.

    §16.2: scenario match → outline_ids lock.
    §4.3: apply_question_gating shrinks/expands outline.

    Modifies pipeline in-place and returns it.
    """
    scenario_id = params.get("scenario_id")
    if not scenario_id:
        return pipeline

    scenario = get_scenario(pipeline, scenario_id)
    if not scenario:
        return pipeline

    # Lock outline to scenario's outline_ids
    outline_ids = scenario.get("outline_ids", [])
    if outline_ids:
        outline_set = set(outline_ids)
        pipeline["outline"] = [
            sec for sec in pipeline.get("outline", [])
            if sec.get("id") in outline_set
        ]
        # Reorder to match scenario's outline_ids order
        id_to_sec = {sec["id"]: sec for sec in pipeline["outline"]}
        pipeline["outline"] = [
            id_to_sec[oid] for oid in outline_ids if oid in id_to_sec
        ]

    # Merge scenario params into pipeline params_hint
    scenario_params = scenario.get("params", {})
    if scenario_params:
        pipeline.setdefault("params_hint", {}).update(scenario_params)

    # Gate slots: if phase not in required phases, mark non-required
    # (Phase filtering based on materialization_phase)
    mat_phase = params.get("materialization_phase")
    if mat_phase == "preview":
        # In preview mode, authoritative phase slots become non-required
        for slot in pipeline.get("slots", []):
            if slot.get("phase_id") == "authoritative":
                slot["required"] = False

    return pipeline


def get_outline_ids(pipeline: dict[str, Any]) -> list[str]:
    """Return ordered list of outline section IDs."""
    return [sec.get("id", "") for sec in pipeline.get("outline", [])]


def get_slots_for_section(
    pipeline: dict[str, Any], section_id: str
) -> list[Slot]:
    """Return slots assigned to a given section."""
    return [
        s for s in pipeline.get("slots", [])
        if s.get("section_id") == section_id
    ]


def get_derive_steps(pipeline: dict[str, Any]) -> list[dict[str, Any]]:
    """Return derive steps from pipeline."""
    return pipeline.get("derive", [])


def get_methods(pipeline: dict[str, Any]) -> list[Method]:
    """Return methods from pipeline."""
    return pipeline.get("methods", [])


def get_phases(pipeline: dict[str, Any]) -> list[dict[str, Any]]:
    """Return phases in pipeline order."""
    return pipeline.get("phases", [])
