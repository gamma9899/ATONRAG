"""Keyword & concept expansion + Ontology Network traversal."""

from __future__ import annotations

import logging
from typing import Any

from doc_index_tool.index_db import _tokenize

from doc_ontology_tool.graph_store import OntologyStore

logger = logging.getLogger(__name__)


def _extract_query_keywords(
    query: str,
    store: OntologyStore,
    playbook_config: dict[str, Any] | None = None,
) -> list[str]:
    """Identify core domain keywords present in the user query."""
    q_low = query.lower()
    q_tokens = set(_tokenize(query))
    matched: list[str] = []

    concept_nodes = store.list_nodes(kind="concept")
    for cn in concept_nodes:
        lbl = cn["label"]
        lbl_low = lbl.lower()
        lbl_tokens = set(_tokenize(lbl))
        if lbl_low in q_low or (lbl_tokens and lbl_tokens.issubset(q_tokens)):
            if lbl not in matched:
                matched.append(lbl)

    if playbook_config:
        for k in (playbook_config.get("concept_expansions") or {}).keys():
            k_str = str(k).strip()
            if k_str.lower() in q_low or set(_tokenize(k_str)).issubset(q_tokens):
                if k_str not in matched:
                    matched.append(k_str)
        for canonical, alias_list in (playbook_config.get("aliases") or {}).items():
            for al in alias_list or []:
                al_str = str(al).strip().lower()
                if al_str and (al_str in q_low or al_str in q_tokens):
                    if str(canonical) not in matched:
                        matched.append(str(canonical))

    # Fallback: add informative query tokens if no concept matched directly
    if not matched:
        matched = [t for t in _tokenize(query) if len(t) >= 2][:6]
    return matched


def expand_keywords_and_traverse(
    query: str,
    store: OntologyStore,
    *,
    index_db: Any = None,
    playbook_config: dict[str, Any] | None = None,
    llm_client: Any = None,
    max_hops: int = 2,
    max_expansions: int = 12,
) -> dict[str, Any]:
    """Expand query keywords into derived terms and traverse the ontology network."""
    query_keywords = _extract_query_keywords(query, store, playbook_config=playbook_config)
    derived_keywords: list[str] = []

    def _add_derived(term: str) -> None:
        clean = term.strip()
        if clean and clean not in query_keywords and clean not in derived_keywords:
            if len(derived_keywords) < max_expansions:
                derived_keywords.append(clean)

    # 1. Playbook concept expansions (direct + fuzzy token match from query keywords)
    expansions_map = (playbook_config or {}).get("concept_expansions") or {}
    for qk in query_keywords:
        for child in expansions_map.get(qk, []) or []:
            _add_derived(str(child))
        qk_tok = set(_tokenize(qk))
        for k_parent, children in expansions_map.items():
            if qk_tok & set(_tokenize(str(k_parent))):
                for child in children or []:
                    _add_derived(str(child))

    # 2. Graph-based expansion along `derived_from` and `caused_by` edges
    concept_nodes = store.list_nodes(kind="concept")
    label_to_cid = {cn["label"]: cn["node_id"] for cn in concept_nodes}

    for qk in list(query_keywords) + list(derived_keywords):
        cid = label_to_cid.get(qk)
        if not cid:
            continue
        for _edge, nbr in store.neighbors(cid, relations=["derived_from", "caused_by"]):
            if nbr["kind"] == "concept":
                _add_derived(nbr["label"])

    # 2b. Fallback sibling/contextual concept expansion when derived_keywords is still sparse
    if len(derived_keywords) < 3:
        for qk in list(query_keywords):
            for cn in concept_nodes:
                if qk.lower() in cn["label"].lower() or cn["label"].lower() in qk.lower():
                    for _e1, mid in store.neighbors(cn["node_id"]):
                        if mid["kind"] == "concept":
                            _add_derived(mid["label"])
                        else:
                            for _e2, c2 in store.neighbors(mid["node_id"]):
                                if c2["kind"] == "concept":
                                    _add_derived(c2["label"])

    # 3. Optional LLM keyword expansion when live LLM is enabled
    if llm_client is not None and len(derived_keywords) < max_expansions:
        try:
            prompt = (
                f"List up to 5 concrete sub-metrics or causal keywords related to: {query}\n"
                "Return comma-separated terms only."
            )
            resp = llm_client.chat([{"role": "user", "content": prompt}], max_tokens=100)
            for item in str(resp).split(","):
                _add_derived(item)
        except Exception as e:
            logger.debug("LLM keyword expansion skipped: %s", e)

    all_terms = query_keywords + derived_keywords
    all_term_tokens = set()
    for term in all_terms:
        all_term_tokens.update(_tokenize(term))

    # 4. Find seed nodes in OntologyStore matching core + derived keywords
    seed_ids: list[str] = []
    for node in store.list_nodes():
        nid = node["node_id"]
        haystack = f"{node.get('label', '')} {node.get('exp', '')}".lower()
        hay_tokens = set(_tokenize(haystack))
        if any(t.lower() in haystack for t in all_terms if len(t) >= 2) or (
            len(all_term_tokens & hay_tokens) >= 1 and node["kind"] in ("concept", "a_table")
        ):
            if nid not in seed_ids:
                seed_ids.append(nid)

    # Include top hybrid search B-chunks as seeds too
    if index_db is not None:
        search_q = " ".join(all_terms) or query
        hybrid_hits = index_db.search_hybrid(search_q, limit=5)
        for hit in hybrid_hits:
            cid = hit["chunk_id"]
            if cid not in seed_ids and store.get_node(cid) is not None:
                seed_ids.append(cid)

    # 5. Traverse ontology network (N-hop BFS)
    subgraph = store.bfs_traverse(seed_ids, max_hops=max_hops)
    sub_nodes = subgraph["nodes"]
    sub_edges = subgraph["edges"]

    # Detect superseded A-path facts via store `supersedes` edges
    superseded_by_map: dict[str, list[dict[str, str]]] = {}
    for edge in store.list_edges(relation="supersedes"):
        superseded_by_map.setdefault(edge["dst"], []).append(
            {
                "by_node": edge["src"],
                "reason": str((edge.get("metadata") or {}).get("reason", "superseded")),
            }
        )

    active_a_facts: list[dict[str, Any]] = []
    superseded_a_facts: list[dict[str, Any]] = []
    a_tables: list[dict[str, Any]] = []
    b_chunks: list[dict[str, Any]] = []

    for node in sub_nodes:
        kind = node["kind"]
        payload = dict(node.get("payload") or {})
        payload.setdefault("node_id", node["node_id"])
        payload.setdefault("source_doc", node.get("source_doc", ""))
        payload.setdefault("loc", node.get("loc", ""))
        payload.setdefault("exp", node.get("exp", ""))
        if kind == "a_fact":
            nid = node["node_id"]
            if nid in superseded_by_map:
                payload["superseded_by"] = superseded_by_map[nid]
                superseded_a_facts.append(payload)
            else:
                active_a_facts.append(payload)
        elif kind == "a_table":
            a_tables.append(payload)
        elif kind == "b_chunk":
            b_chunks.append(payload)

    # Rank active A-facts: confirmed first, then direct term matches
    def _fact_score(f: dict[str, Any]) -> tuple[int, int]:
        st = 2 if f.get("status") == "confirmed" else (1 if f.get("status") == "unknown" else 0)
        key_match = 1 if any(t.lower() in str(f.get("key", "")).lower() for t in all_terms) else 0
        return (st, key_match)

    active_a_facts.sort(key=_fact_score, reverse=True)

    return {
        "query_keywords": query_keywords,
        "derived_keywords": derived_keywords,
        "active_a_facts": active_a_facts,
        "superseded_a_facts": superseded_a_facts,
        "a_tables": a_tables,
        "b_chunks": b_chunks,
        "network_trace": {
            "query_keywords": query_keywords,
            "derived_keywords": derived_keywords,
            "nodes": sub_nodes,
            "edges": sub_edges,
            "visited_hops": subgraph["visited_hops"],
        },
    }
