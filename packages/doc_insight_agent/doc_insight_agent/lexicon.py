"""Lexicon — surface forms from grid labels (§2.4 plan step 2).

build_lexicon extracts label tokens from grid data for slot matching.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def build_lexicon(
    grids: list[dict[str, Any]],
    pipeline: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build lexicon from grid labels and pipeline slot names.

    Returns dict with:
        surfaces: {normalized_label: [original_forms]}
        slot_hints: {slot_id: [related_surface_keys]}
    """
    surfaces: dict[str, list[str]] = {}
    slot_hints: dict[str, list[str]] = {}

    # Extract from grids
    for grid in grids:
        headers = grid.get("headers", [])
        for h in headers:
            if isinstance(h, str) and h.strip():
                key = _normalize_label(h)
                surfaces.setdefault(key, [])
                if h not in surfaces[key]:
                    surfaces[key].append(h)

        rows = grid.get("rows", [])
        for row in rows:
            if isinstance(row, dict):
                for k in row.keys():
                    if isinstance(k, str) and k.strip():
                        key = _normalize_label(k)
                        surfaces.setdefault(key, [])
                        if k not in surfaces[key]:
                            surfaces[key].append(k)

    # Extract from pipeline slots
    if pipeline:
        for slot in pipeline.get("slots", []):
            slot_id = slot.get("id", "")
            name = slot.get("name", "")
            synonyms = slot.get("synonyms", [])

            hints = []
            if name:
                key = _normalize_label(name)
                surfaces.setdefault(key, [name])
                hints.append(key)

            for syn in synonyms:
                key = _normalize_label(syn)
                surfaces.setdefault(key, [])
                if syn not in surfaces[key]:
                    surfaces[key].append(syn)
                hints.append(key)

            if hints:
                slot_hints[slot_id] = hints

    return {"surfaces": surfaces, "slot_hints": slot_hints}


def _normalize_label(label: str) -> str:
    """Normalize a label for lexicon matching.

    Lowercase, strip whitespace, remove common particles.
    """
    s = label.strip().lower()
    # Remove Korean particles (josa)
    s = re.sub(r"[은는이가을를의에서로부터까지도만]$", "", s)
    # Collapse whitespace
    s = re.sub(r"\s+", " ", s)
    return s


def save_lexicon(lexicon: dict[str, Any], path: str | Path) -> None:
    """Persist lexicon to JSON."""
    Path(path).write_text(json.dumps(lexicon, ensure_ascii=False, indent=2), encoding="utf-8")


def load_lexicon(path: str | Path) -> dict[str, Any]:
    """Load lexicon from JSON."""
    return json.loads(Path(path).read_text(encoding="utf-8"))
