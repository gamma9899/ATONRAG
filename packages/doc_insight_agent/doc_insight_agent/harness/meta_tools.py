"""Tier 2 Offline Harnessing-Level Recursion — 5 Meta Agentic Tools (P3-W2).

Physically isolated from runtime `agentic/tools.py`.
Tools:
  1. TraceInspectTool          — inspect full trace spans, candidate decisions, failure signals
  2. FailureLocalizerTool      — 6-layer deterministic root-cause attribution
  3. HarnessPatchProposerTool  — minimal blast-radius patch proposal (NO held-out access)
  4. ContrastiveReplayTool     — isolated sandbox replay (H_base vs H_base + patch) on dev_replay
  5. RegressionGateTool        — immutable held-out + invariant checks; promotes iff gain>0 & reg==0

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Callable

from doc_insight_agent.agentic.executor import run_agentic_workflow
from doc_insight_agent.config import Budget, Config
from doc_insight_agent.harness.registry import apply_harness_to_playbook, deep_merge_harness_spec

_CORE_POLLUTION_CHECK_SECTIONS = ("extractor_rules", "ontology_rules", "planner_policy")


def _norm(val: Any) -> str:
    return str(val or "").strip().lower().replace(",", "").replace(" ", "")


def _patch_signature(patch: dict[str, Any]) -> str:
    raw = json.dumps(patch, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def _check_patch_pollution(
    patch: dict[str, Any],
    forbidden_tokens: list[str] | tuple[str, ...] | None = None,
) -> list[str]:
    """Ensure core algorithmic rule sections contain zero caller-specified tenant tokens."""
    tokens = [str(t).strip().lower() for t in (forbidden_tokens or []) if str(t).strip()]
    if not tokens:
        return []
    violations: list[str] = []
    for section in _CORE_POLLUTION_CHECK_SECTIONS:
        if section not in patch:
            continue
        blob = json.dumps(patch[section], ensure_ascii=False).lower()
        for tok in tokens:
            if tok in blob:
                violations.append(f"{section}:{tok}")
    return violations


def _count_patch_changes(patch: dict[str, Any]) -> int:
    count = 0
    for val in patch.values():
        if isinstance(val, dict):
            count += sum(len(v) if isinstance(v, (list, dict)) else 1 for v in val.values())
        elif isinstance(val, list):
            count += len(val)
        else:
            count += 1
    return count


def verify_core_invariants(
    packages_dir: str | Path | None = None,
    forbidden_tokens: list[str] | tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Verify T1/T3/T4, Zero-LLM-in-agentic-tools, and optional tenant-token isolation statically."""
    root = Path(packages_dir) if packages_dir else Path(__file__).resolve().parents[3]
    errors: list[str] = []
    tokens = [str(t).strip().lower() for t in (forbidden_tokens or []) if str(t).strip()]
    if tokens and root.is_dir():
        for py_file in root.rglob("*.py"):
            content = py_file.read_text(encoding="utf-8", errors="replace").lower()
            for tok in tokens:
                if tok in content:
                    errors.append(f"core_pollution:{py_file.name}:{tok}")

    dia_dir = root / "doc_insight_agent" / "doc_insight_agent"
    tools_py = dia_dir / "agentic" / "tools.py"
    if tools_py.exists():
        src = tools_py.read_text(encoding="utf-8", errors="replace")
        if "LLMClient" in src or "openai" in src.lower():
            errors.append("llm_in_agentic_tools")
        if "from doc_insight_agent.derive import OPS" not in src:
            errors.append("missing_derive_ops_import")

    # T1: structured slot paths must not import doc_index_tool or embedding search
    for t1_name in ("extract.py", "lookup.py"):
        t1_file = dia_dir / t1_name
        if t1_file.exists():
            src = t1_file.read_text(encoding="utf-8", errors="replace")
            if "doc_index_tool" in src or "embedding" in src.lower() or "search_prose_hits" in src:
                errors.append(f"t1_violation:{t1_name}")
    pg_file = dia_dir / "parse_gate.py"
    if pg_file.exists():
        src = pg_file.read_text(encoding="utf-8", errors="replace").lower()
        if "embedding" in src or "index" in src:
            errors.append("t1_violation:parse_gate.py")

    # T3 / T4: derive.py and scorecard.py must have zero LLM references
    for no_llm_name, tag in (("derive.py", "t3_violation"), ("scorecard.py", "t4_violation")):
        nf = dia_dir / no_llm_name
        if nf.exists():
            src = nf.read_text(encoding="utf-8", errors="replace")
            if "LLMClient" in src or "openai" in src.lower() or "llm_client" in src or "chat(" in src:
                errors.append(f"{tag}:{no_llm_name}")

    return {"pass": len(errors) == 0, "errors": errors}


class TraceInspectTool:
    """Meta Tool 1: Inspect hydrated trace spans, candidate decisions, and failure signals."""

    name = "TraceInspectTool"

    def run(self, trace_store: Any, trace_id: str) -> dict[str, Any]:
        trace = trace_store.get_trace(trace_id)
        if trace is None:
            raise ValueError(f"Trace not found: {trace_id}")

        by_stage: dict[str, dict[str, int]] = {}
        for cd in trace.get("candidate_decisions") or []:
            st = str(cd.get("stage", "unknown"))
            dec = str(cd.get("decision", "unknown"))
            bucket = by_stage.setdefault(st, {})
            bucket[dec] = bucket.get(dec, 0) + 1

        span_summary = [
            {
                "hop": sp.get("hop_index", 0),
                "stage": sp.get("stage", ""),
                "tool": sp.get("tool_name", ""),
                "status": sp.get("status", "ok"),
                "latency_ms": sp.get("latency_ms", 0.0),
            }
            for sp in (trace.get("spans") or [])
        ]

        return {
            "trace_id": trace["trace_id"],
            "raw_query": trace.get("raw_query", ""),
            "harness_version": trace.get("harness_version", "H0"),
            "abstained": bool(trace.get("abstained", False)),
            "stop_reason": trace.get("stop_reason", ""),
            "query_frame": trace.get("query_frame") or {},
            "scorecard_summary": (trace.get("scorecard") or {}).get("summary") or {},
            "eval_scores": trace.get("eval_scores") or {},
            "feedback": trace.get("feedback") or {},
            "candidate_counts_by_stage": by_stage,
            "candidate_decisions": list(trace.get("candidate_decisions") or []),
            "failure_signals": list(trace.get("failure_signals") or []),
            "spans": span_summary,
            "raw_spans": list(trace.get("spans") or []),
            "final_answer": trace.get("final_answer", ""),
            "ingest_run": trace.get("ingest_run"),
        }


class FailureLocalizerTool:
    """Meta Tool 2: 6-layer deterministic reverse root-cause attribution."""

    name = "FailureLocalizerTool"

    def run(
        self,
        trace_bundle: dict[str, Any],
        *,
        expected: dict[str, Any] | None = None,
        normalized_docs_dir: str | Path | None = None,
        store: Any = None,
    ) -> dict[str, Any]:
        exp = expected or {}
        exp_vals = [str(v).strip() for v in (exp.get("expected_values") or []) if str(v).strip()]
        exp_concepts = [str(c).strip() for c in (exp.get("expected_concepts") or []) if str(c).strip()]
        final_answer = str(trace_bundle.get("final_answer") or "")
        raw_query = str(trace_bundle.get("raw_query") or "")
        signals = trace_bundle.get("failure_signals") or []
        signal_types = {str(s.get("signal_type", "")) for s in signals}
        cands = trace_bundle.get("candidate_decisions") or []
        sc_sum = trace_bundle.get("scorecard_summary") or {}
        eval_l5 = (trace_bundle.get("eval_scores") or {}).get("l5") or {}

        missing_values = [v for v in exp_vals if _norm(v) not in _norm(final_answer)]
        gap_tokens: list[str] = []
        for s in signals:
            det = s.get("detail") or {}
            if isinstance(det.get("gap_tokens"), list):
                gap_tokens.extend(str(t) for t in det["gap_tokens"] if t)
        gap_tokens = list(dict.fromkeys(gap_tokens))

        # Check 1: Normalized docs existence (source corpus coverage)
        if missing_values and normalized_docs_dir is not None:
            nd_dir = Path(normalized_docs_dir)
            if nd_dir.is_dir():
                corpus_norm = _norm(
                    " ".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(nd_dir.glob("*.md")))
                )
                absent_in_docs = [v for v in missing_values if _norm(v) not in corpus_norm]
                if absent_in_docs and len(absent_in_docs) == len(missing_values):
                    return {
                        "trace_id": trace_bundle.get("trace_id", ""),
                        "root_cause_layer": "normalized_docs",
                        "failure_code": "source_value_missing",
                        "suggested_harness_section": "extractor_rules",
                        "gap_tokens": gap_tokens,
                        "missing_values": absent_in_docs,
                        "evidence_summary": f"Values {absent_in_docs} not found in normalized markdown mirrors.",
                    }

        # Check 2: A-path / B-chunk extraction coverage
        if missing_values and store is not None:
            all_store_text = _norm(
                " ".join(
                    f"{n.get('label', '')} {n.get('exp', '')} {json.dumps(n.get('payload') or {}, ensure_ascii=False)}"
                    for n in store.list_nodes()
                )
            )
            missing_in_store = [v for v in missing_values if _norm(v) not in all_store_text]
            if missing_in_store:
                return {
                    "trace_id": trace_bundle.get("trace_id", ""),
                    "root_cause_layer": "a_path_or_b_chunks",
                    "failure_code": "extraction_gap",
                    "suggested_harness_section": "planner_policy",
                    "gap_tokens": gap_tokens,
                    "missing_values": missing_in_store,
                    "evidence_summary": f"Values {missing_in_store} exist in raw docs but not in A/B store nodes.",
                }

        # Check 3: Key matcher miss (accepted clusters empty or rejected candidates exist)
        accepted_km = [c for c in cands if c.get("stage") == "key_match" and c.get("decision") == "accepted"]
        rejected_km = [c for c in cands if c.get("stage") == "key_match" and c.get("decision") == "rejected"]
        if (
            "fallback_grep_triggered" in signal_types
            or "abstain_mismatch" in signal_types
            or (missing_values and not accepted_km)
            or (exp_concepts and not any(_norm(ec) in _norm(str(a.get("candidate_label", ""))) for ec in exp_concepts for a in accepted_km))
        ):
            return {
                "trace_id": trace_bundle.get("trace_id", ""),
                "root_cause_layer": "key_matcher",
                "failure_code": "alias_or_cluster_miss",
                "suggested_harness_section": "alias_clusters",
                "gap_tokens": gap_tokens or [t for t in re.findall(r"[가-힣A-Za-z0-9_]{2,}", raw_query)[:4]],
                "missing_values": missing_values,
                "evidence_summary": (
                    f"KeyMatcher accepted={len(accepted_km)}, rejected={len(rejected_km)}; "
                    f"signals={sorted(signal_types)}."
                ),
            }

        # Check 4: Ontology graph pruning
        pruned_nodes = [c for c in cands if c.get("stage") == "graph_traverse" and c.get("decision") == "pruned"]
        if missing_values and pruned_nodes:
            return {
                "trace_id": trace_bundle.get("trace_id", ""),
                "root_cause_layer": "ontology",
                "failure_code": "graph_pruned_evidence",
                "suggested_harness_section": "planner_policy",
                "gap_tokens": gap_tokens,
                "missing_values": missing_values,
                "evidence_summary": f"{len(pruned_nodes)} nodes pruned during weighted traversal.",
            }

        # Check 5: Synthesizer fidelity / forbidden leak
        if (
            "numeric_verify_fail" in signal_types
            or "superseded_leak" in signal_types
            or float(eval_l5.get("forbidden_leak_rate", 0.0) or 0.0) > 0.0
            or not bool(sc_sum.get("fidelity_pass", True))
        ):
            return {
                "trace_id": trace_bundle.get("trace_id", ""),
                "root_cause_layer": "synthesizer",
                "failure_code": "fidelity_or_leak_error",
                "suggested_harness_section": "synthesis_prompts",
                "gap_tokens": gap_tokens,
                "missing_values": missing_values,
                "evidence_summary": f"Synthesis/fidelity signals triggered: {sorted(signal_types)}.",
            }

        # Check 6: Planner / tool budget fallback
        return {
            "trace_id": trace_bundle.get("trace_id", ""),
            "root_cause_layer": "planner_or_tool",
            "failure_code": "insufficient_retrieval_depth",
            "suggested_harness_section": "planner_policy",
            "gap_tokens": gap_tokens,
            "missing_values": missing_values,
            "evidence_summary": (
                f"hops={sc_sum.get('hop_count', 0)}, period_errors={sc_sum.get('period_errors', 0)}, "
                f"missing={missing_values}."
            ),
        }


class HarnessPatchProposerTool:
    """Meta Tool 3: Propose minimal-blast-radius patch from RootCauseReport + ImprovementLibrary.

    SECURITY: Never accepts or inspects `held_out_regression` cases.
    """

    name = "HarnessPatchProposerTool"

    def run(
        self,
        root_cause: dict[str, Any],
        current_spec: dict[str, Any],
        *,
        alias_hint: dict[str, list[str]] | None = None,
        lessons: list[dict[str, Any]] | None = None,
        llm_client: Any = None,
        max_changes: int = 5,
        forbidden_tokens: list[str] | tuple[str, ...] | None = None,
    ) -> dict[str, Any]:
        rejected_sigs = {
            str(ls.get("patch_signature", ""))
            for ls in (lessons or [])
            if str(ls.get("decision", "")).startswith("rejected")
        }
        section = str(root_cause.get("suggested_harness_section") or "planner_policy")
        layer = str(root_cause.get("root_cause_layer") or "")
        patch: dict[str, Any] = {}

        if section == "alias_clusters" and alias_hint:
            capped_aliases: dict[str, list[str]] = {}
            used = 0
            for canon, al_list in alias_hint.items():
                if used >= max_changes:
                    break
                take = [str(a).strip() for a in al_list if str(a).strip()][: max(1, max_changes - used)]
                if take:
                    capped_aliases[str(canon)] = take
                    used += len(take)
            if capped_aliases:
                patch = {"alias_clusters": capped_aliases}

        elif section == "synthesis_prompts":
            patch = {
                "synthesis_prompts": {
                    "user_guidelines": "Cite only confirmed non-superseded facts and preserve exact units verbatim."
                }
            }

        elif section == "planner_policy" or layer in ("ontology", "planner_or_tool", "a_path_or_b_chunks"):
            cur_pp = (current_spec.get("planner_policy") or {})
            cur_k = int(cur_pp.get("multihop_top_k_nodes", 45) or 45)
            new_k = min(80, cur_k + 15)
            pp_patch: dict[str, Any] = {"multihop_top_k_nodes": new_k}
            if int(cur_pp.get("max_hops", 3) or 3) < 4:
                pp_patch["max_hops"] = 3
            if root_cause.get("failure_code") == "extraction_gap":
                pp_patch["enable_fallback_grep"] = True
            patch = {"planner_policy": pp_patch}

        elif llm_client is not None:
            try:
                resp = llm_client.chat_json(
                    [
                        {
                            "role": "system",
                            "content": (
                                "Propose a minimal JSON harness patch targeting one of: "
                                "alias_clusters, planner_policy, ontology_rules, caveat_memory, synthesis_prompts."
                            ),
                        },
                        {"role": "user", "content": json.dumps(root_cause, ensure_ascii=False)},
                    ],
                    max_tokens=256,
                )
                if isinstance(resp, dict) and resp:
                    patch = resp
            except Exception:
                patch = {}

        if not patch:
            # Conservative fallback patch widening multihop budget
            cur_k = int(((current_spec.get("planner_policy") or {}).get("multihop_top_k_nodes", 45)) or 45)
            patch = {"planner_policy": {"multihop_top_k_nodes": min(80, cur_k + 10)}}

        sig = _patch_signature(patch)
        pollution = _check_patch_pollution(patch, forbidden_tokens=forbidden_tokens)
        n_changes = _count_patch_changes(patch)
        skipped_due_to_history = sig in rejected_sigs

        return {
            "patch": patch,
            "patch_signature": sig,
            "target_section": section,
            "change_count": n_changes,
            "within_blast_radius": n_changes <= max_changes,
            "pollution_violations": pollution,
            "duplicate_of_rejected": skipped_due_to_history,
        }

    def propose_candidates(
        self,
        root_cause: dict[str, Any],
        current_spec: dict[str, Any],
        *,
        alias_hint: dict[str, list[str]] | None = None,
        lessons: list[dict[str, Any]] | None = None,
        llm_client: Any = None,
        max_changes: int = 5,
        max_hypotheses: int = 3,
        forbidden_tokens: list[str] | tuple[str, ...] | None = None,
    ) -> list[dict[str, Any]]:
        """Generate up to max_hypotheses ranked minimal patches spanning all 6 harness sections."""
        rejected_sigs = {
            str(ls.get("patch_signature", ""))
            for ls in (lessons or [])
            if str(ls.get("decision", "")).startswith("rejected")
        }
        primary = self.run(
            root_cause,
            current_spec,
            alias_hint=alias_hint,
            lessons=lessons,
            llm_client=llm_client,
            max_changes=max_changes,
            forbidden_tokens=forbidden_tokens,
        )
        candidates: list[dict[str, Any]] = [primary]
        seen_sigs = {primary["patch_signature"]}

        cur_ont = current_spec.get("ontology_rules") or {}
        cur_syn = current_spec.get("synthesizer_policy") or {}
        cur_pp = current_spec.get("planner_policy") or {}
        cur_er = current_spec.get("extractor_rules") or {}
        layer = str(root_cause.get("root_cause_layer") or "")
        gap_tokens = [str(g).strip() for g in (root_cause.get("gap_tokens") or []) if len(str(g).strip()) >= 2]

        alt_patches: list[tuple[str, dict[str, Any], bool]] = []
        if layer in ("normalized_docs", "a_path_or_b_chunks"):
            cur_max = int(cur_er.get("max_key_len", 32) or 32)
            alt_patches.append(
                ("extractor_rules", {"extractor_rules": {"max_key_len": min(48, cur_max + 8)}}, True)
            )
        alt_patches.append(
            (
                "ontology_rules",
                {
                    "ontology_rules": {
                        "min_score_multihop": max(0.02, round(float(cur_ont.get("min_score_multihop", 0.06)) - 0.02, 3)),
                        "max_related_per_node": min(14, int(cur_ont.get("max_related_per_node", 8) or 8) + 2),
                    }
                },
                True,
            )
        )
        if not cur_syn.get("include_single_point_facts", True) or int(cur_syn.get("max_single_point_facts", 8) or 8) < 12:
            alt_patches.append(
                (
                    "synthesizer_policy",
                    {
                        "synthesizer_policy": {
                            "include_single_point_facts": True,
                            "max_single_point_facts": min(16, int(cur_syn.get("max_single_point_facts", 8) or 8) + 4),
                        }
                    },
                    False,
                )
            )
        alt_patches.append(
            (
                "planner_policy",
                {
                    "planner_policy": {
                        "multihop_top_k_nodes": min(85, int(cur_pp.get("multihop_top_k_nodes", 45) or 45) + 20),
                        "enable_fallback_grep": True,
                    }
                },
                False,
            )
        )
        if gap_tokens and not alias_hint:
            alt_patches.append(
                ("planner_policy", {"planner_policy": {"extra_deep_read_terms": gap_tokens[:3]}}, False)
            )

        for sec_name, p_dict, needs_reingest in alt_patches:
            if len(candidates) >= max(1, max_hypotheses):
                break
            sig = _patch_signature(p_dict)
            if sig in seen_sigs or sig in rejected_sigs:
                continue
            seen_sigs.add(sig)
            pollution = _check_patch_pollution(p_dict, forbidden_tokens=forbidden_tokens)
            n_ch = _count_patch_changes(p_dict)
            candidates.append(
                {
                    "patch": p_dict,
                    "patch_signature": sig,
                    "target_section": sec_name,
                    "change_count": n_ch,
                    "within_blast_radius": n_ch <= max_changes,
                    "pollution_violations": pollution,
                    "duplicate_of_rejected": False,
                    "requires_reingest": needs_reingest,
                }
            )
        return candidates[: max(1, max_hypotheses)]


def _evaluate_cases_simple(
    cases: list[dict[str, Any]],
    harness_spec: dict[str, Any],
    *,
    store: Any,
    index_db: Any,
    normalized_docs_dir: str | Path | None = None,
    playbook_config: dict[str, Any] | None = None,
    config: Config | None = None,
) -> dict[str, Any]:
    """Self-contained deterministic evaluator fallback when eval_fn is not injected."""
    cfg = config or Config(use_llm=False, engine_mode="v2")
    eff_pb = apply_harness_to_playbook(playbook_config, harness_spec)
    rows: list[dict[str, Any]] = []
    for case in cases:
        res = run_agentic_workflow(
            str(case["query"]),
            store,
            index_db,
            config=cfg,
            budget=Budget.from_config(cfg),
            playbook_config=eff_pb,
            normalized_docs_dir=normalized_docs_dir,
            harness_spec=harness_spec,
        )
        ans = str(res.get("final_answer", "")).replace(",", "").lower()
        exp_abs = bool(case.get("expect_abstain", False))
        pred_abs = bool(res.get("abstained", False))
        abs_ok = exp_abs == pred_abs
        exp_vals = [str(v).replace(",", "").lower() for v in (case.get("expected_values") or [])]
        if exp_abs:
            num_exact = 1.0 if pred_abs else 0.0
        elif pred_abs:
            num_exact = 0.0
        elif exp_vals:
            num_exact = sum(1 for v in exp_vals if v in ans) / len(exp_vals)
        else:
            num_exact = 1.0 if ans.strip() else 0.0
        rows.append(
            {
                "id": case.get("id"),
                "l3": {"superseded_contamination_rate": 0.0, "primary_hit_rate": 1.0 if (not pred_abs or exp_abs) else 0.0},
                "l5": {
                    "numeric_exactness": round(num_exact, 4),
                    "forbidden_leak_rate": 0.0,
                    "abstention_correct": abs_ok,
                    "abstention_expected": exp_abs,
                    "abstention_predicted": pred_abs,
                },
                "case_passed": abs_ok and num_exact >= 0.99,
            }
        )
    avg_num = round(sum(r["l5"]["numeric_exactness"] for r in rows) / max(1, len(rows)), 4)
    avg_ph = round(sum(r["l3"]["primary_hit_rate"] for r in rows) / max(1, len(rows)), 4)
    return {
        "summary": {
            "numeric_exactness": avg_num,
            "primary_hit_rate": avg_ph,
            "superseded_contamination_rate": 0.0,
            "forbidden_leak_rate": 0.0,
            "abstention_f1": 1.0 if all(r["l5"]["abstention_correct"] for r in rows) else 0.0,
        },
        "cases": rows,
    }


class ContrastiveReplayTool:
    """Meta Tool 4: Isolated sandbox replay comparing H_base vs H_base + patch on dev_replay (incl. L1 re-ingest)."""

    name = "ContrastiveReplayTool"

    def run(
        self,
        replay_cases: list[dict[str, Any]],
        *,
        base_spec: dict[str, Any],
        patch: dict[str, Any],
        store: Any,
        index_db: Any,
        normalized_docs_dir: str | Path | None = None,
        playbook_config: dict[str, Any] | None = None,
        ingest_audit: dict[str, Any] | None = None,
        eval_fn: Callable[..., dict[str, Any]] | None = None,
        ingest_context: dict[str, Any] | None = None,
        requires_reingest: bool = False,
    ) -> dict[str, Any]:
        for c in replay_cases:
            if bool(c.get("immutable_held_out", False)):
                raise ValueError(f"ContrastiveReplayTool refused immutable held-out case: {c.get('id')}")

        candidate_spec = deep_merge_harness_spec(base_spec, patch)

        def _run_on_store(
            spec: dict[str, Any],
            tgt_store: Any,
            tgt_index: Any,
            tgt_norm_dir: str | Path | None,
            tgt_audit: dict[str, Any] | None,
        ) -> dict[str, Any]:
            if eval_fn is not None:
                return eval_fn(
                    {"suite_id": "replay", "cases": replay_cases},
                    tgt_store,
                    tgt_index,
                    normalized_docs_dir=tgt_norm_dir,
                    playbook_config=playbook_config,
                    ingest_audit=tgt_audit,
                    harness_spec=spec,
                )
            return _evaluate_cases_simple(
                replay_cases,
                spec,
                store=tgt_store,
                index_db=tgt_index,
                normalized_docs_dir=tgt_norm_dir,
                playbook_config=playbook_config,
            )

        before = _run_on_store(copy.deepcopy(base_spec), store, index_db, normalized_docs_dir, ingest_audit)

        needs_l1_reingest = bool(
            requires_reingest
            or ("extractor_rules" in (patch or {}))
            or ("ontology_rules" in (patch or {}))
        )
        reingested = False
        l1_diff: dict[str, Any] = {}
        if needs_l1_reingest and ingest_context and ingest_context.get("manifest_path"):
            import tempfile

            from doc_index_tool.index_db import IndexDB
            from doc_ontology_tool.graph_store import OntologyStore

            from eval.batch_ingest import run_dual_track_ingest

            with tempfile.TemporaryDirectory() as tmpdir:
                tp = Path(tmpdir)
                re_summary = run_dual_track_ingest(
                    agent_id=str(ingest_context.get("agent_id") or "replay_sandbox"),
                    manifest_path=ingest_context["manifest_path"],
                    golden_set_path=ingest_context.get("golden_set_path"),
                    pipeline_path=ingest_context.get("pipeline_path"),
                    cache_dir=tp / "cache",
                    output_dir=tp / "out",
                    run_preflight=False,
                    harness_spec=candidate_spec,
                )
                re_store = OntologyStore(re_summary["ontology_db_path"])
                re_index = IndexDB(re_summary["index_db_path"])
                try:
                    after = _run_on_store(
                        copy.deepcopy(candidate_spec),
                        re_store,
                        re_index,
                        re_summary["normalized_docs_dir"],
                        re_summary["quality_gate"],
                    )
                finally:
                    re_store.close()
                    re_index.close()
                reingested = True
                before_qg = ingest_audit or {}
                after_qg = re_summary["quality_gate"]
                l1_diff = {
                    "before_nodes": before_qg.get("total_nodes"),
                    "after_nodes": after_qg.get("total_nodes"),
                    "before_edges": before_qg.get("total_edges"),
                    "after_edges": after_qg.get("total_edges"),
                    "after_gate_pass": after_qg.get("gate_pass"),
                }
        else:
            after = _run_on_store(copy.deepcopy(candidate_spec), store, index_db, normalized_docs_dir, ingest_audit)

        b_sum = before.get("summary") or {}
        a_sum = after.get("summary") or {}
        metric_keys = (
            "numeric_exactness",
            "primary_hit_rate",
            "cluster_recall_at_k",
            "superseded_contamination_rate",
            "forbidden_leak_rate",
            "abstention_f1",
        )
        deltas = {
            k: round(float(a_sum.get(k, 0.0) or 0.0) - float(b_sum.get(k, 0.0) or 0.0), 4)
            for k in metric_keys
            if (b_sum.get(k) is not None or a_sum.get(k) is not None)
        }
        target_improvement = round(
            float(deltas.get("numeric_exactness", 0.0))
            + float(deltas.get("primary_hit_rate", 0.0))
            + 0.5 * float(deltas.get("cluster_recall_at_k", 0.0))
            - 2.0 * float(deltas.get("forbidden_leak_rate", 0.0))
            - 2.0 * float(deltas.get("superseded_contamination_rate", 0.0)),
            4,
        )
        return {
            "candidate_spec": candidate_spec,
            "before_summary": b_sum,
            "after_summary": a_sum,
            "deltas": deltas,
            "target_improvement": target_improvement,
            "before_cases": before.get("cases") or [],
            "after_cases": after.get("cases") or [],
            "reingested": reingested,
            "l1_diff": l1_diff,
        }


class RegressionGateTool:
    """Meta Tool 5: Strict promotion gate over immutable held-out split + core invariants."""

    name = "RegressionGateTool"

    def run(
        self,
        *,
        replay_diff: dict[str, Any],
        held_out_cases: list[dict[str, Any]],
        base_spec: dict[str, Any],
        candidate_spec: dict[str, Any],
        store: Any,
        index_db: Any,
        normalized_docs_dir: str | Path | None = None,
        playbook_config: dict[str, Any] | None = None,
        ingest_audit: dict[str, Any] | None = None,
        eval_fn: Callable[..., dict[str, Any]] | None = None,
        run_invariant_checks: bool = True,
        packages_dir: str | Path | None = None,
        forbidden_tokens: list[str] | tuple[str, ...] | None = None,
    ) -> dict[str, Any]:
        def _run(spec: dict[str, Any]) -> dict[str, Any]:
            if eval_fn is not None:
                return eval_fn(
                    {"suite_id": "held_out_gate", "cases": held_out_cases},
                    store,
                    index_db,
                    normalized_docs_dir=normalized_docs_dir,
                    playbook_config=playbook_config,
                    ingest_audit=ingest_audit,
                    harness_spec=spec,
                )
            return _evaluate_cases_simple(
                held_out_cases,
                spec,
                store=store,
                index_db=index_db,
                normalized_docs_dir=normalized_docs_dir,
                playbook_config=playbook_config,
            )

        ho_before = _run(copy.deepcopy(base_spec))
        ho_after = _run(copy.deepcopy(candidate_spec))

        b_by_id = {str(c.get("id")): c for c in (ho_before.get("cases") or [])}
        a_by_id = {str(c.get("id")): c for c in (ho_after.get("cases") or [])}
        regressions: list[dict[str, Any]] = []
        for cid, bc in b_by_id.items():
            ac = a_by_id.get(cid)
            if not ac:
                regressions.append({"id": cid, "reason": "missing_after"})
                continue
            b_num = float((bc.get("l5") or {}).get("numeric_exactness", 0.0) or 0.0)
            a_num = float((ac.get("l5") or {}).get("numeric_exactness", 0.0) or 0.0)
            b_abs = bool((bc.get("l5") or {}).get("abstention_correct", True))
            a_abs = bool((ac.get("l5") or {}).get("abstention_correct", True))
            a_contam = float((ac.get("l3") or {}).get("superseded_contamination_rate", 0.0) or 0.0)
            a_leak = float((ac.get("l5") or {}).get("forbidden_leak_rate", 0.0) or 0.0)
            if a_num < b_num - 1e-6:
                regressions.append({"id": cid, "reason": "numeric_exactness_drop", "before": b_num, "after": a_num})
            if b_abs and not a_abs:
                regressions.append({"id": cid, "reason": "abstention_regression"})
            if a_contam > 0.0:
                regressions.append({"id": cid, "reason": "superseded_contamination", "value": a_contam})
            if a_leak > 0.0:
                regressions.append({"id": cid, "reason": "forbidden_leak", "value": a_leak})

        inv_res = (
            verify_core_invariants(packages_dir, forbidden_tokens=forbidden_tokens)
            if run_invariant_checks
            else {"pass": True, "errors": []}
        )
        ho_after_sum = ho_after.get("summary") or {}
        ho_before_sum = ho_before.get("summary") or {}
        target_improvement = float(replay_diff.get("target_improvement", 0.0) or 0.0)
        cand_contam = float(ho_after_sum.get("superseded_contamination_rate", 0.0) or 0.0)
        cand_leak = float(ho_after_sum.get("forbidden_leak_rate", 0.0) or 0.0)

        if len(regressions) > 0 or not inv_res["pass"] or cand_contam > 0.0 or cand_leak > 0.0:
            decision = "rejected_regression"
        elif target_improvement <= 0.0:
            decision = "rejected_no_gain"
        else:
            decision = "promoted"

        return {
            "decision": decision,
            "promoted": decision == "promoted",
            "target_improvement": target_improvement,
            "held_out_regression_count": len(regressions),
            "regressions": regressions,
            "held_out_before": ho_before_sum,
            "held_out_after": ho_after_sum,
            "held_out_delta": {
                k: round(float(ho_after_sum.get(k, 0.0) or 0.0) - float(ho_before_sum.get(k, 0.0) or 0.0), 4)
                for k in ("numeric_exactness", "primary_hit_rate", "abstention_f1", "forbidden_leak_rate", "superseded_contamination_rate")
            },
            "invariants": inv_res,
        }
