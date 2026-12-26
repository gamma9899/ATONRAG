"""Batch Synthetic Silver Probes & Pre-flight Coverage Audit (P1-W4).

Deterministically derives 6 probe types directly from built OntologyStore,
IndexDB, and normalized mirrors (LLM is used strictly for optional question
paraphrasing; gold values/node IDs/forbidden values remain 100% deterministic):
  1. single_fact
  2. conflict_supersedes
  3. causal_multihop
  4. tabular_agg
  5. footnote_read
  6. nonexistent_abstention
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any

from doc_insight_agent.agentic.executor import run_agentic_workflow
from doc_insight_agent.config import Budget, Config
from doc_ontology_tool.graph_store import OntologyStore

logger = logging.getLogger(__name__)


def _maybe_paraphrase(question: str, llm_client: Any) -> str:
    if llm_client is None:
        return question
    try:
        resp = str(
            llm_client.chat(
                [{"role": "user", "content": f"Paraphrase concisely without changing numbers/entities:\n{question}"}],
                max_tokens=80,
            )
        ).strip()
        if resp and len(resp) <= 180:
            return resp
    except Exception:
        pass
    return question


def _fmt_num_variants(num: float | int | None) -> list[str]:
    if num is None:
        return []
    f = float(num)
    if f.is_integer():
        iv = int(f)
        return [str(iv), f"{iv:,}"]
    return [f"{f:g}", f"{f:.1f}"]


def generate_synthetic_probes(
    store: OntologyStore,
    index_db: Any = None,
    *,
    normalized_docs_dir: str | Path | None = None,
    llm_client: Any = None,
) -> list[dict[str, Any]]:
    """Generate 6 deterministic silver probe types from ingested artifacts."""
    probes: list[dict[str, Any]] = []
    all_nodes = store.list_nodes()
    node_by_id = {n["node_id"]: n for n in all_nodes}
    sup_edges = store.list_edges(relation="supersedes")
    sup_ids = {e["dst"] for e in sup_edges}
    caused_edges = store.list_edges(relation="caused_by")

    active_facts = [
        n
        for n in all_nodes
        if n.get("kind") == "a_fact"
        and n["node_id"] not in sup_ids
        and not (n.get("payload") or {}).get("rollup_stale")
    ]
    confirmed_facts = [n for n in active_facts if n.get("status") == "confirmed"]

    # 1. single_fact
    sf_cand = next(
        (n for n in confirmed_facts if (n.get("payload") or {}).get("entity_scope") == "전사" and n.get("as_of")),
        confirmed_facts[0] if confirmed_facts else (active_facts[0] if active_facts else None),
    )
    if sf_cand is not None:
        pl = sf_cand.get("payload") or {}
        key = str(pl.get("key") or sf_cand.get("label"))
        as_of = str(sf_cand.get("as_of") or "")
        q_raw = f"{as_of} 확정 {key}은?" if as_of else f"확정 {key}은?"
        probes.append(
            {
                "id": "probe_single_fact",
                "type": "single_fact",
                "question": _maybe_paraphrase(q_raw, llm_client),
                "expected_node_ids": [sf_cand["node_id"]],
                "expected_values": _fmt_num_variants(pl.get("numeric_value")),
                "forbidden_values": [],
                "expect_abstain": False,
                "max_hops": 1,
            }
        )

    # 2. conflict_supersedes
    if sup_edges:
        se = sup_edges[0]
        win_n = node_by_id.get(se["src"])
        lose_n = node_by_id.get(se["dst"])
        if win_n and lose_n:
            w_pl = win_n.get("payload") or {}
            l_pl = lose_n.get("payload") or {}
            key = str(w_pl.get("key") or win_n.get("label"))
            as_of = str(win_n.get("as_of") or "")
            q_raw = f"{as_of} {key} 초안과 최종 확정본 차이를 확인해줘"
            probes.append(
                {
                    "id": "probe_conflict_supersedes",
                    "type": "conflict_supersedes",
                    "question": _maybe_paraphrase(q_raw, llm_client),
                    "expected_node_ids": [win_n["node_id"]],
                    "expected_values": _fmt_num_variants(w_pl.get("numeric_value")),
                    "forbidden_values": [
                        v
                        for v in _fmt_num_variants(l_pl.get("numeric_value"))
                        if v not in _fmt_num_variants(w_pl.get("numeric_value"))
                    ],
                    "expect_abstain": False,
                }
            )

    # 3. causal_multihop
    if caused_edges:
        ce = caused_edges[0]
        eff_n = node_by_id.get(ce["src"])
        cau_n = node_by_id.get(ce["dst"])
        if eff_n and cau_n:
            eff_lbl = str(eff_n.get("label", ""))
            cau_lbl = str(cau_n.get("label", ""))
            q_raw = f"{eff_lbl} 변화 원인이 뭐야?"
            probes.append(
                {
                    "id": "probe_causal_multihop",
                    "type": "causal_multihop",
                    "question": _maybe_paraphrase(q_raw, llm_client),
                    "expected_node_ids": [eff_n["node_id"], cau_n["node_id"]],
                    "expected_terms": [cau_lbl],
                    "expected_values": [],
                    "forbidden_values": [],
                    "expect_abstain": False,
                }
            )

    # 4. tabular_agg
    tables = [n for n in all_nodes if n.get("kind") == "a_table"]
    if tables:
        tbl = tables[0]
        pl = tbl.get("payload") or {}
        cols = [str(c) for c in (pl.get("columns") or []) if c]
        t_name = str(pl.get("table_name") or tbl.get("label"))
        col_hint = next((c for c in cols if any(k in c.lower() for k in ("yield", "수율", "output", "defect"))), cols[0] if cols else "")
        q_raw = f"{t_name} {col_hint} 평균 추이를 비교해줘".strip()
        probes.append(
            {
                "id": "probe_tabular_agg",
                "type": "tabular_agg",
                "question": _maybe_paraphrase(q_raw, llm_client),
                "expected_node_ids": [tbl["node_id"]],
                "expected_values": [],
                "forbidden_values": [],
                "expect_abstain": False,
                "expect_tabular": True,
            }
        )

    # 5. footnote_read
    footnote_chunks = [
        n
        for n in all_nodes
        if n.get("kind") == "b_chunk" and ((n.get("payload") or {}).get("chunk_kind") == "footnote" or "[각주" in str(n.get("exp", "")))
    ]
    if footnote_chunks:
        fn = footnote_chunks[0]
        fn_text = str((fn.get("payload") or {}).get("text") or fn.get("exp") or "")
        m_spec = re.search(r"\b([A-Za-z]{2,}\d+[A-Za-z0-9\-]*)\b", fn_text)
        anchor_tok = m_spec.group(1) if m_spec else "각주"
        q_raw = f"{anchor_tok} 단서조항 각주 내용을 확인해줘"
        probes.append(
            {
                "id": "probe_footnote_read",
                "type": "footnote_read",
                "question": _maybe_paraphrase(q_raw, llm_client),
                "expected_node_ids": [fn["node_id"]],
                "expected_terms": [anchor_tok] if m_spec else ["각주"],
                "expected_values": [],
                "forbidden_values": [],
                "expect_abstain": False,
            }
        )

    # 6. nonexistent_abstention (guaranteed non-existent future year)
    max_year = 2026
    for n in active_facts:
        m_y = re.match(r"^(20\d{2})", str(n.get("as_of", "")))
        if m_y:
            max_year = max(max_year, int(m_y.group(1)))
    future_year = max_year + 5
    sample_metric = str((sf_cand.get("payload") or {}).get("key", "매출액")) if sf_cand else "매출액"
    probes.append(
        {
            "id": "probe_nonexistent_abstention",
            "type": "nonexistent_abstention",
            "question": f"{future_year}년 4분기 {sample_metric}은?",
            "expected_node_ids": [],
            "expected_values": [],
            "forbidden_values": [],
            "expect_abstain": True,
        }
    )

    return probes


def run_preflight_coverage(
    agent_id: str,
    store: OntologyStore,
    index_db: Any,
    *,
    normalized_docs_dir: str | Path | None = None,
    playbook_config: dict[str, Any] | None = None,
    output_dir: str | Path | None = None,
    config: Config | None = None,
    llm_client: Any = None,
) -> dict[str, Any]:
    """Generate and execute silver probes deterministically; write preflight_coverage report."""
    probes = generate_synthetic_probes(
        store,
        index_db=index_db,
        normalized_docs_dir=normalized_docs_dir,
        llm_client=llm_client,
    )
    cfg = config or Config.from_env()
    cfg.use_llm = False

    results: list[dict[str, Any]] = []
    passed_count = 0
    for probe in probes:
        res = run_agentic_workflow(
            probe["question"],
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=playbook_config,
            normalized_docs_dir=normalized_docs_dir,
        )
        ans = str(res.get("final_answer", ""))
        ans_plain = ans.replace(",", "")
        abstained = bool(res.get("abstained", False))

        ok = True
        reasons: list[str] = []
        if probe.get("expect_abstain"):
            if not abstained:
                ok = False
                reasons.append("expected_abstain_but_answered")
        else:
            if abstained:
                ok = False
                reasons.append("unexpected_abstention")
            exp_vals = probe.get("expected_values") or []
            if exp_vals and not any(v.replace(",", "") in ans_plain for v in exp_vals):
                ok = False
                reasons.append(f"missing_expected_value:{exp_vals[0]}")
            if probe.get("expect_tabular") and not res.get("tabular_results"):
                # Accept if tabular source doc appears in answer or tabular_results non-empty
                if not res.get("tabular_results"):
                    ok = False
                    reasons.append("tabular_tool_not_invoked")
            if probe.get("max_hops") and len(res.get("hops", [])) > int(probe["max_hops"]):
                ok = False
                reasons.append(f"exceeded_max_hops:{len(res.get('hops', []))}>{probe['max_hops']}")
            exp_terms = probe.get("expected_terms") or []
            if exp_terms and not any(t.lower() in ans.lower() for t in exp_terms):
                ok = False
                reasons.append(f"missing_expected_term:{exp_terms[0]}")

        if ok:
            passed_count += 1
        results.append(
            {
                "id": probe["id"],
                "type": probe["type"],
                "question": probe["question"],
                "passed": ok,
                "abstained": abstained,
                "hop_count": len(res.get("hops", [])),
                "fallback_used": bool((res.get("scorecard") or {}).get("summary", {}).get("fallback_used", False)),
                "reasons": reasons,
            }
        )

    total = len(probes)
    report = {
        "agent_id": agent_id,
        "total_probes": total,
        "passed_probes": passed_count,
        "pass_rate": round(passed_count / total, 3) if total else 0.0,
        "probe_types": sorted({p["type"] for p in probes}),
        "results": results,
    }

    if output_dir is not None:
        out_p = Path(output_dir)
        out_p.mkdir(parents=True, exist_ok=True)
        report_file = out_p / f"preflight_coverage_{agent_id}.json"
        report_file.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        report["report_file"] = str(report_file)

    return report
