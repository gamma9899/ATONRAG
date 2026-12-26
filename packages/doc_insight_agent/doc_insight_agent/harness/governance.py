"""HITL Governance Store — Approval Queue for Harness Patches & Pinned Ontology Edges (P4-W5).

Enforces enterprise governance: automated proposals wait in `pending` state
until a human reviewer explicitly approves (promoting harness version or
inserting/pinning ontology edge) or rejects them.

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any


class GovernanceStore:
    """Thread-safe SQLite WAL store for HITL approval proposals and pinned ontology edges."""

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
                CREATE TABLE IF NOT EXISTS governance_proposals (
                    proposal_id TEXT PRIMARY KEY,
                    agent_id TEXT DEFAULT '',
                    proposal_type TEXT NOT NULL,
                    candidate_version TEXT DEFAULT '',
                    payload_json TEXT DEFAULT '{}',
                    gate_report_json TEXT DEFAULT '{}',
                    status TEXT DEFAULT 'pending',
                    reviewer TEXT DEFAULT '',
                    review_note TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    reviewed_at TIMESTAMP DEFAULT NULL
                );
                CREATE TABLE IF NOT EXISTS pinned_edges (
                    edge_key TEXT PRIMARY KEY,
                    agent_id TEXT DEFAULT '',
                    src TEXT NOT NULL,
                    dst TEXT NOT NULL,
                    relation TEXT NOT NULL,
                    metadata_json TEXT DEFAULT '{}',
                    pinned_by TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_gp_agent_status ON governance_proposals(agent_id, status);
                CREATE INDEX IF NOT EXISTS idx_pe_agent ON pinned_edges(agent_id);
            """)
            conn.commit()
        finally:
            self._close(conn)

    @staticmethod
    def _hydrate_proposal(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "proposal_id": row["proposal_id"],
            "agent_id": row["agent_id"],
            "proposal_type": row["proposal_type"],
            "candidate_version": row["candidate_version"],
            "payload": json.loads(row["payload_json"] or "{}"),
            "gate_report": json.loads(row["gate_report_json"] or "{}"),
            "status": row["status"],
            "reviewer": row["reviewer"],
            "review_note": row["review_note"],
            "created_at": row["created_at"],
            "reviewed_at": row["reviewed_at"],
        }

    def submit_proposal(
        self,
        *,
        agent_id: str,
        proposal_type: str,
        payload: dict[str, Any],
        candidate_version: str = "",
        gate_report: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if proposal_type not in ("harness_patch", "induced_edge"):
            raise ValueError(f"Unsupported proposal_type: {proposal_type}")
        pid = f"prop_{uuid.uuid4().hex[:12]}"
        conn = self._connect()
        try:
            conn.execute(
                """INSERT INTO governance_proposals
                   (proposal_id, agent_id, proposal_type, candidate_version, payload_json, gate_report_json, status)
                   VALUES (?, ?, ?, ?, ?, ?, 'pending')""",
                (
                    pid,
                    str(agent_id),
                    proposal_type,
                    str(candidate_version),
                    json.dumps(payload or {}, ensure_ascii=False),
                    json.dumps(gate_report or {}, ensure_ascii=False),
                ),
            )
            conn.commit()
        finally:
            self._close(conn)
        return self.get_proposal(pid) or {"proposal_id": pid, "status": "pending"}

    def get_proposal(self, proposal_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM governance_proposals WHERE proposal_id = ?",
                (str(proposal_id),),
            ).fetchone()
            return self._hydrate_proposal(row) if row else None
        finally:
            self._close(conn)

    def list_proposals(
        self,
        *,
        agent_id: str | None = None,
        status: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if agent_id:
            clauses.append("agent_id = ?")
            params.append(str(agent_id))
        if status:
            clauses.append("status = ?")
            params.append(str(status))
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(max(1, int(limit)))
        conn = self._connect()
        try:
            rows = conn.execute(
                f"SELECT * FROM governance_proposals {where} ORDER BY rowid DESC LIMIT ?",
                params,
            ).fetchall()
            return [self._hydrate_proposal(r) for r in rows]
        finally:
            self._close(conn)

    def approve_proposal(
        self,
        proposal_id: str,
        *,
        reviewer: str = "admin",
        note: str = "",
        registry: Any = None,
        store: Any = None,
    ) -> dict[str, Any] | None:
        prop = self.get_proposal(proposal_id)
        if prop is None:
            return None
        if prop["status"] != "pending":
            return prop

        if prop["proposal_type"] == "harness_patch" and registry is not None and prop.get("candidate_version"):
            registry.promote(prop["candidate_version"], gate_report=prop.get("gate_report") or {})
        elif prop["proposal_type"] == "induced_edge" and store is not None:
            pl = prop.get("payload") or {}
            src = str(pl.get("src") or "")
            dst = str(pl.get("dst") or "")
            rel = str(pl.get("relation") or "related_to")
            if src and dst:
                meta = dict(pl.get("metadata") or {})
                meta["pinned_by"] = reviewer
                store.upsert_edge(
                    {
                        "src": src,
                        "dst": dst,
                        "relation": rel,
                        "weight": float(pl.get("weight", 0.85)),
                        "origin": str(pl.get("origin") or "induced"),
                        "metadata": meta,
                    }
                )
                self.pin_edge(
                    agent_id=prop["agent_id"],
                    src=src,
                    dst=dst,
                    relation=rel,
                    metadata=meta,
                    pinned_by=reviewer,
                )

        conn = self._connect()
        try:
            conn.execute(
                """UPDATE governance_proposals
                   SET status = 'approved', reviewer = ?, review_note = ?, reviewed_at = CURRENT_TIMESTAMP
                   WHERE proposal_id = ?""",
                (str(reviewer), str(note), str(proposal_id)),
            )
            conn.commit()
        finally:
            self._close(conn)
        return self.get_proposal(proposal_id)

    def reject_proposal(
        self,
        proposal_id: str,
        *,
        reviewer: str = "admin",
        note: str = "",
        registry: Any = None,
    ) -> dict[str, Any] | None:
        prop = self.get_proposal(proposal_id)
        if prop is None:
            return None
        if prop["status"] != "pending":
            return prop

        if prop["proposal_type"] == "harness_patch" and registry is not None and prop.get("candidate_version"):
            registry.reject(prop["candidate_version"], reason=note or "rejected_by_reviewer", gate_report=prop.get("gate_report") or {})

        conn = self._connect()
        try:
            conn.execute(
                """UPDATE governance_proposals
                   SET status = 'rejected', reviewer = ?, review_note = ?, reviewed_at = CURRENT_TIMESTAMP
                   WHERE proposal_id = ?""",
                (str(reviewer), str(note), str(proposal_id)),
            )
            conn.commit()
        finally:
            self._close(conn)
        return self.get_proposal(proposal_id)

    def pin_edge(
        self,
        *,
        agent_id: str,
        src: str,
        dst: str,
        relation: str,
        metadata: dict[str, Any] | None = None,
        pinned_by: str = "admin",
    ) -> dict[str, Any]:
        edge_key = f"{agent_id}:{src}:{relation}:{dst}"
        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO pinned_edges
                   (edge_key, agent_id, src, dst, relation, metadata_json, pinned_by)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    edge_key,
                    str(agent_id),
                    str(src),
                    str(dst),
                    str(relation),
                    json.dumps(metadata or {}, ensure_ascii=False),
                    str(pinned_by),
                ),
            )
            conn.commit()
        finally:
            self._close(conn)
        return {
            "edge_key": edge_key,
            "agent_id": agent_id,
            "src": src,
            "dst": dst,
            "relation": relation,
            "metadata": metadata or {},
            "pinned_by": pinned_by,
        }

    def list_pinned_edges(self, *, agent_id: str | None = None) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            if agent_id:
                rows = conn.execute("SELECT * FROM pinned_edges WHERE agent_id = ? ORDER BY rowid DESC", (str(agent_id),)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM pinned_edges ORDER BY rowid DESC").fetchall()
            return [
                {
                    "edge_key": r["edge_key"],
                    "agent_id": r["agent_id"],
                    "src": r["src"],
                    "dst": r["dst"],
                    "relation": r["relation"],
                    "metadata": json.loads(r["metadata_json"] or "{}"),
                    "pinned_by": r["pinned_by"],
                    "created_at": r["created_at"],
                }
                for r in rows
            ]
        finally:
            self._close(conn)
