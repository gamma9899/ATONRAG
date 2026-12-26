"""Layer 5 Evaluation — Deterministic Answer Verifier + RAGAS 4-Axis Evaluator (P2-W2).

Computes deterministic numeric exactness, citation grounding, forbidden leak rate
(excluding explicit audit/exclusion lines), abstention accuracy, and RAGAS 4 axes
(`faithfulness`, `answer_relevancy`, `context_precision`, `context_recall`) using:
  1. Optional `ragas` library adapter (`use_ragas=True`, lazy import with safe fallback)
  2. Optional live `llm_client` JSON judge
  3. Deterministic offline proxy (default, zero network/LLM)
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_EXCLUSION_CLAUSE_WORDS = ("배제", "제외", "초안", "잠정", "구버전", "폐기", "superseded", "excluded", "draft")
_CITATION_FILE_RE = re.compile(r"`([^`]+\.(?:pptx|xlsx|docx|pdf|csv|sqlite))`")


def _norm_num_text(text: str) -> str:
    return str(text or "").replace(",", "").lower()


def _token_present(token: str, blob: str) -> bool:
    t_norm = _norm_num_text(token).strip()
    if not t_norm:
        return True
    b_norm = _norm_num_text(blob)
    if re.fullmatch(r"\d+(?:\.\d+)?", t_norm):
        return bool(re.search(rf"(?<!\d){re.escape(t_norm)}(?!\d)", b_norm))
    return t_norm in b_norm


def _tokenize_simple(text: str) -> set[str]:
    return {t.lower() for t in re.findall(r"[가-힣A-Za-z0-9_]{2,}", str(text or ""))}


def _compute_deterministic_ragas_proxy(
    case: dict[str, Any],
    result: dict[str, Any],
    context_texts: list[str],
    final_answer: str,
) -> dict[str, float]:
    expect_abstain = bool(case.get("expect_abstain", False))
    abstained = bool(result.get("abstained", False))
    if expect_abstain and abstained:
        return {
            "faithfulness": 1.0,
            "answer_relevancy": 1.0,
            "context_precision": 1.0,
            "context_recall": 1.0,
        }

    ctx_blob = " ".join(context_texts)
    ans_tokens = _tokenize_simple(final_answer)
    ctx_tokens = _tokenize_simple(ctx_blob)
    q_tokens = _tokenize_simple(str(case.get("query", "")))

    # Faithfulness: fraction of answer numbers/content tokens grounded in retrieved context
    ans_nums = set(re.findall(r"(?<![0-9.,])\d+(?:\.\d+)?(?=\s*(?:억원|조원|usd/kg|mwh|%p|%))", _norm_num_text(final_answer)))
    ctx_nums = _norm_num_text(ctx_blob)
    num_grounded = sum(1 for n in ans_nums if re.search(rf"(?<!\d){re.escape(n)}(?!\d)", ctx_nums))
    tok_overlap = len(ans_tokens & ctx_tokens) / max(1, len(ans_tokens)) if ans_tokens else 0.0
    if ans_nums:
        faithfulness = 0.65 * (num_grounded / len(ans_nums)) + 0.35 * min(1.0, tok_overlap * 1.5)
    else:
        faithfulness = min(1.0, tok_overlap * 1.5) if ctx_tokens else (1.0 if abstained else 0.0)

    # Answer relevancy: overlap of query/expected tokens with final answer
    relevancy_target = q_tokens | _tokenize_simple(" ".join(str(k) for k in (case.get("expected_values") or [])))
    answer_relevancy = len(ans_tokens & relevancy_target) / max(1, min(len(relevancy_target), 8)) if relevancy_target else 0.0

    # Context precision: fraction of context chunks containing query terms or expected values
    exp_vals = [str(v) for v in (case.get("expected_values") or [])]
    if context_texts:
        useful_ctx = 0
        for ct in context_texts:
            ct_toks = _tokenize_simple(ct)
            if (q_tokens & ct_toks) or any(_token_present(v, ct) for v in exp_vals):
                useful_ctx += 1
        context_precision = useful_ctx / len(context_texts)
    else:
        context_precision = 0.0

    # Context recall: fraction of expected values & keywords present in retrieved context
    recall_targets = list(exp_vals) + [str(k) for k in (case.get("expected_keywords") or [])]
    if recall_targets:
        found = sum(1 for rt in recall_targets if _token_present(rt, ctx_blob))
        context_recall = found / len(recall_targets)
    else:
        context_recall = 1.0 if context_texts else 0.0

    return {
        "faithfulness": round(min(1.0, max(0.0, faithfulness)), 4),
        "answer_relevancy": round(min(1.0, max(0.0, answer_relevancy)), 4),
        "context_precision": round(min(1.0, max(0.0, context_precision)), 4),
        "context_recall": round(min(1.0, max(0.0, context_recall)), 4),
    }


def _try_ragas_adapter(
    query: str,
    final_answer: str,
    context_texts: list[str],
    reference: str,
) -> dict[str, float] | None:
    """Lazy optional import of `ragas`; returns None safely if unavailable or fails."""
    try:
        import ragas  # type: ignore[import-not-found]  # noqa: F401
        from datasets import Dataset  # type: ignore[import-not-found]
        from ragas import evaluate as ragas_evaluate  # type: ignore[import-not-found]
        from ragas.metrics import (  # type: ignore[import-not-found]
            answer_relevancy,
            context_precision,
            context_recall,
            faithfulness,
        )

        ds = Dataset.from_dict(
            {
                "question": [query],
                "answer": [final_answer],
                "contexts": [context_texts or [""]],
                "ground_truth": [reference],
            }
        )
        scores = ragas_evaluate(ds, metrics=[faithfulness, answer_relevancy, context_precision, context_recall])
        row = scores.to_pandas().iloc[0].to_dict()
        return {
            "faithfulness": round(float(row.get("faithfulness", 0.0)), 4),
            "answer_relevancy": round(float(row.get("answer_relevancy", 0.0)), 4),
            "context_precision": round(float(row.get("context_precision", 0.0)), 4),
            "context_recall": round(float(row.get("context_recall", 0.0)), 4),
        }
    except Exception as exc:
        logger.warning("RAGAS adapter unavailable or failed (%s); falling back safely.", exc)
        return None


def _try_llm_judge(
    llm_client: Any,
    query: str,
    final_answer: str,
    context_texts: list[str],
    expected_values: list[str],
) -> dict[str, float] | None:
    """Optional live LLM-Judge computing RAGAS 4 axes in [0.0, 1.0]."""
    try:
        messages = [
            {
                "role": "system",
                "content": (
                    "Score the RAG answer on 4 axes strictly as JSON floats in [0.0, 1.0]: "
                    '{"faithfulness": float, "answer_relevancy": float, '
                    '"context_precision": float, "context_recall": float}.'
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {query}\n"
                    f"Expected values: {expected_values}\n"
                    f"Contexts: {context_texts[:6]}\n"
                    f"Answer: {final_answer[:1500]}"
                ),
            },
        ]
        parsed = llm_client.chat_json(messages, max_tokens=200)
        if not isinstance(parsed, dict):
            return None
        out: dict[str, float] = {}
        for key in ("faithfulness", "answer_relevancy", "context_precision", "context_recall"):
            val = parsed.get(key)
            if not isinstance(val, (int, float)):
                return None
            out[key] = round(min(1.0, max(0.0, float(val))), 4)
        return out
    except Exception as exc:
        logger.warning("LLM judge failed (%s); falling back to deterministic proxy.", exc)
        return None


def evaluate_l5_answer(
    case: dict[str, Any],
    result: dict[str, Any],
    *,
    llm_client: Any = None,
    use_ragas: bool = False,
) -> dict[str, Any]:
    """Evaluate answer exactness, citation grounding, forbidden leaks, abstention, and RAGAS 4 axes."""
    final_answer = str(result.get("final_answer", "") or "")
    expect_abstain = bool(case.get("expect_abstain", False))
    abstained = bool(result.get("abstained", False))
    abstention_correct = expect_abstain == abstained

    active_facts = result.get("active_a_facts") or []
    b_chunks = result.get("b_chunks") or []
    tabular_results = result.get("tabular_results") or []
    file_inspect_results = result.get("file_inspect_results") or []

    # Build retrieved context texts for citation & RAGAS checks
    context_texts: list[str] = []
    source_docs_pool: set[str] = set()
    for f in active_facts:
        sd = Path(str(f.get("source_doc", ""))).name
        if sd:
            source_docs_pool.add(sd)
        context_texts.append(f"{f.get('key', '')}: {f.get('value', '')} ({f.get('as_of', '')}) {f.get('exp', '')}")
    for ch in b_chunks:
        sd = Path(str(ch.get("source_doc", "") or ch.get("source_path", ""))).name
        if sd:
            source_docs_pool.add(sd)
        context_texts.append(str(ch.get("text", "")))
    for tr in tabular_results:
        sd = Path(str(tr.get("source_doc", ""))).name
        if sd:
            source_docs_pool.add(sd)
        context_texts.append(
            f"{tr.get('table_name', '')} {tr.get('applied_filter', '')} {tr.get('groups', '')} {tr.get('breakdown_by_filter', '')}"
        )
    for fi in file_inspect_results:
        for h in fi.get("hits") or []:
            sd = Path(str(h.get("source_doc", ""))).name
            if sd:
                source_docs_pool.add(sd)
            context_texts.append(str(h.get("excerpt", "")))
    for sf in result.get("superseded_facts") or []:
        sd = Path(str(sf.get("source_doc", ""))).name
        if sd:
            source_docs_pool.add(sd)

    # 1. Numeric / expected value exactness
    exp_values = [str(v).strip() for v in (case.get("expected_values") or []) if str(v).strip()]
    if expect_abstain:
        numeric_exactness = 1.0 if abstained else 0.0
    elif abstained:
        numeric_exactness = 0.0
    elif exp_values:
        matched_v = sum(1 for v in exp_values if _token_present(v, final_answer))
        numeric_exactness = round(matched_v / len(exp_values), 4)
    else:
        numeric_exactness = 1.0 if final_answer.strip() else 0.0

    # 2. Citation grounding rate
    if expect_abstain and abstained:
        citation_grounding_rate = 1.0
    else:
        cited_files = [Path(m.group(1)).name for m in _CITATION_FILE_RE.finditer(final_answer)]
        if cited_files:
            grounded = sum(1 for cf in cited_files if cf in source_docs_pool)
            citation_grounding_rate = round(grounded / len(cited_files), 4)
        elif active_facts:
            anchored = sum(1 for f in active_facts if f.get("source_doc"))
            citation_grounding_rate = round(anchored / len(active_facts), 4)
        else:
            citation_grounding_rate = 1.0 if (b_chunks or tabular_results or file_inspect_results) else 0.0

    # 3. Forbidden leak rate (checks active_a_facts + non-exclusion answer lines)
    forbidden_vals = [str(v).strip() for v in (case.get("forbidden_values") or []) if str(v).strip()]
    forbidden_docs = {Path(str(d)).name for d in (case.get("forbidden_source_docs") or []) if str(d).strip()}
    leaks_found: list[str] = []

    if forbidden_vals or forbidden_docs:
        for f in active_facts:
            f_doc = Path(str(f.get("source_doc", ""))).name
            if f_doc and f_doc in forbidden_docs:
                leaks_found.append(f"active_doc:{f_doc}")
            f_blob = f"{f.get('value', '')} {f.get('numeric_value', '')}"
            for fv in forbidden_vals:
                if _token_present(fv, f_blob):
                    leaks_found.append(f"active_fact:{fv}")

        for line in final_answer.splitlines():
            low_line = line.lower()
            if any(w in low_line for w in _EXCLUSION_CLAUSE_WORDS):
                continue
            for fv in forbidden_vals:
                if _token_present(fv, line):
                    leaks_found.append(f"answer:{fv}")

    total_forbidden_checks = max(1, len(forbidden_vals) + len(forbidden_docs))
    forbidden_leak_rate = round(min(1.0, len(set(leaks_found)) / total_forbidden_checks), 4) if leaks_found else 0.0

    # 4. RAGAS 4 axes
    ragas_scores: dict[str, float] | None = None
    ragas_mode = "deterministic_proxy"
    if use_ragas:
        ragas_scores = _try_ragas_adapter(
            str(case.get("query", "")),
            final_answer,
            context_texts,
            " ".join(exp_values),
        )
        if ragas_scores is not None:
            ragas_mode = "ragas"

    if ragas_scores is None and llm_client is not None:
        ragas_scores = _try_llm_judge(
            llm_client,
            str(case.get("query", "")),
            final_answer,
            context_texts,
            exp_values,
        )
        if ragas_scores is not None:
            ragas_mode = "llm_judge"

    if ragas_scores is None:
        ragas_scores = _compute_deterministic_ragas_proxy(case, result, context_texts, final_answer)
        ragas_mode = "deterministic_proxy"

    return {
        "numeric_exactness": numeric_exactness,
        "citation_grounding_rate": citation_grounding_rate,
        "forbidden_leak_rate": forbidden_leak_rate,
        "forbidden_leaks": sorted(set(leaks_found)),
        "abstention_expected": expect_abstain,
        "abstention_predicted": abstained,
        "abstention_correct": abstention_correct,
        "faithfulness": ragas_scores["faithfulness"],
        "answer_relevancy": ragas_scores["answer_relevancy"],
        "context_precision": ragas_scores["context_precision"],
        "context_recall": ragas_scores["context_recall"],
        "ragas_mode": ragas_mode,
    }
