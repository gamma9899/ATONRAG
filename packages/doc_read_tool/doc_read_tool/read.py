"""Read — insight working memory (§3.4).

Produces insights[] + anchors from blocks. NO full doc dump in answer.
"""

from __future__ import annotations

from typing import Any

from doc_normalize_tool.block_store import BlockStore


def read_insights(
    blocks: list[dict[str, Any]],
    *,
    slot_names: list[str] | None = None,
    max_chars: int = 60000,
) -> list[dict[str, Any]]:
    """Read insights from blocks for working memory.

    §3.4: returns insights[] + anchors. Full doc dump forbidden.

    Filters blocks to relevant content and truncates to max_chars.
    """
    insights: list[dict[str, Any]] = []
    total_chars = 0

    for block in blocks:
        if total_chars >= max_chars:
            break

        block_type = block.get("type", "text")
        block_id = block.get("id", "")

        if block_type in ("grid", "table"):
            # Grid insight — compact representation
            headers = block.get("headers", [])
            rows = block.get("rows", [])
            preview = _grid_preview(headers, rows)
            insight = {
                "type": "grid",
                "id": block_id,
                "preview": preview,
                "n_rows": len(rows),
                "headers": headers,
                "anchor": f"grid:{block_id}",
            }
        else:
            text = block.get("text", "") or block.get("content", "")
            if not text.strip():
                continue

            # Truncate text block
            remaining = max_chars - total_chars
            truncated = text[:remaining]

            insight = {
                "type": "text",
                "id": block_id,
                "text": truncated,
                "anchor": f"text:{block_id}",
                "page": block.get("page"),
            }
            total_chars += len(truncated)

        insights.append(insight)

    return insights


def _grid_preview(headers: list[str], rows: list[Any], max_rows: int = 3) -> str:
    """Compact preview of a grid block."""
    header_str = " | ".join(str(h) for h in headers[:8])
    preview_rows = rows[:max_rows]
    row_strs = []
    for r in preview_rows:
        if isinstance(r, dict):
            vals = [str(v) for v in list(r.values())[:8]]
        elif isinstance(r, list):
            vals = [str(v) for v in r[:8]]
        else:
            vals = [str(r)]
        row_strs.append(" | ".join(vals))

    return f"[{header_str}]\n" + "\n".join(row_strs)
