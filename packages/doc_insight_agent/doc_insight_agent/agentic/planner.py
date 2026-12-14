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


class DynamicWorkflowPlanner:
    """Plans initial and follow-up Re-Hop tool invocations based on query & intermediate findings."""

    def plan_initial_hop(
        self,
        query: str,
        *,
        playbook_config: dict[str, Any] | None = None,
        llm_client: Any = None,
    ) -> list[dict[str, Any]]:
        """Design Hop 1 tool steps dynamically for the incoming query."""
        steps: list[dict[str, Any]] = [
            {
                "tool": "OntologyExpandTool",
                "args": {"query": query, "max_hops": 2},
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 전수 탐색",
            },
            {
                "tool": "APathFactTool",
                "args": {},
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
            },
        ]

        # Include immediate B-path semantic retrieval if query already contains causal/context words
        q_low = query.lower()
        if any(p in q_low for p in _CAUSAL_PATTERNS) or len(query) > 25:
            steps.append(
                {
                    "tool": "BPathRagTool",
                    "args": {"query": query, "limit": 5},
                    "purpose": "B 경로 비정형 서술 및 원인 맥락 초기 탐색",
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
    ) -> list[dict[str, Any]] | None:
        """Inspect intermediate Hop findings and decide whether a follow-up Hop is required."""
        if hop_index >= max_hops:
            return None

        executed_sigs: set[str] = accumulated.get("executed_sigs", set())
        steps: list[dict[str, Any]] = []

        # Detect metric divergence in Hop 1 (e.g., revenue grew while profit declined)
        derived_metrics = accumulated.get("derived_metrics", [])
        divergent_signals = any(
            (dm.get("qoq_pct") or 0) > 0 for dm in derived_metrics
        ) and any((dm.get("qoq_pct") or 0) < 0 for dm in derived_metrics)

        q_low = query.lower()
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

        for tbl in a_tables:
            tid = str(tbl.get("node_id", ""))
            if tid and tid not in queried_table_ids:
                # Prefer CSV over SQLite duplicate if same row_count/columns, or run first unqueried relevant table
                t_sig = f"TabularQueryTool:{tid}"
                if t_sig not in executed_sigs:
                    steps.append(
                        {
                            "tool": "TabularQueryTool",
                            "args": {"table_meta": tbl, "context_terms": context_terms},
                            "purpose": f"대용량 테이블 '{tbl.get('table_name')}' 동적 Read-Only 집계 조회",
                        }
                    )
                    queried_table_ids.add(tid)
                    break  # One primary tabular drill-down per hop unless another hop is needed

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
            and any(p in q_low for p in _DEEP_READ_PATTERNS)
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

        if has_norm and not file_inspect_scheduled and not accumulated.get("file_inspect_fallback_done"):
            distinctive_tokens = _extract_distinctive_tokens(query)
            evidence_parts = [
                f"{f.get('key', '')} {f.get('value', '')} {f.get('exp', '')}"
                for f in accumulated.get("active_a_facts", [])
            ]
            evidence_parts.extend(str(c.get("text", "")) for c in accumulated.get("b_chunks", []))
            for fi in accumulated.get("file_inspect_results", []):
                evidence_parts.extend(str(h.get("excerpt", "")) for h in fi.get("hits", []))
            evidence_blob = " ".join(evidence_parts).lower()

            missing_tokens = [tok for tok in distinctive_tokens if tok.lower() not in evidence_blob]
            no_primary_evidence = (
                len(accumulated.get("active_a_facts", [])) == 0
                and len(accumulated.get("b_chunks", [])) == 0
            )
            grounded_missed = (
                bool(accumulated.get("file_inspect_grounded_done"))
                and not any(r.get("hits") for r in accumulated.get("file_inspect_results", []))
                and len(missing_tokens) >= 1
            )
            weak_long_tail = len(missing_tokens) >= 1 and not bool(
                accumulated.get("file_inspect_grounded_done")
            )

            if no_primary_evidence or grounded_missed or weak_long_tail:
                steps.append(
                    {
                        "tool": "FileInspectTool",
                        "args": {
                            "mode": "fallback_grep",
                            "excluded_source_docs": superseded_docs,
                            "query": query,
                            "query_terms": missing_tokens or distinctive_tokens,
                        },
                        "purpose": "미등록 롱테일 질의 대응 — 배제 문서 제외 전체 정규화 원문 폴백 Grep",
                    }
                )
                accumulated["file_inspect_fallback_done"] = True

        # Optional LLM dynamic planning enhancement when live LLM is active
        if llm_client is not None and not steps and hop_index < max_hops - 1:
            try:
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
