"""Lookup — single-pass pipeline-phase-ordered extract (§2.4 extract, lookup path).

Prod recommended path: DIA_LOOKUP=1.
"""

from __future__ import annotations

import logging
from typing import Any

from doc_insight_agent.config import Budget, Config
from doc_insight_agent.evaluate import evaluate_datums
from doc_insight_agent.extract import extract_from_blocks
from doc_insight_agent.schema import Datum, FileState, InsightPlan, Slot

logger = logging.getLogger(__name__)


def run_lookup(
    plan: InsightPlan,
    files: list[FileState],
    blocks_by_file: dict[str, list[dict[str, Any]]],
    config: Config,
    budget: Budget,
) -> dict[str, Any]:
    """Single-pass lookup extraction — pipeline phase order.

    §2.4 extract (lookup path):
    1. Iterate phases in pipeline order
    2. For each phase, extract from matching files
    3. Gate each datum
    4. No re-visit — single pass

    Returns:
        {accepted: {slot_id: [Datum]}, rejected: [(Datum, reason)], warnings: [str]}
    """
    accepted: dict[str, list[Datum]] = {}
    rejected: list[tuple[Datum, str]] = []
    warnings: list[str] = []

    slots = plan.get("slots", [])
    slot_map = {s["id"]: s for s in slots}

    # Group slots by phase
    phase_slots: dict[str, list[Slot]] = {}
    for slot in slots:
        if slot.get("kind") == "derived":
            continue
        phase = slot.get("phase_id", "default")
        phase_slots.setdefault(phase, []).append(slot)

    # Iterate files once, extract for all slots
    for fstate in files:
        file_path = fstate.get("path", "")
        file_tags = fstate.get("tags", [])
        file_blocks = blocks_by_file.get(file_path, [])

        if not file_blocks:
            continue

        for phase_id, slots_in_phase in phase_slots.items():
            # Filter slots relevant to this file's tags
            relevant_slots = [
                s for s in slots_in_phase
                if not s.get("collect_tags") or
                any(t in file_tags for t in s["collect_tags"])
            ]

            if not relevant_slots:
                continue

            # Extract
            raw_datums = extract_from_blocks(
                file_blocks,
                relevant_slots,
                source_path=file_path,
                source_tag=file_tags[0] if file_tags else None,
            )

            # Gate each datum
            for d in raw_datums:
                slot = slot_map.get(d.get("slot_id", ""))
                if not slot:
                    continue

                acc, rej = evaluate_datums(
                    [d], slot,
                    required_anchor=(slot.get("kind") == "structured"),
                )
                for a in acc:
                    accepted.setdefault(a["slot_id"], []).append(a)
                for r, reason in rej:
                    rejected.append((r, reason))

    # Check for structured_store_miss
    for slot in slots:
        if slot.get("kind") == "structured" and slot["id"] not in accepted:
            warnings.append(f"structured_store_miss:{slot['id']}")

    budget.track_pass()

    return {
        "accepted": accepted,
        "rejected": rejected,
        "warnings": warnings,
    }
