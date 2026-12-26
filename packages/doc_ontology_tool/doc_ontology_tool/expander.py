"""Keyword & concept expansion + Ontology Network traversal."""

from __future__ import annotations

import logging
from typing import Any

from doc_index_tool.index_db import _tokenize, is_acl_allowed

from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.matcher import match_query_to_clusters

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


def _derive_superseded_source_docs(store: OntologyStore) -> set[str]:
    superseded_ids = {e["dst"] for e in store.list_edges(relation="supersedes")}
    if not superseded_ids:
        return set()
    counts: dict[str, dict[str, int]] = {}
    for node in store.list_nodes(kind="a_fact"):
        s_doc = str(node.get("source_doc", "")).strip()
        if not s_doc:
            continue
        cnt = counts.setdefault(s_doc, {"active": 0, "active_prov": 0, "sup": 0})
        if node["node_id"] in superseded_ids:
            cnt["sup"] += 1
        else:
            cnt["active"] += 1
            if node.get("status") == "provisional" or (node.get("payload") or {}).get("rollup_stale"):
                cnt["active_prov"] += 1
    out: set[str] = set()
    for doc_name, cnt in counts.items():
        if cnt["sup"] >= 1 and (cnt["active"] == 0 or cnt["active_prov"] == cnt["active"]):
            out.add(doc_name)
    return out


def _matches_time_scope(fact_as_of: str, time_scopes: list[str]) -> bool:
    if not time_scopes:
        return True
    f_low = str(fact_as_of or "").strip().lower()
    if not f_low:
        return False
    for ts in time_scopes:
        t_low = str(ts).strip().lower()
        if not t_low:
            continue
        if f_low == t_low or f_low.startswith(t_low) or t_low.startswith(f_low):
            return True
    return False


def expand_keywords_and_traverse(
    query: str,
    store: OntologyStore,
    *,
    index_db: Any = None,
    playbook_config: dict[str, Any] | None = None,
    llm_client: Any = None,
    max_hops: int = 2,
    max_expansions: int = 12,
    excluded_source_docs: list[str] | set[str] | None = None,
    query_frame: dict[str, Any] | None = None,
    use_weighted: bool = True,
    top_k_nodes: int | None = None,
    user_groups: list[str] | set[str] | None = None,
    ontology_rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Expand query keywords via RRF KeyCluster matching and weighted ontology traversal."""
    from doc_ontology_tool.rules import resolve_ontology_rules

    resolved_ont = resolve_ontology_rules(ontology_rules)
    qf = query_frame or {}
    is_simple = bool(qf.get("is_simple_fact_lookup", False))
    intents = list(qf.get("intents") or [])
    qf_times = [str(t) for t in (qf.get("time_scopes") or []) if t]
    qf_strict_times = [str(t) for t in ((qf.get("strict_constraints") or {}).get("time_scopes") or []) if t]
    qf_measures = [str(m) for m in (qf.get("measure_types") or []) if m]
    qf_derived_concepts = [str(c).strip() for c in (qf.get("derived_query_concepts") or []) if str(c).strip()]

    query_keywords = _extract_query_keywords(query, store, playbook_config=playbook_config)
    derived_keywords: list[str] = []
    for dc in qf_derived_concepts:
        if dc not in query_keywords and dc not in derived_keywords:
            derived_keywords.append(dc)

    acl_blocked_docs: set[str] = set()
    acl_filter_decisions: list[dict[str, Any]] = []
    if user_groups is not None:
        for node in store.list_nodes():
            pl = node.get("payload") or {}
            doc_acl = pl.get("acl_groups") or []
            s_doc = str(node.get("source_doc", "")).strip()
            if s_doc and not is_acl_allowed(doc_acl, user_groups):
                acl_blocked_docs.add(s_doc)
                acl_filter_decisions.append(
                    {
                        "stage": "acl_filter",
                        "candidate_id": node["node_id"],
                        "candidate_label": node.get("label", node["node_id"]),
                        "candidate_kind": node.get("kind", ""),
                        "decision": "filtered_acl",
                        "score": 0.0,
                        "reason_code": "acl_denied",
                    }
                )

    excluded_set = _derive_superseded_source_docs(store) | {
        str(d).strip() for d in (excluded_source_docs or []) if str(d).strip()
    } | acl_blocked_docs

    # RRF KeyCluster matching (Alias + BM25 + Dense entity_vectors)
    cluster_top_k = 3 if is_simple else 8
    match_terms = list(dict.fromkeys(query_keywords + qf_derived_concepts[:8]))
    match_res = match_query_to_clusters(
        query,
        store,
        index_db=index_db,
        playbook_config=playbook_config,
        query_terms=match_terms,
        excluded_source_docs=excluded_set,
        top_k=cluster_top_k,
        user_groups=user_groups,
    )
    matched_clusters = match_res["matched_clusters"]
    rejected_clusters = match_res["rejected_clusters"]
    rrf_seed_scores: dict[str, float] = dict(match_res["seed_scores"])

    # In simple lookups, keep exact keyword-matched concepts at top seed priority
    if is_simple:
        concept_nodes_all = store.list_nodes(kind="concept")
        qk_lows = {k.lower() for k in query_keywords}
        exact_cids = {
            cn["node_id"]: 1.0
            for cn in concept_nodes_all
            if cn["label"].lower() in qk_lows
        }
        if exact_cids:
            rrf_seed_scores = exact_cids
        else:
            for mc in matched_clusters[:2]:
                if mc["canonical_label"] not in query_keywords:
                    query_keywords.append(mc["canonical_label"])

    def _add_derived(term: str) -> None:
        clean = term.strip()
        if clean and clean not in query_keywords and clean not in derived_keywords:
            if len(derived_keywords) < max_expansions:
                derived_keywords.append(clean)

    if not is_simple:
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

    # 4. Combine RRF seeds with deterministic concept/table seeds
    seed_scores: dict[str, float] = dict(rrf_seed_scores)
    if not is_simple:
        for node in store.list_nodes():
            nid = node["node_id"]
            kind = node["kind"]
            lbl_low = str(node.get("label", "")).lower()
            haystack = f"{lbl_low} {node.get('exp', '')}".lower()
            hay_tokens = set(_tokenize(haystack))
            if kind == "concept" and (
                any(t.lower() in lbl_low for t in all_terms if len(t) >= 2)
                or len(all_term_tokens & set(_tokenize(lbl_low))) >= 1
            ):
                seed_scores[nid] = max(seed_scores.get(nid, 0.0), 0.90)
            elif kind == "a_table" and (
                any(t.lower() in haystack for t in all_terms if len(t) >= 2)
                or len(all_term_tokens & hay_tokens) >= 1
            ):
                seed_scores[nid] = max(seed_scores.get(nid, 0.0), 0.85)
            elif kind == "a_fact" and any(t.lower() == lbl_low for t in query_keywords if len(t) >= 2):
                seed_scores[nid] = max(seed_scores.get(nid, 0.0), 0.80)
            elif kind == "clause" and (
                any(t.lower() in haystack for t in all_terms if len(t) >= 2)
                or len(all_term_tokens & hay_tokens) >= 1
            ):
                seed_scores[nid] = max(seed_scores.get(nid, 0.0), 0.88)

        # Include top hybrid search B-chunks as seeds too (excluding superseded & ACL-blocked docs)
        if index_db is not None:
            search_q = " ".join(all_terms) or query
            hybrid_hits = index_db.search_hybrid(
                search_q,
                limit=5,
                excluded_source_docs=excluded_set,
                user_groups=user_groups,
            )
            for hit in hybrid_hits:
                cid = hit["chunk_id"]
                if store.get_node(cid) is not None:
                    seed_scores[cid] = max(seed_scores.get(cid, 0.0), 0.70)

    # 5. Traverse ontology network (weighted vs legacy BFS)
    eff_max_hops = 1 if is_simple else max_hops
    eff_top_k = top_k_nodes if top_k_nodes is not None else (12 if is_simple else 48)
    intent_boosts: dict[str, float] = {}
    if "causal_diagnosis" in intents:
        intent_boosts["caused_by"] = 1.25
        intent_boosts["derived_from"] = 1.15
    if "tabular_agg" in intents or "trend_compare" in intents:
        intent_boosts["has_metric"] = 1.15
    if "footnote_audit" in intents:
        intent_boosts["has_exception"] = 1.25
        intent_boosts["defines_rule"] = 1.20
    eff_min_score = (
        float(resolved_ont["min_score_simple"])
        if is_simple
        else float(resolved_ont["min_score_multihop"])
    )

    if use_weighted and hasattr(store, "weighted_traverse"):
        subgraph = store.weighted_traverse(
            seed_scores,
            max_hops=eff_max_hops,
            top_k_nodes=eff_top_k,
            min_score=eff_min_score,
            intent_boosts=intent_boosts,
            excluded_source_docs=acl_blocked_docs if acl_blocked_docs else None,
            ontology_rules=ontology_rules,
        )
    else:
        subgraph = store.bfs_traverse(list(seed_scores.keys()), max_hops=eff_max_hops)
        if acl_blocked_docs:
            subgraph["nodes"] = [
                n for n in subgraph["nodes"] if str(n.get("source_doc", "")).strip() not in acl_blocked_docs
            ]
        subgraph["node_scores"] = {n["node_id"]: 1.0 for n in subgraph["nodes"]}
        subgraph["pruned_nodes"] = []

    sub_nodes = subgraph["nodes"]
    sub_edges = subgraph["edges"]

    # Detect superseded A-path facts via store `supersedes` edges
    superseded_by_map: dict[str, list[dict[str, str]]] = {}
    outgoing_supersedes: dict[str, list[str]] = {}
    for edge in store.list_edges(relation="supersedes"):
        superseded_by_map.setdefault(edge["dst"], []).append(
            {
                "by_node": edge["src"],
                "reason": str((edge.get("metadata") or {}).get("reason", "superseded")),
            }
        )
        outgoing_supersedes.setdefault(edge["src"], []).append(edge["dst"])

    active_a_facts: list[dict[str, Any]] = []
    superseded_a_facts: list[dict[str, Any]] = []
    seen_sup_ids: set[str] = set()
    a_tables: list[dict[str, Any]] = []
    b_chunks: list[dict[str, Any]] = []
    superseded_b_chunks: list[dict[str, Any]] = []
    active_clauses: list[dict[str, Any]] = []

    def _pack_node(node: dict[str, Any]) -> dict[str, Any]:
        pl = dict(node.get("payload") or {})
        pl.setdefault("node_id", node["node_id"])
        pl.setdefault("source_doc", node.get("source_doc", ""))
        pl.setdefault("loc", node.get("loc", ""))
        pl.setdefault("exp", node.get("exp", ""))
        return pl

    for node in sub_nodes:
        kind = node["kind"]
        payload = _pack_node(node)
        if kind == "a_fact":
            nid = node["node_id"]
            if nid in superseded_by_map:
                payload["superseded_by"] = superseded_by_map[nid]
                if nid not in seen_sup_ids:
                    seen_sup_ids.add(nid)
                    superseded_a_facts.append(payload)
            elif payload.get("rollup_stale"):
                payload["superseded_by"] = [{"by_node": "rollup_quarantine", "reason": "provisional_rollup_superseded"}]
                if nid not in seen_sup_ids:
                    seen_sup_ids.add(nid)
                    superseded_a_facts.append(payload)
            else:
                active_a_facts.append(payload)
        elif kind == "a_table":
            a_tables.append(payload)
        elif kind == "clause":
            if str(node.get("source_doc", "")).strip() not in excluded_set:
                active_clauses.append(payload)
        elif kind == "b_chunk":
            if str(node.get("source_doc", "")).strip() in excluded_set:
                payload["quarantined_reason"] = "superseded_source_doc"
                superseded_b_chunks.append(payload)
            else:
                b_chunks.append(payload)

    # Preserve supersedes audit trail for every active fact (without traversing outward from superseded nodes)
    for af in list(active_a_facts):
        aid = str(af.get("node_id", ""))
        for dst_id in outgoing_supersedes.get(aid, []):
            if dst_id in seen_sup_ids:
                continue
            dst_node = store.get_node(dst_id)
            if dst_node is not None and dst_node.get("kind") == "a_fact":
                d_pl = _pack_node(dst_node)
                d_pl["superseded_by"] = superseded_by_map.get(dst_id, [])
                seen_sup_ids.add(dst_id)
                superseded_a_facts.append(d_pl)

    # Apply QueryFrame time/measure filtering and record fact_filter candidate decisions
    fact_filter_decisions: list[dict[str, Any]] = []
    if qf_strict_times:
        all_store_periods = {
            str(n.get("as_of", "")).strip()
            for n in store.list_nodes(kind="a_fact")
            if str(n.get("as_of", "")).strip()
        }
        any_store_match = any(_matches_time_scope(p, qf_strict_times) for p in all_store_periods)
        if not any_store_match:
            for dropped in active_a_facts:
                fact_filter_decisions.append(
                    {
                        "stage": "fact_filter",
                        "candidate_id": dropped.get("node_id", ""),
                        "candidate_label": dropped.get("key", ""),
                        "candidate_kind": "a_fact",
                        "decision": "filtered_time",
                        "score": 0.0,
                        "reason_code": "strict_time_scope_miss",
                    }
                )
            active_a_facts = []
            b_chunks = []
            a_tables = []

    if is_simple and active_a_facts:
        if qf_times:
            tf = [f for f in active_a_facts if _matches_time_scope(str(f.get("as_of", "")), qf_times)]
            if tf:
                kept_ids = {str(f.get("node_id", "")) for f in tf}
                for dropped in active_a_facts:
                    if str(dropped.get("node_id", "")) not in kept_ids:
                        fact_filter_decisions.append(
                            {
                                "stage": "fact_filter",
                                "candidate_id": dropped.get("node_id", ""),
                                "candidate_label": dropped.get("key", ""),
                                "candidate_kind": "a_fact",
                                "decision": "filtered_time",
                                "score": 0.0,
                                "reason_code": "query_frame_filter",
                            }
                        )
                active_a_facts = tf
        if qf_measures:
            mf = [f for f in active_a_facts if str(f.get("measure_type", "actual")) in qf_measures]
            if mf:
                kept_ids = {str(f.get("node_id", "")) for f in mf}
                for dropped in active_a_facts:
                    if str(dropped.get("node_id", "")) not in kept_ids:
                        fact_filter_decisions.append(
                            {
                                "stage": "fact_filter",
                                "candidate_id": dropped.get("node_id", ""),
                                "candidate_label": dropped.get("key", ""),
                                "candidate_kind": "a_fact",
                                "decision": "filtered_measure",
                                "score": 0.0,
                                "reason_code": "query_frame_filter",
                            }
                        )
                active_a_facts = mf

    # Rank active A-facts: confirmed first, then direct term matches
    def _fact_score(f: dict[str, Any]) -> tuple[int, int]:
        st = 2 if f.get("status") == "confirmed" else (1 if f.get("status") == "unknown" else 0)
        key_match = 1 if any(t.lower() in str(f.get("key", "")).lower() for t in all_terms) else 0
        return (st, key_match)

    active_a_facts.sort(key=_fact_score, reverse=True)

    norm_matched = [
        {**dict(mc), "stage": "key_match", "decision": "accepted"}
        for mc in matched_clusters
    ]
    norm_rejected = [
        {**dict(rc), "stage": "key_match", "decision": "rejected"}
        for rc in rejected_clusters
    ]
    norm_pruned = [
        {**dict(pn), "stage": "graph_traverse", "decision": "pruned"}
        for pn in (subgraph.get("pruned_nodes") or [])
    ]
    candidate_decisions = norm_matched + norm_rejected + norm_pruned + fact_filter_decisions + acl_filter_decisions

    return {
        "query_keywords": query_keywords,
        "derived_keywords": derived_keywords,
        "active_a_facts": active_a_facts,
        "superseded_a_facts": superseded_a_facts,
        "a_tables": a_tables,
        "active_clauses": active_clauses,
        "b_chunks": b_chunks,
        "superseded_b_chunks": superseded_b_chunks,
        "matched_clusters": matched_clusters,
        "candidate_decisions": candidate_decisions,
        "visited_node_count": len(sub_nodes),
        "network_trace": {
            "query_keywords": query_keywords,
            "derived_keywords": derived_keywords,
            "nodes": sub_nodes,
            "edges": sub_edges,
            "visited_hops": subgraph["visited_hops"],
            "node_scores": subgraph.get("node_scores", {}),
        },
    }
