"""Editable Harness Registry with Immutable Baseline H0, Diff, Promote, Reject, and Rollback (P3-W1).

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import copy
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_H0_SPEC: dict[str, Any] = {
    "extractor_rules": {
        "min_key_len": 2,
        "max_key_len": 32,
        "extra_stop_keys": [],
    },
    "ontology_rules": {
        "edge_weight_overrides": {},
        "hop_decay_overrides": {},
        "max_related_per_node": 8,
        "min_score_simple": 0.15,
        "min_score_multihop": 0.06,
    },
    "alias_clusters": {},
    "caveat_memory": [],
    "planner_policy": {
        "simple_top_k_nodes": 12,
        "multihop_top_k_nodes": 45,
        "max_hops": 3,
        "enable_fallback_grep": True,
        "enable_task_recursion": True,
        "max_task_recursion": 2,
        "extra_deep_read_terms": [],
        "intent_boosts": {},
    },
    "synthesizer_policy": {
        "include_single_point_facts": True,
        "max_single_point_facts": 8,
    },
    "synthesis_prompts": {
        "system_suffix": "",
        "user_guidelines": "",
    },
}


def _canonical_hash(spec: dict[str, Any]) -> str:
    raw = json.dumps(spec, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def deep_merge_harness_spec(base_spec: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    """Return a deep-merged copy of base_spec with patch applied without mutating inputs."""
    merged = copy.deepcopy(base_spec) if base_spec else copy.deepcopy(DEFAULT_H0_SPEC)
    for key, val in (patch or {}).items():
        if isinstance(val, dict) and isinstance(merged.get(key), dict):
            sub_base = merged[key]
            for sk, sv in val.items():
                if isinstance(sv, list) and isinstance(sub_base.get(sk), list):
                    combined = list(sub_base[sk])
                    for item in sv:
                        if item not in combined:
                            combined.append(copy.deepcopy(item))
                    sub_base[sk] = combined
                elif isinstance(sv, dict) and isinstance(sub_base.get(sk), dict):
                    sub_base[sk] = deep_merge_harness_spec(sub_base[sk], sv)
                else:
                    sub_base[sk] = copy.deepcopy(sv)
        elif isinstance(val, list) and isinstance(merged.get(key), list):
            combined = list(merged[key])
            for item in val:
                if item not in combined:
                    combined.append(copy.deepcopy(item))
            merged[key] = combined
        else:
            merged[key] = copy.deepcopy(val)
    return merged


def apply_harness_to_playbook(
    playbook_config: dict[str, Any] | None,
    harness_spec: dict[str, Any] | None,
) -> dict[str, Any]:
    """Non-mutating overlay of harness alias_clusters and caveat_memory onto playbook_config."""
    out = copy.deepcopy(playbook_config) if playbook_config else {}
    if not harness_spec:
        return out
    alias_clusters = harness_spec.get("alias_clusters") or {}
    if isinstance(alias_clusters, dict) and alias_clusters:
        aliases = out.setdefault("aliases", {})
        if not isinstance(aliases, dict):
            aliases = {}
            out["aliases"] = aliases
        for canon, al_list in alias_clusters.items():
            if not isinstance(al_list, list):
                continue
            bucket = list(aliases.get(str(canon)) or [])
            seen_low = {str(x).strip().lower() for x in bucket}
            for al in al_list:
                al_s = str(al).strip()
                if al_s and al_s.lower() not in seen_low:
                    bucket.append(al_s)
                    seen_low.add(al_s.lower())
            aliases[str(canon)] = bucket
    caveat_mem = harness_spec.get("caveat_memory") or []
    if isinstance(caveat_mem, list) and caveat_mem:
        out["harness_caveat_memory"] = copy.deepcopy(caveat_mem)
    return out


class HarnessRegistry:
    """SQLite WAL version registry for editable harness specifications (H0 is immutable)."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._mem_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._mem_conn.row_factory = sqlite3.Row
        else:
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        self._ensure_h0()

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
                CREATE TABLE IF NOT EXISTS harness_versions (
                    version TEXT PRIMARY KEY,
                    parent_version TEXT DEFAULT '',
                    status TEXT DEFAULT 'candidate',
                    description TEXT DEFAULT '',
                    spec_json TEXT NOT NULL,
                    spec_hash TEXT NOT NULL,
                    metadata_json TEXT DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS harness_state (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
            """)
            conn.commit()
        finally:
            self._close(conn)

    def _ensure_h0(self) -> None:
        conn = self._connect()
        try:
            existing = conn.execute("SELECT version FROM harness_versions WHERE version = 'H0'").fetchone()
            if existing is None:
                h0_spec = copy.deepcopy(DEFAULT_H0_SPEC)
                conn.execute(
                    """INSERT INTO harness_versions
                       (version, parent_version, status, description, spec_json, spec_hash, metadata_json)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        "H0",
                        "",
                        "baseline",
                        "Immutable baseline harness specification",
                        json.dumps(h0_spec, ensure_ascii=False),
                        _canonical_hash(h0_spec),
                        json.dumps({"immutable": True}, ensure_ascii=False),
                    ),
                )
            active = conn.execute("SELECT value FROM harness_state WHERE key = 'active_version'").fetchone()
            if active is None:
                conn.execute(
                    "INSERT OR REPLACE INTO harness_state (key, value) VALUES ('active_version', 'H0')"
                )
            conn.commit()
        finally:
            self._close(conn)

    @staticmethod
    def _hydrate(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "version": row["version"],
            "parent_version": row["parent_version"],
            "status": row["status"],
            "description": row["description"],
            "spec": json.loads(row["spec_json"] or "{}"),
            "spec_hash": row["spec_hash"],
            "metadata": json.loads(row["metadata_json"] or "{}"),
            "created_at": row["created_at"],
        }

    def get(self, version: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM harness_versions WHERE version = ?", (str(version),)).fetchone()
            return self._hydrate(row) if row else None
        finally:
            self._close(conn)

    def get_active(self) -> dict[str, Any]:
        conn = self._connect()
        try:
            state = conn.execute("SELECT value FROM harness_state WHERE key = 'active_version'").fetchone()
            ver = str(state["value"]) if state else "H0"
            row = conn.execute("SELECT * FROM harness_versions WHERE version = ?", (ver,)).fetchone()
            if row is None:
                row = conn.execute("SELECT * FROM harness_versions WHERE version = 'H0'").fetchone()
            return self._hydrate(row)
        finally:
            self._close(conn)

    def list_versions(self) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM harness_versions ORDER BY rowid ASC").fetchall()
            return [self._hydrate(r) for r in rows]
        finally:
            self._close(conn)

    def register_candidate(
        self,
        parent_version: str,
        patch: dict[str, Any],
        *,
        description: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        parent = self.get(parent_version)
        if parent is None:
            raise ValueError(f"Unknown parent harness version: {parent_version}")
        new_spec = deep_merge_harness_spec(parent["spec"], patch)
        conn = self._connect()
        try:
            rows = conn.execute("SELECT version FROM harness_versions").fetchall()
            nums = []
            for r in rows:
                v = str(r["version"])
                if v.startswith("H") and v[1:].isdigit():
                    nums.append(int(v[1:]))
            next_ver = f"H{(max(nums) + 1) if nums else 1}"
            meta = dict(metadata or {})
            meta["patch"] = copy.deepcopy(patch)
            conn.execute(
                """INSERT INTO harness_versions
                   (version, parent_version, status, description, spec_json, spec_hash, metadata_json)
                   VALUES (?, ?, 'candidate', ?, ?, ?, ?)""",
                (
                    next_ver,
                    str(parent_version),
                    str(description),
                    json.dumps(new_spec, ensure_ascii=False),
                    _canonical_hash(new_spec),
                    json.dumps(meta, ensure_ascii=False),
                ),
            )
            conn.commit()
            return self.get(next_ver)  # type: ignore[return-value]
        finally:
            self._close(conn)

    def promote(self, version: str, *, gate_report: dict[str, Any] | None = None) -> dict[str, Any]:
        target = self.get(version)
        if target is None:
            raise ValueError(f"Unknown harness version: {version}")
        meta = dict(target.get("metadata") or {})
        if gate_report is not None:
            meta["gate_report"] = gate_report
        new_status = "baseline" if version == "H0" else "promoted"
        conn = self._connect()
        try:
            conn.execute(
                "UPDATE harness_versions SET status = ?, metadata_json = ? WHERE version = ?",
                (new_status, json.dumps(meta, ensure_ascii=False), str(version)),
            )
            conn.execute(
                "INSERT OR REPLACE INTO harness_state (key, value) VALUES ('active_version', ?)",
                (str(version),),
            )
            conn.commit()
        finally:
            self._close(conn)
        return self.get(version)  # type: ignore[return-value]

    def reject(
        self,
        version: str,
        *,
        reason: str = "rejected_regression",
        gate_report: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if version == "H0":
            raise ValueError("Cannot reject immutable baseline H0")
        target = self.get(version)
        if target is None:
            raise ValueError(f"Unknown harness version: {version}")
        meta = dict(target.get("metadata") or {})
        meta["rejection_reason"] = reason
        if gate_report is not None:
            meta["gate_report"] = gate_report
        conn = self._connect()
        try:
            conn.execute(
                "UPDATE harness_versions SET status = ?, metadata_json = ? WHERE version = ?",
                (str(reason), json.dumps(meta, ensure_ascii=False), str(version)),
            )
            conn.commit()
        finally:
            self._close(conn)
        return self.get(version)  # type: ignore[return-value]

    def rollback(self, target_version: str = "H0") -> dict[str, Any]:
        target = self.get(target_version)
        if target is None:
            raise ValueError(f"Unknown rollback target version: {target_version}")
        conn = self._connect()
        try:
            conn.execute(
                "INSERT OR REPLACE INTO harness_state (key, value) VALUES ('active_version', ?)",
                (str(target_version),),
            )
            conn.commit()
        finally:
            self._close(conn)
        return target

    def diff(self, v_a: str, v_b: str) -> dict[str, Any]:
        a = self.get(v_a)
        b = self.get(v_b)
        if a is None or b is None:
            raise ValueError(f"Cannot diff missing versions: {v_a}, {v_b}")
        changes: dict[str, dict[str, Any]] = {}
        all_keys = sorted(set(a["spec"].keys()) | set(b["spec"].keys()))
        for k in all_keys:
            va = a["spec"].get(k)
            vb = b["spec"].get(k)
            if va != vb:
                changes[k] = {"before": va, "after": vb}
        return {"from": v_a, "to": v_b, "changed_sections": sorted(changes.keys()), "changes": changes}
