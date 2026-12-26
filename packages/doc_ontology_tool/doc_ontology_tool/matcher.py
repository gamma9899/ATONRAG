"""Key-Cluster Builder & 3-Signal Hybrid RRF Matcher (P1-W3).

Persists concept key clusters into OntologyStore (`key_clusters`) and indexes
`concept_cluster`, `a_fact`, and `a_table` vectors into IndexDB (`entity_vectors`).
Matches incoming queries using weighted Reciprocal Rank Fusion (RRF) across:
  1. Exact / Alias match (`alias`)
  2. Okapi BM25 over cluster search text (`bm25`)
  3. Dense cosine similarity from `entity_vectors` (`dense`)
Returns both accepted matches and rejected candidates with full score breakdowns.
"""

from __future__ import annotations

import math
from typing import Any, TypedDict

from doc_index_tool.embedder import tokenize_text

from doc_ontology_tool.graph_store import OntologyStore


class KeyCluster(TypedDict, total=False):
    cluster_id: str
    canonical_label: str
    aliases: list[str]
    member_node_ids: list[str]
    member_keys: list[str]
    entity_scopes: list[str]
    sample_exp: str
    search_text: str
    metadata: dict[str, Any]


def _collect_alias_map(
    playbook_config: dict[str, Any] | None,
    index_db: Any = None,
) -> dict[str, list[str]]:
    alias_map: dict[str, list[str]] = {}

    def _add(canon: str, alias: str) -> None:
        c = str(canon or "").strip()
        a = str(alias or "").strip()
        if not c or not a or a.lower() == c.lower():
            return
        bucket = alias_map.setdefault(c.lower(), [])
        if a not in bucket and a.lower() not in {x.lower() for x in bucket}:
            bucket.append(a)

    for canon, al_list in ((playbook_config or {}).get("aliases") or {}).items():
        if isinstance(al_list, list):
            for a in al_list:
                _add(str(canon), str(a))

    if index_db is not None and hasattr(index_db, "get_all_aliases"):
        try:
            for row in index_db.get_all_aliases():
                _add(str(row.get("canonical", "")), str(row.get("alias", "")))
        except Exception:
            pass

    return alias_map


def build_key_clusters(
    store: OntologyStore,
    *,
    playbook_config: dict[str, Any] | None = None,
    index_db: Any = None,
) -> list[KeyCluster]:
    """Aggregate concept nodes with linked A-facts/tables & aliases, persist & vector-index."""
    all_nodes = store.list_nodes()
    all_edges = store.list_edges()
    node_by_id = {n["node_id"]: n for n in all_nodes}
    alias_map = _collect_alias_map(playbook_config, index_db=index_db)

    superseded_ids = {e["dst"] for e in all_edges if e["relation"] == "supersedes"}

    concept_nodes = [n for n in all_nodes if n.get("kind") == "concept"]
    linked_by_concept: dict[str, list[dict[str, Any]]] = {n["node_id"]: [] for n in concept_nodes}
    seen_pairs: set[tuple[str, str]] = set()

    for edge in all_edges:
        rel = edge.get("relation", "")
        if rel not in ("has_metric", "part_of"):
            continue
        s_id, d_id = edge["src"], edge["dst"]
        s_n = node_by_id.get(s_id)
        d_n = node_by_id.get(d_id)
        if not s_n or not d_n:
            continue
        if rel == "has_metric" and s_n["kind"] == "concept" and d_n["kind"] in ("a_fact", "a_table"):
            if (s_id, d_id) not in seen_pairs:
                seen_pairs.add((s_id, d_id))
                linked_by_concept[s_id].append(d_n)
        elif rel == "part_of" and d_n["kind"] == "concept" and s_n["kind"] == "a_fact":
            if (d_id, s_id) not in seen_pairs:
                seen_pairs.add((d_id, s_id))
                linked_by_concept[d_id].append(s_n)

    clusters: list[KeyCluster] = []
    vec_items: list[dict[str, Any]] = []

    for cn in concept_nodes:
        cid = cn["node_id"]
        label = str(cn.get("label", "")).strip()
        if not label:
            continue
        members = linked_by_concept.get(cid, [])
        aliases = list(alias_map.get(label.lower(), []))
        member_node_ids: list[str] = []
        member_keys: list[str] = []
        entity_scopes: list[str] = []
        exp_parts: list[str] = []
        col_parts: list[str] = []
        has_active = False

        for mn in members:
            mid = mn["node_id"]
            member_node_ids.append(mid)
            pl = mn.get("payload") or {}
            is_sup = mid in superseded_ids or bool(pl.get("rollup_stale"))
            if not is_sup:
                has_active = True
            mk = str(pl.get("key") or pl.get("table_name") or mn.get("label") or "").strip()
            if mk and mk not in member_keys:
                member_keys.append(mk)
            es = str(pl.get("entity_scope") or "").strip()
            if es and es not in entity_scopes:
                entity_scopes.append(es)
            m_exp = str(mn.get("exp") or "").strip()
            if m_exp and len(exp_parts) < 3 and not is_sup:
                exp_parts.append(m_exp[:120])
            if mn["kind"] == "a_table":
                for col in (pl.get("columns") or [])[:12]:
                    cs = str(col).strip()
                    if cs and cs not in col_parts:
                        col_parts.append(cs)

        sample_exp = exp_parts[0] if exp_parts else str(cn.get("exp", "")).strip()
        search_text = " ".join(
            p
            for p in [
                label,
                " ".join(aliases),
                " ".join(member_keys[:12]),
                " ".join(entity_scopes[:8]),
                " ".join(col_parts),
                " ".join(exp_parts),
            ]
            if p
        ).strip()

        cluster: KeyCluster = {
            "cluster_id": cid,
            "canonical_label": label,
            "aliases": aliases,
            "member_node_ids": member_node_ids,
            "member_keys": member_keys,
            "entity_scopes": entity_scopes,
            "sample_exp": sample_exp,
            "search_text": search_text,
            "metadata": {
                "member_count": len(member_node_ids),
                "has_active_member": has_active,
                "has_table": any(node_by_id[mid]["kind"] == "a_table" for mid in member_node_ids if mid in node_by_id),
            },
        }
        clusters.append(cluster)

        if index_db is not None and hasattr(index_db, "upsert_entity_vectors_batch"):
            vec_items.append(
                {
                    "entity_id": cid,
                    "entity_kind": "concept_cluster",
                    "text": search_text or label,
                    "source_doc": "",
                    "is_superseded": False,
                    "metadata": {"canonical_label": label, "aliases": aliases[:10]},
                }
            )

    clusters = cluster_synonymous_keys(clusters, index_db=index_db)
    store.upsert_key_clusters(clusters)

    if index_db is not None and hasattr(index_db, "upsert_entity_vectors_batch"):
        # Rebuild concept_cluster vec_items from merged clusters + pack a_fact/a_table/clause
        merged_vec_items: list[dict[str, Any]] = [
            {
                "entity_id": c["cluster_id"],
                "entity_kind": "concept_cluster",
                "text": c.get("search_text") or c.get("canonical_label", ""),
                "source_doc": "",
                "is_superseded": False,
                "metadata": {"canonical_label": c.get("canonical_label", ""), "aliases": (c.get("aliases") or [])[:10]},
            }
            for c in clusters
        ]
        _pack_entity_vector_items(all_nodes, superseded_ids, merged_vec_items)
        index_db.upsert_entity_vectors_batch(merged_vec_items)

    return clusters

_BILINGUAL_EQUIV_GROUPS: tuple[tuple[str, ...], ...] = (
    ("매출액", "매출", "총매출", "탑라인", "revenue", "sales", "top-line", "topline"),
    ("영업이익", "영업손익", "operating profit", "ebit"),
    ("당기순이익", "순이익", "net income", "net profit"),
    ("수익성", "마진", "profitability", "margin", "opm"),
    ("설비투자", "자본지출", "시설투자", "capex", "capital expenditure"),
    ("원가", "제조원가", "원재료", "cost", "cogs"),
    ("수율", "yield", "생산 수율"),
    ("불량률", "defect rate", "scrap rate"),
    ("원격근무", "재택근무", "remote work", "telework", "wfh"),
    ("신고", "보고", "통보", "report", "notify", "escalate"),
    ("단말기", "노트북", "기기", "laptop", "device", "endpoint"),
    ("인증", "승인", "허가", "certification", "approval"),
    ("단서", "각주", "예외", "footnote", "exception", "waiver", "clause"),
    ("초기화", "와이프", "wipe", "remote wipe"),
)


def _equiv_group_id(text: str) -> int | None:
    low = str(text or "").strip().lower().replace(" ", "")
    if not low:
        return None
    for idx, grp in enumerate(_BILINGUAL_EQUIV_GROUPS):
        if any(g.replace(" ", "") == low or (len(g) >= 2 and g.replace(" ", "") in low) for g in grp):
            return idx
    return None


def cluster_synonymous_keys(
    clusters: list[KeyCluster],
    *,
    index_db: Any = None,
    sim_threshold: float = 0.76,
) -> list[KeyCluster]:
    """Unsupervised agglomerative merging of synonymous KeyClusters (morphological, bilingual, optional dense)."""
    if len(clusters) < 2:
        return clusters

    from doc_index_tool.embedder import cosine_similarity

    embedder = getattr(index_db, "embedder", None) if index_db is not None else None
    use_dense = embedder is not None and "hash" not in str(getattr(embedder, "embedder_id", "hash")).lower()
    vecs: list[list[float]] = []
    if use_dense:
        try:
            vecs = embedder.embed_batch([c.get("canonical_label", "") for c in clusters])
        except Exception:
            use_dense = False

    n = len(clusters)
    parent = list(range(n))

    def _find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def _union(a: int, b: int) -> None:
        ra, rb = _find(a), _find(b)
        if ra != rb:
            parent[rb] = ra

    stems = ["".join(sorted(set(tokenize_text(c.get("canonical_label", ""))))) for c in clusters]
    eq_groups = [_equiv_group_id(c.get("canonical_label", "")) for c in clusters]

    for i in range(n):
        for j in range(i + 1, n):
            same = False
            if stems[i] and stems[i] == stems[j]:
                same = True
            elif eq_groups[i] is not None and eq_groups[i] == eq_groups[j]:
                # Avoid collapsing distinct compound scopes (e.g. EV revenue vs total revenue) unless exact bilingual synonym
                li = str(clusters[i].get("canonical_label", "")).strip()
                lj = str(clusters[j].get("canonical_label", "")).strip()
                if len(li.split()) == 1 and len(lj.split()) == 1:
                    same = True
            elif use_dense and i < len(vecs) and j < len(vecs):
                if cosine_similarity(vecs[i], vecs[j]) >= sim_threshold:
                    same = True
            if same:
                _union(i, j)

    grouped: dict[int, list[KeyCluster]] = {}
    for idx, cl in enumerate(clusters):
        grouped.setdefault(_find(idx), []).append(cl)

    merged: list[KeyCluster] = []
    for members in grouped.values():
        if len(members) == 1:
            merged.append(members[0])
            continue
        # Elect cleanest/most populated cluster as canonical anchor
        members.sort(key=lambda c: (len(c.get("member_node_ids") or []), 1 if any("\uac00" <= ch <= "\ud7af" for ch in str(c.get("canonical_label", ""))) else 0, -len(str(c.get("canonical_label", "")))), reverse=True)
        base = dict(members[0])
        canon = str(base.get("canonical_label", ""))
        aliases = list(base.get("aliases") or [])
        m_ids = list(base.get("member_node_ids") or [])
        m_keys = list(base.get("member_keys") or [])
        e_scopes = list(base.get("entity_scopes") or [])
        s_texts = [str(base.get("search_text") or "")]
        for other in members[1:]:
            o_lbl = str(other.get("canonical_label", "")).strip()
            if o_lbl and o_lbl.lower() != canon.lower() and o_lbl.lower() not in {x.lower() for x in aliases}:
                aliases.append(o_lbl)
            for a in other.get("aliases") or []:
                if a.lower() != canon.lower() and a.lower() not in {x.lower() for x in aliases}:
                    aliases.append(a)
            for mid in other.get("member_node_ids") or []:
                if mid not in m_ids:
                    m_ids.append(mid)
            for mk in other.get("member_keys") or []:
                if mk not in m_keys:
                    m_keys.append(mk)
            for es in other.get("entity_scopes") or []:
                if es not in e_scopes:
                    e_scopes.append(es)
            if other.get("search_text"):
                s_texts.append(str(other["search_text"]))
        base["aliases"] = aliases
        base["member_node_ids"] = m_ids
        base["member_keys"] = m_keys
        base["entity_scopes"] = e_scopes
        base["search_text"] = " ".join(s_texts).strip()
        meta = dict(base.get("metadata") or {})
        meta["member_count"] = len(m_ids)
        meta["merged_from_count"] = len(members)
        base["metadata"] = meta
        merged.append(base)  # type: ignore[arg-type]

    return merged


def _pack_entity_vector_items(
    all_nodes: list[dict[str, Any]],
    superseded_ids: set[str],
    vec_items: list[dict[str, Any]],
) -> None:
    """Append a_fact, a_table, and qualitative clause nodes into vec_items."""
    for node in all_nodes:
        nid = node["node_id"]
        kind = node.get("kind")
        pl = node.get("payload") or {}
        if kind == "a_fact":
            is_sup = nid in superseded_ids or bool(pl.get("rollup_stale"))
            attrs = pl.get("attributes") if isinstance(pl.get("attributes"), dict) else {}
            attr_txt = " ".join(f"{k} {v}" for k, v in attrs.items())
            f_txt = " ".join(
                p
                for p in [
                    str(pl.get("key", node.get("label", ""))),
                    str(pl.get("entity_scope", "")),
                    str(node.get("as_of", "")),
                    str(node.get("exp", "")),
                    attr_txt,
                ]
                if p
            )
            vec_items.append(
                {
                    "entity_id": nid,
                    "entity_kind": "a_fact",
                    "text": f_txt,
                    "source_doc": str(node.get("source_doc", "")),
                    "is_superseded": is_sup,
                    "acl_groups": list(pl.get("acl_groups") or []),
                    "metadata": {"key": pl.get("key", ""), "as_of": node.get("as_of", "")},
                }
            )
        elif kind == "a_table":
            cols = " ".join(str(c) for c in (pl.get("columns") or []))
            t_txt = f"{pl.get('table_name', node.get('label', ''))} {cols} {node.get('exp', '')}"
            vec_items.append(
                {
                    "entity_id": nid,
                    "entity_kind": "a_table",
                    "text": t_txt,
                    "source_doc": str(node.get("source_doc", "")),
                    "is_superseded": False,
                    "acl_groups": list(pl.get("acl_groups") or []),
                    "metadata": {"table_name": pl.get("table_name", "")},
                }
            )
        elif kind == "clause":
            c_txt = " ".join(
                p
                for p in [
                    str(pl.get("clause_title", node.get("label", ""))),
                    str(pl.get("subject_entity", "")),
                    str(pl.get("obligation_text", "")),
                    str(pl.get("exception_text", "")),
                ]
                if p
            )
            vec_items.append(
                {
                    "entity_id": nid,
                    "entity_kind": "clause",
                    "text": c_txt,
                    "source_doc": str(node.get("source_doc", "")),
                    "is_superseded": False,
                    "acl_groups": list(pl.get("acl_groups") or []),
                    "metadata": {"clause_title": pl.get("clause_title", "")},
                }
            )


def _compute_bm25_scores(query_tokens: list[str], docs_tokens: dict[str, list[str]]) -> dict[str, float]:
    """Lightweight Okapi BM25 over cluster search texts (k1=1.5, b=0.75)."""
    if not query_tokens or not docs_tokens:
        return {}
    n_docs = len(docs_tokens)
    avgdl = sum(len(toks) for toks in docs_tokens.values()) / max(1, n_docs)
    df: dict[str, int] = {}
    q_unique = list(dict.fromkeys(query_tokens))
    for tok in q_unique:
        df[tok] = sum(1 for toks in docs_tokens.values() if tok in toks)

    k1, b = 1.5, 0.75
    scores: dict[str, float] = {}
    for cid, toks in docs_tokens.items():
        dl = len(toks)
        if dl == 0:
            continue
        tf_map: dict[str, int] = {}
        for t in toks:
            tf_map[t] = tf_map.get(t, 0) + 1
        sc = 0.0
        for qt in q_unique:
            tf = tf_map.get(qt, 0)
            if tf == 0:
                continue
            idf = math.log((n_docs - df[qt] + 0.5) / (df[qt] + 0.5) + 1.0)
            denom = tf + k1 * (1.0 - b + b * (dl / max(1e-6, avgdl)))
            sc += idf * (tf * (k1 + 1.0)) / denom
        if sc > 0.0:
            scores[cid] = sc
    return scores


def match_query_to_clusters(
    query: str,
    store: OntologyStore,
    *,
    index_db: Any = None,
    playbook_config: dict[str, Any] | None = None,
    query_terms: list[str] | None = None,
    excluded_source_docs: list[str] | set[str] | None = None,
    top_k: int = 8,
    rrf_k: int = 60,
    min_rrf: float = 0.008,
    user_groups: list[str] | set[str] | None = None,
) -> dict[str, Any]:
    """Match user query against KeyClusters via 3-signal weighted RRF (Alias + BM25 + Dense)."""
    clusters = store.list_key_clusters()
    if not clusters:
        clusters = build_key_clusters(store, playbook_config=playbook_config, index_db=index_db)

    combined_q = " ".join([query] + list(query_terms or [])).strip()
    q_low = combined_q.lower()
    q_tokens = tokenize_text(combined_q)
    q_token_set = set(q_tokens)

    # Map member nodes back to cluster IDs so dense a_fact/a_table hits boost parent clusters too
    member_to_clusters: dict[str, list[str]] = {}
    for cl in clusters:
        cid = cl["cluster_id"]
        for mid in cl.get("member_node_ids") or []:
            member_to_clusters.setdefault(mid, []).append(cid)

    # Signal 1: Exact / Alias matching
    alias_scores: dict[str, float] = {}
    for cl in clusters:
        cid = cl["cluster_id"]
        lbl_low = str(cl.get("canonical_label", "")).lower()
        sc = 0.0
        if lbl_low and len(lbl_low) >= 2:
            if lbl_low in q_low:
                sc = max(sc, 1.0)
            else:
                lbl_toks = set(tokenize_text(lbl_low))
                if lbl_toks and lbl_toks.issubset(q_token_set):
                    sc = max(sc, 0.85)
        for al in cl.get("aliases") or []:
            al_low = str(al).strip().lower()
            if al_low and len(al_low) >= 2 and (al_low in q_low or al_low in q_token_set):
                sc = max(sc, 0.92)
        for mk in cl.get("member_keys") or []:
            mk_low = str(mk).strip().lower()
            if mk_low and len(mk_low) >= 2 and mk_low in q_low:
                sc = max(sc, 0.80)
        if sc > 0.0:
            alias_scores[cid] = sc

    # Signal 2: Okapi BM25 over cluster search_text
    docs_tokens = {
        cl["cluster_id"]: tokenize_text(str(cl.get("search_text") or cl.get("canonical_label", "")))
        for cl in clusters
    }
    bm25_scores = _compute_bm25_scores(q_tokens, docs_tokens)

    # Signal 3: Dense cosine similarity from IndexDB entity_vectors
    dense_scores: dict[str, float] = {}
    direct_entity_seeds: dict[str, float] = {}
    if index_db is not None and hasattr(index_db, "search_entity_vectors") and combined_q:
        vec_hits = index_db.search_entity_vectors(
            combined_q,
            entity_kinds=["concept_cluster", "a_fact", "a_table", "clause"],
            limit=max(top_k * 3, 24),
            excluded_source_docs=excluded_source_docs,
            exclude_superseded=True,
            min_score=0.22,
            user_groups=user_groups,
        )
        for vh in vec_hits:
            eid = str(vh.get("entity_id", ""))
            ek = str(vh.get("entity_kind", ""))
            sim = float(vh.get("score", 0.0))
            if ek == "concept_cluster":
                dense_scores[eid] = max(dense_scores.get(eid, 0.0), sim)
            else:
                direct_entity_seeds[eid] = max(direct_entity_seeds.get(eid, 0.0), sim)
                for parent_cid in member_to_clusters.get(eid, []):
                    dense_scores[parent_cid] = max(dense_scores.get(parent_cid, 0.0), sim * 0.9)

    # Weighted RRF fusion
    w_alias, w_bm25, w_dense = 1.4, 1.0, 0.9
    emb_id = str(getattr(getattr(index_db, "embedder", None), "embedder_id", "hash")).lower()
    is_hash_embedder = "hash" in emb_id
    alias_ranks = {cid: idx + 1 for idx, cid in enumerate(sorted(alias_scores, key=lambda k: alias_scores[k], reverse=True))}
    bm25_ranks = {cid: idx + 1 for idx, cid in enumerate(sorted(bm25_scores, key=lambda k: bm25_scores[k], reverse=True))}
    dense_ranks = {cid: idx + 1 for idx, cid in enumerate(sorted(dense_scores, key=lambda k: dense_scores[k], reverse=True))}

    candidates: list[dict[str, Any]] = []
    for cl in clusters:
        cid = cl["cluster_id"]
        rrf = 0.0
        if cid in alias_ranks:
            rrf += w_alias / (rrf_k + alias_ranks[cid])
        if cid in bm25_ranks:
            rrf += w_bm25 / (rrf_k + bm25_ranks[cid])
        if cid in dense_ranks:
            if (not is_hash_embedder) or (cid in alias_ranks or cid in bm25_ranks):
                rrf += w_dense / (rrf_k + dense_ranks[cid])

        a_sc = round(alias_scores.get(cid, 0.0), 4)
        b_sc = round(bm25_scores.get(cid, 0.0), 4)
        d_sc = round(dense_scores.get(cid, 0.0), 4)
        rrf_r = round(rrf, 5)
        if rrf_r <= 0.0:
            continue
        candidates.append(
            {
                "cluster_id": cid,
                "canonical_label": cl["canonical_label"],
                "aliases": cl.get("aliases", []),
                "member_node_ids": cl.get("member_node_ids", []),
                "member_keys": cl.get("member_keys", []),
                "scores": {"alias": a_sc, "bm25": b_sc, "dense": d_sc, "rrf": rrf_r},
            }
        )

    candidates.sort(key=lambda c: (c["scores"]["rrf"], c["scores"]["alias"], c["scores"]["bm25"]), reverse=True)

    matched: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for idx, cand in enumerate(candidates):
        if idx < top_k and cand["scores"]["rrf"] >= min_rrf:
            rec = dict(cand)
            rec["status"] = "accepted"
            rec["reason_code"] = "rrf_top_k"
            matched.append(rec)
        else:
            rec = dict(cand)
            rec["status"] = "rejected"
            rec["reason_code"] = "below_threshold" if cand["scores"]["rrf"] < min_rrf else "below_top_k"
            rejected.append(rec)

    # Normalize seed scores for weighted_traverse (top cluster = 1.0)
    seed_scores: dict[str, float] = {}
    if matched:
        max_rrf = max(c["scores"]["rrf"] for c in matched) or 1.0
        for c in matched:
            seed_scores[c["cluster_id"]] = round(max(0.25, c["scores"]["rrf"] / max_rrf), 4)
    if (not is_hash_embedder) or matched:
        for eid, sim in sorted(direct_entity_seeds.items(), key=lambda kv: kv[1], reverse=True)[:6]:
            if sim >= 0.35:
                seed_scores[eid] = max(seed_scores.get(eid, 0.0), round(min(0.85, sim), 4))

    return {
        "matched_clusters": matched,
        "rejected_clusters": rejected,
        "seed_scores": seed_scores,
    }
