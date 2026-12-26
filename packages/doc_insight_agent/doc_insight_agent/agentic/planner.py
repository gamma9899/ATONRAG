"""Dynamic Workflow Planner (v2): builds query-adaptive tool plans & triggers dynamic Re-Hops."""

from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

_CAUSAL_PATTERNS = ("원인", "이유", "왜", "배경", "요인", "why", "cause", "reason", "driver")
_COMPARE_PATTERNS = ("변했", "비교", "대비", "추이", "증감", "변화", "qoq", "yoy", "trend", "change")
_DEEP_READ_PATTERNS = (
    "각주",
    "단서",
    "조항",
    "조건",
    "예외",
    "기한",
    "페널티",
    "납기",
    "전제",
    "인증",
    "세부",
    "일정",
    "계약",
    "리스크",
    "clause",
    "footnote",
    "condition",
    "deadline",
)
_GENERIC_QUERY_TOKENS = frozenset(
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
        "장비",
        "일정",
        "내용",
        "확인",
        "결과",
        "기준",
        "분기",
        "전년",
        "전분기",
        "당기",
        "변했고",
        "변화",
        "핵심",
        "특히",
        "원인",
        "이유",
        "영향",
        "현황",
        "전망",
        "추이",
        "분석",
        "도입",
        "이슈",
        "실적",
        "성과",
        "사업부별",
        "어땠어",
        "설명",
        "보여줘",
        "대비",
        "가장",
        "주요",
        "확정",
        "what",
        "why",
        "how",
        "explain",
        "impact",
        "trend",
        "show",
        "give",
        "summary",
    }
)
_JOSA_SUFFIXES = (
    "에서는",
    "에서도",
    "으로",
    "에서",
    "까지",
    "부터",
    "에게",
    "은",
    "는",
    "이",
    "가",
    "을",
    "를",
    "의",
    "에",
    "로",
    "과",
    "와",
    "도",
    "만",
)


def _extract_distinctive_tokens(query: str) -> list[str]:
    raw_words = re.findall(r"[가-힣A-Za-z0-9_]+", query)
    out: list[str] = []
    seen: set[str] = set()
    for w in raw_words:
        stem = w
        for suf in _JOSA_SUFFIXES:
            if w.endswith(suf) and len(w) > len(suf) + 1:
                stem = w[: -len(suf)]
                break
        if len(stem) < 2:
            continue
        low = stem.lower()
        if low in _GENERIC_QUERY_TOKENS or low in seen:
            continue
        seen.add(low)
        out.append(stem)
    return out


_VALID_TOOLS = frozenset(
    {
        "OntologyExpandTool",
        "APathFactTool",
        "BPathRagTool",
        "TabularQueryTool",
        "FileInspectTool",
        "CrossCheckTool",
    }
)


def _validate_llm_steps(raw_steps: Any, default_query: str) -> list[dict[str, Any]]:
    if not isinstance(raw_steps, list):
        return []
    out: list[dict[str, Any]] = []
    for item in raw_steps[:4]:
        if not isinstance(item, dict):
            continue
        t_name = str(item.get("tool") or "").strip()
        if t_name not in _VALID_TOOLS or t_name == "CrossCheckTool":
            continue
        args = item.get("args") if isinstance(item.get("args"), dict) else {}
        if t_name in ("OntologyExpandTool", "BPathRagTool") and not args.get("query"):
            args["query"] = default_query
        out.append(
            {
                "tool": t_name,
                "args": dict(args),
                "purpose": str(item.get("purpose") or f"LLM 계획 실행: {t_name}")[:120],
            }
        )
    return out


class DynamicWorkflowPlanner:
    """Plans initial and follow-up Re-Hop tool invocations based on query & intermediate findings."""

    def plan_initial_hop(
        self,
        query: str,
        *,
        playbook_config: dict[str, Any] | None = None,
        llm_client: Any = None,
        query_frame: dict[str, Any] | None = None,
        planner_policy: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Design Hop 1 tool steps dynamically for the incoming query (deterministic + optional LLM multi-tool)."""
        qf = query_frame or {}
        pp = planner_policy or {}
        is_simple = bool(qf.get("is_simple_fact_lookup", False)) and not bool(pp.get("relax_simple", False))
        simple_k = int(pp.get("simple_top_k_nodes", 12) or 12)
        multihop_k = int(pp.get("multihop_top_k_nodes", 45) or 45)
        fact_args: dict[str, Any] = {}
        if qf.get("time_scopes"):
            fact_args["time_scopes"] = list(qf["time_scopes"])
        if qf.get("target_entities"):
            fact_args["target_entities"] = list(qf["target_entities"])
        if is_simple and qf.get("measure_types"):
            fact_args["measure_types"] = list(qf["measure_types"])

        base_expand = {
            "tool": "OntologyExpandTool",
            "args": {
                "query": query,
                "max_hops": 1 if is_simple else 2,
                "top_k_nodes": simple_k if is_simple else multihop_k,
                "query_frame": qf,
            },
            "purpose": (
                "단건 정밀 조회 — 1-Hop RRF 키 군집 매칭"
                if is_simple
                else "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색"
            ),
        }

        if llm_client is not None and not is_simple:
            try:
                plan_msgs = [
                    {
                        "role": "system",
                        "content": (
                            "Return JSON {\"steps\": [{\"tool\": str, \"args\": {}, \"purpose\": str}]}. "
                            "Allowed tools: OntologyExpandTool, APathFactTool, BPathRagTool, TabularQueryTool, FileInspectTool."
                        ),
                    },
                    {
                        "role": "user",
                        "content": f"Query: {query}\nIntents: {qf.get('intents', [])}\nEntities: {qf.get('target_entities', [])}",
                    },
                ]
                parsed = llm_client.chat_json(plan_msgs, max_tokens=220)
                llm_steps = _validate_llm_steps((parsed or {}).get("steps"), query) if isinstance(parsed, dict) else []
                if llm_steps:
                    if not any(s["tool"] == "OntologyExpandTool" for s in llm_steps):
                        llm_steps.insert(0, base_expand)
                    return llm_steps
            except Exception as e:
                logger.debug("LLM initial planner fallback to deterministic: %s", e)

        steps: list[dict[str, Any]] = [
            base_expand,
            {
                "tool": "APathFactTool",
                "args": fact_args,
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
            },
        ]

        if is_simple:
            return steps

        # Include immediate B-path semantic retrieval for causal, policy, footnote, or longer queries
        q_low = query.lower()
        intents = set(qf.get("intents") or [])
        if (
            any(p in q_low for p in _CAUSAL_PATTERNS)
            or any(p in q_low for p in _DEEP_READ_PATTERNS)
            or ("footnote_audit" in intents)
            or len(query) > 25
            or bool(pp.get("force_deep_read", False))
        ):
            steps.append(
                {
                    "tool": "BPathRagTool",
                    "args": {"query": query, "limit": 5},
                    "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                }
            )
        return steps

    def plan_next_hop(
        self,
        query: str,
        hop_index: int,
        accumulated: dict[str, Any],
        *,
        max_hops: int = 3,
        playbook_config: dict[str, Any] | None = None,
        llm_client: Any = None,
        query_frame: dict[str, Any] | None = None,
        planner_policy: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]] | None:
        """Inspect intermediate Hop findings and decide whether a follow-up Hop is required."""
        if hop_index >= max_hops:
            return None

        pp = planner_policy or {}
        qf = query_frame or accumulated.get("query_frame") or {}
        is_simple = bool(qf.get("is_simple_fact_lookup", False)) and not bool(pp.get("relax_simple", False))
        q_low = query.lower()
        deep_terms = _DEEP_READ_PATTERNS + tuple(str(t).lower() for t in (pp.get("extra_deep_read_terms") or []))
        wants_deep = bool(pp.get("force_deep_read", False)) or any(p in q_low for p in deep_terms)

        # Short-circuit simple single-fact lookup in 1 hop ONLY when primary facts actually cover the query
        if is_simple and accumulated.get("active_a_facts") and not wants_deep:
            strict_ents = (qf.get("strict_constraints") or {}).get("entities") or []
            ev_low = " ".join(
                f"{f.get('key', '')} {f.get('exp', '')} {f.get('entity_scope', '')} {f.get('value', '')}"
                for f in accumulated.get("active_a_facts", [])
            ).lower()
            ev_nospace = ev_low.replace(" ", "")
            ent_ok = (not strict_ents) or any(
                e.lower() in ev_low or e.lower().replace(" ", "") in ev_nospace for e in strict_ents
            )
            # Exclude tenant entity hints / time tokens / generic words from distinctive coverage check
            d_toks = _extract_distinctive_tokens(query)
            pb_entity = str((playbook_config or {}).get("entity", "") or "").lower().strip()
            uncovered = [
                t
                for t in d_toks
                if not re.fullmatch(r"\d+(?:년|분기|월|일|q[1-4])?", t.lower())
                and t.lower() != pb_entity
                and t.lower() not in ev_low
            ]
            has_target_metric = bool(qf.get("target_metrics"))
            if ent_ok and has_target_metric and not uncovered:
                return None

        executed_sigs: set[str] = accumulated.get("executed_sigs", set())
        steps: list[dict[str, Any]] = []

        if not is_simple:
            # Detect metric divergence in Hop 1 (e.g., revenue grew while profit declined)
            derived_metrics = accumulated.get("derived_metrics", [])
            divergent_signals = any(
                (dm.get("qoq_pct") or 0) > 0 for dm in derived_metrics
            ) and any((dm.get("qoq_pct") or 0) < 0 for dm in derived_metrics)

            needs_causal = (
                any(p in q_low for p in _CAUSAL_PATTERNS)
                or any(p in q_low for p in _COMPARE_PATTERNS)
                or divergent_signals
            )

            # Trigger 1: Deep causal & cost/production drill-down via derived keywords
            derived_kws: list[str] = accumulated.get("derived_keywords", [])
            causal_subquery = " ".join(derived_kws[:6]) if derived_kws else query
            if needs_causal and not accumulated.get("causal_hop_done"):
                rag_sig = f"BPathRagTool:{causal_subquery}"
                if rag_sig not in executed_sigs:
                    steps.append(
                        {
                            "tool": "BPathRagTool",
                            "args": {"query": causal_subquery, "limit": 6},
                            "purpose": "중간 지표 변화 원인(비용·수율·맥락) 심층 RAG 탐색",
                        }
                    )
                accumulated["causal_hop_done"] = True

            # Trigger 2: Query uninspected A-path large tables (`a_table`) discovered in ontology network
            a_tables: list[dict[str, Any]] = accumulated.get("a_tables", [])
            queried_table_ids: set[str] = accumulated.get("queried_table_ids", set())
            b_texts = " ".join(str(c.get("text", "")) for c in accumulated.get("b_chunks", []))
            context_terms = [query] + derived_kws + re.findall(r"[가-힣A-Za-z0-9_]{2,}", b_texts)[:40]
            agg_op = str(qf.get("agg_op") or "mean")

            # Trigger 2a: Deterministic multi-table auto-join when 2 tables have distinct columns + shared key
            join_scheduled = False
            if len(a_tables) >= 2 and not accumulated.get("tabular_join_done"):
                join_cues = ("조인", "결합", "연계", "합쳐", "join", "merge", "combine")
                wants_join_cue = any(c in q_low for c in join_cues) or any(c in q_low for c in _COMPARE_PATTERNS)
                for i in range(len(a_tables)):
                    if join_scheduled:
                        break
                    left_tbl = a_tables[i]
                    l_cols = [str(c) for c in (left_tbl.get("columns") or []) if str(c).strip()]
                    l_set = set(l_cols)
                    if not l_set:
                        continue
                    for j in range(i + 1, len(a_tables)):
                        right_tbl = a_tables[j]
                        r_cols = [str(c) for c in (right_tbl.get("columns") or []) if str(c).strip()]
                        r_set = set(r_cols)
                        if not r_set:
                            continue
                        shared_cols = [c for c in l_cols if c in r_set]
                        l_only = l_set - r_set
                        r_only = r_set - l_set
                        if not shared_cols or not l_only or not r_only:
                            continue
                        mentions_both = any(c.lower() in q_low for c in l_only) and any(c.lower() in q_low for c in r_only)
                        if not (wants_join_cue or mentions_both):
                            continue
                        join_key = shared_cols[0]
                        for pref in ("plant", "line_id", "month", "period", "entity", "id", "공장", "라인", "기간"):
                            hit_k = next((c for c in shared_cols if pref in c.lower()), None)
                            if hit_k:
                                join_key = hit_k
                                break
                        l_id = str(left_tbl.get("node_id", ""))
                        r_id = str(right_tbl.get("node_id", ""))
                        j_sig = f"TabularQueryTool:JOIN:{l_id}:{r_id}"
                        if j_sig not in executed_sigs:
                            steps.append(
                                {
                                    "tool": "TabularQueryTool",
                                    "args": {
                                        "table_meta": left_tbl,
                                        "join_table_meta": right_tbl,
                                        "join_key": join_key,
                                        "context_terms": context_terms,
                                        "agg_op": agg_op,
                                    },
                                    "purpose": f"다중 테이블 '{left_tbl.get('table_name')}' ⋈ '{right_tbl.get('table_name')}' ({join_key}) 자동 조인 집계",
                                }
                            )
                            accumulated["tabular_join_done"] = True
                            if l_id:
                                queried_table_ids.add(l_id)
                            if r_id:
                                queried_table_ids.add(r_id)
                            join_scheduled = True
                            break

            if not join_scheduled:
                for tbl in a_tables:
                    tid = str(tbl.get("node_id", ""))
                    if tid and tid not in queried_table_ids:
                        t_sig = f"TabularQueryTool:{tid}"
                        if t_sig not in executed_sigs:
                            steps.append(
                                {
                                    "tool": "TabularQueryTool",
                                    "args": {"table_meta": tbl, "context_terms": context_terms, "agg_op": agg_op},
                                    "purpose": f"대용량 테이블 '{tbl.get('table_name')}' 동적 Read-Only 집계 조회",
                                }
                            )
                            queried_table_ids.add(tid)
                            break

        # Trigger 3 & 4: Ontology-Grounded Hybrid File Inspection (OGDA constrained read & long-tail fallback)
        has_norm = bool(accumulated.get("has_normalized_docs"))
        superseded_docs = sorted({str(d) for d in accumulated.get("superseded_source_docs", []) if d})
        superseded_set = set(superseded_docs)

        verified_docs: list[str] = []
        seen_docs: set[str] = set()
        for item in list(accumulated.get("active_a_facts", [])) + list(accumulated.get("b_chunks", [])):
            s_doc = str(item.get("source_doc", "")).strip()
            if s_doc and s_doc not in superseded_set and s_doc not in seen_docs:
                seen_docs.add(s_doc)
                verified_docs.append(s_doc)

        file_inspect_scheduled = False
        if (
            has_norm
            and not accumulated.get("file_inspect_grounded_done")
            and verified_docs
            and wants_deep
        ):
            steps.append(
                {
                    "tool": "FileInspectTool",
                    "args": {
                        "mode": "grounded_read",
                        "allowed_source_docs": verified_docs,
                        "excluded_source_docs": superseded_docs,
                        "query": query,
                        "query_terms": derived_kws[:8],
                    },
                    "purpose": "온톨로지 검증 문서 대상 원문 정밀 판독 (각주·단서조항·예외 조건 확인)",
                }
            )
            accumulated["file_inspect_grounded_done"] = True
            file_inspect_scheduled = True

        allow_fb = bool(pp.get("enable_fallback_grep", True))
        if has_norm and allow_fb and not file_inspect_scheduled and not accumulated.get("file_inspect_fallback_done"):
            distinctive_tokens = _extract_distinctive_tokens(query)
            evidence_parts = [
                f"{f.get('key', '')} {f.get('value', '')} {f.get('exp', '')}"
                for f in accumulated.get("active_a_facts", [])
            ]
            evidence_parts.extend(
                f"{cl.get('clause_title', '')} {cl.get('obligation_text', '')} {cl.get('exception_text', '')} {cl.get('deadline_or_threshold', '')}"
                for cl in accumulated.get("active_clauses", [])
            )
            evidence_parts.extend(str(c.get("text", "")) for c in accumulated.get("b_chunks", []))
            for fi in accumulated.get("file_inspect_results", []):
                evidence_parts.extend(str(h.get("excerpt", "")) for h in fi.get("hits", []))
            evidence_blob = " ".join(evidence_parts).lower()

            matched_concepts = {
                str(kw).lower()
                for kw in (
                    list(accumulated.get("query_keywords", []))
                    + list(accumulated.get("derived_keywords", []))
                    + list(qf.get("derived_query_concepts", []))
                )
            }
            missing_tokens = [tok for tok in distinctive_tokens if tok.lower() not in evidence_blob]

            def _is_unindexed_spec_or_entity(tok: str) -> bool:
                low = tok.lower()
                if low in matched_concepts or any(low in mc or mc in low for mc in matched_concepts if len(mc) >= 2):
                    return False
                # Alphanumeric spec/model code (e.g. UL9540A, Model-XK9)
                if re.search(r"[A-Za-z]", tok) and re.search(r"\d", tok):
                    return True
                # Unmatched multi-char domain noun not covered by ontology concepts/aliases
                if len(tok) >= 3 and not re.fullmatch(r"\d+(?:년|분기|월|일)?", tok):
                    return True
                return False

            unindexed_tokens = [tok for tok in missing_tokens if _is_unindexed_spec_or_entity(tok)]
            no_primary_evidence = (
                len(accumulated.get("active_a_facts", [])) == 0
                and len(accumulated.get("active_clauses", [])) == 0
                and len(accumulated.get("b_chunks", [])) == 0
                and len(accumulated.get("tabular_results", [])) == 0
            )
            grounded_missed = (
                bool(accumulated.get("file_inspect_grounded_done"))
                and not any(r.get("hits") for r in accumulated.get("file_inspect_results", []))
                and len(missing_tokens) >= 1
                and not (bool(accumulated.get("active_clauses")) and not unindexed_tokens)
            )
            # Only trigger weak_long_tail when genuine unindexed entity/spec tokens exist
            # and aren't already answered by matched primary concepts or qualitative clauses/chunks.
            has_qualitative_hit = bool(accumulated.get("active_clauses")) or bool(accumulated.get("b_chunks"))
            weak_long_tail = (
                len(unindexed_tokens) >= 1
                and not bool(accumulated.get("file_inspect_grounded_done"))
                and not (has_qualitative_hit and not any(re.search(r"[A-Za-z]", t) and re.search(r"\d", t) for t in unindexed_tokens))
                and (
                    len(accumulated.get("query_keywords", [])) == 0
                    or len(qf.get("target_metrics", [])) == 0
                    or any(re.search(r"[A-Za-z]", t) and re.search(r"\d", t) for t in unindexed_tokens)
                )
            )

            if no_primary_evidence or grounded_missed or weak_long_tail:
                reason = (
                    "no_primary_evidence"
                    if no_primary_evidence
                    else ("grounded_missed" if grounded_missed else "unindexed_distinctive_token")
                )
                gap_tokens = unindexed_tokens or missing_tokens or distinctive_tokens
                accumulated["fallback_reason"] = reason
                accumulated["fallback_gap_tokens"] = list(gap_tokens)
                steps.append(
                    {
                        "tool": "FileInspectTool",
                        "args": {
                            "mode": "fallback_grep",
                            "excluded_source_docs": superseded_docs,
                            "query": query,
                            "query_terms": gap_tokens,
                        },
                        "purpose": "미등록 롱테일 질의 대응 — 배제 문서 제외 전체 정규화 원문 폴백 Grep",
                    }
                )
                accumulated["file_inspect_fallback_done"] = True

        # Optional LLM dynamic multi-tool re-planning enhancement when live LLM is active
        if llm_client is not None and not steps and hop_index < max_hops - 1:
            try:
                if hasattr(llm_client, "chat_json"):
                    parsed = llm_client.chat_json(
                        [
                            {
                                "role": "system",
                                "content": (
                                    "Decide if follow-up tool steps are needed. Return JSON "
                                    '{"done": bool, "steps": [{"tool": str, "args": {}, "purpose": str}]}. '
                                    "Allowed tools: OntologyExpandTool, APathFactTool, BPathRagTool, TabularQueryTool, FileInspectTool."
                                ),
                            },
                            {
                                "role": "user",
                                "content": (
                                    f"Query: {query}\n"
                                    f"Facts={len(accumulated.get('active_a_facts', []))}, "
                                    f"Clauses={len(accumulated.get('active_clauses', []))}, "
                                    f"Chunks={len(accumulated.get('b_chunks', []))}, "
                                    f"Tables={len(accumulated.get('tabular_results', []))}."
                                ),
                            },
                        ],
                        max_tokens=180,
                    )
                    if isinstance(parsed, dict) and not parsed.get("done", True):
                        llm_steps = _validate_llm_steps(parsed.get("steps"), query)
                        for ls in llm_steps:
                            sig = f"{ls['tool']}:{ls['args'].get('query', '')}"
                            if sig not in executed_sigs:
                                steps.append(ls)
                if not steps:
                    prompt = (
                        f"Query: {query}\n"
                        f"Facts found: {len(accumulated.get('active_a_facts', []))}, "
                        f"Chunks found: {len(accumulated.get('b_chunks', []))}.\n"
                        "If an additional focused sub-query is needed, return it as 1 short line; else return DONE."
                    )
                    resp = str(llm_client.chat([{"role": "user", "content": prompt}], max_tokens=60)).strip()
                    if resp and "DONE" not in resp.upper():
                        sub_sig = f"BPathRagTool:{resp}"
                        if sub_sig not in executed_sigs:
                            steps.append(
                                {
                                    "tool": "BPathRagTool",
                                    "args": {"query": resp, "limit": 4},
                                    "purpose": f"LLM 동적 Re-Hop 탐색: {resp[:40]}",
                                }
                            )
            except Exception as e:
                logger.debug("Optional LLM replanner skipped: %s", e)

        return steps if steps else None
