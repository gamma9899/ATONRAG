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
from shared_doc_kit.units import canonicalize_unit_value

from doc_normalize_tool.normalize import DEFAULT_TABLE_ROW_THRESHOLD, extract_inline_metrics_with_audit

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
    canonical_numeric_value: float | None
    canonical_unit: str
    as_of: str
    status: StatusType
    entity: str
    entity_scope: str
    metric_concept: str
    measure_type: str
    attributes: dict[str, str]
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
    chunk_kind: str


class QualitativeClause(TypedDict, total=False):
    node_id: str
    record_type: Literal["clause"]
    source_doc: str
    source_path: str
    loc: str
    section_title: str
    clause_title: str
    subject_entity: str
    obligation_text: str
    exception_text: str
    deadline_or_threshold: str
    exp: str
    tags: list[str]


_PERIOD_COL_RE = re.compile(r"^(?:\d{4}[qQ][1-4]|\d{4}[-/.]\d{1,2}|\d{4}년\s*[1-4]분기)$")
_PERIOD_IN_TEXT_RE = re.compile(r"(\d{4})\s*(?:년\s*([1-4])\s*분기|[qQ]([1-4]))")
_YEAR_IN_TEXT_RE = re.compile(r"(?<!\d)(20\d{2})(?:\s*년|[_-])")


def _normalize_period(raw: str) -> str:
    m = _PERIOD_IN_TEXT_RE.search(raw)
    if m:
        year = m.group(1)
        q = m.group(2) or m.group(3)
        return f"{year}Q{q}"
    return raw.strip()


def _extract_period_or_year(text: str, source_doc: str) -> str:
    """Extract quarter scope (YYYYQN) first, falling back to year (YYYY) from text or filename."""
    combined = f"{source_doc} {text}"
    m_q = _PERIOD_IN_TEXT_RE.search(combined)
    if m_q:
        return f"{m_q.group(1)}Q{m_q.group(2) or m_q.group(3)}"
    m_y = _YEAR_IN_TEXT_RE.search(combined)
    if m_y:
        return m_y.group(1)
    return ""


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

    period = _extract_period_or_year(" ".join(combined_parts), source_doc)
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
    categorical attributes, comparison context, and source origin.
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

    attrs = record.get("attributes") or {}
    attr_note = ""
    if isinstance(attrs, dict) and attrs:
        attr_pairs = ", ".join(f"{k}={v}" for k, v in attrs.items() if v)
        if attr_pairs:
            attr_note = f" [{attr_pairs}]"

    ctx_snippet = ""
    if surrounding_text:
        first_line = surrounding_text.strip().splitlines()[0][:80]
        if first_line:
            ctx_snippet = f" — {first_line}"

    parts = [p for p in [entity, as_of, status_ko, f"{key}: {val_disp}"] if p]
    return f"{' '.join(parts)}{attr_note}{comp}{ctx_snippet} [출처: {source_doc} {loc}]".strip()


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
            canon_num, canon_unit = canonicalize_unit_value(num_cur, unit_cur)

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
                "canonical_numeric_value": canon_num,
                "canonical_unit": canon_unit,
                "as_of": cur_period,
                "status": status,
                "entity": entity_hint or Path(source_doc).stem,
                "attributes": {},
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

        # Capture non-numeric categorical attributes (e.g., customer, status, region)
        row_attrs: dict[str, str] = {}
        for col in headers[1:]:
            if col in period_col_candidates:
                continue
            raw_attr = str(row.get(col, "")).strip()
            if not raw_attr:
                continue
            col_unit_chk = _detect_column_unit(col)
            num_chk, _ = _parse_numeric_and_unit(raw_attr, default_unit=col_unit_chk)
            if num_chk is None or col in status_col_candidates:
                row_attrs[col] = raw_attr

        for col in headers[1:]:
            if col in period_col_candidates or col in status_col_candidates:
                continue
            raw_v = row.get(col, "")
            col_unit = _detect_column_unit(col)
            num_v, unit_v = _parse_numeric_and_unit(raw_v, default_unit=col_unit)
            if num_v is None:
                continue
            canon_num, canon_unit = canonicalize_unit_value(num_v, unit_v)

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
                canonical_numeric_value=canon_num,
                canonical_unit=canon_unit,
                as_of=as_of,
                status=status,
                entity=entity_hint or Path(source_doc).stem,
                attributes=dict(row_attrs),
                prev_value=None,
                prev_numeric_value=None,
                prev_as_of=None,
                tags=tags,
                exp="",
            )
            fact["exp"] = generate_exp(dict(fact), context_text, llm_client=llm_client)
            facts.append(fact)

    return facts


_HEADING_LINE_RE = re.compile(r"^(#{1,4}\s+.+|제\s*\d+\s*조[^\n]*|\d+\.\s+[가-힣A-Za-z].{1,40}|(?:Article|Section)\s+\d+[^\n]*)$")
_FOOTNOTE_LINE_RE = re.compile(r"^(?:\[각주\s*\d*\]|각주\s*\d*\s*:|※|\[note\s*\d*\]|footnote\s*\d*\s*:)", flags=re.IGNORECASE)
_OBLIGATION_CUE_RE = re.compile(r"(?:해야\s*한다|하여야\s*한다|해야\s*함|금지|불가|신청할\s*수\s*있다|신고|필수|의무|준수|요청해야|승인을?\s*받|must|shall|prohibited|required|forbidden)", flags=re.IGNORECASE)
_EXCEPTION_CUE_RE = re.compile(r"(?:^단\s*,|단서|예외|제외하고|제외되며|않는\s*한|없이는|except|unless|provided\s+that|waiver)", flags=re.IGNORECASE)
_DEADLINE_RE = re.compile(r"(\d+\s*(?:시간|일|주|개월|영업일|회|분)(?:\s*(?:이내|까지|마다|간))?|\d{1,2}\s*월\s*\d{1,2}\s*일|주\s*\d+\s*회|within\s+\d+\s+(?:hours?|days?|weeks?|months?))", flags=re.IGNORECASE)


def _clean_heading_title(raw: str) -> str:
    return re.sub(r"^#{1,4}\s+", "", str(raw or "")).strip()


def extract_qualitative_clauses(
    blocks: list[dict[str, Any]],
    source_doc: str,
    source_path: str,
    entity_hint: str = "",
    tags: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Extract structured policy/contract/procedure clauses from qualitative text blocks."""
    clauses: list[dict[str, Any]] = []
    tag_list = list(tags or [])
    seen_ids: set[str] = set()

    for b_idx, block in enumerate(blocks):
        if block.get("type", "text") != "text":
            continue
        raw_text = str(block.get("text", "") or "").strip()
        if not raw_text:
            continue
        loc_base = str(block.get("loc") or f"section_{b_idx + 1}")
        lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]

        cur_doc_title = ""
        cur_sec_title = ""
        sec_lines: list[str] = []
        sec_idx = 0

        def _flush_section() -> None:
            nonlocal sec_idx
            if not sec_lines:
                return
            sec_idx += 1
            body = "\n".join(sec_lines).strip()
            has_obligation = bool(_OBLIGATION_CUE_RE.search(body))
            has_exception = bool(_EXCEPTION_CUE_RE.search(body))
            title = cur_sec_title or cur_doc_title
            if not title and not has_obligation and not has_exception:
                return
            # Avoid turning pure short numeric financial summaries into noisy clauses
            if not has_obligation and not has_exception and not re.search(r"(?:정책|규정|절차|조항|원칙|기준|조치|policy|rule|procedure|clause)", f"{source_doc} {title} {body}", re.I):
                return

            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", body) if s.strip()]
            obligation_sents = [s for s in sentences if _OBLIGATION_CUE_RE.search(s)]
            exception_sents = [s for s in sentences if _EXCEPTION_CUE_RE.search(s)]
            deadlines = [m.group(1).strip() for m in _DEADLINE_RE.finditer(body)]
            deadline_str = ", ".join(dict.fromkeys(deadlines))[:120]

            # Subject entity from heading or first noun phrase
            subj_src = cur_sec_title or cur_doc_title or Path(source_doc).stem
            subj_clean = re.sub(r"^(?:제\s*\d+\s*조|\d+\.|Article\s+\d+|Section\s+\d+)\s*", "", subj_src).strip()
            subj_tokens = [
                t
                for t in re.findall(r"[가-힣A-Za-z0-9_]{2,}", subj_clean)
                if t not in ("및", "시", "대한", "관련", "조치", "절차", "정책", "규정", "안내")
            ]
            subject_entity = " ".join(subj_tokens[:3]) or (entity_hint or Path(source_doc).stem)

            cid = f"CL-{sha1_16(f'{source_doc}:{loc_base}:{title}:{sec_idx}'.encode('utf-8'))[:8]}"
            if cid in seen_ids:
                return
            seen_ids.add(cid)

            ob_text = " ".join(obligation_sents)[:320] or body[:240]
            ex_text = " ".join(exception_sents)[:280]
            exp_parts = [f"규정/조항 [{title or subject_entity}]"]
            if ob_text:
                exp_parts.append(f"내용: {ob_text[:140]}")
            if ex_text:
                exp_parts.append(f"예외/단서: {ex_text[:100]}")
            if deadline_str:
                exp_parts.append(f"기한/기준: {deadline_str}")
            exp_str = " | ".join(exp_parts) + f" [출처: {source_doc} {loc_base}/clause_{sec_idx}]"

            clauses.append(
                {
                    "node_id": cid,
                    "record_type": "clause",
                    "source_doc": source_doc,
                    "source_path": source_path,
                    "loc": f"{loc_base}/clause_{sec_idx}",
                    "section_title": cur_doc_title or title,
                    "clause_title": title or subject_entity,
                    "subject_entity": subject_entity,
                    "obligation_text": ob_text,
                    "exception_text": ex_text,
                    "deadline_or_threshold": deadline_str,
                    "exp": exp_str,
                    "tags": list(dict.fromkeys(tag_list + ["qualitative_clause"])),
                }
            )

        for ln in lines:
            if _HEADING_LINE_RE.match(ln):
                cleaned_h = _clean_heading_title(ln)
                if ln.startswith("# ") and not cur_doc_title and not sec_lines:
                    cur_doc_title = cleaned_h
                    continue
                _flush_section()
                cur_sec_title = cleaned_h
                sec_lines = []
            elif _FOOTNOTE_LINE_RE.match(ln):
                # Capture explicit footnotes as clause items when containing condition/exception cues
                if _EXCEPTION_CUE_RE.search(ln) or _OBLIGATION_CUE_RE.search(ln) or _DEADLINE_RE.search(ln):
                    sec_idx += 1
                    cid = f"CL-{sha1_16(f'{source_doc}:{loc_base}:fn:{sec_idx}:{ln[:40]}'.encode('utf-8'))[:8]}"
                    if cid not in seen_ids:
                        seen_ids.add(cid)
                        deadlines = [m.group(1).strip() for m in _DEADLINE_RE.finditer(ln)]
                        clauses.append(
                            {
                                "node_id": cid,
                                "record_type": "clause",
                                "source_doc": source_doc,
                                "source_path": source_path,
                                "loc": f"{loc_base}/footnote_{sec_idx}",
                                "section_title": cur_doc_title or cur_sec_title or "각주",
                                "clause_title": f"각주 단서조항 {sec_idx}",
                                "subject_entity": entity_hint or Path(source_doc).stem,
                                "obligation_text": ln[:320],
                                "exception_text": ln[:280] if _EXCEPTION_CUE_RE.search(ln) else "",
                                "deadline_or_threshold": ", ".join(dict.fromkeys(deadlines))[:120],
                                "exp": f"각주 단서/조건: {ln[:180]} [출처: {source_doc} {loc_base}/footnote_{sec_idx}]",
                                "tags": list(dict.fromkeys(tag_list + ["qualitative_clause", "footnote_clause"])),
                            }
                        )
            else:
                sec_lines.append(ln)
        _flush_section()

    return clauses


def split_narrative_chunks(
    text: str,
    *,
    max_chars: int = 600,
    overlap: int = 80,
    default_kind: str = "",
) -> list[tuple[str, str]]:
    """Split narrative, policy, and footnote blocks cleanly along semantic boundaries.

    Splits on Markdown headings (`#`/`##`), numbered policy articles (`제1조`), and
    explicit footnote markers (`[각주 N]`, `※`, `Footnote`) even when total length <= max_chars.
    Returns list of (chunk_kind, chunk_text) pairs.
    """
    cleaned = str(text or "").strip()
    if not cleaned:
        return []

    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    has_structure = any(_HEADING_LINE_RE.match(ln) or _FOOTNOTE_LINE_RE.match(ln) for ln in lines)

    if len(cleaned) <= max_chars and not has_structure:
        kind = default_kind or (
            "footnote"
            if re.search(r"(?:\[각주|각주\s*\d|※|\[note|footnote)", cleaned, flags=re.IGNORECASE)
            else "narrative"
        )
        return [(kind, cleaned)]

    chunks: list[tuple[str, str]] = []
    buf: list[str] = []
    buf_len = 0
    buf_kind = default_kind or "narrative"

    def _flush_buf(*, keep_overlap: bool) -> None:
        nonlocal buf, buf_len, buf_kind
        if not buf:
            return
        joined = "\n".join(buf).strip()
        if joined:
            # Skip standalone bare heading without body if next section carries content
            if len(buf) == 1 and _HEADING_LINE_RE.match(joined) and len(lines) > 1:
                buf = []
                buf_len = 0
                return
            chunks.append((buf_kind, joined))
        if keep_overlap and overlap > 0 and len(joined) > overlap:
            tail = joined[-overlap:].strip()
            buf = [tail] if tail else []
            buf_len = len(tail)
        else:
            buf = []
            buf_len = 0

    cur_heading = ""
    for ln in lines:
        if _FOOTNOTE_LINE_RE.match(ln):
            _flush_buf(keep_overlap=False)
            chunks.append(("footnote", ln))
            buf_kind = default_kind or "narrative"
            continue
        if _HEADING_LINE_RE.match(ln):
            _flush_buf(keep_overlap=False)
            if ln.startswith("# ") and not cur_heading:
                cur_heading = ln
            buf_kind = default_kind or ("policy" if re.search(r"(?:정책|규정|조|원칙|절차|policy|rule|article|section)", ln, re.I) else "narrative")
            buf = [ln]
            buf_len = len(ln)
            continue
        if buf and buf_len + len(ln) + 1 > max_chars:
            _flush_buf(keep_overlap=True)
        buf.append(ln)
        buf_len += len(ln) + 1

    if buf:
        joined = "\n".join(buf).strip()
        if joined:
            if not chunks or joined != chunks[-1][1][-len(joined) :]:
                chunks.append((buf_kind, joined))

    if not chunks:
        return [(default_kind or "narrative", cleaned)]
    # Prepend document title heading context onto first chunk only if dropped
    if cur_heading and not any(cur_heading in c_txt for _, c_txt in chunks):
        first_k, first_t = chunks[0]
        chunks[0] = (first_k, f"{cur_heading}\n{first_t}")
    return chunks


def _inline_duplicates_table_fact(
    inline_key: str,
    canon_num: float | None,
    canon_unit: str,
    existing_facts: list[dict[str, Any]],
) -> bool:
    if canon_num is None:
        return False
    inl_low = inline_key.lower().strip()
    inl_tokens = {t for t in re.findall(r"[가-힣a-z0-9]+", inl_low) if len(t) >= 2}
    for ef in existing_facts:
        if "inline_metric" in (ef.get("tags") or []):
            continue
        e_num = ef.get("canonical_numeric_value", ef.get("numeric_value"))
        e_unit = ef.get("canonical_unit", ef.get("unit", ""))
        if e_num is None or e_unit != canon_unit:
            continue
        if abs(float(e_num) - float(canon_num)) > 1e-6:
            continue
        ek_low = str(ef.get("key", "")).lower().strip()
        if not ek_low:
            continue
        if ek_low in inl_low or inl_low in ek_low:
            return True
        ek_tokens = {t for t in re.findall(r"[가-힣a-z0-9]+", ek_low) if len(t) >= 2}
        if inl_tokens and ek_tokens and (inl_tokens & ek_tokens):
            return True
    return False


def route_dual_track(
    blocks: list[dict[str, Any]],
    source_doc: str,
    *,
    source_path: str = "",
    table_row_threshold: int = DEFAULT_TABLE_ROW_THRESHOLD,
    entity_hint: str = "",
    tags: list[str] | None = None,
    llm_client: Any = None,
    extractor_rules: dict[str, Any] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Route normalized blocks from any file type into A-path (JSON+exp), B-path (RAG), and qualitative clauses.

    Preserves `source_doc` linkage across A-path facts/tables, qualitative clauses, and B-path narrative chunks.
    """
    src_path = source_path or source_doc
    tag_list = tags or []
    a_facts: list[dict[str, Any]] = []
    a_tables: list[dict[str, Any]] = []
    b_chunks: list[dict[str, Any]] = []
    rejected_candidates: list[dict[str, Any]] = []

    full_doc_text = "\n".join(
        str(b.get("text", "")) for b in blocks if b.get("type") == "text"
    )

    text_blocks_for_inline: list[tuple[str, str]] = []

    # Pass 1: route tables, grids, and B-path narrative chunks first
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
            default_kind = str(block.get("chunk_kind", "") or "")
            split_parts = split_narrative_chunks(text, default_kind=default_kind)
            for p_idx, (c_kind, c_text) in enumerate(split_parts):
                cid_seed = f"{source_doc}:{loc}:{b_idx}" if len(split_parts) == 1 else f"{source_doc}:{loc}:{b_idx}:{p_idx}"
                cid = f"B-{sha1_16(cid_seed.encode('utf-8'))[:8]}"
                b_chunks.append(
                    {
                        "chunk_id": cid,
                        "source_doc": source_doc,
                        "source_path": src_path,
                        "loc": loc if len(split_parts) == 1 else f"{loc}/part_{p_idx + 1}",
                        "text": c_text,
                        "page": block.get("page"),
                        "linked_a_nodes": [],
                        "source_tag": tag_list[0] if tag_list else "",
                        "chunk_kind": c_kind,
                    }
                )
            text_blocks_for_inline.append((loc, text))

    # Pass 2: extract validated inline metrics deduplicated against ALL table facts in this doc
    existing_keys = {(f["key"].lower(), str(f["numeric_value"])) for f in a_facts}
    for loc, text in text_blocks_for_inline:
        accepted_inl, rejected_inl = extract_inline_metrics_with_audit(
            text, source_doc, loc, extractor_rules=extractor_rules
        )
        rejected_candidates.extend(rejected_inl)
        for m_item in accepted_inl:
            num_v, unit_v = _parse_numeric_and_unit(f"{m_item['value']}{m_item['unit']}")
            if num_v is None:
                continue
            canon_num, canon_unit = canonicalize_unit_value(num_v, unit_v)
            if (m_item["key"].lower(), str(num_v)) in existing_keys:
                rejected_candidates.append(
                    {
                        "key": m_item["key"],
                        "value": f"{m_item['value']}{m_item['unit']}",
                        "source_doc": source_doc,
                        "loc": loc,
                        "reason_code": "duplicate_inline_exact",
                    }
                )
                continue
            if _inline_duplicates_table_fact(m_item["key"], canon_num, canon_unit, a_facts):
                rejected_candidates.append(
                    {
                        "key": m_item["key"],
                        "value": f"{m_item['value']}{m_item['unit']}",
                        "source_doc": source_doc,
                        "loc": loc,
                        "reason_code": "duplicate_of_table_fact",
                    }
                )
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
                "canonical_numeric_value": canon_num,
                "canonical_unit": canon_unit,
                "as_of": as_of,
                "status": status,
                "entity": entity_hint or Path(source_doc).stem,
                "attributes": {},
                "prev_value": None,
                "prev_numeric_value": None,
                "prev_as_of": None,
                "tags": tag_list + ["inline_metric"],
                "exp": "",
            }
            inl_fact["exp"] = generate_exp(dict(inl_fact), m_item["snippet"], llm_client=llm_client)
            a_facts.append(dict(inl_fact))
            existing_keys.add((m_item["key"].lower(), str(num_v)))

    # Pass 3: extract structured qualitative policy/contract/procedure clauses
    qualitative_clauses = extract_qualitative_clauses(
        blocks, source_doc, src_path, entity_hint=entity_hint, tags=tag_list
    )

    # Link A-node IDs onto B-path chunks from the same source_doc
    all_a_ids = [f["node_id"] for f in a_facts] + [t["node_id"] for t in a_tables]
    for chunk in b_chunks:
        chunk["linked_a_nodes"] = list(all_a_ids)

    return {
        "a_facts": a_facts,
        "a_tables": a_tables,
        "b_chunks": b_chunks,
        "rejected_candidates": rejected_candidates,
        "qualitative_clauses": qualitative_clauses,
    }
