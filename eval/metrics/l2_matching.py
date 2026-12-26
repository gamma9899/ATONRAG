"""Layer 2 Evaluation — Intent Frame & Key-Cluster Matching (P2-W2)."""

from __future__ import annotations

from typing import Any


def _set_f1(expected: set[str], predicted: set[str]) -> float | None:
    if not expected:
        return None
    if not predicted:
        return 0.0
    tp = len(expected & predicted)
    if tp == 0:
        return 0.0
    precision = tp / len(predicted)
    recall = tp / len(expected)
    return round(2.0 * precision * recall / (precision + recall), 4)


def _norm(val: Any) -> str:
    return str(val or "").strip().lower().replace(" ", "")


def evaluate_l2_matching(case: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    """Evaluate query intent parsing, time/entity extraction, cluster recall, and derived keyword precision.

    Optional unannotated ground-truth fields return None (N/A) instead of inflating to 1.0.
    """
    qf = result.get("query_frame") or {}
    exp_intents = {str(x).strip().lower() for x in (case.get("expected_intents") or []) if str(x).strip()}
    pred_intents = {str(x).strip().lower() for x in (qf.get("intents") or []) if str(x).strip()}
    intent_f1 = _set_f1(exp_intents, pred_intents)

    # Time scope accuracy
    exp_times = [str(t).strip().lower() for t in (case.get("expected_time_scopes") or []) if str(t).strip()]
    pred_times = [str(t).strip().lower() for t in (qf.get("time_scopes") or []) if str(t).strip()]
    if not exp_times:
        time_scope_acc: float | None = None
    else:
        matched_t = sum(
            1
            for et in exp_times
            if any(pt == et or pt.startswith(et) or et.startswith(pt) for pt in pred_times)
        )
        time_scope_acc = round(matched_t / len(exp_times), 4)

    # Entity accuracy
    exp_entities = [_norm(e) for e in (case.get("expected_entities") or []) if _norm(e)]
    pred_entities = [
        _norm(e)
        for e in (list(qf.get("target_entities") or []) + list(result.get("query_keywords") or []))
        if _norm(e)
    ]
    if not exp_entities:
        entity_acc: float | None = None
    else:
        matched_e = sum(
            1
            for ee in exp_entities
            if any(ee in pe or pe in ee for pe in pred_entities)
        )
        entity_acc = round(matched_e / len(exp_entities), 4)

    # Cluster recall@k
    exp_concepts = [_norm(c) for c in (case.get("expected_concepts") or []) if _norm(c)]
    cluster_labels: list[str] = []
    for mc in result.get("matched_clusters") or []:
        if isinstance(mc, dict):
            cluster_labels.append(_norm(mc.get("canonical_label")))
            for al in mc.get("aliases") or []:
                cluster_labels.append(_norm(al))
    for kw in list(result.get("query_keywords") or []) + list(result.get("derived_keywords") or []):
        cluster_labels.append(_norm(kw))
    cluster_labels = [c for c in cluster_labels if c]

    if not exp_concepts:
        cluster_recall: float | None = None
    else:
        hit_c = sum(1 for ec in exp_concepts if any(ec in cl or cl in ec for cl in cluster_labels))
        cluster_recall = round(hit_c / len(exp_concepts), 4)

    # Derived keyword precision (only computed when derived_kws were produced OR expected)
    derived_kws = [str(k).strip() for k in (result.get("derived_keywords") or []) if str(k).strip()]
    exp_derived = {_norm(k) for k in (case.get("expected_derived_keywords") or []) if _norm(k)}
    if not derived_kws:
        derived_kw_precision: float | None = None if not exp_derived else 0.0
    else:
        ev_parts: list[str] = []
        for f in result.get("active_a_facts") or []:
            ev_parts.append(f"{f.get('key', '')} {f.get('exp', '')} {f.get('source_doc', '')}")
        for cl in result.get("active_clauses") or []:
            ev_parts.append(f"{cl.get('clause_title', '')} {cl.get('obligation_text', '')} {cl.get('exception_text', '')}")
        for ch in result.get("b_chunks") or []:
            ev_parts.append(str(ch.get("text", "")))
        for tr in result.get("tabular_results") or []:
            ev_parts.append(f"{tr.get('table_name', '')} {tr.get('applied_filter', '')} {tr.get('groups', '')}")
        for fi in result.get("file_inspect_results") or []:
            for h in fi.get("hits") or []:
                ev_parts.append(str(h.get("excerpt", "")))
        ev_norm = _norm(" ".join(ev_parts))
        useful = sum(
            1
            for dk in derived_kws
            if _norm(dk) in exp_derived or (_norm(dk) and _norm(dk) in ev_norm)
        )
        derived_kw_precision = round(useful / len(derived_kws), 4)

    return {
        "intent_f1": intent_f1,
        "time_scope_acc": time_scope_acc,
        "entity_acc": entity_acc,
        "cluster_recall_at_k": cluster_recall,
        "derived_kw_precision": derived_kw_precision,
    }
