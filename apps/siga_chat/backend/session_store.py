"""SQLite WAL Multi-Turn Session Store for coreference & turn context (P3-W3)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class SessionStore:
    """Thread-safe persistent store tracking conversation turns per session_id."""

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
                CREATE TABLE IF NOT EXISTS session_turns (
                    turn_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    agent_id TEXT DEFAULT '',
                    query TEXT NOT NULL,
                    query_frame_json TEXT DEFAULT '{}',
                    trace_id TEXT DEFAULT '',
                    excluded_drafts_json TEXT DEFAULT '[]',
                    answer_summary TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_st_session ON session_turns(session_id);
            """)
            conn.commit()
        finally:
            self._close(conn)

    def append_turn(
        self,
        session_id: str,
        *,
        agent_id: str,
        query: str,
        query_frame: dict[str, Any] | None = None,
        trace_id: str = "",
        excluded_drafts: list[str] | None = None,
        answer_summary: str = "",
    ) -> int:
        if not session_id:
            return 0
        conn = self._connect()
        try:
            cur = conn.execute(
                """INSERT INTO session_turns
                   (session_id, agent_id, query, query_frame_json, trace_id, excluded_drafts_json, answer_summary)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    str(session_id),
                    str(agent_id),
                    str(query),
                    json.dumps(query_frame or {}, ensure_ascii=False),
                    str(trace_id),
                    json.dumps(list(excluded_drafts or []), ensure_ascii=False),
                    str(answer_summary[:400]),
                ),
            )
            conn.commit()
            return int(cur.lastrowid or 0)
        finally:
            self._close(conn)

    def list_turns(self, session_id: str, limit: int = 20) -> list[dict[str, Any]]:
        if not session_id:
            return []
        conn = self._connect()
        try:
            rows = conn.execute(
                """SELECT * FROM session_turns WHERE session_id = ?
                   ORDER BY turn_id DESC LIMIT ?""",
                (str(session_id), max(1, int(limit))),
            ).fetchall()
        finally:
            self._close(conn)
        rows = list(reversed(rows))
        return [
            {
                "turn_id": r["turn_id"],
                "session_id": r["session_id"],
                "agent_id": r["agent_id"],
                "query": r["query"],
                "query_frame": json.loads(r["query_frame_json"] or "{}"),
                "trace_id": r["trace_id"],
                "excluded_drafts": json.loads(r["excluded_drafts_json"] or "[]"),
                "answer_summary": r["answer_summary"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def get_session_context(self, session_id: str) -> dict[str, Any]:
        turns = self.list_turns(session_id, limit=10)
        if not turns:
            return {
                "session_id": session_id,
                "turn_count": 0,
                "last_query": "",
                "last_entities": [],
                "last_time_scopes": [],
                "last_metrics": [],
                "excluded_drafts": [],
            }
        last_entities: list[str] = []
        last_time_scopes: list[str] = []
        last_metrics: list[str] = []
        excluded_drafts: list[str] = []
        for t in reversed(turns):
            qf = t.get("query_frame") or {}
            if not last_entities and qf.get("target_entities"):
                last_entities = list(qf["target_entities"])
            if not last_time_scopes and qf.get("time_scopes"):
                last_time_scopes = list(qf["time_scopes"])
            if not last_metrics and qf.get("target_metrics"):
                last_metrics = list(qf["target_metrics"])
            for ed in t.get("excluded_drafts") or []:
                if ed not in excluded_drafts:
                    excluded_drafts.append(ed)
        return {
            "session_id": session_id,
            "turn_count": len(turns),
            "last_query": turns[-1]["query"],
            "last_entities": last_entities,
            "last_time_scopes": last_time_scopes,
            "last_metrics": last_metrics,
            "excluded_drafts": excluded_drafts,
        }
