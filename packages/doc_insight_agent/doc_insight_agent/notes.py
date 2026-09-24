"""Notes — scenario fact hint seeds (§2.4 plan step 9).

DIA_NOTES=1 enables pre-seeded scenario notes from batch ingest.
These are NOT golden fixtures — just lookup accelerators.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_scenario_notes(
    pipeline: dict[str, Any],
    params: dict[str, Any],
    accepted_datums: dict[str, list[dict]] | None = None,
) -> dict[str, Any]:
    """Build scenario-specific notes from pipeline + extracted data.

    Notes are keyed by scenario_id and contain slot value hints.
    These accelerate lookup but are NOT authoritative — gates still apply.
    """
    notes: dict[str, Any] = {}

    for scenario in pipeline.get("scenarios", []):
        sid = scenario.get("id", "")
        outline_ids = scenario.get("outline_ids", [])

        scenario_notes: dict[str, Any] = {
            "scenario_id": sid,
            "outline_ids": outline_ids,
            "slot_hints": {},
        }

        # Seed from accepted datums if available
        if accepted_datums:
            for slot_id, datums in accepted_datums.items():
                if datums:
                    scenario_notes["slot_hints"][slot_id] = {
                        "value": datums[0].get("value"),
                        "source": datums[0].get("source_path"),
                        "confidence": datums[0].get("confidence"),
                    }

        notes[sid] = scenario_notes

    return notes


def save_notes(notes: dict[str, Any], path: str | Path) -> None:
    """Persist notes to JSON."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(
        json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_notes(path: str | Path) -> dict[str, Any]:
    """Load notes from JSON. Returns empty dict if file missing."""
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def merge_notes_into_plan(
    plan: dict[str, Any],
    notes: dict[str, Any],
    scenario_id: str,
) -> dict[str, Any]:
    """Merge scenario notes hints into plan slots.

    Only merges if slot is still 'empty' — does not override extracted data.
    """
    scenario_notes = notes.get(scenario_id, {})
    slot_hints = scenario_notes.get("slot_hints", {})

    for slot in plan.get("slots", []):
        sid = slot.get("id", "")
        if sid in slot_hints and slot.get("status") == "empty":
            slot.setdefault("notes", []).append(
                f"hint: {slot_hints[sid].get('value')} (from notes)"
            )

    return plan
