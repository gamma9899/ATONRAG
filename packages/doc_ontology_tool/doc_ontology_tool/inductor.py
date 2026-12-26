"""Zero-YAML / Zero-Golden Automatic Ontology Inductor (P1-W4).

Automatically induces from raw corpus records alone:
  1. Cross-language / synonym key aliases via exact dual-point numeric co-occurrence
     `(as_of, canonical_unit, numeric_value, prev_numeric_value)` (plus optional
     non-hash semantic embedder cosine >= 0.78).
  2. Document-grounded causal triples (`caused_by`, `origin='induced'`) with mandatory
     exact substring `evidence_span` verification (`verify_evidence_span`).
  3. Additive rollup `part_of` hierarchy candidates (`sum(children) ≈ parent <= 1%`).

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import itertools
import logging
import re
from typing import Any

from doc_index_tool.embedder import cosine_similarity

from doc_ontology_tool.rules import is_valid_concept_label

logger = logging.getLogger(__name__)

# Generic domain-agnostic bilingual concept dictionary (NO tenant names/plants!)
_GENERIC_BILINGUAL_CONCEPTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("수익성", ("수익성", "마진", "profitability", "margin", "opm")),
    ("매출액", ("매출액", "매출", "총매출", "revenue", "sales")),
    ("영업이익", ("영업이익", "operating profit", "ebit")),
    ("당기순이익", ("당기순이익", "순이익", "net income", "net profit")),
    ("원가", ("제조원가", "원재료", "원가", "비용", "cost", "raw material")),
    ("단가", ("단가", "가격", "price")),
    ("수율", ("수율", "yield")),
    ("불량률", ("불량률", "defect rate", "defect", "scrap")),
    ("출하량", ("출하량", "판매량", "출하", "shipment", "volume")),
    ("수주", ("수주", "계약", "order", "contract")),
    ("재무성과", ("재무성과", "실적", "financial performance", "results")),
)

_CAUSAL_PATTERNS_EN = (
    re.compile(r"([A-Za-z0-9 %+\-]{3,60}?)\s+(?:was|were|is|are)?\s*(?:caused by|due to|driven by|triggered by|attributed to)\s+([^\n.;]{3,140})", re.IGNORECASE),
    re.compile(r"([A-Za-z0-9 %+\-]{3,60}?)\s+(?:because of|as a result of)\s+([^\n.;]{3,140})", re.IGNORECASE),
)
_CAUSAL_PATTERNS_KO = (
    re.compile(r"([^.\n;]{3,80}?(?:상승|급등|하락|저하|악화|증가|감소|지연|부족|차질|확대|축소))(?:으로|로)\s*(?:인해|인한|비롯)?[^.\n;]{0,20}([^.\n;]{3,80})"),
    re.compile(r"([^.\n;]{3,80}?)(?:때문|영향으로|요인으로)\s*([^.\n;]{3,80})"),
)
_EFFECT_HINT_TOKENS = (
    "수익성",
    "영업이익",
    "매출액",
    "매출",
    "마진",
    "순이익",
    "실적",
    "profitability",
    "margin",
    "operating profit",
    "revenue",
    "net income",
    "decline",
    "drop",
    "surge",
    "growth",
    "악화",
    "감소",
    "하락",
    "성장",
    "확대",
)


def _normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


def _has_hangul(text: str) -> bool:
    return any("\uac00" <= ch <= "\ud7af" for ch in text)


def verify_evidence_span(quote: str, source_text: str) -> bool:
    """Strictly verify that `quote` occurs verbatim (modulo whitespace) in `source_text`."""
    q_norm = _normalize_ws(quote)
    s_norm = _normalize_ws(source_text)
    if len(q_norm) < 4 or not s_norm:
        return False
    return q_norm in s_norm


def _choose_canonical_label(labels: list[str]) -> str:
    """Prefer clean Hangul labels when pairing Korean/English equivalents, then shorter labels."""
    valid = [lbl for lbl in dict.fromkeys(s.strip() for s in labels if s and s.strip()) if is_valid_concept_label(lbl)]
    if not valid:
        return ""
    valid.sort(key=lambda s: (0 if _has_hangul(s) else 1, len(s), s.lower()))
    return valid[0]


def _induce_cross_lang_aliases(
    a_facts: list[dict[str, Any]],
    *,
    embedder: Any = None,
    semantic_threshold: float = 0.78,
) -> dict[str, list[str]]:
    """Induce synonym & cross-language aliases via exact dual-point numeric co-occurrence."""
    by_sig: dict[tuple[str, str, float, float], list[str]] = {}
    by_unit_period: dict[tuple[str, str], list[str]] = {}

    for f in a_facts:
        key = str(f.get("key", "") or "").strip()
        if not key or not is_valid_concept_label(key):
            continue
        if "inline_metric" in (f.get("tags") or []):
            continue
        as_of = str(f.get("as_of", "") or "").strip()
        c_unit = str(f.get("canonical_unit") or f.get("unit") or "").strip()
        num_v = f.get("canonical_numeric_value", f.get("numeric_value"))
        prev_v = f.get("prev_numeric_value")
        if not as_of or not c_unit or not isinstance(num_v, (int, float)):
            continue
        by_unit_period.setdefault((as_of, c_unit), []).append(key)
        if isinstance(prev_v, (int, float)):
            sig = (as_of, c_unit, round(float(num_v), 4), round(float(prev_v), 4))
            bucket = by_sig.setdefault(sig, [])
            if key not in bucket:
                bucket.append(key)

    induced: dict[str, list[str]] = {}

    def _merge(canon: str, alias: str) -> None:
        if not canon or not alias or canon.lower() == alias.lower():
            return
        lst = induced.setdefault(canon, [])
        if alias not in lst and alias.lower() not in {x.lower() for x in lst}:
            lst.append(alias)

    for keys in by_sig.values():
        if len(keys) < 2:
            continue
        canon = _choose_canonical_label(keys)
        if not canon:
            continue
        for k in keys:
            _merge(canon, k)

    # Optional semantic embedder clustering (ONLY when non-hash embedder is supplied)
    if embedder is not None and "hash" not in str(getattr(embedder, "embedder_id", "hash")).lower():
        for keys in by_unit_period.values():
            uniq = list(dict.fromkeys(k for k in keys if is_valid_concept_label(k)))
            if len(uniq) < 2:
                continue
            try:
                vecs = embedder.embed_batch(uniq)
            except Exception as e:
                logger.debug("Semantic alias induction skipped: %s", e)
                continue
            for i in range(len(uniq)):
                for j in range(i + 1, len(uniq)):
                    sim = cosine_similarity(vecs[i], vecs[j])
                    if sim >= semantic_threshold:
                        canon = _choose_canonical_label([uniq[i], uniq[j]])
                        other = uniq[j] if canon == uniq[i] else uniq[i]
                        _merge(canon, other)

    return induced


def _detect_concept_mentions(
    text: str,
    known_concepts: list[str],
    alias_to_canon: dict[str, str],
) -> list[str]:
    low = text.lower()
    found: list[str] = []

    def _add(label: str) -> None:
        canon = alias_to_canon.get(label.lower(), label)
        if is_valid_concept_label(canon) and canon not in found:
            found.append(canon)

    # Match corpus concepts / keys first (longest first avoids partial overshadowing)
    for kc in sorted(known_concepts, key=len, reverse=True):
        if len(kc) >= 2 and kc.lower() in low:
            _add(kc)

    # Match generic bilingual concepts
    for canon, terms in _GENERIC_BILINGUAL_CONCEPTS:
        if any(t.lower() in low for t in terms):
            _add(canon)

    return found


def _extract_causal_edges(
    b_chunks: list[dict[str, Any]],
    known_concepts: list[str],
    alias_to_canon: dict[str, str],
    *,
    normalized_docs: dict[str, str] | None = None,
    llm_client: Any = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract document-grounded `caused_by` edges verified via verify_evidence_span()."""
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()

    def _try_add(
        effect: str,
        cause: str,
        source_doc: str,
        loc: str,
        quote: str,
        source_text: str,
        method: str,
    ) -> None:
        eff_c = alias_to_canon.get(effect.lower().strip(), effect.strip())
        cau_c = alias_to_canon.get(cause.lower().strip(), cause.strip())
        if not eff_c or not cau_c or eff_c.lower() == cau_c.lower():
            return
        if not is_valid_concept_label(eff_c) or not is_valid_concept_label(cau_c):
            return
        if not verify_evidence_span(quote, source_text):
            rejected.append(
                {
                    "effect": eff_c,
                    "cause": cau_c,
                    "source_doc": source_doc,
                    "quote": quote,
                    "reason": "evidence_span_unverified",
                }
            )
            return
        pk = (eff_c.lower(), cau_c.lower())
        if pk in seen_pairs:
            return
        seen_pairs.add(pk)
        accepted.append(
            {
                "effect": eff_c,
                "cause": cau_c,
                "relation": "caused_by",
                "origin": "induced",
                "weight": 0.85,
                "metadata": {
                    "method": method,
                    "evidence_span": {
                        "source_doc": source_doc,
                        "loc": loc,
                        "quote": quote.strip()[:240],
                    },
                },
            }
        )

    for ch in b_chunks:
        text = str(ch.get("text", "") or "").strip()
        if not text:
            continue
        s_doc = str(ch.get("source_doc", "") or "")
        loc = str(ch.get("loc", "") or "body")
        doc_blob = (normalized_docs or {}).get(s_doc, text)

        # Split into sentences/clauses
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) >= 8]
        for sent in sentences:
            s_low = sent.lower()
            has_causal_cue = any(
                cue in s_low
                for cue in (
                    "caused by",
                    "due to",
                    "driven by",
                    "because of",
                    "상승으로",
                    "급등으로",
                    "저하로",
                    "하락으로",
                    "악화로",
                    "지연으로",
                    "영향으로",
                    "때문",
                    "인해",
                )
            )
            if not has_causal_cue:
                continue

            # EN explicit cause patterns
            matched_rule = False
            for pat in _CAUSAL_PATTERNS_EN:
                for m in pat.finditer(sent):
                    eff_mentions = _detect_concept_mentions(m.group(1), known_concepts, alias_to_canon)
                    cau_mentions = _detect_concept_mentions(m.group(2), known_concepts, alias_to_canon)
                    for eff_c in eff_mentions:
                        for cau_c in cau_mentions:
                            _try_add(eff_c, cau_c, s_doc, loc, m.group(0), doc_blob, "pattern_en")
                            matched_rule = True

            # KO explicit cause patterns
            for pat in _CAUSAL_PATTERNS_KO:
                for m in pat.finditer(sent):
                    g1, g2 = m.group(1), m.group(2)
                    g1_c = _detect_concept_mentions(g1, known_concepts, alias_to_canon)
                    g2_c = _detect_concept_mentions(g2, known_concepts, alias_to_canon)
                    # Determine direction: whichever clause holds effect hint tokens is effect
                    g2_is_effect = any(h in g2.lower() for h in _EFFECT_HINT_TOKENS)
                    g1_is_effect = any(h in g1.lower() for h in _EFFECT_HINT_TOKENS)
                    if g2_is_effect and not g1_is_effect:
                        eff_list, cau_list = g2_c, g1_c
                    elif g1_is_effect and not g2_is_effect:
                        eff_list, cau_list = g1_c, g2_c
                    else:
                        eff_list, cau_list = g2_c, g1_c
                    for eff_c in eff_list:
                        for cau_c in cau_list:
                            _try_add(eff_c, cau_c, s_doc, loc, m.group(0), doc_blob, "pattern_ko")
                            matched_rule = True

            # Sentence-level co-occurrence fallback when causal cue is present
            if not matched_rule:
                all_mentions = _detect_concept_mentions(sent, known_concepts, alias_to_canon)
                eff_candidates = [
                    m for m in all_mentions if any(h in m.lower() for h in ("수익성", "영업이익", "매출액", "매출", "마진", "profitability", "margin", "revenue"))
                ]
                cau_candidates = [m for m in all_mentions if m not in eff_candidates]
                for eff_c in eff_candidates:
                    for cau_c in cau_candidates:
                        _try_add(eff_c, cau_c, s_doc, loc, sent, doc_blob, "cue_cooccurrence")

        # Optional LLM extraction — ALWAYS gated by verify_evidence_span()
        if llm_client is not None:
            try:
                messages = [
                    {
                        "role": "system",
                        "content": (
                            "Extract causal triples from the text as JSON list of objects: "
                            '[{"effect": "...", "cause": "...", "quote": "<exact substring from text>"}].'
                        ),
                    },
                    {"role": "user", "content": text[:1500]},
                ]
                raw = llm_client.chat_json(messages, max_tokens=300)
                items = raw if isinstance(raw, list) else (raw.get("triples", []) if isinstance(raw, dict) else [])
                for item in items:
                    if isinstance(item, dict):
                        _try_add(
                            str(item.get("effect", "")),
                            str(item.get("cause", "")),
                            s_doc,
                            loc,
                            str(item.get("quote", "")),
                            doc_blob,
                            "llm_verified",
                        )
            except Exception as e:
                logger.debug("LLM causal induction skipped: %s", e)

    return accepted, rejected


def _induce_additive_part_of(
    a_facts: list[dict[str, Any]],
    *,
    tolerance: float = 0.01,
) -> list[dict[str, Any]]:
    """Detect additive rollup relationships within same (source_doc, as_of, canonical_unit)."""
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for f in a_facts:
        s_doc = str(f.get("source_doc", "") or "").strip()
        as_of = str(f.get("as_of", "") or "").strip()
        c_unit = str(f.get("canonical_unit") or f.get("unit") or "").strip()
        num_v = f.get("canonical_numeric_value", f.get("numeric_value"))
        if not s_doc or not c_unit or not isinstance(num_v, (int, float)) or float(num_v) <= 0:
            continue
        if "inline_metric" in (f.get("tags") or []):
            continue
        groups.setdefault((s_doc, as_of, c_unit), []).append(f)

    edges: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()
    for (s_doc, as_of, c_unit), items in groups.items():
        if len(items) < 3 or len(items) > 12:
            continue
        ordered = sorted(items, key=lambda x: float(x.get("canonical_numeric_value", x["numeric_value"])), reverse=True)
        for p_idx, parent in enumerate(ordered):
            p_val = float(parent.get("canonical_numeric_value", parent["numeric_value"]))
            p_key = str(parent.get("key", "")).strip()
            p_nid = str(parent.get("node_id", ""))
            if not p_key or not p_nid:
                continue
            children_pool = [c for c_idx, c in enumerate(ordered) if c_idx != p_idx and float(c.get("canonical_numeric_value", c["numeric_value"])) < p_val]
            if len(children_pool) < 2:
                continue
            found_combo = False
            for r in range(2, min(5, len(children_pool) + 1)):
                for combo in itertools.combinations(children_pool, r):
                    total = sum(float(c.get("canonical_numeric_value", c["numeric_value"])) for c in combo)
                    if abs(total - p_val) <= max(1e-6, p_val * tolerance):
                        for ch in combo:
                            c_nid = str(ch.get("node_id", ""))
                            pk = (c_nid, p_key.lower())
                            if pk in seen_pairs:
                                continue
                            seen_pairs.add(pk)
                            edges.append(
                                {
                                    "src_node_id": c_nid,
                                    "src_key": str(ch.get("key", "")),
                                    "dst_concept": p_key,
                                    "relation": "part_of",
                                    "origin": "induced",
                                    "weight": 0.80,
                                    "metadata": {
                                        "reason": "additive_rollup",
                                        "source_doc": s_doc,
                                        "as_of": as_of,
                                        "unit": c_unit,
                                        "parent_value": p_val,
                                        "sum_children": round(total, 4),
                                    },
                                }
                            )
                        found_combo = True
                        break
                if found_combo:
                    break
    return edges


def _induce_qualitative_relations(
    b_chunks: list[dict[str, Any]],
    qualitative_clauses: list[dict[str, Any]] | None = None,
    *,
    normalized_docs: dict[str, str] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Domain-agnostic induction connecting clauses/concepts to exception/target concepts with verbatim evidence check."""
    clauses = list(qualitative_clauses or [])
    if not clauses:
        return [], []
    norm_docs = normalized_docs or {}
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()

    role_cues = (
        re.compile(r"([가-힣A-Za-z0-9]{2,14}(?:팀|센터|부서|본부|위원회|담당자|책임자|SOC|CISO|Team|Center|Officer))"),
    )
    for cl in clauses:
        cl_id = str(cl.get("node_id") or "")
        s_doc = str(cl.get("source_doc") or "")
        ob_txt = str(cl.get("obligation_text") or "")
        ex_txt = str(cl.get("exception_text") or "")
        blob = f"{ob_txt} {ex_txt}".strip()
        if not cl_id or not blob:
            continue
        source_text = norm_docs.get(s_doc, "") or " ".join(
            str(ch.get("text", "")) for ch in b_chunks if ch.get("source_doc") == s_doc
        ) or blob
        for pat in role_cues:
            for m in pat.finditer(blob):
                actor = m.group(1).strip()
                if not is_valid_concept_label(actor):
                    continue
                quote = m.group(0)
                if not verify_evidence_span(quote, source_text):
                    rejected.append(
                        {"src": cl_id, "dst_concept": actor, "relation": "applies_to", "reason": "evidence_span_not_found"}
                    )
                    continue
                key = (cl_id, actor.lower(), "applies_to")
                if key in seen:
                    continue
                seen.add(key)
                accepted.append(
                    {
                        "src_node_id": cl_id,
                        "dst_concept": actor,
                        "relation": "applies_to",
                        "origin": "induced",
                        "weight": 0.82,
                        "metadata": {
                            "evidence_span": {"source_doc": s_doc, "loc": cl.get("loc", ""), "quote": quote},
                            "reason": "qualitative_actor_extraction",
                        },
                    }
                )
    return accepted, rejected


def induce_ontology_from_corpus(
    a_facts: list[dict[str, Any]],
    a_tables: list[dict[str, Any]],
    b_chunks: list[dict[str, Any]],
    *,
    normalized_docs: dict[str, str] | None = None,
    embedder: Any = None,
    llm_client: Any = None,
    qualitative_clauses: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run all Zero-YAML/Zero-Golden induction passes (aliases, causal, additive part_of, qualitative actor/clause)."""
    induced_aliases = _induce_cross_lang_aliases(a_facts, embedder=embedder)

    alias_to_canon: dict[str, str] = {}
    for canon, al_list in induced_aliases.items():
        alias_to_canon[canon.lower()] = canon
        for a in al_list:
            alias_to_canon[a.lower()] = canon

    known_concepts: list[str] = list(induced_aliases.keys())
    for f in a_facts:
        fk = str(f.get("key", "") or "").strip()
        if fk and is_valid_concept_label(fk) and fk not in known_concepts:
            known_concepts.append(fk)

    causal_edges, rejected_induced = _extract_causal_edges(
        b_chunks,
        known_concepts,
        alias_to_canon,
        normalized_docs=normalized_docs,
        llm_client=llm_client,
    )
    part_of_edges = _induce_additive_part_of(a_facts)
    qual_edges, qual_rejected = _induce_qualitative_relations(
        b_chunks,
        qualitative_clauses=qualitative_clauses,
        normalized_docs=normalized_docs,
    )

    return {
        "induced_aliases": induced_aliases,
        "induced_causal_edges": causal_edges,
        "induced_part_of_edges": part_of_edges,
        "induced_qualitative_edges": qual_edges,
        "rejected_induced_edges": rejected_induced + qual_rejected,
    }
