"""Lexicon tree — 2-stage broad→narrow plan (§2.4 plan step 2).

Controlled by DIA_PLAN_TREE config flag.
"""

from __future__ import annotations

from typing import Any


def build_lexicon_tree(lexicon: dict[str, Any]) -> dict[str, Any]:
    """Build hierarchical lexicon tree from flat lexicon.

    Stage 1 (broad): top-level categories
    Stage 2 (narrow): specific labels under each category

    Returns tree structure for 2-stage plan refinement.
    """
    surfaces = lexicon.get("surfaces", {})
    slot_hints = lexicon.get("slot_hints", {})

    # Group surfaces by first token (broad categories)
    categories: dict[str, list[str]] = {}
    for key in surfaces:
        parts = key.split()
        category = parts[0] if parts else key
        categories.setdefault(category, []).append(key)

    tree = {
        "categories": categories,
        "slot_hints": slot_hints,
        "depth": 2,
    }
    return tree
