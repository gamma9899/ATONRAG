"""Parse gate — block-level routing (§2.4 extract).

Routes blocks to grid extract vs text extract based on structure.
"""

from __future__ import annotations

from typing import Any


def classify_block(block: dict[str, Any]) -> str:
    """Classify a block as 'grid' or 'text'.

    Grid blocks have structured table data (rows/columns).
    Text blocks are prose/narrative.
    """
    if block.get("type") == "grid":
        return "grid"
    if block.get("type") == "table":
        return "grid"
    if block.get("headers") and block.get("rows"):
        return "grid"
    if block.get("cells"):
        return "grid"
    return "text"


def route_blocks(
    blocks: list[dict[str, Any]],
    slot_kind: str,
) -> list[dict[str, Any]]:
    """Filter blocks relevant for a given slot kind.

    structured slots → grid blocks only
    unstructured slots → text blocks (and grids for context)
    derived slots → empty (derive uses accepted datums, not blocks)
    """
    if slot_kind == "derived":
        return []

    if slot_kind == "structured":
        return [b for b in blocks if classify_block(b) == "grid"]

    # unstructured — all blocks
    return blocks


def parse_grid_block(block: dict[str, Any]) -> dict[str, Any]:
    """Parse a grid block into a structured representation.

    Returns dict with headers, rows, and metadata.
    """
    return {
        "headers": block.get("headers", []),
        "rows": block.get("rows", []),
        "source_block_id": block.get("id", ""),
        "page": block.get("page"),
        "n_rows": len(block.get("rows", [])),
        "n_cols": len(block.get("headers", [])),
    }
