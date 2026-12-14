"""2nd-Stage Ontology Builder: exp-driven graph generation + incomplete Golden Set reinforcement."""

from __future__ import annotations

import logging
import re
from typing import Any

from doc_index_tool.index_db import _tokenize
from shared_doc_kit.types import sha1_16

from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.schema import coerce_golden_entry

logger = logging.getLogger(__name__)


def _concept_id(label: str) -> str:
    clean = re.sub(r"\s+", "_", label.strip().lower())
    return f"CONCEPT-{sha1_16(clean.encode('utf-8'))[:8]}"


def _build_alias_lookup(playbook_config: dict[str, Any] | None) -> dict[str, str]:
    lookup: dict[str, str] = {}
    if not playbook_config:
        return lookup
    aliases = playbook_config.get("aliases") or {}
    if isinstance(aliases, dict):
        for canonical, alias_list in aliases.items():
            c_clean = str(canonical).strip()
            lookup[c_clean.lower()] = c_clean
            if isinstance(alias_list, list):
                for a in alias_list:
                    a_clean = str(a).strip().lower()
                    if a_clean:
                        lookup[a_clean] = c_clean
    return lookup


def _canonicalize_label(raw_label: str, alias_lookup: dict[str, str]) -> str:
    low = raw_label.strip().lower()
    if low in alias_lookup:
        return alias_lookup[low]
    for alias_key, canonical in alias_lookup.items():
        if alias_key and alias_key in low:
            return canonical
    return raw_label.strip()


def _authority_score(fact: dict[str, Any]) -> tuple[int, int, str]:
    status = fact.get("status", "unknown")
    status_rank = {"confirmed": 3, "unknown": 2, "provisional": 1}.get(status, 1)

    src = str(fact.get("source_doc", "")).lower()
    tags = [str(t).lower() for t in fact.get("tags", [])]
    ver_score = 0
    if "최종" in src or "final" in src:
        ver_score += 5
    if "임시" in src or "잠정" in src or "draft" in src:
        ver_score -= 5
    if "inline_metric" in tags:
        ver_score -= 2
    m = re.search(r"v(\d+)", src)
    if m:
        ver_score += int(m.group(1))
    return (status_rank, ver_score, fact.get("node_id", ""))


def build_ontology_graph(
    store: OntologyStore,
    a_facts: list[dict[str, Any]],
    a_tables: list[dict[str, Any]],
    b_chunks: list[dict[str, Any]],
    *,
    golden_set: list[dict[str, Any]] | None = None,
    playbook_config: dict[str, Any] | None = None,
    llm_client: Any = None,
) -> dict[str, Any]:
    """Build search-oriented ontology graph primarily from `exp`, reinforced by optional Golden Set."""
    alias_lookup = _build_alias_lookup(playbook_config)
    concept_cache: dict[str, str] = {}

    def ensure_concept(label: str, exp_note: str = "") -> str:
        canonical = _canonicalize_label(label, alias_lookup)
        if canonical in concept_cache:
            return concept_cache[canonical]
        cid = _concept_id(canonical)
        concept_cache[canonical] = cid
        store.upsert_node(
            {
                "node_id": cid,
                "kind": "concept",
                "label": canonical,
                "source_doc": "",
                "loc": "",
                "exp": exp_note or f"도메인 개념 노드: {canonical}",
                "status": "concept",
                "as_of": "",
                "payload": {"canonical": canonical},
            }
        )
        return cid

    # 1. Seed playbook concept hierarchy & causal hints (Zero-Core-Pollution: comes from YAML)
    if playbook_config:
        expansions = playbook_config.get("concept_expansions") or {}
        if isinstance(expansions, dict):
            for parent, children in expansions.items():
                p_cid = ensure_concept(str(parent))
                if isinstance(children, list):
                    for ch in children:
                        ch_cid = ensure_concept(str(ch))
                        if p_cid != ch_cid:
                            store.upsert_edge(
                                {
                                    "src": p_cid,
                                    "dst": ch_cid,
                                    "relation": "derived_from",
                                    "weight": 1.0,
                                    "origin": "playbook",
                                    "metadata": {"parent": parent, "child": ch},
                                }
                            )

        causal_hints = playbook_config.get("causal_hints") or []
        if isinstance(causal_hints, list):
            for item in causal_hints:
                if not isinstance(item, dict):
                    continue
                eff = str(item.get("effect", "")).strip()
                if not eff:
                    continue
                eff_cid = ensure_concept(eff)
                for cause in item.get("causes", []):
                    c_cid = ensure_concept(str(cause))
                    store.upsert_edge(
                        {
                            "src": eff_cid,
                            "dst": c_cid,
                            "relation": "caused_by",
                            "weight": 1.0,
                            "origin": "playbook",
                            "metadata": {"effect": eff, "cause": cause},
                        }
                    )

    # 2. Upsert A-path facts & link via `exp` to concept nodes
    a_fact_nodes_by_group: dict[tuple[str, str], list[dict[str, Any]]] = {}
    all_a_nodes: list[dict[str, Any]] = []

    for fact in a_facts:
        nid = fact["node_id"]
        canonical_key = _canonicalize_label(fact.get("key", ""), alias_lookup)
        node_payload = dict(fact)
        node_payload["canonical_key"] = canonical_key
        store.upsert_node(
            {
                "node_id": nid,
                "kind": "a_fact",
                "label": canonical_key,
                "source_doc": fact.get("source_doc", ""),
                "loc": fact.get("loc", ""),
                "exp": fact.get("exp", ""),
                "status": fact.get("status", "unknown"),
                "as_of": fact.get("as_of", ""),
                "payload": node_payload,
            }
        )
        all_a_nodes.append(node_payload)

        c_cid = ensure_concept(canonical_key)
        store.upsert_edge(
            {
                "src": c_cid,
                "dst": nid,
                "relation": "has_metric",
                "weight": 1.0 if fact.get("status") == "confirmed" else 0.6,
                "origin": "exp",
                "metadata": {"as_of": fact.get("as_of", ""), "status": fact.get("status", "")},
            }
        )

        # Also link any concept mentioned in exp to this fact
        exp_low = str(fact.get("exp", "")).lower()
        for c_label, other_cid in list(concept_cache.items()):
            if other_cid != c_cid and c_label.lower() in exp_low:
                store.upsert_edge(
                    {
                        "src": other_cid,
                        "dst": nid,
                        "relation": "related_to",
                        "weight": 0.75,
                        "origin": "exp",
                        "metadata": {"matched_in": "exp"},
                    }
                )

        grp_key = (canonical_key, str(fact.get("as_of", "")))
        a_fact_nodes_by_group.setdefault(grp_key, []).append(node_payload)

    # 3. Upsert A-path large table metadata nodes
    for tbl in a_tables:
        nid = tbl["node_id"]
        t_name = tbl.get("table_name", nid)
        store.upsert_node(
            {
                "node_id": nid,
                "kind": "a_table",
                "label": t_name,
                "source_doc": tbl.get("source_doc", ""),
                "loc": tbl.get("loc", ""),
                "exp": tbl.get("exp", ""),
                "status": "table_meta",
                "as_of": tbl.get("period_range", ""),
                "payload": dict(tbl),
            }
        )
        all_a_nodes.append(tbl)
        exp_low = f"{t_name} {tbl.get('exp', '')} {' '.join(tbl.get('columns', []))}".lower()
        for c_label, cid in list(concept_cache.items()):
            if c_label.lower() in exp_low or any(t in exp_low for t in _tokenize(c_label)):
                store.upsert_edge(
                    {
                        "src": cid,
                        "dst": nid,
                        "relation": "has_metric",
                        "weight": 0.85,
                        "origin": "exp",
                        "metadata": {"record_type": "table_meta"},
                    }
                )

    # 4. Upsert B-path chunks + structural `same_source_doc` + `exp` semantic overlap edges
    a_by_source: dict[str, list[str]] = {}
    for an in all_a_nodes:
        a_by_source.setdefault(an.get("source_doc", ""), []).append(an["node_id"])

    for chunk in b_chunks:
        cid = chunk["chunk_id"]
        s_doc = chunk.get("source_doc", "")
        text = chunk.get("text", "")
        store.upsert_node(
            {
                "node_id": cid,
                "kind": "b_chunk",
                "label": f"{s_doc} {chunk.get('loc', '')}".strip(),
                "source_doc": s_doc,
                "loc": chunk.get("loc", ""),
                "exp": text[:200],
                "status": "narrative",
                "as_of": "",
                "payload": dict(chunk),
            }
        )

        # Link to A-nodes in the same source_doc (same_source_doc)
        linked_ids = set(chunk.get("linked_a_nodes") or []) | set(a_by_source.get(s_doc, []))
        for aid in linked_ids:
            if store.get_node(aid) is not None:
                store.upsert_edge(
                    {
                        "src": cid,
                        "dst": aid,
                        "relation": "same_source_doc",
                        "weight": 0.9,
                        "origin": "structural",
                        "metadata": {"source_doc": s_doc},
                    }
                )

        # Link concepts / A-node exp tokens matching B-chunk text
        b_tokens = set(_tokenize(text))
        for c_label, concept_nid in list(concept_cache.items()):
            c_tokens = set(_tokenize(c_label))
            if c_tokens and c_tokens.issubset(b_tokens):
                store.upsert_edge(
                    {
                        "src": concept_nid,
                        "dst": cid,
                        "relation": "related_to",
                        "weight": 0.85,
                        "origin": "exp",
                        "metadata": {"concept": c_label},
                    }
                )
        for an in all_a_nodes:
            a_tokens = set(_tokenize(f"{an.get('key', '')} {an.get('exp', '')}"))
            overlap = b_tokens & a_tokens
            if len(overlap) >= 2:
                store.upsert_edge(
                    {
                        "src": an["node_id"],
                        "dst": cid,
                        "relation": "related_to",
                        "weight": min(1.0, 0.5 + 0.1 * len(overlap)),
                        "origin": "exp",
                        "metadata": {"overlap_tokens": sorted(overlap)[:6]},
                    }
                )

    # 5. Generate `supersedes` edges within same (canonical_key, as_of) & OGDA Data Caveats
    supersedes_count = 0
    superseded_ids: set[str] = set()
    winner_by_loser: dict[str, tuple[dict[str, Any], str]] = {}
    losers_by_winner: dict[str, list[dict[str, Any]]] = {}

    for (c_key, as_of), group in a_fact_nodes_by_group.items():
        if len(group) < 2:
            continue
        ranked = sorted(group, key=_authority_score, reverse=True)
        winner = ranked[0]
        w_rank = _authority_score(winner)
        for loser in ranked[1:]:
            l_rank = _authority_score(loser)
            if w_rank[:2] > l_rank[:2]:
                reason = (
                    "confirmed_over_provisional"
                    if winner.get("status") == "confirmed" and loser.get("status") != "confirmed"
                    else "higher_authority_version"
                )
                store.upsert_edge(
                    {
                        "src": winner["node_id"],
                        "dst": loser["node_id"],
                        "relation": "supersedes",
                        "weight": 1.0,
                        "origin": "exp",
                        "metadata": {"key": c_key, "as_of": as_of, "reason": reason},
                    }
                )
                supersedes_count += 1
                superseded_ids.add(loser["node_id"])
                winner_by_loser[loser["node_id"]] = (winner, reason)
                losers_by_winner.setdefault(winner["node_id"], []).append(loser)

    # 5b. OGDA-inspired Data Caveat / Pitfall Notes tagging
    data_caveats: list[dict[str, Any]] = []
    for loser_id, (winner, reason) in winner_by_loser.items():
        node = store.get_node(loser_id)
        if node is None:
            continue
        payload = dict(node.get("payload") or {})
        m_key = payload.get("canonical_key") or payload.get("key") or node.get("label", "")
        as_of = payload.get("as_of") or node.get("as_of", "")
        caveat_str = (
            f"⚠️ [Pitfall] 동일 지표({m_key}, {as_of})에 상위 권위 문서"
            f"({winner.get('source_doc', '')})가 존재하여 배제됨 ({reason})"
        )
        payload["caveat"] = caveat_str
        payload["superseded_by"] = winner["node_id"]
        node["payload"] = payload
        store.upsert_node(node)
        data_caveats.append(
            {
                "node_id": loser_id,
                "source_doc": node.get("source_doc", ""),
                "severity": "pitfall",
                "caveat": caveat_str,
            }
        )

    for winner_id, loser_list in losers_by_winner.items():
        node = store.get_node(winner_id)
        if node is None:
            continue
        payload = dict(node.get("payload") or {})
        loser_docs = ", ".join(sorted({str(lr.get("source_doc", "")) for lr in loser_list if lr.get("source_doc")}))
        caveat_str = (
            f"ℹ️ [Verified] 동일 지표 구버전/잠정 문서 {len(loser_list)}건"
            f"({loser_docs})을 supersedes로 배제 후 확정 채택"
        )
        payload["caveat"] = caveat_str
        node["payload"] = payload
        store.upsert_node(node)
        data_caveats.append(
            {
                "node_id": winner_id,
                "source_doc": node.get("source_doc", ""),
                "severity": "verified",
                "caveat": caveat_str,
            }
        )

    doc_fact_counts: dict[str, dict[str, int]] = {}
    for fact in a_facts:
        s_doc = str(fact.get("source_doc", "")).strip()
        if not s_doc:
            continue
        counts = doc_fact_counts.setdefault(s_doc, {"active": 0, "superseded": 0})
        if fact["node_id"] in superseded_ids:
            counts["superseded"] += 1
        else:
            counts["active"] += 1

    superseded_source_docs = sorted(
        doc_name
        for doc_name, cnt in doc_fact_counts.items()
        if cnt["superseded"] >= 1 and cnt["active"] == 0
    )

    # 6. Optional / Incomplete Golden Set reinforcement (Secondary)
    golden_edges = 0
    if golden_set:
        all_nodes = store.list_nodes()
        for raw_entry in golden_set:
            entry = coerce_golden_entry(raw_entry)
            q_text = entry["question"]
            if not q_text and not entry["source_paths"] and not entry["recommended_answer"]:
                continue

            g_tokens = set(_tokenize(f"{q_text} {entry['recommended_answer']} {' '.join(entry['keywords'])}"))
            matched_concepts = [
                n["node_id"]
                for n in all_nodes
                if n["kind"] == "concept" and set(_tokenize(n["label"])) & g_tokens
            ]
            matched_docs = [
                n["node_id"]
                for n in all_nodes
                if n["kind"] in ("a_fact", "a_table", "b_chunk")
                and (
                    any(sp in n.get("source_doc", "") or n.get("source_doc", "") in sp for sp in entry["source_paths"])
                    or len(set(_tokenize(n.get("exp", ""))) & g_tokens) >= 2
                )
            ]

            for cid in matched_concepts:
                for did in matched_docs:
                    store.upsert_edge(
                        {
                            "src": cid,
                            "dst": did,
                            "relation": "golden_hint",
                            "weight": 0.8,
                            "origin": "golden_set",
                            "metadata": {"golden_id": entry["id"], "question": q_text[:80]},
                        }
                    )
                    golden_edges += 1

    graph_stats = store.to_graph_dict()["stats"]
    return {
        "stats": graph_stats,
        "supersedes_edges": supersedes_count,
        "golden_hint_edges": golden_edges,
        "data_caveats": data_caveats,
        "superseded_source_docs": superseded_source_docs,
    }
