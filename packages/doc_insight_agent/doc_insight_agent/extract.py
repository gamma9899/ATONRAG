"""Extract — grid/sentence extraction from blocks (§2.4 extract).

Grid extract for structured slots; sentence extract for text slots.
Returns Datum[] — all go through evaluate.datum_gate next.
"""

from __future__ import annotations

import logging
from typing import Any

from doc_insight_agent.config import Config
from doc_insight_agent.schema import Datum, Slot, coerce_datum
from doc_insight_agent.parse_gate import classify_block, route_blocks
from doc_insight_agent.units import normalize_unit, parse_numeric

logger = logging.getLogger(__name__)


def extract_from_blocks(
    blocks: list[dict[str, Any]],
    slots: list[Slot],
    *,
    source_path: str = "",
    source_tag: str | None = None,
    lexicon: dict[str, Any] | None = None,
) -> list[Datum]:
    """Extract datums from blocks for given slots.

    §2.4 extract: grid extract for kind=structured, sentence for kind=text.
    """
    datums: list[Datum] = []

    for slot in slots:
        kind = slot.get("kind", "unstructured")
        if kind == "derived":
            continue

        relevant_blocks = route_blocks(blocks, kind)

        if kind == "structured":
            slot_datums = _extract_structured(
                relevant_blocks, slot,
                source_path=source_path,
                source_tag=source_tag,
                lexicon=lexicon,
            )
        else:
            slot_datums = _extract_unstructured(
                relevant_blocks, slot,
                source_path=source_path,
                source_tag=source_tag,
            )

        datums.extend(slot_datums)

    return datums


def _extract_structured(
    grid_blocks: list[dict[str, Any]],
    slot: Slot,
    *,
    source_path: str = "",
    source_tag: str | None = None,
    lexicon: dict[str, Any] | None = None,
) -> list[Datum]:
    """Extract structured data from grid blocks for a slot.

    Matches slot name/synonyms against grid headers and row labels.
    """
    datums: list[Datum] = []
    slot_name = slot.get("name", "").lower()
    synonyms = [s.lower() for s in slot.get("synonyms", [])]
    match_terms = [slot_name] + synonyms

    for block in grid_blocks:
        headers = [h.lower() if isinstance(h, str) else "" for h in block.get("headers", [])]
        rows = block.get("rows", [])

        for row in rows:
            if isinstance(row, dict):
                _extract_from_dict_row(
                    row, headers, match_terms, slot, datums,
                    block=block, source_path=source_path, source_tag=source_tag,
                )
            elif isinstance(row, list):
                _extract_from_list_row(
                    row, headers, match_terms, slot, datums,
                    block=block, source_path=source_path, source_tag=source_tag,
                )

    return datums


def _extract_from_dict_row(
    row: dict[str, Any],
    headers: list[str],
    match_terms: list[str],
    slot: Slot,
    datums: list[Datum],
    *,
    block: dict[str, Any],
    source_path: str,
    source_tag: str | None,
) -> None:
    """Extract from a dict-format grid row."""
    # Identify the label column: try first column's value, then keys
    row_items = list(row.items())
    label_key = row_items[0][0] if row_items else ""
    label_value = str(row_items[0][1]).lower() if row_items else ""
    row_label = label_value  # The actual row label is the VALUE of the first column

    # Check if any match_term appears in the row label (value of first column)
    matched = any(term in row_label for term in match_terms if term)

    if not matched:
        # Also check if any match_term appears in any key
        for key in row:
            if isinstance(key, str) and any(t in key.lower() for t in match_terms if t):
                matched = True
                row_label = key.lower()
                break

    if not matched:
        # Also check all values for a match
        for val in row.values():
            val_str = str(val).lower()
            if any(t in val_str for t in match_terms if t):
                matched = True
                break

    if not matched:
        return

    # Extract numeric value(s) from row — skip the label column
    for key, val in row_items[1:]:
        parsed = parse_numeric(val)
        if parsed is not None:
            d = coerce_datum({
                "slot_id": slot["id"],
                "value": parsed,
                "unit": normalize_unit(slot.get("unit")),
                "unit_normalized": True,
                "period": key if key != label_key else slot.get("period"),
                "entity": slot.get("entity"),
                "text": f"{row_label}: {val}",
                "source_path": source_path,
                "source_tag": source_tag,
                "anchor": f"grid:{block.get('id', '')}",
                "confidence": "confirmed",
            })
            datums.append(d)


def _extract_from_list_row(
    row: list[Any],
    headers: list[str],
    match_terms: list[str],
    slot: Slot,
    datums: list[Datum],
    *,
    block: dict[str, Any],
    source_path: str,
    source_tag: str | None,
) -> None:
    """Extract from a list-format grid row."""
    if not row:
        return

    row_label = str(row[0]).lower() if row else ""

    if not any(term in row_label for term in match_terms if term):
        return

    for i, val in enumerate(row[1:], 1):
        parsed = parse_numeric(val)
        if parsed is not None:
            header = headers[i] if i < len(headers) else f"col_{i}"
            d = coerce_datum({
                "slot_id": slot["id"],
                "value": parsed,
                "unit": normalize_unit(slot.get("unit")),
                "unit_normalized": True,
                "period": header if header else slot.get("period"),
                "entity": slot.get("entity"),
                "text": f"{row_label}: {val}",
                "source_path": source_path,
                "source_tag": source_tag,
                "anchor": f"grid:{block.get('id', '')}",
                "confidence": "confirmed",
            })
            datums.append(d)


def _extract_unstructured(
    blocks: list[dict[str, Any]],
    slot: Slot,
    *,
    source_path: str = "",
    source_tag: str | None = None,
) -> list[Datum]:
    """Extract text snippets for unstructured slots.

    Sentence-level extraction matching slot name/synonyms.
    """
    datums: list[Datum] = []
    slot_name = slot.get("name", "").lower()
    synonyms = [s.lower() for s in slot.get("synonyms", [])]
    match_terms = [slot_name] + synonyms

    for block in blocks:
        text = block.get("text", "") or block.get("content", "")
        if not text:
            continue

        text_lower = text.lower()
        if any(term in text_lower for term in match_terms if term):
            d = coerce_datum({
                "slot_id": slot["id"],
                "value": None,
                "text": text[:500],  # Truncate for WM
                "source_path": source_path,
                "source_tag": source_tag,
                "anchor": f"text:{block.get('id', '')}",
                "confidence": "unclear",
            })
            datums.append(d)

    return datums
