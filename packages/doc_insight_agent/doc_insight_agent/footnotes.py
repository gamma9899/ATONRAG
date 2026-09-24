"""Footnotes — source tag labeling per playbook rules."""

from __future__ import annotations

from typing import Any

from doc_insight_agent.schema import Datum


def build_footnotes(
    datums: dict[str, list[Datum]],
    *,
    label_format: str = "[{index}]",
) -> tuple[dict[str, str], list[str]]:
    """Build footnote labels and reference list.

    Returns:
        (source_labels: {source_path: label}, reference_list: [formatted refs])
    """
    sources: dict[str, str] = {}
    refs: list[str] = []
    index = 1

    for slot_id, slot_datums in datums.items():
        for d in slot_datums:
            source = d.get("source_path", "")
            if source and source not in sources:
                label = label_format.format(index=index)
                sources[source] = label
                tag = d.get("source_tag", "")
                refs.append(f"{label} {source}" + (f" ({tag})" if tag else ""))
                index += 1

    return sources, refs


def apply_footnotes(
    text: str,
    source_labels: dict[str, str],
) -> str:
    """Apply footnote labels to source references in text."""
    for source, label in source_labels.items():
        # Replace source paths with footnote labels
        text = text.replace(source, f"{source} {label}")
    return text
