"""Query Semantic Frame Parser & Post-Search Abstention Gate (P1-W2).

Deterministically parses user intent, time scopes, measure types, structural
entity constraints, aggregation ops, and sub-queries (with optional LLM JSON
enhancement). Runs `evaluate_abstention()` strictly AFTER primary KG/vector
retrieval and bounded `fallback_grep`, immediately BEFORE answer synthesis.

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Literal, TypedDict

from doc_index_tool.embedder import tokenize_text

from doc_insight_agent.decompose import _rule_based_decompose

logger = logging.getLogger(__name__)

IntentType = Literal[
    "fact_lookup",
    "causal_diagnosis",
    "trend_compare",
    "tabular_agg",
    "footnote_audit",
    "conflict_audit",
    "guidance_outlook",
]


class QueryFrame(TypedDict, total=False):
    raw_query: str
    intents: list[IntentType]
    primary_intent: IntentType
    target_entities: list[str]
    target_metrics: list[str]
    derived_query_concepts: list[str]
    time_scopes: list[str]
    measure_types: list[str]
    agg_op: str | None
    sub_queries: list[str]
    strict_constraints: dict[str, list[str]]
    is_simple_fact_lookup: bool
    parse_mode: Literal["deterministic", "llm"]
    resolved_query: str
    inherited_from_session: list[str]


_CONCEPT_EXPANSION_GROUPS: tuple[tuple[str, ...], ...] = (
    ("탑라인", "매출", "매출액", "총매출", "revenue", "sales", "top-line"),
    ("바텀라인", "당기순이익", "순이익", "net income", "net profit"),
    ("영업이익", "영업손익", "operating profit", "ebit"),
    ("수익성", "마진", "영업이익률", "profitability", "margin", "opm"),
    ("현금 지출", "설비투자", "자본지출", "시설투자", "capex", "capital expenditure"),
    ("원가", "제조원가", "원재료", "단가", "cost", "cogs"),
    ("수율", "생산수율", "yield"),
    ("불량", "불량률", "defect", "scrap"),
    ("원격근무", "재택근무", "remote work", "telework", "wfh"),
    ("노트북", "단말기", "기기", "laptop", "device", "endpoint"),
    ("잃어버", "분실", "lost", "stolen", "신고", "보안관제센터", "SOC"),
    ("초기화", "와이프", "remote wipe", "wipe"),
    ("각주", "단서", "조항", "예외", "인증", "기한", "footnote", "clause", "waiver", "exception"),
    ("수주", "계약", "파이프라인", "order", "contract", "backlog"),
)


def expand_query_concepts(
    query: str,
    query_frame: dict[str, Any] | None = None,
    *,
    llm_client: Any = None,
    max_terms: int = 10,
) -> list[str]:
    """Derive synonym and conceptual keywords for zero-lexical-overlap matching."""
    q_low = str(query or "").lower()
    q_compact = q_low.replace(" ", "")
    seed_terms = [q_low] + [str(m).lower() for m in ((query_frame or {}).get("target_metrics") or [])]
    derived: list[str] = []
    seen: set[str] = set()

    for grp in _CONCEPT_EXPANSION_GROUPS:
        hit = any(
            (g.lower() in s or g.lower().replace(" ", "") in q_compact)
            for g in grp
            for s in seed_terms
            if len(g) >= 2
        )
        if not hit:
            continue
        for cand in grp:
            c_low = cand.lower()
            if c_low in seen or c_low in q_low:
                continue
            seen.add(c_low)
            derived.append(cand)
            if len(derived) >= max_terms:
                return derived

    if llm_client is not None and len(derived) < max_terms:
        try:
            prompt = (
                f"Generate up to 5 synonymous or domain-equivalent Korean/English keywords "
                f"to match structured enterprise data fields for this query:\n{query}\n"
                "Return comma-separated keywords only."
            )
            resp = str(llm_client.chat([{"role": "user", "content": prompt}], max_tokens=80))
            for tok in resp.split(","):
                clean = tok.strip()
                if clean and len(clean) >= 2 and clean.lower() not in seen and clean.lower() not in q_low:
                    seen.add(clean.lower())
                    derived.append(clean)
                    if len(derived) >= max_terms:
                        break
        except Exception:
            pass
    return derived


_CAUSAL_CUES = ("원인", "이유", "왜", "배경", "요인", "악화", "하락", "급등", "why", "cause", "reason", "driver")
_TREND_CUES = ("변했", "비교", "대비", "추이", "증감", "변화", "qoq", "yoy", "trend", "change", "compare", "vs")
_TABULAR_CUES = ("평균", "합계", "총합", "최대", "최소", "건수", "라인별", "공장별", "부서별", "집계", "average", "mean", "sum", "total", "max", "min", "count", "group by")
_FOOTNOTE_CUES = ("각주", "단서", "조항", "조건", "예외", "기한", "페널티", "납기", "인증", "계약", "footnote", "clause", "condition", "deadline", "waiver", "deferral")
_CONFLICT_CUES = ("초안", "임시", "잠정", "충돌", "버전", "최종본", "배제", "구버전", "draft", "provisional", "conflict", "reconcile", "superseded", "caveat")
_GUIDANCE_CUES = ("가이던스", "목표", "전망", "예상", "계획", "예산", "guidance", "target", "outlook", "forecast", "budget", "plan")

_GENERIC_ENTITY_PREFIXES = frozenset(
    {
        "공장별",
        "사업부별",
        "법인별",
        "지사별",
        "센터별",
        "신규라인",
        "생산라인",
        "전체공장",
        "각공장",
        "해당공장",
        "주요공장",
        "모든공장",
        "전사",
        "전체",
        "신규",
        "기존",
        "해당",
        "모든",
    }
)
_ENTITY_SUFFIX_KO_RE = re.compile(r"([가-힣A-Za-z0-9]{2,12}(?:공장|사업부|법인|지사|센터|연구소|본사))(?![가-힣A-Za-z0-9]*별)")
_ENTITY_EN_RE = re.compile(r"\b([A-Z][a-zA-Z0-9]+(?:\s+[A-Z0-9][a-zA-Z0-9]*)?\s+(?:Plant|Factory|Division|Branch|Site))\b")

_FULL_QUARTER_RE = re.compile(r"(20\d{2})\s*(?:년\s*([1-4])\s*분기|[qQ]([1-4]))")
_QUARTER_ONLY_RE = re.compile(r"(?:^|[^0-9])([1-4])\s*(?:분기|[qQ](?![a-zA-Z0-9]))")
_Q_PREFIX_ONLY_RE = re.compile(r"(?:^|[^0-9a-zA-Z])[qQ]([1-4])(?![0-9a-zA-Z])")
_YEAR_ONLY_RE = re.compile(r"(?<!\d)(20\d{2})(?:\s*년|(?![0-9qQ]))")

_DISTINCTIVE_STOPWORDS = frozenset(
    {
        "알려줘",
        "어떻게",
        "뭐야",
        "있는지",
        "있어",
        "관련",
        "대해",
        "대한",
        "비교",
        "정리",
        "요약",
        "언제야",
        "언제",
        "얼마",
        "얼마야",
        "무엇",
        "어디",
        "경우",
        "이유",
        "원인",
        "내용",
        "확인",
        "결과",
        "보여줘",
        "찾아줘",
        "설명",
        "분석",
        "확정",
        "기준",
        "전분기",
        "전년",
        "당기",
        "분기",
        "what",
        "when",
        "where",
        "how",
        "why",
        "about",
        "the",
        "and",
        "for",
        "with",
        "show",
        "find",
        "check",
    }
)


def _infer_default_year(store: Any = None, playbook_config: dict[str, Any] | None = None) -> str:
    hint = str(((playbook_config or {}).get("params_hint") or {}).get("time_scope", "") or "")
    m = re.match(r"^(20\d{2})", hint)
    if m:
        return m.group(1)
    if store is not None:
        year_counts: dict[str, int] = {}
        try:
            for node in store.list_nodes(kind="a_fact"):
                as_of = str(node.get("as_of", "") or "")
                my = re.match(r"^(20\d{2})", as_of)
                if my:
                    year_counts[my.group(1)] = year_counts.get(my.group(1), 0) + 1
        except Exception:
            pass
        if year_counts:
            return max(year_counts, key=lambda y: year_counts[y])
    return ""


def _extract_time_scopes(
    query: str,
    *,
    default_year: str = "",
) -> tuple[list[str], list[str]]:
    """Return (normalized_time_scopes, strict_time_scopes)."""
    scopes: list[str] = []
    strict: list[str] = []
    seen_years: list[str] = []

    def _add(val: str, is_strict: bool) -> None:
        if val and val not in scopes:
            scopes.append(val)
        if is_strict and val and val not in strict:
            strict.append(val)

    # 1. Explicit full year+quarter (always strict)
    consumed_spans: list[tuple[int, int]] = []
    for m in _FULL_QUARTER_RE.finditer(query):
        year = m.group(1)
        q = m.group(2) or m.group(3)
        if year not in seen_years:
            seen_years.append(year)
        _add(f"{year}Q{q}", is_strict=True)
        consumed_spans.append(m.span())

    def _in_consumed(start: int, end: int) -> bool:
        return any(cs <= start and end <= ce for cs, ce in consumed_spans)

    # 2. Standalone years (strict when not already part of a full quarter)
    for m in _YEAR_ONLY_RE.finditer(query):
        if _in_consumed(*m.span()):
            continue
        year = m.group(1)
        if year not in seen_years:
            seen_years.append(year)
        # Only add standalone year if no explicit quarter with that year was already recorded
        if not any(sc.startswith(f"{year}Q") for sc in scopes):
            _add(year, is_strict=True)

    # 3. Quarter-only mentions bind to year seen in query or default_year
    bind_year = seen_years[0] if seen_years else default_year
    for pat in (_QUARTER_ONLY_RE, _Q_PREFIX_ONLY_RE):
        for m in pat.finditer(query):
            if _in_consumed(*m.span()):
                continue
            q = m.group(1)
            if bind_year:
                val = f"{bind_year}Q{q}"
                # Strict only if year was explicitly stated in query
                _add(val, is_strict=bool(seen_years))
                # If standalone year was previously added as fallback, keep it out of scopes/strict? No, refine:
                if bind_year in scopes and val != bind_year:
                    scopes.remove(bind_year)
                if bind_year in strict and val != bind_year:
                    strict.remove(bind_year)

    return scopes, strict


def _detect_agg_op(q_low: str) -> str | None:
    if any(tok in q_low for tok in ("합계", "총합", "sum", "total")):
        return "sum"
    if any(tok in q_low for tok in ("중앙값", "median")):
        return "median"
    if any(tok in q_low for tok in ("최대", "최고", "max", "highest")):
        return "max"
    if any(tok in q_low for tok in ("최소", "최저", "min", "lowest")):
        return "min"
    if any(tok in q_low for tok in ("평균", "average", "mean", "avg")):
        return "mean"
    if any(tok in q_low for tok in ("건수", "개수", "count")):
        return "count"
    return None


def _detect_measure_types(q_low: str) -> list[str]:
    types: list[str] = []
    if any(t in q_low for t in ("목표", "target")):
        types.append("target")
    if any(t in q_low for t in ("가이던스", "전망", "guidance", "outlook")):
        types.append("guidance")
    if any(t in q_low for t in ("예산", "capex", "설비투자", "budget")):
        types.append("budget")
    if any(t in q_low for t in ("예상", "추정", "forecast", "estimate")):
        types.append("estimate")
    if any(t in q_low for t in ("확정", "실적", "actual", "confirmed", "audited")):
        if "actual" not in types:
            types.append("actual")
    return types


def _detect_entities(query: str) -> list[str]:
    entities: list[str] = []
    for m in _ENTITY_SUFFIX_KO_RE.finditer(query):
        raw = m.group(1).strip()
        if raw in _GENERIC_ENTITY_PREFIXES:
            continue
        if any(raw.startswith(p) for p in ("신규", "기존", "각", "모든", "전체", "해당", "주요")) and len(raw) <= 4:
            continue
        if raw not in entities:
            entities.append(raw)
    for m in _ENTITY_EN_RE.finditer(query):
        raw = re.sub(r"\s+", " ", m.group(1)).strip()
        if raw.lower().startswith(("each ", "all ", "every ", "the ", "this ")):
            continue
        if raw not in entities:
            entities.append(raw)
    return entities


def _match_known_metrics(
    query: str,
    *,
    store: Any = None,
    playbook_config: dict[str, Any] | None = None,
) -> list[str]:
    q_low = query.lower()
    q_tokens = set(tokenize_text(query))
    candidates: list[str] = []
    if store is not None:
        try:
            for cn in store.list_nodes(kind="concept"):
                lbl = str(cn.get("label", "")).strip()
                if lbl and lbl not in candidates:
                    candidates.append(lbl)
        except Exception:
            pass
    if playbook_config:
        for k in (playbook_config.get("concept_expansions") or {}).keys():
            ks = str(k).strip()
            if ks and ks not in candidates:
                candidates.append(ks)
        for canon, al_list in (playbook_config.get("aliases") or {}).items():
            cs = str(canon).strip()
            if cs and cs not in candidates:
                candidates.append(cs)
            for al in al_list or []:
                al_low = str(al).strip().lower()
                if al_low and (al_low in q_low or al_low in q_tokens):
                    if cs and cs not in candidates:
                        candidates.append(cs)

    matched: list[str] = []
    for cand in candidates:
        c_low = cand.lower()
        if len(c_low) < 2:
            continue
        c_toks = set(tokenize_text(cand))
        if c_low in q_low or (c_toks and c_toks.issubset(q_tokens)):
            if cand not in matched:
                matched.append(cand)
    # Also promote canonical alias target when an alias matched verbatim
    if playbook_config:
        for canon, al_list in (playbook_config.get("aliases") or {}).items():
            cs = str(canon).strip()
            for al in al_list or []:
                al_low = str(al).strip().lower()
                if al_low and len(al_low) >= 2 and (al_low in q_low or al_low in q_tokens):
                    if cs and cs not in matched:
                        matched.append(cs)
    return matched


_COREF_CUES = (
    "거기",
    "그 공장",
    "해당 공장",
    "그 수치",
    "그때",
    "같은 분기",
    "그럼",
    "그러면",
    "원인은",
    "이유는",
    "왜",
    "자세히",
    "전분기 대비",
    "there",
    "that plant",
    "that quarter",
    "same period",
    "why did it",
    "what about",
    "its ",
)


def parse_query_frame(
    query: str,
    *,
    store: Any = None,
    playbook_config: dict[str, Any] | None = None,
    llm_client: Any = None,
    session_context: dict[str, Any] | None = None,
) -> QueryFrame:
    """Parse user query into structured QueryFrame (deterministic + optional LLM JSON + multi-turn coref)."""
    q_clean = str(query or "").strip()
    q_low = q_clean.lower()

    intents: list[IntentType] = []
    if any(c in q_low for c in _CAUSAL_CUES):
        intents.append("causal_diagnosis")
    if any(c in q_low for c in _TREND_CUES):
        intents.append("trend_compare")
    if any(c in q_low for c in _TABULAR_CUES):
        intents.append("tabular_agg")
    if any(c in q_low for c in _FOOTNOTE_CUES):
        intents.append("footnote_audit")
    if any(c in q_low for c in _CONFLICT_CUES):
        intents.append("conflict_audit")
    if any(c in q_low for c in _GUIDANCE_CUES):
        intents.append("guidance_outlook")
    if not intents:
        intents.append("fact_lookup")

    # Priority order for primary_intent
    priority: list[IntentType] = [
        "causal_diagnosis",
        "conflict_audit",
        "footnote_audit",
        "tabular_agg",
        "trend_compare",
        "guidance_outlook",
        "fact_lookup",
    ]
    primary_intent: IntentType = next((p for p in priority if p in intents), "fact_lookup")

    default_year = _infer_default_year(store=store, playbook_config=playbook_config)
    time_scopes, strict_times = _extract_time_scopes(q_clean, default_year=default_year)
    measure_types = _detect_measure_types(q_low)
    agg_op = _detect_agg_op(q_low)
    target_entities = _detect_entities(q_clean)
    target_metrics = _match_known_metrics(q_clean, store=store, playbook_config=playbook_config)
    sub_queries = _rule_based_decompose(q_clean, budget_cap=4)

    # Multi-turn coreference resolution using prior session context
    inherited: list[str] = []
    resolved_parts: list[str] = []
    if session_context and any(cue in q_low for cue in _COREF_CUES):
        if not target_entities:
            last_ents = [str(e).strip() for e in (session_context.get("last_entities") or []) if str(e).strip()]
            if last_ents:
                target_entities = list(last_ents)
                inherited.append("target_entities")
                resolved_parts.extend(last_ents[:2])
        if not time_scopes:
            last_ts = [str(t).strip() for t in (session_context.get("last_time_scopes") or []) if str(t).strip()]
            if last_ts:
                time_scopes = list(last_ts)
                inherited.append("time_scopes")
                resolved_parts.extend(last_ts[:1])
        if not target_metrics:
            last_m = [str(m).strip() for m in (session_context.get("last_metrics") or []) if str(m).strip()]
            if last_m:
                target_metrics = list(last_m[:2])
                inherited.append("target_metrics")
    resolved_query = f"{q_clean} ({' '.join(resolved_parts)})".strip() if resolved_parts else q_clean

    has_non_actual = any(mt != "actual" for mt in measure_types)
    is_simple = (
        intents == ["fact_lookup"]
        and len(sub_queries) <= 1
        and len(q_clean) <= 45
        and len(time_scopes) <= 1
        and not has_non_actual
        and agg_op is None
        and not inherited
    )
    if is_simple and not measure_types:
        measure_types = ["actual"]

    strict_constraints: dict[str, list[str]] = {}
    if strict_times:
        strict_constraints["time_scopes"] = strict_times
    if target_entities:
        strict_constraints["entities"] = list(target_entities)

    # Active domain-agnostic synonym / concept expansion for zero-lexical-overlap matching
    derived_query_concepts = expand_query_concepts(q_clean, {"target_metrics": target_metrics}, llm_client=llm_client)

    frame: QueryFrame = {
        "raw_query": q_clean,
        "resolved_query": resolved_query,
        "inherited_from_session": inherited,
        "intents": intents,
        "primary_intent": primary_intent,
        "target_entities": target_entities,
        "target_metrics": target_metrics,
        "derived_query_concepts": derived_query_concepts,
        "time_scopes": time_scopes,
        "measure_types": measure_types,
        "agg_op": agg_op,
        "sub_queries": sub_queries,
        "strict_constraints": strict_constraints,
        "is_simple_fact_lookup": is_simple,
        "parse_mode": "deterministic",
    }

    if llm_client is not None:
        try:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "Extract a JSON query frame with optional keys: intents, primary_intent, "
                        "target_entities, target_metrics, time_scopes (YYYYQN or YYYY), "
                        "measure_types (actual/target/guidance/estimate/budget), agg_op."
                    ),
                },
                {"role": "user", "content": resolved_query},
            ]
            parsed = llm_client.chat_json(messages, max_tokens=256)
            if isinstance(parsed, dict):
                valid_intents = {
                    "fact_lookup",
                    "causal_diagnosis",
                    "trend_compare",
                    "tabular_agg",
                    "footnote_audit",
                    "conflict_audit",
                    "guidance_outlook",
                }
                if isinstance(parsed.get("intents"), list):
                    llm_intents = [i for i in parsed["intents"] if i in valid_intents]
                    if llm_intents:
                        frame["intents"] = llm_intents  # type: ignore[assignment]
                        frame["primary_intent"] = llm_intents[0]  # type: ignore[assignment]
                if isinstance(parsed.get("time_scopes"), list) and parsed["time_scopes"]:
                    merged_ts = list(dict.fromkeys(frame["time_scopes"] + [str(t) for t in parsed["time_scopes"] if t]))
                    frame["time_scopes"] = merged_ts
                if isinstance(parsed.get("target_entities"), list) and parsed["target_entities"]:
                    frame["target_entities"] = list(
                        dict.fromkeys(frame["target_entities"] + [str(e) for e in parsed["target_entities"] if e])
                    )
                if isinstance(parsed.get("target_metrics"), list) and parsed["target_metrics"]:
                    frame["target_metrics"] = list(
                        dict.fromkeys(frame["target_metrics"] + [str(m) for m in parsed["target_metrics"] if m])
                    )
                frame["parse_mode"] = "llm"
        except Exception as e:
            logger.debug("LLM QueryFrame parsing failed, keeping deterministic frame: %s", e)

    return frame


def _time_scope_matches_blob(scope: str, blob: str, fact_periods: set[str]) -> bool:
    s_low = scope.lower()
    if s_low in fact_periods:
        return True
    if s_low in blob:
        return True
    m_q = re.match(r"^(20\d{2})q([1-4])$", s_low)
    if m_q:
        yy, q = m_q.group(1), m_q.group(2)
        if f"{yy}년 {q}분기" in blob or f"{yy}년{q}분기" in blob or f"{yy}-q{q}" in blob:
            return True
    return False


def _distinctive_tokens(query: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for tok in tokenize_text(query):
        low = tok.lower()
        if len(low) < 2 or low in _DISTINCTIVE_STOPWORDS or low in seen:
            continue
        if re.fullmatch(r"\d+(?:년|분기|월|일|q[1-4])?", low):
            continue
        seen.add(low)
        out.append(low)
    return out


def evaluate_abstention(
    query_frame: QueryFrame,
    accumulated: dict[str, Any],
) -> dict[str, Any]:
    """Post-search abstention gate executed AFTER primary retrieval and bounded fallback_grep."""
    active_facts = accumulated.get("active_a_facts", []) or []
    b_chunks = accumulated.get("b_chunks", []) or []
    tab_results = accumulated.get("tabular_results", []) or []
    fi_results = accumulated.get("file_inspect_results", []) or []

    fi_hits: list[dict[str, Any]] = []
    for fi in fi_results:
        fi_hits.extend(fi.get("hits", []) or [])

    total_evidence = len(active_facts) + len(b_chunks) + len(tab_results) + len(fi_hits)
    if total_evidence == 0:
        return {
            "abstained": True,
            "reason": "no_matching_evidence",
            "unmatched_constraints": [],
            "message": "요청하신 조건과 일치하는 근거 데이터를 검증된 원천 문서에서 찾지 못했습니다.",
        }

    # Build unified evidence text & period set from ALL grounded channels (including file_inspect hits)
    blob_parts: list[str] = []
    fact_periods: set[str] = set()
    for f in active_facts:
        for pk in ("as_of", "prev_as_of"):
            pv = str(f.get(pk, "") or "").strip().lower()
            if pv:
                fact_periods.add(pv)
                my = re.match(r"^(20\d{2})", pv)
                if my:
                    fact_periods.add(my.group(1))
        blob_parts.append(
            f"{f.get('key', '')} {f.get('value', '')} {f.get('exp', '')} "
            f"{f.get('source_doc', '')} {f.get('entity_scope', '')} {f.get('attributes', {})}"
        )
    for ch in b_chunks:
        blob_parts.append(f"{ch.get('text', '')} {ch.get('source_doc', '')}")
    for tr in tab_results:
        blob_parts.append(f"{tr.get('table_name', '')} {tr.get('applied_filter', '')} {tr.get('groups', {})}")
        for gk in (tr.get("groups") or {}).keys():
            g_low = str(gk).lower()
            fact_periods.add(g_low)
            my = re.match(r"^(20\d{2})", g_low)
            if my:
                fact_periods.add(my.group(1))
    for h in fi_hits:
        blob_parts.append(f"{h.get('excerpt', '')} {h.get('source_doc', '')}")

    evidence_blob = " ".join(blob_parts).lower()
    strict = query_frame.get("strict_constraints") or {}
    unmatched: list[str] = []

    # Check strict time scopes (e.g. 2030Q4 / 2030)
    strict_times = strict.get("time_scopes") or []
    if strict_times:
        if not any(_time_scope_matches_blob(ts, evidence_blob, fact_periods) for ts in strict_times):
            unmatched.extend(f"time_scope:{ts}" for ts in strict_times)
            return {
                "abstained": True,
                "reason": "unmatched_time_scope",
                "unmatched_constraints": unmatched,
                "message": (
                    f"요청하신 시점({', '.join(strict_times)})에 해당하는 검증된 근거 데이터를 "
                    "보유 문서에서 찾을 수 없어 무관한 기간 수치는 제시하지 않았습니다."
                ),
            }

    # Check strict facility/entity constraints (e.g. nonexistent plant name)
    strict_entities = strict.get("entities") or []
    if strict_entities:
        ent_matched = False
        for ent in strict_entities:
            e_low = ent.lower()
            e_nospace = re.sub(r"\s+", "", e_low)
            blob_nospace = re.sub(r"\s+", "", evidence_blob)
            if e_low in evidence_blob or e_nospace in blob_nospace:
                ent_matched = True
                break
        if not ent_matched:
            unmatched.extend(f"entity:{e}" for e in strict_entities)
            return {
                "abstained": True,
                "reason": "unmatched_entity",
                "unmatched_constraints": unmatched,
                "message": (
                    f"요청하신 대상({', '.join(strict_entities)})과 일치하는 검증된 근거 데이터를 "
                    "보유 문서에서 찾을 수 없어 무관한 대상 수치는 제시하지 않았습니다."
                ),
            }

    # If fallback_grep ran and found 0 hits, check whether any distinctive token exists in primary evidence
    fb_ran = any(fi.get("mode") == "fallback_grep" for fi in fi_results)
    if fb_ran and len(fi_hits) == 0:
        d_toks = _distinctive_tokens(str(query_frame.get("raw_query", "")))
        if d_toks and not any(t in evidence_blob for t in d_toks):
            return {
                "abstained": True,
                "reason": "no_matching_evidence",
                "unmatched_constraints": [f"token:{t}" for t in d_toks[:5]],
                "message": (
                    "1차 온톨로지·벡터 검색과 안전 원문 폴백 탐색 모두에서 질의와 일치하는 "
                    "근거를 찾을 수 없어 답변을 보류했습니다."
                ),
            }

    return {
        "abstained": False,
        "reason": "",
        "unmatched_constraints": [],
        "message": "",
    }
