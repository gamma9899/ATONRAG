"""2nd-Stage Ontology Builder: 4-axis dimension schema, declarative rule validation, and clean supersedes."""

from __future__ import annotations

import logging
import re
from typing import Any

from doc_index_tool.index_db import _tokenize
from shared_doc_kit.types import sha1_16

from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.inductor import induce_ontology_from_corpus
from doc_ontology_tool.matcher import build_key_clusters
from doc_ontology_tool.rules import is_valid_concept_label, resolve_ontology_rules, validate_edge
from doc_ontology_tool.schema import FactDimensions, coerce_golden_entry

logger = logging.getLogger(__name__)

_DEFAULT_ENTITY_SCOPE = "전사"
_BOILERPLATE_STOP_TOKENS = frozenset(
    {
        "확정",
        "잠정",
        "초안",
        "일반",
        "출처",
        "항목",
        "비고",
        "상태",
        "대비",
        "기준",
        "전분기",
        "전기",
        "당기",
        "전년",
        "분기",
        "억원",
        "조원",
        "백만원",
        "만원",
        "usd",
        "kg",
        "mwh",
        "pct",
        "report",
        "note",
        "final",
        "draft",
        "table",
        "sheet",
        "slide",
        "section",
        "body",
        "page",
        "confirmed",
        "provisional",
        "unknown",
        "narrative",
        "summary",
        "2024",
        "2025",
        "2026",
        "2027",
        "2025q1",
        "2025q2",
        "2025q3",
        "2025q4",
        "2026q1",
        "2026q2",
        "2026q3",
        "2026q4",
    }
)
_MEASURE_TOKENS_REMOVE = ("목표", "가이던스", "예상", "추정", "target", "guidance", "forecast", "estimate")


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
            if c_clean:
                lookup[c_clean.lower()] = c_clean
            if isinstance(alias_list, list):
                for a in alias_list:
                    a_clean = str(a).strip().lower()
                    if a_clean:
                        lookup[a_clean] = c_clean
    return lookup


def _canonicalize_exact(raw_label: str, alias_lookup: dict[str, str]) -> str:
    """Exact-match canonicalization only (prevents substring overwrite bugs)."""
    clean = re.sub(r"\s+", " ", str(raw_label or "")).strip()
    if not clean:
        return ""
    return alias_lookup.get(clean.lower(), clean)


def _infer_measure_type(key: str, tags: list[str] | None = None) -> str:
    low = key.lower()
    if "목표" in low or "target" in low:
        return "target"
    if "가이던스" in low or "guidance" in low:
        return "guidance"
    if any(tok in low for tok in ("예상", "추정", "forecast", "estimate")):
        return "estimate"
    if any(tok in low for tok in ("capex", "예산", "설비투자", "budget")):
        return "budget"
    return "actual"


def decompose_fact_dimensions(
    fact: dict[str, Any],
    alias_lookup: dict[str, str],
    playbook_config: dict[str, Any] | None = None,
) -> FactDimensions:
    """Decompose an A-path fact key into 4-axis dimensions to prevent false merges.

    Axes: (entity_scope, metric_concept, measure_type, as_of)
    Uses exact alias matching only — never blind substring overwrite.
    """
    raw_key = re.sub(r"\s+", " ", str(fact.get("key", "") or "")).strip()
    as_of = str(fact.get("as_of", "") or "").strip()
    tags = [str(t).lower() for t in (fact.get("tags") or [])]
    measure_type = _infer_measure_type(raw_key, tags)
    attrs = fact.get("attributes") if isinstance(fact.get("attributes"), dict) else {}
    customer_attr = str(attrs.get("고객사") or attrs.get("customer") or attrs.get("client") or "").strip()

    low_key = raw_key.lower()
    # 1. Exact full-key alias match -> company-wide metric concept
    if low_key in alias_lookup:
        return {
            "entity_scope": _DEFAULT_ENTITY_SCOPE,
            "metric_concept": alias_lookup[low_key],
            "measure_type": measure_type,  # type: ignore[typeddict-item]
            "as_of": as_of,
        }

    # 2. Compound key: split leading entity/segment scope from trailing exact metric
    tokens = raw_key.split()
    if len(tokens) >= 2:
        for split_idx in range(1, len(tokens)):
            prefix = " ".join(tokens[:split_idx]).strip()
            suffix = " ".join(tokens[split_idx:]).strip()
            # Clean measure qualifiers from prefix for scope clarity
            prefix_clean = prefix
            for mw in _MEASURE_TOKENS_REMOVE:
                prefix_clean = re.sub(rf"\b{re.escape(mw)}\b", "", prefix_clean, flags=re.IGNORECASE).strip()
                prefix_clean = prefix_clean.replace(mw, "").strip()
            prefix_clean = re.sub(r"\s+", " ", prefix_clean).strip()

            if suffix.lower() in alias_lookup:
                canonical_metric = alias_lookup[suffix.lower()]
                scope = prefix_clean or _DEFAULT_ENTITY_SCOPE
                if customer_attr and scope != _DEFAULT_ENTITY_SCOPE:
                    scope = f"{customer_attr}:{scope}"
                elif customer_attr:
                    scope = customer_attr
                return {
                    "entity_scope": scope,
                    "metric_concept": canonical_metric,
                    "measure_type": measure_type,  # type: ignore[typeddict-item]
                    "as_of": as_of,
                }

        # Fallback for non-alias compound keys with customer/project attributes (e.g. pipeline trackers)
        if customer_attr:
            scope_part = " ".join(tokens[:-1]).strip()
            metric_part = tokens[-1].strip()
            return {
                "entity_scope": f"{customer_attr}:{scope_part}" if scope_part else customer_attr,
                "metric_concept": metric_part or raw_key,
                "measure_type": measure_type,  # type: ignore[typeddict-item]
                "as_of": as_of,
            }

    return {
        "entity_scope": customer_attr or _DEFAULT_ENTITY_SCOPE,
        "metric_concept": raw_key,
        "measure_type": measure_type,  # type: ignore[typeddict-item]
        "as_of": as_of,
    }


def _authority_score(fact: dict[str, Any]) -> tuple[int, int, int, int, int, str]:
    """5-signal authority ranking tuple (plus deterministic node_id tie-breaker)."""
    status = fact.get("status", "unknown")
    status_rank = {"confirmed": 3, "unknown": 2, "provisional": 1}.get(status, 1)

    src = str(fact.get("source_doc", "")).lower()
    tags = [str(t).lower() for t in (fact.get("tags") or [])]

    manifest_tag_rank = 0
    if any(t in ("authoritative_report", "authoritative_structured", "final_report") for t in tags):
        manifest_tag_rank += 3
    if any(t in ("provisional_sheet", "draft_report", "temp_sheet") for t in tags):
        manifest_tag_rank -= 3
    if "최종" in src or "final" in src:
        manifest_tag_rank += 2
    if "임시" in src or "잠정" in src or "초안" in src or "draft" in src:
        manifest_tag_rank -= 2

    m_ver = re.search(r"(?:^|[^a-z])v(\d+)", src)
    ver_num = int(m_ver.group(1)) if m_ver else 0

    m_date = re.search(r"(20\d{2})(\d{2})?(\d{2})?", src)
    doc_date_num = 0
    if m_date:
        yy = int(m_date.group(1))
        mm = int(m_date.group(2)) if m_date.group(2) else 0
        dd = int(m_date.group(3)) if m_date.group(3) else 0
        doc_date_num = yy * 10000 + mm * 100 + dd

    table_over_inline_rank = 0 if "inline_metric" in tags else 1
    return (
        status_rank,
        manifest_tag_rank,
        ver_num,
        doc_date_num,
        table_over_inline_rank,
        str(fact.get("node_id", "")),
    )


def _informative_tokens(text: str, extra_stop: set[str]) -> set[str]:
    out: set[str] = set()
    for tok in _tokenize(text):
        low = tok.lower()
        if len(low) < 2:
            continue
        if low in _BOILERPLATE_STOP_TOKENS or low in extra_stop:
            continue
        if re.fullmatch(r"\d+(?:q[1-4])?", low):
            continue
        out.add(low)
    return out


def build_ontology_graph(
    store: OntologyStore,
    a_facts: list[dict[str, Any]],
    a_tables: list[dict[str, Any]],
    b_chunks: list[dict[str, Any]],
    *,
    golden_set: list[dict[str, Any]] | None = None,
    playbook_config: dict[str, Any] | None = None,
    llm_client: Any = None,
    max_related_per_node: int | None = None,
    auto_induce: bool = True,
    embedder: Any = None,
    index_db: Any = None,
    normalized_docs: dict[str, str] | None = None,
    qualitative_clauses: list[dict[str, Any]] | None = None,
    ontology_rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build search-oriented ontology graph using 4-axis fact dimensions, qualitative clauses, auto-induction, and resolved declarative rules."""
    resolved_rules = resolve_ontology_rules(ontology_rules)
    edge_specs = resolved_rules["edge_specs"]
    eff_max_related = (
        int(max_related_per_node)
        if max_related_per_node is not None
        else int(resolved_rules["max_related_per_node"])
    )
    clauses_list = list(qualitative_clauses or [])

    alias_lookup = _build_alias_lookup(playbook_config)
    induced_data: dict[str, Any] = {
        "induced_aliases": {},
        "induced_causal_edges": [],
        "induced_part_of_edges": [],
        "induced_qualitative_edges": [],
        "rejected_induced_edges": [],
    }
    if auto_induce:
        eff_embedder = embedder if embedder is not None else getattr(index_db, "embedder", None)
        induced_data = induce_ontology_from_corpus(
            a_facts,
            a_tables,
            b_chunks,
            normalized_docs=normalized_docs,
            embedder=eff_embedder,
            llm_client=llm_client,
            qualitative_clauses=clauses_list,
        )
        # Merge induced aliases without overriding explicit playbook aliases
        for canon, al_list in (induced_data.get("induced_aliases") or {}).items():
            c_clean = str(canon).strip()
            if c_clean and c_clean.lower() not in alias_lookup:
                alias_lookup[c_clean.lower()] = c_clean
            for al in al_list or []:
                a_clean = str(al).strip().lower()
                if a_clean and a_clean not in alias_lookup:
                    alias_lookup[a_clean] = alias_lookup.get(c_clean.lower(), c_clean)

    concept_cache: dict[str, str] = {}
    node_kinds: dict[str, str] = {}
    schema_rejections: list[dict[str, Any]] = []

    entity_hint = str((playbook_config or {}).get("entity", "") or "").strip()
    extra_stop = {t.lower() for t in _tokenize(entity_hint)} if entity_hint else set()
    for f in a_facts:
        ent = str(f.get("entity", "") or "").strip()
        if ent and len(ent) <= 20:
            extra_stop.update(t.lower() for t in _tokenize(ent))

    def _add_edge(edge: dict[str, Any]) -> bool:
        src_id = str(edge.get("src", ""))
        dst_id = str(edge.get("dst", ""))
        if not src_id or not dst_id or src_id == dst_id:
            return False
        s_kind = node_kinds.get(src_id)
        d_kind = node_kinds.get(dst_id)
        if s_kind is None:
            n_s = store.get_node(src_id)
            s_kind = n_s["kind"] if n_s else ""
            if s_kind:
                node_kinds[src_id] = s_kind
        if d_kind is None:
            n_d = store.get_node(dst_id)
            d_kind = n_d["kind"] if n_d else ""
            if d_kind:
                node_kinds[dst_id] = d_kind
        if not s_kind or not d_kind:
            return False
        ok, reason = validate_edge(s_kind, d_kind, edge, edge_specs=edge_specs)
        if not ok:
            schema_rejections.append({"src": src_id, "dst": dst_id, "relation": edge.get("relation"), "reason": reason})
            return False
        store.upsert_edge(edge)  # type: ignore[arg-type]
        return True

    def ensure_concept(label: str, exp_note: str = "", *, canonicalize: bool = True) -> str | None:
        raw = _canonicalize_exact(label, alias_lookup) if canonicalize else re.sub(r"\s+", " ", str(label or "")).strip()
        if not is_valid_concept_label(raw):
            return None
        if raw in concept_cache:
            return concept_cache[raw]
        cid = _concept_id(raw)
        concept_cache[raw] = cid
        node_kinds[cid] = "concept"
        store.upsert_node(
            {
                "node_id": cid,
                "kind": "concept",
                "label": raw,
                "source_doc": "",
                "loc": "",
                "exp": exp_note or f"도메인 개념 노드: {raw}",
                "status": "concept",
                "as_of": "",
                "payload": {"canonical": raw},
            }
        )
        return cid

    # Track capped `related_to` candidates to prevent graph hairball explosions
    related_candidates: list[dict[str, Any]] = []

    def queue_related(src: str, dst: str, weight: float, origin: str, metadata: dict[str, Any]) -> None:
        if src == dst:
            return
        related_candidates.append(
            {
                "src": src,
                "dst": dst,
                "relation": "related_to",
                "weight": round(weight, 4),
                "origin": origin,
                "metadata": metadata,
            }
        )

    # 1. Seed playbook concept hierarchy & causal hints (Zero-Core-Pollution: comes from YAML)
    if playbook_config:
        expansions = playbook_config.get("concept_expansions") or {}
        if isinstance(expansions, dict):
            for parent, children in expansions.items():
                p_cid = ensure_concept(str(parent))
                if not p_cid or not isinstance(children, list):
                    continue
                for ch in children:
                    ch_cid = ensure_concept(str(ch))
                    if ch_cid and p_cid != ch_cid:
                        _add_edge(
                            {
                                "src": p_cid,
                                "dst": ch_cid,
                                "relation": "derived_from",
                                "weight": edge_specs["derived_from"]["default_weight"],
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
                if not eff_cid:
                    continue
                for cause in item.get("causes", []):
                    c_cid = ensure_concept(str(cause))
                    if c_cid and c_cid != eff_cid:
                        _add_edge(
                            {
                                "src": eff_cid,
                                "dst": c_cid,
                                "relation": "caused_by",
                                "weight": edge_specs["caused_by"]["default_weight"],
                                "origin": "playbook",
                                "metadata": {"effect": eff, "cause": cause},
                            }
                        )

    # 2. Upsert A-path facts with 4-axis dimension decomposition
    a_fact_nodes_by_group: dict[tuple[str, str, str, str], list[dict[str, Any]]] = {}
    all_a_nodes: list[dict[str, Any]] = []
    fact_dims_by_id: dict[str, FactDimensions] = {}

    for fact in a_facts:
        nid = fact["node_id"]
        dims = decompose_fact_dimensions(fact, alias_lookup, playbook_config)
        fact_dims_by_id[nid] = dims

        raw_key = str(fact.get("key", "") or "").strip()
        entity_scope = dims["entity_scope"]
        metric_concept = dims["metric_concept"]
        measure_type = dims["measure_type"]
        as_of = dims["as_of"]

        node_label = raw_key if entity_scope != _DEFAULT_ENTITY_SCOPE else metric_concept
        node_payload = dict(fact)
        node_payload["canonical_key"] = metric_concept if entity_scope == _DEFAULT_ENTITY_SCOPE else raw_key
        node_payload["entity_scope"] = entity_scope
        node_payload["metric_concept"] = metric_concept
        node_payload["measure_type"] = measure_type

        node_kinds[nid] = "a_fact"
        store.upsert_node(
            {
                "node_id": nid,
                "kind": "a_fact",
                "label": node_label,
                "source_doc": fact.get("source_doc", ""),
                "loc": fact.get("loc", ""),
                "exp": fact.get("exp", ""),
                "status": fact.get("status", "unknown"),
                "as_of": as_of,
                "payload": node_payload,
            }
        )
        all_a_nodes.append(node_payload)

        metric_cid = ensure_concept(metric_concept)
        if metric_cid:
            if entity_scope == _DEFAULT_ENTITY_SCOPE:
                _add_edge(
                    {
                        "src": metric_cid,
                        "dst": nid,
                        "relation": "has_metric",
                        "weight": 1.0 if fact.get("status") == "confirmed" else 0.6,
                        "origin": "exp",
                        "metadata": {"as_of": as_of, "status": fact.get("status", ""), "measure_type": measure_type},
                    }
                )
            else:
                # Connect scoped sub-metric as part_of parent metric concept (never collapses into supersedes!)
                _add_edge(
                    {
                        "src": nid,
                        "dst": metric_cid,
                        "relation": "part_of",
                        "weight": edge_specs["part_of"]["default_weight"],
                        "origin": "structural",
                        "metadata": {"entity_scope": entity_scope, "parent_metric": metric_concept},
                    }
                )
                scope_label = entity_scope.split(":", 1)[0].strip()
                scope_cid = ensure_concept(scope_label, canonicalize=False)
                if scope_cid:
                    _add_edge(
                        {
                            "src": scope_cid,
                            "dst": nid,
                            "relation": "has_metric",
                            "weight": 0.9 if fact.get("status") == "confirmed" else 0.6,
                            "origin": "exp",
                            "metadata": {"entity_scope": entity_scope, "as_of": as_of},
                        }
                    )

        # Link concepts explicitly mentioned in exp (excluding generic stop concepts)
        exp_low = str(fact.get("exp", "")).lower()
        for c_label, other_cid in list(concept_cache.items()):
            if other_cid == metric_cid or len(c_label) < 2:
                continue
            if c_label.lower() in exp_low and c_label.lower() not in _BOILERPLATE_STOP_TOKENS:
                queue_related(other_cid, nid, 0.55, "exp", {"matched_in": "exp"})

        grp_key = (entity_scope, metric_concept, measure_type, as_of)
        a_fact_nodes_by_group.setdefault(grp_key, []).append(node_payload)

    # 3. Upsert A-path large table metadata nodes
    for tbl in a_tables:
        nid = tbl["node_id"]
        t_name = tbl.get("table_name", nid)
        node_kinds[nid] = "a_table"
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
            c_info_toks = _informative_tokens(c_label, extra_stop)
            if c_label.lower() in exp_low or (c_info_toks and any(t in exp_low for t in c_info_toks)):
                _add_edge(
                    {
                        "src": cid,
                        "dst": nid,
                        "relation": "has_metric",
                        "weight": edge_specs["has_metric"]["default_weight"] * 0.94,
                        "origin": "exp",
                        "metadata": {"record_type": "table_meta"},
                    }
                )

    # 4. Upsert B-path chunks + structural `same_source_doc` + filtered `related_to` candidates
    a_by_source: dict[str, list[str]] = {}
    for an in all_a_nodes:
        a_by_source.setdefault(an.get("source_doc", ""), []).append(an["node_id"])
    b_by_source: dict[str, list[dict[str, Any]]] = {}

    for chunk in b_chunks:
        cid = chunk["chunk_id"]
        s_doc = chunk.get("source_doc", "")
        text = chunk.get("text", "")
        b_by_source.setdefault(s_doc, []).append(chunk)
        node_kinds[cid] = "b_chunk"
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

        # Link to A-nodes in the same source_doc (structural)
        linked_ids = set(chunk.get("linked_a_nodes") or []) | set(a_by_source.get(s_doc, []))
        for aid in linked_ids:
            if aid in node_kinds or store.get_node(aid) is not None:
                _add_edge(
                    {
                        "src": cid,
                        "dst": aid,
                        "relation": "same_source_doc",
                        "weight": edge_specs["same_source_doc"]["default_weight"],
                        "origin": "structural",
                        "metadata": {"source_doc": s_doc},
                    }
                )

        # Filtered semantic overlap edges (boilerplate tokens stripped + Jaccard floor)
        b_tokens = _informative_tokens(text, extra_stop)
        for c_label, concept_nid in list(concept_cache.items()):
            c_tokens = _informative_tokens(c_label, extra_stop)
            if c_tokens and c_tokens.issubset(b_tokens):
                queue_related(concept_nid, cid, 0.70, "exp", {"concept": c_label})

        for an in all_a_nodes:
            if an.get("source_doc") == s_doc:
                continue  # Already linked via structural `same_source_doc`
            a_tokens = _informative_tokens(f"{an.get('key', '')} {an.get('exp', '')}", extra_stop)
            overlap = b_tokens & a_tokens
            if len(overlap) < 2:
                continue
            denom = max(1, min(len(a_tokens), len(b_tokens)))
            jaccard = len(overlap) / denom
            if jaccard >= 0.25:
                queue_related(
                    an["node_id"],
                    cid,
                    min(0.85, 0.35 + 0.45 * jaccard),
                    "exp",
                    {"overlap_tokens": sorted(overlap)[:6], "jaccard": round(jaccard, 3)},
                )

    # 4b. Upsert Qualitative Policy/Contract/Procedure `clause` nodes & semantic edges
    clauses_by_source: dict[str, list[dict[str, Any]]] = {}
    for cl in clauses_list:
        cl_id = str(cl.get("node_id") or "")
        if not cl_id:
            continue
        s_doc = str(cl.get("source_doc") or "")
        clauses_by_source.setdefault(s_doc, []).append(cl)
        node_kinds[cl_id] = "clause"
        store.upsert_node(
            {
                "node_id": cl_id,
                "kind": "clause",
                "label": str(cl.get("clause_title") or cl.get("subject_entity") or cl_id),
                "source_doc": s_doc,
                "loc": str(cl.get("loc") or ""),
                "exp": str(cl.get("exp") or ""),
                "status": "policy_clause",
                "as_of": "",
                "payload": dict(cl),
            }
        )
        sec_title = re.sub(r"^(?:제\s*\d+\s*조|\d+\.|Article\s+\d+|Section\s+\d+)\s*", "", str(cl.get("section_title") or "")).strip()
        subj_lbl = str(cl.get("subject_entity") or "").strip()
        sec_cid = ensure_concept(sec_title[:28], f"문서/섹션 개념: {sec_title}", canonicalize=False) if sec_title else None
        subj_cid = ensure_concept(subj_lbl[:28], f"규정 대상 개념: {subj_lbl}", canonicalize=False) if subj_lbl else None

        if sec_cid:
            _add_edge(
                {
                    "src": sec_cid,
                    "dst": cl_id,
                    "relation": "defines_rule",
                    "weight": edge_specs["defines_rule"]["default_weight"],
                    "origin": "structural",
                    "metadata": {"section_title": sec_title},
                }
            )
        if subj_cid:
            _add_edge(
                {
                    "src": cl_id,
                    "dst": subj_cid,
                    "relation": "applies_to",
                    "weight": edge_specs["applies_to"]["default_weight"],
                    "origin": "structural",
                    "metadata": {"subject_entity": subj_lbl},
                }
            )
        # Connect clause to matching B-chunks in the same source doc
        cl_toks = _informative_tokens(f"{cl.get('clause_title', '')} {cl.get('obligation_text', '')} {cl.get('exception_text', '')}", extra_stop)
        for ch in b_by_source.get(s_doc, []):
            ch_id = ch["chunk_id"]
            ch_toks = _informative_tokens(str(ch.get("text", "")), extra_stop)
            if cl_toks & ch_toks:
                _add_edge(
                    {
                        "src": ch_id,
                        "dst": cl_id,
                        "relation": "same_source_doc",
                        "weight": edge_specs["same_source_doc"]["default_weight"],
                        "origin": "structural",
                        "metadata": {"source_doc": s_doc},
                    }
                )
                if cl.get("exception_text") and any(k in str(ch.get("text", "")) for k in ("단,", "예외", "금지", "제외", "except", "unless")):
                    _add_edge(
                        {
                            "src": cl_id,
                            "dst": ch_id,
                            "relation": "has_exception",
                            "weight": edge_specs["has_exception"]["default_weight"],
                            "origin": "structural",
                            "metadata": {"exception_excerpt": str(cl.get("exception_text", ""))[:100]},
                        }
                    )

    # Link sibling clauses within same document that carry exception cues
    for _s_doc, cl_items in clauses_by_source.items():
        if len(cl_items) >= 2:
            for c_a, c_b in zip(cl_items, cl_items[1:]):
                if c_b.get("exception_text") and c_a["node_id"] != c_b["node_id"]:
                    _add_edge(
                        {
                            "src": c_a["node_id"],
                            "dst": c_b["node_id"],
                            "relation": "has_exception",
                            "weight": edge_specs["has_exception"]["default_weight"] * 0.9,
                            "origin": "structural",
                            "metadata": {"reason": "sibling_clause_exception"},
                        }
                    )

    # Enforce per-node degree cap for `related_to` edges (prevents BFS hairball explosion)
    related_candidates.sort(key=lambda e: e["weight"], reverse=True)
    rel_deg: dict[str, int] = {}
    seen_rel_pairs: set[tuple[str, str]] = set()
    for rc in related_candidates:
        s_id, d_id = rc["src"], rc["dst"]
        pair_key = (min(s_id, d_id), max(s_id, d_id))
        if pair_key in seen_rel_pairs:
            continue
        if rel_deg.get(s_id, 0) >= eff_max_related or rel_deg.get(d_id, 0) >= eff_max_related:
            continue
        if _add_edge(rc):
            seen_rel_pairs.add(pair_key)
            rel_deg[s_id] = rel_deg.get(s_id, 0) + 1
            rel_deg[d_id] = rel_deg.get(d_id, 0) + 1

    # 5. Generate `supersedes` edges strictly within same 4-tuple (entity_scope, metric_concept, measure_type, as_of)
    supersedes_count = 0
    superseded_ids: set[str] = set()
    winner_by_loser: dict[str, tuple[dict[str, Any], str]] = {}
    losers_by_winner: dict[str, list[dict[str, Any]]] = {}

    for (e_scope, m_concept, m_type, as_of), group in a_fact_nodes_by_group.items():
        if len(group) < 2:
            continue
        ranked = sorted(group, key=_authority_score, reverse=True)
        winner = ranked[0]
        w_rank = _authority_score(winner)
        for loser in ranked[1:]:
            l_rank = _authority_score(loser)
            if w_rank[:5] > l_rank[:5]:
                reason = (
                    "confirmed_over_provisional"
                    if winner.get("status") == "confirmed" and loser.get("status") != "confirmed"
                    else "higher_authority_version"
                )
                ok = _add_edge(
                    {
                        "src": winner["node_id"],
                        "dst": loser["node_id"],
                        "relation": "supersedes",
                        "weight": 1.0,
                        "origin": "exp",
                        "metadata": {
                            "entity_scope": e_scope,
                            "metric_concept": m_concept,
                            "measure_type": m_type,
                            "as_of": as_of,
                            "reason": reason,
                        },
                    }
                )
                if ok:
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
        m_key = payload.get("metric_concept") or payload.get("key") or node.get("label", "")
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

    # 5c. Document quarantine with Provisional Rollup Cascade
    doc_fact_counts: dict[str, dict[str, int]] = {}
    doc_active_provisional_ids: dict[str, list[str]] = {}
    for fact in a_facts:
        s_doc = str(fact.get("source_doc", "")).strip()
        if not s_doc:
            continue
        counts = doc_fact_counts.setdefault(s_doc, {"active": 0, "active_provisional": 0, "superseded": 0})
        if fact["node_id"] in superseded_ids:
            counts["superseded"] += 1
        else:
            counts["active"] += 1
            if fact.get("status") == "provisional":
                counts["active_provisional"] += 1
                doc_active_provisional_ids.setdefault(s_doc, []).append(fact["node_id"])

    quarantined_docs_detail: dict[str, str] = {}
    for doc_name, cnt in sorted(doc_fact_counts.items()):
        if cnt["superseded"] >= 1 and cnt["active"] == 0:
            quarantined_docs_detail[doc_name] = "fully_superseded"
        elif cnt["superseded"] >= 1 and cnt["active"] > 0 and cnt["active_provisional"] == cnt["active"]:
            quarantined_docs_detail[doc_name] = "provisional_rollup_superseded"
            for child_id in doc_active_provisional_ids.get(doc_name, []):
                c_node = store.get_node(child_id)
                if c_node is None:
                    continue
                c_payload = dict(c_node.get("payload") or {})
                c_payload["rollup_stale"] = True
                caveat_str = (
                    f"⚠️ [Pitfall] 동일 잠정 문서({doc_name})의 상위 합계 지표가 확정본에 의해 배제됨 "
                    "(provisional_rollup_superseded — 세부 항목 키는 보존하되 문서 격리)"
                )
                c_payload["caveat"] = caveat_str
                c_node["payload"] = c_payload
                store.upsert_node(c_node)
                data_caveats.append(
                    {
                        "node_id": child_id,
                        "source_doc": doc_name,
                        "severity": "pitfall",
                        "caveat": caveat_str,
                    }
                )

    superseded_source_docs = sorted(quarantined_docs_detail.keys())

    # 6. Optional / Incomplete Golden Set reinforcement (Secondary — NEVER point to superseded nodes!)
    golden_edges = 0
    if golden_set:
        all_nodes = store.list_nodes()
        for raw_entry in golden_set:
            entry = coerce_golden_entry(raw_entry)
            q_text = entry["question"]
            if not q_text and not entry["source_paths"] and not entry["recommended_answer"]:
                continue

            g_tokens = _informative_tokens(
                f"{q_text} {entry['recommended_answer']} {' '.join(entry['keywords'])}",
                extra_stop,
            )
            matched_concepts = [
                n["node_id"]
                for n in all_nodes
                if n["kind"] == "concept"
                and (_informative_tokens(n["label"], extra_stop) & g_tokens)
            ]
            matched_docs = [
                n["node_id"]
                for n in all_nodes
                if n["kind"] in ("a_fact", "a_table", "b_chunk", "clause")
                and n["node_id"] not in superseded_ids
                and n.get("source_doc", "") not in quarantined_docs_detail
                and (
                    any(sp in n.get("source_doc", "") or n.get("source_doc", "") in sp for sp in entry["source_paths"])
                    or len(_informative_tokens(n.get("exp", ""), extra_stop) & g_tokens) >= 2
                )
            ]

            for cid in matched_concepts:
                for did in matched_docs:
                    if _add_edge(
                        {
                            "src": cid,
                            "dst": did,
                            "relation": "golden_hint",
                            "weight": edge_specs["golden_hint"]["default_weight"],
                            "origin": "golden_set",
                            "metadata": {"golden_id": entry["id"], "question": q_text[:80]},
                        }
                    ):
                        golden_edges += 1

    # 6b. Insert validated induced edges (origin='induced', evidence_span verified!)
    induced_causal_added = 0
    for ice in induced_data.get("induced_causal_edges") or []:
        eff_cid = ensure_concept(str(ice.get("effect", "")))
        cau_cid = ensure_concept(str(ice.get("cause", "")))
        if eff_cid and cau_cid and eff_cid != cau_cid:
            if _add_edge(
                {
                    "src": eff_cid,
                    "dst": cau_cid,
                    "relation": "caused_by",
                    "weight": float(ice.get("weight", edge_specs["caused_by"]["default_weight"])),
                    "origin": "induced",
                    "metadata": dict(ice.get("metadata") or {}),
                }
            ):
                induced_causal_added += 1

    induced_part_of_added = 0
    for ipo in induced_data.get("induced_part_of_edges") or []:
        src_nid = str(ipo.get("src_node_id", ""))
        dst_label = str(ipo.get("dst_concept", ""))
        if not src_nid or src_nid not in node_kinds:
            continue
        dst_cid = ensure_concept(dst_label)
        if dst_cid and src_nid != dst_cid:
            if _add_edge(
                {
                    "src": src_nid,
                    "dst": dst_cid,
                    "relation": "part_of",
                    "weight": float(ipo.get("weight", edge_specs["part_of"]["default_weight"])),
                    "origin": "induced",
                    "metadata": dict(ipo.get("metadata") or {}),
                }
            ):
                induced_part_of_added += 1

    induced_qual_added = 0
    for iqe in induced_data.get("induced_qualitative_edges") or []:
        s_nid = str(iqe.get("src_node_id") or "")
        if not s_nid or s_nid not in node_kinds:
            continue
        d_nid = str(iqe.get("dst_node_id") or "")
        if not d_nid and iqe.get("dst_concept"):
            d_nid = ensure_concept(str(iqe["dst_concept"])) or ""
        rel = str(iqe.get("relation") or "applies_to")
        if d_nid and d_nid in node_kinds and s_nid != d_nid and rel in edge_specs:
            if _add_edge(
                {
                    "src": s_nid,
                    "dst": d_nid,
                    "relation": rel,
                    "weight": float(iqe.get("weight", edge_specs[rel]["default_weight"])),
                    "origin": "induced",
                    "metadata": dict(iqe.get("metadata") or {}),
                }
            ):
                induced_qual_added += 1

    # 7. Persist KeyClusters & index entity vectors (concept_cluster, a_fact, a_table, clause)
    effective_pb = dict(playbook_config or {})
    merged_aliases_out: dict[str, list[str]] = {}
    for canon, al_list in (effective_pb.get("aliases") or {}).items():
        if isinstance(al_list, list):
            merged_aliases_out[str(canon)] = [str(a) for a in al_list]
    for canon, al_list in (induced_data.get("induced_aliases") or {}).items():
        bucket = merged_aliases_out.setdefault(str(canon), [])
        for a in al_list or []:
            if str(a) not in bucket:
                bucket.append(str(a))
    effective_pb["aliases"] = merged_aliases_out
    clusters = build_key_clusters(store, playbook_config=effective_pb, index_db=index_db)

    graph_stats = store.to_graph_dict()["stats"]
    return {
        "stats": graph_stats,
        "supersedes_edges": supersedes_count,
        "golden_hint_edges": golden_edges,
        "data_caveats": data_caveats,
        "superseded_source_docs": superseded_source_docs,
        "quarantined_docs_detail": quarantined_docs_detail,
        "schema_rejections": schema_rejections,
        "key_clusters_count": len(clusters),
        "clauses_count": len(clauses_list),
        "induced_summary": {
            "induced_aliases": induced_data.get("induced_aliases") or {},
            "induced_causal_edges_added": induced_causal_added,
            "induced_part_of_edges_added": induced_part_of_added,
            "induced_qualitative_edges_added": induced_qual_added,
            "rejected_induced_edges": induced_data.get("rejected_induced_edges") or [],
        },
    }
