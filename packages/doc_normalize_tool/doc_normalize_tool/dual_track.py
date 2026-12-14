"""Dual-track 1st-stage routing: A-path (JSON + exp) and B-path (RAG chunks).

Format-agnostic processor that routes structured elements (tables, table schemas,
inline quantitative metrics) into A-path JSON records enriched with contextual
explanation metadata (`exp`), and narrative prose into B-path RAG chunks linked
via `source_doc`.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any, Literal, TypedDict

from shared_doc_kit.types import sha1_16

from doc_normalize_tool.normalize import DEFAULT_TABLE_ROW_THRESHOLD, extract_inline_metrics

logger = logging.getLogger(__name__)

StatusType = Literal["confirmed", "provisional", "unknown"]


class APathFact(TypedDict, total=False):
    node_id: str
    record_type: Literal["fact"]
    source_doc: str
    source_path: str
    loc: str
    key: str
    value: str
    numeric_value: float | None
    unit: str
    as_of: str
    status: StatusType
    entity: str
    prev_value: str | None
    prev_numeric_value: float | None
    prev_as_of: str | None
    exp: str
    tags: list[str]


class APathTableMeta(TypedDict, total=False):
    node_id: str
    record_type: Literal["table_meta"]
    source_doc: str
    source_path: str
    loc: str
    table_name: str
    columns: list[str]
    period_range: str
    row_count: int
    summary_stats: dict[str, Any]
    query_ref: str
    exp: str
    tags: list[str]


class BPathChunk(TypedDict, total=False):
    chunk_id: str
    source_doc: str
    source_path: str
    loc: str
    text: str
    page: int | None
    linked_a_nodes: list[str]
    source_tag: str


_PERIOD_COL_RE = re.compile(r"^(?:\d{4}[qQ][1-4]|\d{4}[-/.]\d{1,2}|\d{4}년\s*[1-4]분기)$")
_PERIOD_IN_TEXT_RE = re.compile(r"(\d{4})\s*(?:년\s*([1-4])\s*분기|[qQ]([1-4]))")


def _normalize_period(raw: str) -> str:
    m = _PERIOD_IN_TEXT_RE.search(raw)
    if m:
        year = m.group(1)
        q = m.group(2) or m.group(3)
        return f"{year}Q{q}"
    return raw.strip()


def _parse_numeric_and_unit(raw_val: Any, default_unit: str = "") -> tuple[float | None, str]:
    s = str(raw_val).strip()
    if not s:
        return None, default_unit
    m = re.match(r"^\s*([+-]?\d[\d,]*(?:\.\d+)?)\s*(.*)$", s)
    if not m:
        return None, default_unit
    num_str = m.group(1).replace(",", "")
    unit_part = m.group(2).strip() or default_unit
    try:
        return float(num_str), unit_part
    except ValueError:
        return None, unit_part


def infer_status_and_period(
    text: str,
    source_doc: str,
    row: dict[str, Any] | None = None,
) -> tuple[StatusType, str]:
    """Infer authority status (`confirmed`/`provisional`/`unknown`) and period from context."""
    combined_parts = [source_doc, text]
    if row:
        combined_parts.extend(str(v) for v in row.values() if v is not None)
    combined = " ".join(combined_parts).lower()

    status: StatusType = "unknown"
    if any(tok in combined for tok in ("잠정", "임시", "초안", "provisional", "draft", "예상", "preview")):
        status = "provisional"
    if any(tok in combined for tok in ("확정", "최종", "confirmed", "authoritative", "audited")):
        # Explicit confirmed in row/title overrides generic filename tokens unless row itself says 잠정/초안
        row_str = " ".join(str(v) for v in (row or {}).values()).lower()
        if not any(tok in row_str for tok in ("잠정", "임시", "초안", "draft", "provisional")):
            status = "confirmed"

    period = _normalize_period(" ".join(combined_parts))
    if period == " ".join(combined_parts).strip():
        period = ""
    return status, period


def generate_exp(
    record: dict[str, Any],
    surrounding_text: str = "",
    *,
    llm_client: Any = None,
) -> str:
    """Generate a single-line contextual explanation (`exp`) for an A-path item.

    Uses `llm_client` when provided, otherwise produces a deterministic
    structured explanation containing entity, period, status, key/value,
    comparison context, and source origin.
    """
    if llm_client is not None:
        try:
            prompt = (
                "Summarize this structured record into ONE concise factual metadata sentence "
                "specifying entity, time period, confirmed/provisional status, metric name, value/unit, "
                "and source file.\n"
                f"Record: {record}\n"
                f"Context: {surrounding_text[:400]}"
            )
            resp = llm_client.chat([{"role": "user", "content": prompt}], max_tokens=160)
            line = str(resp).strip().splitlines()[0].strip()
            if line:
                return line
        except Exception as e:
            logger.debug("LLM exp generation failed, using deterministic fallback: %s", e)

    rec_type = record.get("record_type", "fact")
    source_doc = record.get("source_doc", "")
    loc = record.get("loc", "")
    entity = record.get("entity") or Path(source_doc).stem

    if rec_type == "table_meta":
        t_name = record.get("table_name", "table")
        cols = ", ".join(record.get("columns", [])[:8])
        period_range = record.get("period_range", "")
        row_count = record.get("row_count", 0)
        p_note = f" 기간 {period_range}" if period_range else ""
        return (
            f"{entity} 대용량 테이블 '{t_name}' ({row_count}행){p_note}, "
            f"포함 컬럼: [{cols}]. [출처: {source_doc} {loc}]"
        ).strip()

    key = record.get("key", "")
    value = record.get("value", "")
    unit = record.get("unit", "")
    as_of = record.get("as_of", "")
    status = record.get("status", "unknown")
    status_ko = {"confirmed": "확정", "provisional": "잠정", "unknown": "일반"}.get(status, status)
    val_disp = f"{value}{unit}" if unit and unit not in str(value) else str(value)

    prev_val = record.get("prev_value")
    prev_as_of = record.get("prev_as_of")
    comp = ""
    if prev_val:
        comp = f" (비교 기준 {prev_as_of or '전기'}: {prev_val})"

    ctx_snippet = ""
    if surrounding_text:
        first_line = surrounding_text.strip().splitlines()[0][:80]
        if first_line:
            ctx_snippet = f" — {first_line}"

    parts = [p for p in [entity, as_of, status_ko, f"{key}: {val_disp}"] if p]
    return f"{' '.join(parts)}{comp}{ctx_snippet} [출처: {source_doc} {loc}]".strip()


def _detect_column_unit(col_name: str) -> str:
    m = re.search(r"\(([^)]+)\)", col_name)
    return m.group(1).strip() if m else ""


def _summarize_table_block(
    block: dict[str, Any],
    source_doc: str,
    source_path: str,
    entity_hint: str,
    tags: list[str],
    llm_client: Any,
) -> APathTableMeta:
    headers = [str(h) for h in block.get("headers", [])]
    rows = block.get("rows") or block.get("sample_rows") or []
    row_count = int(block.get("row_count", len(rows)))
    table_name = block.get("table_name") or block.get("sheet") or Path(source_doc).stem
    loc = block.get("loc") or f"table:{table_name}"
    query_ref = block.get("query_ref") or f"csv://{source_path}"

    # Infer period range from month/period/date columns if present
    period_vals: list[str] = []
    for r in rows:
        if isinstance(r, dict):
            for col in ("month", "period", "기간", "date", "as_of"):
                if col in r and r[col]:
                    period_vals.append(str(r[col]))
    period_range = f"{min(period_vals)} ~ {max(period_vals)}" if period_vals else ""

    summary_stats: dict[str, Any] = {}
    if rows and isinstance(rows[0], dict):
        for h in headers:
            nums: list[float] = []
            for r in rows:
                n, _ = _parse_numeric_and_unit(r.get(h, ""))
                if n is not None:
                    nums.append(n)
            if nums:
                summary_stats[h] = {
                    "min": min(nums),
                    "max": max(nums),
                    "avg": round(sum(nums) / len(nums), 2),
                }

    node_id = f"A-TBL-{sha1_16(f'{source_doc}:{loc}:{table_name}'.encode('utf-8'))[:8]}"
    meta: APathTableMeta = {
        "node_id": node_id,
        "record_type": "table_meta",
        "source_doc": source_doc,
        "source_path": source_path,
        "loc": loc,
        "table_name": table_name,
        "columns": headers,
        "period_range": period_range,
        "row_count": row_count,
        "summary_stats": summary_stats,
        "query_ref": query_ref,
        "tags": tags,
        "exp": "",
    }
    if entity_hint:
        meta["entity"] = entity_hint  # type: ignore[typeddict-unknown-key]
    meta["exp"] = generate_exp(dict(meta), llm_client=llm_client)
    return meta


def _extract_facts_from_grid(
    block: dict[str, Any],
    source_doc: str,
    source_path: str,
    context_text: str,
    entity_hint: str,
    tags: list[str],
    llm_client: Any,
) -> list[APathFact]:
    headers = [str(h) for h in block.get("headers", [])]
    rows = block.get("rows", [])
    loc = block.get("loc") or f"page_{block.get('page', 0)}"
    facts: list[APathFact] = []

    period_cols = [h for h in headers if _PERIOD_COL_RE.match(h.strip())]
    label_col = headers[0] if headers else ""

    # Case A: Wide table with period columns (e.g. 항목 | 2025Q4 | 2026Q1 | 비고)
    if period_cols and label_col:
        sorted_periods = sorted(period_cols, key=_normalize_period)
        cur_col = sorted_periods[-1]
        prev_col = sorted_periods[-2] if len(sorted_periods) >= 2 else None
        cur_period = _normalize_period(cur_col)
        prev_period = _normalize_period(prev_col) if prev_col else None

        for r_idx, row in enumerate(rows):
            if not isinstance(row, dict):
                continue
            metric_key = str(row.get(label_col, "")).strip()
            if not metric_key:
                continue
            # Clean trailing unit info inside metric key like "Lithium Price (USD/kg)"
            inferred_unit = _detect_column_unit(metric_key)
            clean_key = re.sub(r"\s*\([^)]*\)\s*", " ", metric_key).strip()

            raw_cur = row.get(cur_col, "")
            num_cur, unit_cur = _parse_numeric_and_unit(raw_cur, default_unit=inferred_unit)
            if num_cur is None:
                continue

            raw_prev = row.get(prev_col, "") if prev_col else ""
            num_prev, _ = _parse_numeric_and_unit(raw_prev, default_unit=unit_cur)
            status, _ = infer_status_and_period(context_text, source_doc, row=row)

            nid = f"A-{sha1_16(f'{source_doc}:{loc}:{clean_key}:{cur_period}:{r_idx}'.encode('utf-8'))[:8]}"
            fact: APathFact = {
                "node_id": nid,
                "record_type": "fact",
                "source_doc": source_doc,
                "source_path": source_path,
                "loc": loc,
                "key": clean_key,
                "value": str(raw_cur).strip(),
                "numeric_value": num_cur,
                "unit": unit_cur,
                "as_of": cur_period,
                "status": status,
                "entity": entity_hint or Path(source_doc).stem,
                "prev_value": str(raw_prev).strip() if raw_prev else None,
                "prev_numeric_value": num_prev,
                "prev_as_of": prev_period,
                "tags": tags,
                "exp": "",
            }
            fact["exp"] = generate_exp(dict(fact), context_text, llm_client=llm_client)
            facts.append(fact)
        return facts

    # Case B: Long / row-oriented table (e.g. 사업부 | 기간 | 매출(억원) | 상태)
    period_col_candidates = [h for h in headers if any(k in h.lower() for k in ("기간", "period", "분기", "month"))]
    status_col_candidates = [h for h in headers if any(k in h.lower() for k in ("상태", "status", "구분", "비고"))]

    for r_idx, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        subject = str(row.get(label_col, "")).strip() if label_col else ""
        row_period = ""
        for pc in period_col_candidates:
            if row.get(pc):
                row_period = _normalize_period(str(row[pc]))
                break
        status, text_period = infer_status_and_period(context_text, source_doc, row=row)
        as_of = row_period or text_period

        for col in headers[1:]:
            if col in period_col_candidates or col in status_col_candidates:
                continue
            raw_v = row.get(col, "")
            col_unit = _detect_column_unit(col)
            num_v, unit_v = _parse_numeric_and_unit(raw_v, default_unit=col_unit)
            if num_v is None:
                continue

            clean_col = re.sub(r"\s*\([^)]*\)\s*", "", col).strip()
            # Combine subject + column name or use column/subject sensibly
            fact_key = clean_col if not subject or subject == clean_col else f"{subject} {clean_col}"
            # If subject already looks like a primary financial line item, prefer it for rollup
            if (
                subject
                and any(tok in subject for tok in ("매출액", "영업이익", "당기순이익"))
                and len(rows) > 1
            ):
                fact_key = subject

            nid = f"A-{sha1_16(f'{source_doc}:{loc}:{fact_key}:{as_of}:{r_idx}'.encode('utf-8'))[:8]}"
            fact = APathFact(
                node_id=nid,
                record_type="fact",
                source_doc=source_doc,
                source_path=source_path,
                loc=loc,
                key=fact_key,
                value=str(raw_v).strip(),
                numeric_value=num_v,
                unit=unit_v,
                as_of=as_of,
                status=status,
                entity=entity_hint or Path(source_doc).stem,
                prev_value=None,
                prev_numeric_value=None,
                prev_as_of=None,
                tags=tags,
                exp="",
            )
            fact["exp"] = generate_exp(dict(fact), context_text, llm_client=llm_client)
            facts.append(fact)

    return facts


def route_dual_track(
    blocks: list[dict[str, Any]],
    source_doc: str,
    *,
    source_path: str = "",
    table_row_threshold: int = DEFAULT_TABLE_ROW_THRESHOLD,
    entity_hint: str = "",
    tags: list[str] | None = None,
    llm_client: Any = None,
) -> dict[str, list[dict[str, Any]]]:
    """Route normalized blocks from any file type into A-path (JSON+exp) and B-path (RAG).

    Preserves `source_doc` linkage between A-path facts/tables and B-path narrative chunks.
    """
    src_path = source_path or source_doc
    tag_list = tags or []
    a_facts: list[dict[str, Any]] = []
    a_tables: list[dict[str, Any]] = []
    b_chunks: list[dict[str, Any]] = []

    full_doc_text = "\n".join(
        str(b.get("text", "")) for b in blocks if b.get("type") == "text"
    )

    for b_idx, block in enumerate(blocks):
        b_type = block.get("type", "text")
        if b_type == "table_meta" or (
            b_type == "grid" and (block.get("large_table") or len(block.get("rows", [])) > table_row_threshold)
        ):
            t_meta = _summarize_table_block(block, source_doc, src_path, entity_hint, tag_list, llm_client)
            a_tables.append(dict(t_meta))
        elif b_type == "grid":
            page_ctx = "\n".join(
                str(tb.get("text", ""))
                for tb in blocks
                if tb.get("type") == "text" and tb.get("page") == block.get("page")
            ) or full_doc_text
            extracted = _extract_facts_from_grid(
                block, source_doc, src_path, page_ctx, entity_hint, tag_list, llm_client
            )
            a_facts.extend(dict(f) for f in extracted)
        elif b_type == "text":
            text = str(block.get("text", "")).strip()
            if not text:
                continue
            loc = block.get("loc") or f"page_{block.get('page', b_idx)}"
            cid = f"B-{sha1_16(f'{source_doc}:{loc}:{b_idx}'.encode('utf-8'))[:8]}"
            b_chunks.append(
                {
                    "chunk_id": cid,
                    "source_doc": source_doc,
                    "source_path": src_path,
                    "loc": loc,
                    "text": text,
                    "page": block.get("page"),
                    "linked_a_nodes": [],
                    "source_tag": tag_list[0] if tag_list else "",
                }
            )

            # Extract inline quantitative metrics if not already captured by tables in this doc
            existing_keys = {(f["key"].lower(), str(f["numeric_value"])) for f in a_facts}
            for m_item in extract_inline_metrics(text, source_doc, loc):
                num_v, unit_v = _parse_numeric_and_unit(f"{m_item['value']}{m_item['unit']}")
                if num_v is None:
                    continue
                if (m_item["key"].lower(), str(num_v)) in existing_keys:
                    continue
                status, as_of = infer_status_and_period(text, source_doc)
                m_key = m_item["key"]
                nid = f"A-INL-{sha1_16(f'{source_doc}:{loc}:{m_key}:{num_v}'.encode('utf-8'))[:8]}"
                inl_fact: APathFact = {
                    "node_id": nid,
                    "record_type": "fact",
                    "source_doc": source_doc,
                    "source_path": src_path,
                    "loc": loc,
                    "key": m_item["key"],
                    "value": f"{m_item['value']}{m_item['unit']}",
                    "numeric_value": num_v,
                    "unit": unit_v,
                    "as_of": as_of,
                    "status": status,
                    "entity": entity_hint or Path(source_doc).stem,
                    "prev_value": None,
                    "prev_numeric_value": None,
                    "prev_as_of": None,
                    "tags": tag_list + ["inline_metric"],
                    "exp": "",
                }
                inl_fact["exp"] = generate_exp(dict(inl_fact), m_item["snippet"], llm_client=llm_client)
                a_facts.append(dict(inl_fact))
                existing_keys.add((m_item["key"].lower(), str(num_v)))

    # Link A-node IDs onto B-path chunks from the same source_doc
    all_a_ids = [f["node_id"] for f in a_facts] + [t["node_id"] for t in a_tables]
    for chunk in b_chunks:
        chunk["linked_a_nodes"] = list(all_a_ids)

    return {
        "a_facts": a_facts,
        "a_tables": a_tables,
        "b_chunks": b_chunks,
    }
