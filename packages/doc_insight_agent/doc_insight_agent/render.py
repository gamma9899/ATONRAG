"""Render — section prompts + synthesize (§2.4 synthesize node).

build_section_prompts: code-rendered markdown tables first, then LLM prose.
synthesize_by_sections: section-by-section LLM calls (budget tracked).
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from doc_insight_agent.config import Budget, Config
from doc_insight_agent.schema import Datum, InsightPlan, Section

logger = logging.getLogger(__name__)


def build_section_prompts(
    plan: InsightPlan,
    accepted: dict[str, list[Datum]],
    derived: list[Datum],
    playbook_text: str,
) -> list[dict[str, Any]]:
    """Build per-section synthesis prompts.

    §2.4 synthesize:
    1. Code-rendered markdown tables first (form: table sections)
    2. Bridge sections after tables (LLM interpretation only)
    3. Text sections with confirmed slot data

    Returns list of {section_id, title, form, prompt, table_md, data_context}.
    """
    # Merge derived into accepted
    all_data: dict[str, list[Datum]] = dict(accepted)
    for d in derived:
        all_data.setdefault(d["slot_id"], []).append(d)

    slots = plan.get("slots", [])
    slot_map = {s["id"]: s for s in slots}

    prompts: list[dict[str, Any]] = []

    for section in plan.get("outline", []):
        sec_id = section.get("id", "")
        title = section.get("title", "")
        form = section.get("form", "text")

        # Gather data for this section
        section_slots = [s for s in slots if s.get("section_id") == sec_id]
        data_context = {}
        for slot in section_slots:
            sid = slot["id"]
            if sid in all_data:
                data_context[sid] = all_data[sid]

        prompt_entry: dict[str, Any] = {
            "section_id": sec_id,
            "title": title,
            "form": form,
            "data_context": data_context,
            "table_md": "",
            "prompt": "",
        }

        if form == "table":
            # Code-rendered markdown table — no LLM needed
            table_md = _render_table_section(section, data_context, slot_map)
            prompt_entry["table_md"] = table_md
            prompt_entry["prompt"] = ""  # No LLM for table rendering
        elif section.get("bridge"):
            # Bridge section — LLM interprets the table above
            bridge_after = section.get("bridge_after", "")
            prompt_entry["prompt"] = _build_bridge_prompt(
                title, bridge_after, data_context, playbook_text,
            )
        else:
            # Regular text section
            prompt_entry["prompt"] = _build_text_prompt(
                title, data_context, slot_map, playbook_text, plan,
            )

        prompts.append(prompt_entry)

    return prompts


def _render_table_section(
    section: Section,
    data_context: dict[str, list[Datum]],
    slot_map: dict[str, Any],
) -> str:
    """Render a markdown table from confirmed slot data — deterministic, no LLM."""
    columns = section.get("columns", [])
    if not columns:
        columns = ["항목", "값"]

    # Build rows from data
    rows: list[list[str]] = []
    for slot_id, datums in data_context.items():
        slot = slot_map.get(slot_id, {})
        for d in datums:
            row = _datum_to_table_row(d, slot, columns)
            rows.append(row)

    if not rows:
        return f"*{section.get('title', '')}: 데이터 없음*\n"

    # Render markdown table
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"
    body_lines = []
    for row in rows:
        # Pad or truncate row to match columns
        padded = row[:len(columns)]
        while len(padded) < len(columns):
            padded.append("")
        body_lines.append("| " + " | ".join(str(c) for c in padded) + " |")

    return "\n".join([header, separator] + body_lines) + "\n"


def _datum_to_table_row(
    datum: Datum,
    slot: dict[str, Any],
    columns: list[str],
) -> list[str]:
    """Convert a datum to a table row matching column layout."""
    name = slot.get("name", datum.get("slot_id", ""))
    value = datum.get("value", "")
    unit = datum.get("unit", "")
    if unit and value is not None:
        value_str = f"{value} {unit}".strip()
    else:
        value_str = str(value) if value is not None else "-"

    source = datum.get("source_tag", datum.get("source_path", ""))
    anchor = datum.get("anchor", "")
    derivation = datum.get("derivation", "")

    # Map to column roles
    row = [name, value_str]

    # Add additional columns based on common roles
    if len(columns) > 2:
        row.append(derivation or source)
    if len(columns) > 3:
        row.append(anchor or "")

    return row


def _build_bridge_prompt(
    title: str,
    bridge_after: str,
    data_context: dict[str, list[Datum]],
    playbook_text: str,
) -> str:
    """Build prompt for bridge section — interpret table results."""
    data_summary = _summarize_data_context(data_context)
    return (
        f"## Section: {title}\n"
        f"This section bridges after the '{bridge_after}' table.\n"
        f"Interpret the following data concisely:\n{data_summary}\n\n"
        f"Methodology:\n{playbook_text[:1000]}\n"
        "Write a brief analytical interpretation. Do not repeat the table."
    )


def _build_text_prompt(
    title: str,
    data_context: dict[str, list[Datum]],
    slot_map: dict[str, Any],
    playbook_text: str,
    plan: InsightPlan,
) -> str:
    """Build prompt for text section."""
    data_summary = _summarize_data_context(data_context)
    objective = plan.get("objective", "")
    return (
        f"## Section: {title}\n"
        f"Objective: {objective}\n"
        f"Available data:\n{data_summary}\n\n"
        f"Methodology:\n{playbook_text[:1000]}\n"
        "Write this section based on confirmed data only. "
        "If data is insufficient, explicitly state what is missing."
    )


def _summarize_data_context(data_context: dict[str, list[Datum]]) -> str:
    """Summarize data context for LLM prompts."""
    lines = []
    for slot_id, datums in data_context.items():
        for d in datums:
            value = d.get("value", "N/A")
            unit = d.get("unit", "")
            text = d.get("text", "")
            source = d.get("source_tag", d.get("source_path", ""))
            confidence = d.get("confidence", "unclear")
            lines.append(
                f"- {slot_id}: {value}{(' ' + unit) if unit else ''} "
                f"[{confidence}] (source: {source})"
            )
            if text:
                lines.append(f"  context: {text[:200]}")
    return "\n".join(lines) if lines else "(no data)"


def synthesize_by_sections(
    prompts: list[dict[str, Any]],
    config: Config,
    budget: Budget,
    *,
    llm_client: Any = None,
    playbook_text: str = "",
) -> str:
    """Synthesize answer section by section.

    §2.4 synthesize:
    - Table sections: use pre-rendered table_md (no LLM)
    - Text/bridge sections: LLM call (budget tracked)
    - Concat all → draft_answer
    """
    sections: list[str] = []

    for p in prompts:
        sec_id = p.get("section_id", "")
        title = p.get("title", "")
        form = p.get("form", "text")

        if form == "table" and p.get("table_md"):
            # Code-rendered table — no LLM
            sections.append(f"### {title}\n\n{p['table_md']}")
        elif p.get("prompt") and config.use_llm and llm_client is not None:
            # LLM synthesis
            if budget.llm_exhausted:
                sections.append(f"### {title}\n\n*[Budget exhausted — section skipped]*\n")
                continue

            try:
                messages = [
                    {"role": "system", "content": playbook_text[:2000] if playbook_text else "You are a data analyst."},
                    {"role": "user", "content": p["prompt"]},
                ]
                content = llm_client.chat(messages, max_tokens=2048)
                sections.append(f"### {title}\n\n{content}\n")
            except Exception as e:
                logger.warning("Synthesis failed for %s: %s", sec_id, e)
                sections.append(f"### {title}\n\n*[Synthesis error]*\n")
        elif p.get("table_md"):
            sections.append(f"### {title}\n\n{p['table_md']}")
        else:
            data_ctx = p.get("data_context", {})
            if data_ctx:
                summary = _summarize_data_context(data_ctx)
                sections.append(f"### {title}\n\n{summary}\n")
            else:
                sections.append(f"### {title}\n\n*정보 부족*\n")

    return "\n\n".join(sections)


def load_playbook(path: str | Path) -> str:
    """Load playbook markdown text."""
    p = Path(path)
    if p.exists():
        return p.read_text(encoding="utf-8")
    return ""
