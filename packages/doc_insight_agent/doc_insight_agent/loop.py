"""Loop — multi-pass extract with budget (§2.4 extract, loop path).

Used for explore / cold corpus when DIA_LOOKUP=0.
"""

from __future__ import annotations

import logging
from typing import Any

from doc_insight_agent.config import Budget, Config
from doc_insight_agent.evaluate import evaluate_datums
from doc_insight_agent.extract import extract_from_blocks
from doc_insight_agent.schema import Datum, FileState, InsightPlan, Slot

logger = logging.getLogger(__name__)


def run_loop(
    plan: InsightPlan,
    files: list[FileState],
    blocks_by_file: dict[str, list[dict[str, Any]]],
    config: Config,
    budget: Budget,
    *,
    llm_client: Any = None,
) -> dict[str, Any]:
    """Multi-pass extraction loop with budget tracking.

    §2.4 extract (loop path):
    1. Each pass: lexicon bind → extract batch → evaluate → partial plan update
    2. Stop: budget_exhausted | quality_pass | max_passes | no_progress
    3. Same gate rules as lookup — no embedding for numeric tables

    Returns:
        {accepted: {slot_id: [Datum]}, rejected: [(Datum, reason)],
         warnings: [str], stop_reason: str}
    """
    accepted: dict[str, list[Datum]] = {}
    rejected: list[tuple[Datum, str]] = []
    warnings: list[str] = []
    stop_reason = "unknown"

    slots = plan.get("slots", [])
    slot_map = {s["id"]: s for s in slots}

    prev_accepted_count = 0

    while not budget.exhausted and budget.passes < budget.max_passes:
        budget.track_pass()
        pass_datums = 0

        for fstate in files:
            if fstate.get("exhausted"):
                continue

            file_path = fstate.get("path", "")
            file_tags = fstate.get("tags", [])
            file_blocks = blocks_by_file.get(file_path, [])

            if not file_blocks:
                fstate["exhausted"] = True
                continue

            # Extract for non-derived, non-confirmed slots
            active_slots = [
                s for s in slots
                if s.get("kind") != "derived" and s.get("status") != "confirmed"
                and (not s.get("collect_tags") or any(t in file_tags for t in s["collect_tags"]))
            ]

            if not active_slots:
                continue

            raw_datums = extract_from_blocks(
                file_blocks,
                active_slots,
                source_path=file_path,
                source_tag=file_tags[0] if file_tags else None,
            )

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
                    pass_datums += 1
                for r, reason in rej:
                    rejected.append((r, reason))

            fstate["passes"] = fstate.get("passes", 0) + 1

        # Update slot statuses
        for slot in slots:
            sid = slot["id"]
            if sid in accepted:
                min_samples = slot.get("min_samples", 1)
                if len(accepted[sid]) >= min_samples:
                    slot["status"] = "confirmed"
                else:
                    slot["status"] = "partial"

        # Check quality pass
        required_slots = [s for s in slots if s.get("required")]
        confirmed_required = [s for s in required_slots if s.get("status") == "confirmed"]
        if required_slots and len(confirmed_required) == len(required_slots):
            stop_reason = "quality_pass"
            break

        # Check progress
        current_count = sum(len(v) for v in accepted.values())
        if current_count == prev_accepted_count:
            stop_reason = "no_progress"
            break
        prev_accepted_count = current_count

    else:
        stop_reason = budget.stop_reason or "max_passes"

    # Check for structured_store_miss
    for slot in slots:
        if slot.get("kind") == "structured" and slot["id"] not in accepted:
            warnings.append(f"structured_store_miss:{slot['id']}")

    return {
        "accepted": accepted,
        "rejected": rejected,
        "warnings": warnings,
        "stop_reason": stop_reason,
    }
