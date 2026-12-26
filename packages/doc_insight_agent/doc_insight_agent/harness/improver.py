"""ImprovementLibrary & Tier 2 Continual Recursive Improvement Runner (P3-W2).

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any, Callable

from doc_insight_agent.harness.meta_tools import (
    ContrastiveReplayTool,
    FailureLocalizerTool,
    HarnessPatchProposerTool,
    RegressionGateTool,
    TraceInspectTool,
)
from doc_insight_agent.harness.registry import HarnessRegistry


class ImprovementLibrary:
    """Persistent SQLite WAL store accumulating evidence-based improvement lessons."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._mem_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._mem_conn.row_factory = sqlite3.Row
        else:
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        if self._mem_conn is not None:
            return self._mem_conn
        conn = sqlite3.connect(self.db_path, timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        return conn

    def _close(self, conn: sqlite3.Connection) -> None:
        if self._mem_conn is None:
            conn.close()

    def close(self) -> None:
        if self._mem_conn is not None:
            self._mem_conn.close()
            self._mem_conn = None

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS improvement_lessons (
                    lesson_id TEXT PRIMARY KEY,
                    agent_id TEXT DEFAULT '',
                    base_version TEXT DEFAULT 'H0',
                    candidate_version TEXT DEFAULT '',
                    root_cause_layer TEXT DEFAULT '',
                    failure_code TEXT DEFAULT '',
                    patch_signature TEXT DEFAULT '',
                    patch_json TEXT DEFAULT '{}',
                    decision TEXT NOT NULL,
                    target_delta_json TEXT DEFAULT '{}',
                    held_out_delta_json TEXT DEFAULT '{}',
                    lesson_text TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_il_sig ON improvement_lessons(patch_signature);
                CREATE INDEX IF NOT EXISTS idx_il_agent ON improvement_lessons(agent_id);
            """)
            conn.commit()
        finally:
            self._close(conn)

    def record_lesson(
        self,
        *,
        agent_id: str,
        base_version: str,
        candidate_version: str,
        root_cause_layer: str,
        failure_code: str,
        patch_signature: str,
        patch: dict[str, Any],
        decision: str,
        target_delta: dict[str, Any],
        held_out_delta: dict[str, Any],
        lesson_text: str,
    ) -> str:
        lesson_id = f"les_{uuid.uuid4().hex[:12]}"
        conn = self._connect()
        try:
            conn.execute(
                """INSERT INTO improvement_lessons
                   (lesson_id, agent_id, base_version, candidate_version, root_cause_layer,
                    failure_code, patch_signature, patch_json, decision, target_delta_json,
                    held_out_delta_json, lesson_text)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    lesson_id,
                    str(agent_id),
                    str(base_version),
                    str(candidate_version),
                    str(root_cause_layer),
                    str(failure_code),
                    str(patch_signature),
                    json.dumps(patch, ensure_ascii=False),
                    str(decision),
                    json.dumps(target_delta, ensure_ascii=False),
                    json.dumps(held_out_delta, ensure_ascii=False),
                    str(lesson_text),
                ),
            )
            conn.commit()
            return lesson_id
        finally:
            self._close(conn)

    def list_lessons(
        self,
        *,
        agent_id: str | None = None,
        decision: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            clauses: list[str] = []
            params: list[Any] = []
            if agent_id:
                clauses.append("agent_id = ?")
                params.append(str(agent_id))
            if decision:
                clauses.append("decision = ?")
                params.append(str(decision))
            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            params.append(max(1, int(limit)))
            rows = conn.execute(
                f"SELECT * FROM improvement_lessons {where_sql} ORDER BY rowid DESC LIMIT ?",
                params,
            ).fetchall()
        finally:
            self._close(conn)

        return [
            {
                "lesson_id": r["lesson_id"],
                "agent_id": r["agent_id"],
                "base_version": r["base_version"],
                "candidate_version": r["candidate_version"],
                "root_cause_layer": r["root_cause_layer"],
                "failure_code": r["failure_code"],
                "patch_signature": r["patch_signature"],
                "patch": json.loads(r["patch_json"] or "{}"),
                "decision": r["decision"],
                "target_delta": json.loads(r["target_delta_json"] or "{}"),
                "held_out_delta": json.loads(r["held_out_delta_json"] or "{}"),
                "lesson_text": r["lesson_text"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def has_rejected_signature(self, patch_signature: str) -> bool:
        conn = self._connect()
        try:
            row = conn.execute(
                """SELECT 1 FROM improvement_lessons
                   WHERE patch_signature = ? AND decision LIKE 'rejected%' LIMIT 1""",
                (str(patch_signature),),
            ).fetchone()
            return row is not None
        finally:
            self._close(conn)


class RecursiveImprovementAgent:
    """Multi-hypothesis Tier 2 recursive improvement loop supporting L1 re-ingest and HITL gating."""

    def __init__(self, *, max_iterations: int = 3, max_hypotheses: int = 3) -> None:
        self.max_iterations = max(1, int(max_iterations))
        self.max_hypotheses = max(1, int(max_hypotheses))
        self.inspect_tool = TraceInspectTool()
        self.localize_tool = FailureLocalizerTool()
        self.propose_tool = HarnessPatchProposerTool()
        self.replay_tool = ContrastiveReplayTool()
        self.gate_tool = RegressionGateTool()

    def run(
        self,
        *,
        agent_id: str,
        trace_store: Any,
        trace_id: str,
        replay_cases: list[dict[str, Any]],
        held_out_cases: list[dict[str, Any]],
        registry: HarnessRegistry,
        library: ImprovementLibrary,
        store: Any,
        index_db: Any,
        expected_for_trace: dict[str, Any] | None = None,
        alias_hint: dict[str, list[str]] | None = None,
        normalized_docs_dir: str | Path | None = None,
        playbook_config: dict[str, Any] | None = None,
        ingest_audit: dict[str, Any] | None = None,
        eval_fn: Callable[..., dict[str, Any]] | None = None,
        llm_client: Any = None,
        run_invariant_checks: bool = True,
        packages_dir: str | Path | None = None,
        forbidden_tokens: list[str] | tuple[str, ...] | None = None,
        ingest_context: dict[str, Any] | None = None,
        requires_reingest: bool = False,
        require_human_approval: bool = False,
        governance_store: Any = None,
    ) -> dict[str, Any]:
        active_entry = registry.get_active()
        base_version = active_entry["version"]
        base_spec = active_entry["spec"]

        # 1. Inspect trace
        trace_bundle = self.inspect_tool.run(trace_store, trace_id)
        # 2. Localize failure layer
        root_cause = self.localize_tool.run(
            trace_bundle,
            expected=expected_for_trace,
            normalized_docs_dir=normalized_docs_dir,
            store=store,
        )
        # 3. Propose ranked minimal patches (never sees held_out_cases!)
        prior_lessons = library.list_lessons(agent_id=agent_id, limit=50)
        candidates = self.propose_tool.propose_candidates(
            root_cause,
            base_spec,
            alias_hint=alias_hint,
            lessons=prior_lessons,
            llm_client=llm_client,
            max_hypotheses=max(self.max_hypotheses, self.max_iterations),
            forbidden_tokens=forbidden_tokens,
        )

        attempts: list[dict[str, Any]] = []
        last_result: dict[str, Any] | None = None

        for proposal in candidates:
            if len(attempts) >= self.max_iterations:
                break
            patch = proposal["patch"]
            patch_sig = proposal["patch_signature"]
            if len(attempts) > 0 and library.has_rejected_signature(patch_sig):
                continue

            if proposal["pollution_violations"]:
                lesson_id = library.record_lesson(
                    agent_id=agent_id,
                    base_version=base_version,
                    candidate_version="",
                    root_cause_layer=root_cause["root_cause_layer"],
                    failure_code=root_cause["failure_code"],
                    patch_signature=patch_sig,
                    patch=patch,
                    decision="rejected_pollution",
                    target_delta={},
                    held_out_delta={},
                    lesson_text=f"Rejected patch due to core pollution: {proposal['pollution_violations']}",
                )
                last_result = {
                    "decision": "rejected_pollution",
                    "promoted": False,
                    "base_version": base_version,
                    "candidate_version": "",
                    "root_cause": root_cause,
                    "proposal": proposal,
                    "lesson_id": lesson_id,
                    "attempts": attempts,
                }
                attempts.append({"patch_signature": patch_sig, "decision": "rejected_pollution", "lesson_id": lesson_id})
                continue

            candidate_entry = registry.register_candidate(
                base_version,
                patch,
                description=f"Auto patch for {root_cause['root_cause_layer']}:{root_cause['failure_code']}",
                metadata={"trace_id": trace_id, "patch_signature": patch_sig},
            )
            cand_version = candidate_entry["version"]

            eff_reingest = bool(
                requires_reingest
                or proposal.get("requires_reingest", False)
                or ("extractor_rules" in patch)
                or ("ontology_rules" in patch)
            )
            # 4. Contrastive replay on dev_replay ONLY (with optional sandboxed L1 re-ingest)
            replay_diff = self.replay_tool.run(
                replay_cases,
                base_spec=base_spec,
                patch=patch,
                store=store,
                index_db=index_db,
                normalized_docs_dir=normalized_docs_dir,
                playbook_config=playbook_config,
                ingest_audit=ingest_audit,
                eval_fn=eval_fn,
                ingest_context=ingest_context,
                requires_reingest=eff_reingest,
            )

            # 5. Regression gate on immutable held-out + invariants
            gate_report = self.gate_tool.run(
                replay_diff=replay_diff,
                held_out_cases=held_out_cases,
                base_spec=base_spec,
                candidate_spec=replay_diff["candidate_spec"],
                store=store,
                index_db=index_db,
                normalized_docs_dir=normalized_docs_dir,
                playbook_config=playbook_config,
                ingest_audit=ingest_audit,
                eval_fn=eval_fn,
                run_invariant_checks=run_invariant_checks,
                packages_dir=packages_dir,
                forbidden_tokens=forbidden_tokens,
            )

            decision = gate_report["decision"]
            promoted = False
            proposal_id = ""
            if gate_report["promoted"]:
                if require_human_approval and governance_store is not None:
                    gov_prop = governance_store.submit_proposal(
                        agent_id=agent_id,
                        proposal_type="harness_patch",
                        candidate_version=cand_version,
                        payload={
                            "patch": patch,
                            "patch_signature": patch_sig,
                            "root_cause": root_cause,
                            "reingested": bool(replay_diff.get("reingested", False)),
                            "l1_diff": replay_diff.get("l1_diff") or {},
                        },
                        gate_report=gate_report,
                    )
                    proposal_id = str(gov_prop.get("proposal_id") or "")
                    decision = "pending_approval"
                else:
                    registry.promote(cand_version, gate_report=gate_report)
                    promoted = True
            else:
                registry.reject(cand_version, reason=decision, gate_report=gate_report)

            lesson_text = (
                f"[{decision}] {base_version}->{cand_version} "
                f"layer={root_cause['root_cause_layer']} code={root_cause['failure_code']} "
                f"target_gain={replay_diff['target_improvement']} "
                f"held_out_reg={gate_report['held_out_regression_count']}"
                + (f" reingested={replay_diff.get('reingested')}" if replay_diff.get("reingested") else "")
            )
            lesson_id = library.record_lesson(
                agent_id=agent_id,
                base_version=base_version,
                candidate_version=cand_version,
                root_cause_layer=root_cause["root_cause_layer"],
                failure_code=root_cause["failure_code"],
                patch_signature=patch_sig,
                patch=patch,
                decision=decision,
                target_delta=replay_diff["deltas"],
                held_out_delta=gate_report["held_out_delta"],
                lesson_text=lesson_text,
            )

            attempt_info = {
                "candidate_version": cand_version,
                "patch_signature": patch_sig,
                "target_section": proposal.get("target_section", ""),
                "decision": decision,
                "promoted": promoted,
                "reingested": bool(replay_diff.get("reingested", False)),
                "lesson_id": lesson_id,
            }
            if proposal_id:
                attempt_info["proposal_id"] = proposal_id
            attempts.append(attempt_info)

            last_result = {
                "decision": decision,
                "promoted": promoted,
                "base_version": base_version,
                "candidate_version": cand_version,
                "active_version": registry.get_active()["version"],
                "root_cause": root_cause,
                "proposal": proposal,
                "proposal_id": proposal_id,
                "replay_diff": {
                    "before_summary": replay_diff["before_summary"],
                    "after_summary": replay_diff["after_summary"],
                    "deltas": replay_diff["deltas"],
                    "target_improvement": replay_diff["target_improvement"],
                    "reingested": bool(replay_diff.get("reingested", False)),
                    "l1_diff": replay_diff.get("l1_diff") or {},
                },
                "gate_report": gate_report,
                "lesson_id": lesson_id,
                "lesson_text": lesson_text,
                "attempts": attempts,
            }

            if decision in ("promoted", "pending_approval"):
                return last_result

        if last_result is not None:
            return last_result

        return {
            "decision": "no_candidates",
            "promoted": False,
            "base_version": base_version,
            "candidate_version": "",
            "active_version": registry.get_active()["version"],
            "root_cause": root_cause,
            "attempts": attempts,
        }


def run_recursive_improvement_cycle(
    *,
    agent_id: str,
    trace_store: Any,
    trace_id: str,
    replay_cases: list[dict[str, Any]],
    held_out_cases: list[dict[str, Any]],
    registry: HarnessRegistry,
    library: ImprovementLibrary,
    store: Any,
    index_db: Any,
    expected_for_trace: dict[str, Any] | None = None,
    alias_hint: dict[str, list[str]] | None = None,
    normalized_docs_dir: str | Path | None = None,
    playbook_config: dict[str, Any] | None = None,
    ingest_audit: dict[str, Any] | None = None,
    eval_fn: Callable[..., dict[str, Any]] | None = None,
    llm_client: Any = None,
    run_invariant_checks: bool = True,
    packages_dir: str | Path | None = None,
    forbidden_tokens: list[str] | tuple[str, ...] | None = None,
    ingest_context: dict[str, Any] | None = None,
    requires_reingest: bool = False,
    require_human_approval: bool = False,
    governance_store: Any = None,
    max_iterations: int = 1,
) -> dict[str, Any]:
    """Execute one (or up to max_iterations) 5-tool Tier 2 recursive improvement cycles."""
    agent = RecursiveImprovementAgent(
        max_iterations=max_iterations,
        max_hypotheses=max(3, max_iterations),
    )
    return agent.run(
        agent_id=agent_id,
        trace_store=trace_store,
        trace_id=trace_id,
        replay_cases=replay_cases,
        held_out_cases=held_out_cases,
        registry=registry,
        library=library,
        store=store,
        index_db=index_db,
        expected_for_trace=expected_for_trace,
        alias_hint=alias_hint,
        normalized_docs_dir=normalized_docs_dir,
        playbook_config=playbook_config,
        ingest_audit=ingest_audit,
        eval_fn=eval_fn,
        llm_client=llm_client,
        run_invariant_checks=run_invariant_checks,
        packages_dir=packages_dir,
        forbidden_tokens=forbidden_tokens,
        ingest_context=ingest_context,
        requires_reingest=requires_reingest,
        require_human_approval=require_human_approval,
        governance_store=governance_store,
    )
