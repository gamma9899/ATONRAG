"""SQLite WAL Unified Persistent Trace & Lineage Store (P2-W1).

Tables:
  1. ingest_runs         — batch/incremental ingest runs, embedder/harness version, KG audit
  2. query_traces        — query frames, final answers, abstention, latency, eval scores, feedback
  3. trace_spans         — per-hop / per-stage inputs, outputs, status, latency
  4. candidate_decisions — accepted and rejected/pruned/filtered candidates with score breakdowns
  5. failure_signals     — automated and user-feedback failure triggers for recursive improvement

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any


def _json_dumps(data: Any) -> str:
    return json.dumps(data if data is not None else {}, ensure_ascii=False, default=str)


def _json_loads(raw: str | None, default: Any) -> Any:
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


class TraceStore:
    """Thread-safe persistent SQLite WAL store for traces, lineage, candidates, and failure signals."""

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
                CREATE TABLE IF NOT EXISTS ingest_runs (
                    ingest_run_id TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    harness_version TEXT DEFAULT 'H0',
                    kg_version TEXT DEFAULT 'v3',
                    embedder_id TEXT DEFAULT '',
                    manifest_hash TEXT DEFAULT '',
                    quality_gate_json TEXT DEFAULT '{}',
                    stats_json TEXT DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS query_traces (
                    trace_id TEXT PRIMARY KEY,
                    agent_id TEXT DEFAULT '',
                    session_id TEXT DEFAULT '',
                    ingest_run_id TEXT DEFAULT '',
                    harness_version TEXT DEFAULT 'H0',
                    raw_query TEXT NOT NULL,
                    query_frame_json TEXT DEFAULT '{}',
                    final_answer TEXT DEFAULT '',
                    abstained INTEGER DEFAULT 0,
                    stop_reason TEXT DEFAULT '',
                    total_latency_ms REAL DEFAULT 0.0,
                    llm_calls INTEGER DEFAULT 0,
                    prompt_tokens INTEGER DEFAULT 0,
                    completion_tokens INTEGER DEFAULT 0,
                    cost_usd REAL DEFAULT 0.0,
                    pii_masked_count INTEGER DEFAULT 0,
                    scorecard_json TEXT DEFAULT '{}',
                    eval_scores_json TEXT DEFAULT '{}',
                    feedback_json TEXT DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS trace_spans (
                    span_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trace_id TEXT NOT NULL,
                    hop_index INTEGER DEFAULT 0,
                    stage TEXT NOT NULL,
                    tool_name TEXT DEFAULT '',
                    status TEXT DEFAULT 'ok',
                    latency_ms REAL DEFAULT 0.0,
                    input_json TEXT DEFAULT '{}',
                    output_json TEXT DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS candidate_decisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trace_id TEXT NOT NULL,
                    hop_index INTEGER DEFAULT 0,
                    stage TEXT NOT NULL,
                    candidate_id TEXT NOT NULL,
                    candidate_label TEXT DEFAULT '',
                    candidate_kind TEXT DEFAULT '',
                    decision TEXT NOT NULL,
                    score REAL DEFAULT 0.0,
                    score_breakdown_json TEXT DEFAULT '{}',
                    reason_code TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS failure_signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trace_id TEXT NOT NULL,
                    signal_type TEXT NOT NULL,
                    severity TEXT DEFAULT 'warning',
                    detail_json TEXT DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_qt_agent ON query_traces(agent_id);
                CREATE INDEX IF NOT EXISTS idx_qt_session ON query_traces(session_id);
                CREATE INDEX IF NOT EXISTS idx_spans_trace ON trace_spans(trace_id);
                CREATE INDEX IF NOT EXISTS idx_cand_trace ON candidate_decisions(trace_id);
                CREATE INDEX IF NOT EXISTS idx_fail_trace ON failure_signals(trace_id);
                CREATE INDEX IF NOT EXISTS idx_fail_type ON failure_signals(signal_type);
            """)
            qt_cols = {r["name"] for r in conn.execute("PRAGMA table_info(query_traces)").fetchall()}
            if "prompt_tokens" not in qt_cols:
                conn.execute("ALTER TABLE query_traces ADD COLUMN prompt_tokens INTEGER DEFAULT 0")
            if "completion_tokens" not in qt_cols:
                conn.execute("ALTER TABLE query_traces ADD COLUMN completion_tokens INTEGER DEFAULT 0")
            if "cost_usd" not in qt_cols:
                conn.execute("ALTER TABLE query_traces ADD COLUMN cost_usd REAL DEFAULT 0.0")
            if "pii_masked_count" not in qt_cols:
                conn.execute("ALTER TABLE query_traces ADD COLUMN pii_masked_count INTEGER DEFAULT 0")
            conn.commit()
        finally:
            self._close(conn)

    # --- Ingest run lineage ---

    def record_ingest_run(
        self,
        agent_id: str,
        *,
        harness_version: str = "H0",
        kg_version: str = "v3",
        embedder_id: str = "",
        manifest_hash: str = "",
        quality_gate: dict[str, Any] | None = None,
        stats: dict[str, Any] | None = None,
        ingest_run_id: str | None = None,
    ) -> str:
        run_id = ingest_run_id or f"ing_{uuid.uuid4().hex[:12]}"
        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO ingest_runs
                   (ingest_run_id, agent_id, harness_version, kg_version, embedder_id,
                    manifest_hash, quality_gate_json, stats_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    run_id,
                    str(agent_id),
                    str(harness_version),
                    str(kg_version),
                    str(embedder_id),
                    str(manifest_hash),
                    _json_dumps(quality_gate or {}),
                    _json_dumps(stats or {}),
                ),
            )
            conn.commit()
            return run_id
        finally:
            self._close(conn)

    def get_latest_ingest_run(self, agent_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute(
                """SELECT * FROM ingest_runs WHERE agent_id = ?
                   ORDER BY rowid DESC LIMIT 1""",
                (str(agent_id),),
            ).fetchone()
            return self._hydrate_ingest_run(row) if row else None
        finally:
            self._close(conn)

    @staticmethod
    def _hydrate_ingest_run(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "ingest_run_id": row["ingest_run_id"],
            "agent_id": row["agent_id"],
            "harness_version": row["harness_version"],
            "kg_version": row["kg_version"],
            "embedder_id": row["embedder_id"],
            "manifest_hash": row["manifest_hash"],
            "quality_gate": _json_loads(row["quality_gate_json"], {}),
            "stats": _json_loads(row["stats_json"], {}),
            "created_at": row["created_at"],
        }

    # --- Query trace lifecycle ---

    def start_query_trace(
        self,
        raw_query: str,
        *,
        agent_id: str = "",
        session_id: str = "",
        ingest_run_id: str = "",
        harness_version: str = "H0",
        query_frame: dict[str, Any] | None = None,
        trace_id: str | None = None,
    ) -> str:
        tid = trace_id or f"tr_{uuid.uuid4().hex[:12]}"
        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO query_traces
                   (trace_id, agent_id, session_id, ingest_run_id, harness_version,
                    raw_query, query_frame_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    tid,
                    str(agent_id or ""),
                    str(session_id or ""),
                    str(ingest_run_id or ""),
                    str(harness_version or "H0"),
                    str(raw_query),
                    _json_dumps(query_frame or {}),
                ),
            )
            conn.commit()
            return tid
        finally:
            self._close(conn)

    def append_span(
        self,
        trace_id: str,
        stage: str,
        *,
        hop_index: int = 0,
        tool_name: str = "",
        status: str = "ok",
        latency_ms: float = 0.0,
        input_data: dict[str, Any] | None = None,
        output_data: dict[str, Any] | None = None,
    ) -> int:
        conn = self._connect()
        try:
            cur = conn.execute(
                """INSERT INTO trace_spans
                   (trace_id, hop_index, stage, tool_name, status, latency_ms, input_json, output_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    str(trace_id),
                    int(hop_index),
                    str(stage),
                    str(tool_name or ""),
                    str(status or "ok"),
                    float(latency_ms),
                    _json_dumps(input_data or {}),
                    _json_dumps(output_data or {}),
                ),
            )
            conn.commit()
            return int(cur.lastrowid or 0)
        finally:
            self._close(conn)

    def record_candidate_decisions(
        self,
        trace_id: str,
        decisions: list[dict[str, Any]],
        *,
        hop_index: int = 0,
        default_stage: str = "key_match",
    ) -> int:
        if not decisions:
            return 0
        rows_data: list[tuple[Any, ...]] = []
        for item in decisions:
            if not isinstance(item, dict):
                continue
            cand_id = str(
                item.get("candidate_id")
                or item.get("cluster_id")
                or item.get("node_id")
                or item.get("id")
                or ""
            )
            if not cand_id:
                continue
            cand_label = str(
                item.get("candidate_label")
                or item.get("canonical_label")
                or item.get("label")
                or cand_id
            )
            cand_kind = str(
                item.get("candidate_kind")
                or item.get("kind")
                or ("concept_cluster" if item.get("cluster_id") else "")
            )
            stage = str(
                item.get("stage")
                or (
                    "graph_traverse"
                    if item.get("node_id") and not item.get("cluster_id") and item.get("reason_code") in ("below_threshold", "below_top_k")
                    else default_stage
                )
            )
            decision = str(item.get("decision") or ("rejected" if item.get("reason_code") else "accepted"))
            raw_score = item.get("score")
            if raw_score is None:
                raw_score = item.get("rrf_score", 0.0)
            try:
                score = float(raw_score or 0.0)
            except (TypeError, ValueError):
                score = 0.0
            breakdown = item.get("score_breakdown")
            if not isinstance(breakdown, dict):
                breakdown = {
                    k: item[k]
                    for k in ("alias", "bm25", "dense", "rrf", "rrf_score", "relation")
                    if k in item
                }
            reason_code = str(item.get("reason_code") or "")
            eff_hop = int(item.get("hop_index", hop_index))
            rows_data.append(
                (
                    str(trace_id),
                    eff_hop,
                    stage,
                    cand_id,
                    cand_label,
                    cand_kind,
                    decision,
                    score,
                    _json_dumps(breakdown),
                    reason_code,
                )
            )
        if not rows_data:
            return 0
        conn = self._connect()
        try:
            conn.executemany(
                """INSERT INTO candidate_decisions
                   (trace_id, hop_index, stage, candidate_id, candidate_label, candidate_kind,
                    decision, score, score_breakdown_json, reason_code)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                rows_data,
            )
            conn.commit()
            return len(rows_data)
        finally:
            self._close(conn)

    def record_failure_signal(
        self,
        trace_id: str,
        signal_type: str,
        *,
        severity: str = "warning",
        detail: dict[str, Any] | None = None,
    ) -> int:
        conn = self._connect()
        try:
            cur = conn.execute(
                """INSERT INTO failure_signals
                   (trace_id, signal_type, severity, detail_json)
                   VALUES (?, ?, ?, ?)""",
                (
                    str(trace_id),
                    str(signal_type),
                    str(severity or "warning"),
                    _json_dumps(detail or {}),
                ),
            )
            conn.commit()
            return int(cur.lastrowid or 0)
        finally:
            self._close(conn)

    def finish_query_trace(
        self,
        trace_id: str,
        *,
        final_answer: str = "",
        abstained: bool = False,
        stop_reason: str = "",
        total_latency_ms: float = 0.0,
        llm_calls: int = 0,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        cost_usd: float = 0.0,
        pii_masked_count: int = 0,
        scorecard: dict[str, Any] | None = None,
        query_frame: dict[str, Any] | None = None,
        raw_query_override: str | None = None,
    ) -> None:
        conn = self._connect()
        try:
            sets = [
                "final_answer = ?",
                "abstained = ?",
                "stop_reason = ?",
                "total_latency_ms = ?",
                "llm_calls = ?",
                "prompt_tokens = ?",
                "completion_tokens = ?",
                "cost_usd = ?",
                "pii_masked_count = ?",
                "scorecard_json = ?",
            ]
            params: list[Any] = [
                str(final_answer),
                1 if abstained else 0,
                str(stop_reason),
                float(total_latency_ms),
                int(llm_calls),
                int(prompt_tokens or 0),
                int(completion_tokens or 0),
                float(cost_usd or 0.0),
                int(pii_masked_count or 0),
                _json_dumps(scorecard or {}),
            ]
            if query_frame is not None:
                sets.append("query_frame_json = ?")
                params.append(_json_dumps(query_frame))
            if raw_query_override is not None:
                sets.append("raw_query = ?")
                params.append(str(raw_query_override))
            params.append(str(trace_id))
            conn.execute(
                f"UPDATE query_traces SET {', '.join(sets)} WHERE trace_id = ?",
                params,
            )
            conn.commit()
        finally:
            self._close(conn)

    def update_eval_scores(self, trace_id: str, eval_scores: dict[str, Any]) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "UPDATE query_traces SET eval_scores_json = ? WHERE trace_id = ?",
                (_json_dumps(eval_scores), str(trace_id)),
            )
            conn.commit()
        finally:
            self._close(conn)

    def record_feedback(
        self,
        trace_id: str,
        *,
        rating: int | None = None,
        thumbs_down: bool = False,
        comment: str = "",
        expected_answer: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT trace_id FROM query_traces WHERE trace_id = ?",
                (str(trace_id),),
            ).fetchone()
            if row is None:
                return None
            is_negative = bool(thumbs_down) or (rating is not None and rating < 0)
            fb_payload: dict[str, Any] = {
                "rating": rating,
                "thumbs_down": bool(thumbs_down),
                "comment": str(comment or ""),
                "expected_answer": expected_answer,
                "is_negative": is_negative,
                "metadata": dict(metadata or {}),
            }
            conn.execute(
                "UPDATE query_traces SET feedback_json = ? WHERE trace_id = ?",
                (_json_dumps(fb_payload), str(trace_id)),
            )
            signal_id: int | None = None
            if is_negative:
                cur = conn.execute(
                    """INSERT INTO failure_signals (trace_id, signal_type, severity, detail_json)
                       VALUES (?, ?, ?, ?)""",
                    (
                        str(trace_id),
                        "user_thumbs_down",
                        "error",
                        _json_dumps({"rating": rating, "comment": comment, "expected_answer": expected_answer}),
                    ),
                )
                signal_id = int(cur.lastrowid or 0)
            conn.commit()
            return {"trace_id": str(trace_id), "feedback": fb_payload, "failure_signal_id": signal_id}
        finally:
            self._close(conn)

    # --- Queries ---

    def get_trace(self, trace_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM query_traces WHERE trace_id = ?",
                (str(trace_id),),
            ).fetchone()
            if row is None:
                return None
            span_rows = conn.execute(
                "SELECT * FROM trace_spans WHERE trace_id = ? ORDER BY span_id ASC",
                (str(trace_id),),
            ).fetchall()
            cand_rows = conn.execute(
                "SELECT * FROM candidate_decisions WHERE trace_id = ? ORDER BY id ASC",
                (str(trace_id),),
            ).fetchall()
            sig_rows = conn.execute(
                "SELECT * FROM failure_signals WHERE trace_id = ? ORDER BY id ASC",
                (str(trace_id),),
            ).fetchall()
            ingest_run = None
            if row["ingest_run_id"]:
                ir = conn.execute(
                    "SELECT * FROM ingest_runs WHERE ingest_run_id = ?",
                    (row["ingest_run_id"],),
                ).fetchone()
                if ir is not None:
                    ingest_run = self._hydrate_ingest_run(ir)
        finally:
            self._close(conn)

        return {
            "trace_id": row["trace_id"],
            "agent_id": row["agent_id"],
            "session_id": row["session_id"],
            "ingest_run_id": row["ingest_run_id"],
            "harness_version": row["harness_version"],
            "raw_query": row["raw_query"],
            "query_frame": _json_loads(row["query_frame_json"], {}),
            "final_answer": row["final_answer"],
            "abstained": bool(row["abstained"]),
            "stop_reason": row["stop_reason"],
            "total_latency_ms": float(row["total_latency_ms"] or 0.0),
            "llm_calls": int(row["llm_calls"] or 0),
            "prompt_tokens": int(row["prompt_tokens"] or 0),
            "completion_tokens": int(row["completion_tokens"] or 0),
            "cost_usd": float(row["cost_usd"] or 0.0),
            "pii_masked_count": int(row["pii_masked_count"] or 0),
            "scorecard": _json_loads(row["scorecard_json"], {}),
            "eval_scores": _json_loads(row["eval_scores_json"], {}),
            "feedback": _json_loads(row["feedback_json"], {}),
            "created_at": row["created_at"],
            "ingest_run": ingest_run,
            "spans": [
                {
                    "span_id": sr["span_id"],
                    "hop_index": sr["hop_index"],
                    "stage": sr["stage"],
                    "tool_name": sr["tool_name"],
                    "status": sr["status"],
                    "latency_ms": float(sr["latency_ms"] or 0.0),
                    "input": _json_loads(sr["input_json"], {}),
                    "output": _json_loads(sr["output_json"], {}),
                    "created_at": sr["created_at"],
                }
                for sr in span_rows
            ],
            "candidate_decisions": [
                {
                    "id": cr["id"],
                    "hop_index": cr["hop_index"],
                    "stage": cr["stage"],
                    "candidate_id": cr["candidate_id"],
                    "candidate_label": cr["candidate_label"],
                    "candidate_kind": cr["candidate_kind"],
                    "decision": cr["decision"],
                    "score": float(cr["score"] or 0.0),
                    "score_breakdown": _json_loads(cr["score_breakdown_json"], {}),
                    "reason_code": cr["reason_code"],
                    "created_at": cr["created_at"],
                }
                for cr in cand_rows
            ],
            "failure_signals": [
                {
                    "id": fr["id"],
                    "signal_type": fr["signal_type"],
                    "severity": fr["severity"],
                    "detail": _json_loads(fr["detail_json"], {}),
                    "created_at": fr["created_at"],
                }
                for fr in sig_rows
            ],
        }

    def list_traces(
        self,
        *,
        agent_id: str | None = None,
        limit: int = 50,
        only_failures: bool = False,
    ) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            clauses: list[str] = []
            params: list[Any] = []
            if agent_id:
                clauses.append("qt.agent_id = ?")
                params.append(str(agent_id))
            if only_failures:
                clauses.append(
                    "EXISTS (SELECT 1 FROM failure_signals fs WHERE fs.trace_id = qt.trace_id)"
                )
            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            sql = f"""
                SELECT qt.*,
                       (SELECT COUNT(*) FROM failure_signals fs WHERE fs.trace_id = qt.trace_id) AS failure_count,
                       (SELECT COUNT(*) FROM trace_spans ts WHERE ts.trace_id = qt.trace_id) AS span_count
                FROM query_traces qt
                {where_sql}
                ORDER BY qt.rowid DESC
                LIMIT ?
            """
            params.append(max(1, int(limit)))
            rows = conn.execute(sql, params).fetchall()
        finally:
            self._close(conn)

        return [
            {
                "trace_id": r["trace_id"],
                "agent_id": r["agent_id"],
                "session_id": r["session_id"],
                "ingest_run_id": r["ingest_run_id"],
                "harness_version": r["harness_version"],
                "raw_query": r["raw_query"],
                "abstained": bool(r["abstained"]),
                "stop_reason": r["stop_reason"],
                "total_latency_ms": float(r["total_latency_ms"] or 0.0),
                "llm_calls": int(r["llm_calls"] or 0),
                "prompt_tokens": int(r["prompt_tokens"] or 0),
                "completion_tokens": int(r["completion_tokens"] or 0),
                "cost_usd": float(r["cost_usd"] or 0.0),
                "pii_masked_count": int(r["pii_masked_count"] or 0),
                "scorecard": _json_loads(r["scorecard_json"], {}),
                "eval_scores": _json_loads(r["eval_scores_json"], {}),
                "feedback": _json_loads(r["feedback_json"], {}),
                "failure_count": int(r["failure_count"] or 0),
                "span_count": int(r["span_count"] or 0),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def list_failure_signals(
        self,
        *,
        trace_id: str | None = None,
        signal_type: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            clauses: list[str] = []
            params: list[Any] = []
            if trace_id:
                clauses.append("trace_id = ?")
                params.append(str(trace_id))
            if signal_type:
                clauses.append("signal_type = ?")
                params.append(str(signal_type))
            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            params.append(max(1, int(limit)))
            rows = conn.execute(
                f"SELECT * FROM failure_signals {where_sql} ORDER BY id DESC LIMIT ?",
                params,
            ).fetchall()
        finally:
            self._close(conn)

        return [
            {
                "id": r["id"],
                "trace_id": r["trace_id"],
                "signal_type": r["signal_type"],
                "severity": r["severity"],
                "detail": _json_loads(r["detail_json"], {}),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def clear(self) -> None:
        conn = self._connect()
        try:
            conn.executescript("""
                DELETE FROM failure_signals;
                DELETE FROM candidate_decisions;
                DELETE FROM trace_spans;
                DELETE FROM query_traces;
                DELETE FROM ingest_runs;
            """)
            conn.commit()
        finally:
            self._close(conn)
