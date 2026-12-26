"""Declarative Ontology Specification & Edge Validation Rules (SSOT).

Centralizes node/edge type contracts, relation weights, hop decay factors,
evidence-span requirements, and concept-label hygiene guards.
"""

from __future__ import annotations

import re
from typing import Any

EDGE_RULE_SPECS: dict[str, dict[str, Any]] = {
    "has_metric": {
        "allowed_src_kinds": frozenset({"concept"}),
        "allowed_dst_kinds": frozenset({"a_fact", "a_table"}),
        "directed": True,
        "default_weight": 0.90,
        "hop_decay": 0.90,
        "requires_evidence_span": False,
    },
    "derived_from": {
        "allowed_src_kinds": frozenset({"concept"}),
        "allowed_dst_kinds": frozenset({"concept"}),
        "directed": True,
        "default_weight": 0.85,
        "hop_decay": 0.85,
        "requires_evidence_span": False,
    },
    "caused_by": {
        "allowed_src_kinds": frozenset({"concept", "a_fact"}),
        "allowed_dst_kinds": frozenset({"concept", "a_fact"}),
        "directed": True,
        "default_weight": 0.85,
        "hop_decay": 0.85,
        "requires_evidence_span": False,
    },
    "part_of": {
        "allowed_src_kinds": frozenset({"concept", "a_fact", "clause"}),
        "allowed_dst_kinds": frozenset({"concept", "clause"}),
        "directed": True,
        "default_weight": 0.80,
        "hop_decay": 0.80,
        "requires_evidence_span": False,
    },
    "related_to": {
        "allowed_src_kinds": frozenset({"concept", "a_fact", "a_table", "b_chunk", "clause"}),
        "allowed_dst_kinds": frozenset({"concept", "a_fact", "a_table", "b_chunk", "clause"}),
        "directed": False,
        "default_weight": 0.35,
        "hop_decay": 0.30,
        "requires_evidence_span": False,
    },
    "same_source_doc": {
        "allowed_src_kinds": frozenset({"b_chunk", "a_fact", "a_table", "clause"}),
        "allowed_dst_kinds": frozenset({"b_chunk", "a_fact", "a_table", "clause"}),
        "directed": False,
        "default_weight": 0.60,
        "hop_decay": 0.55,
        "requires_evidence_span": False,
    },
    "supersedes": {
        "allowed_src_kinds": frozenset({"a_fact"}),
        "allowed_dst_kinds": frozenset({"a_fact"}),
        "directed": True,
        "default_weight": 1.0,
        "hop_decay": 0.0,
        "requires_evidence_span": False,
    },
    "golden_hint": {
        "allowed_src_kinds": frozenset({"concept"}),
        "allowed_dst_kinds": frozenset({"a_fact", "a_table", "b_chunk", "clause"}),
        "directed": True,
        "default_weight": 0.75,
        "hop_decay": 0.75,
        "requires_evidence_span": False,
    },
    "defines_rule": {
        "allowed_src_kinds": frozenset({"concept"}),
        "allowed_dst_kinds": frozenset({"clause"}),
        "directed": True,
        "default_weight": 0.90,
        "hop_decay": 0.88,
        "requires_evidence_span": False,
    },
    "has_exception": {
        "allowed_src_kinds": frozenset({"clause"}),
        "allowed_dst_kinds": frozenset({"clause", "b_chunk"}),
        "directed": True,
        "default_weight": 0.85,
        "hop_decay": 0.85,
        "requires_evidence_span": False,
    },
    "applies_to": {
        "allowed_src_kinds": frozenset({"clause"}),
        "allowed_dst_kinds": frozenset({"concept"}),
        "directed": True,
        "default_weight": 0.85,
        "hop_decay": 0.85,
        "requires_evidence_span": False,
    },
}

DEFAULT_ONTOLOGY_SCHEMA: dict[str, Any] = {
    "edge_weight_overrides": {},
    "hop_decay_overrides": {},
    "max_related_per_node": 8,
    "min_score_simple": 0.15,
    "min_score_multihop": 0.06,
    "custom_relation_rules": {},
}


def resolve_ontology_rules(ontology_rules: dict[str, Any] | None = None) -> dict[str, Any]:
    """Merge HarnessSpec.ontology_rules overrides cleanly onto EDGE_RULE_SPECS."""
    cfg = ontology_rules or {}
    w_overrides = {
        str(k): float(v)
        for k, v in (cfg.get("edge_weight_overrides") or {}).items()
        if isinstance(v, (int, float))
    }
    d_overrides = {
        str(k): float(v)
        for k, v in (cfg.get("hop_decay_overrides") or {}).items()
        if isinstance(v, (int, float))
    }
    edge_specs: dict[str, dict[str, Any]] = {}
    for rel, spec in EDGE_RULE_SPECS.items():
        merged = dict(spec)
        if rel in w_overrides:
            merged["default_weight"] = max(0.0, min(2.0, w_overrides[rel]))
        if rel in d_overrides:
            merged["hop_decay"] = max(0.0, min(1.0, d_overrides[rel]))
        edge_specs[rel] = merged
    for rel, raw_custom in (cfg.get("custom_relation_rules") or {}).items():
        if isinstance(raw_custom, dict) and rel not in edge_specs:
            edge_specs[str(rel)] = {
                "allowed_src_kinds": frozenset(raw_custom.get("allowed_src_kinds") or ("concept", "a_fact", "clause")),
                "allowed_dst_kinds": frozenset(raw_custom.get("allowed_dst_kinds") or ("concept", "a_fact", "clause", "b_chunk")),
                "directed": bool(raw_custom.get("directed", True)),
                "default_weight": float(raw_custom.get("default_weight", 0.7)),
                "hop_decay": float(raw_custom.get("hop_decay", 0.7)),
                "requires_evidence_span": bool(raw_custom.get("requires_evidence_span", False)),
            }
    return {
        "edge_specs": edge_specs,
        "edge_weight_overrides": w_overrides,
        "hop_decay_overrides": d_overrides,
        "max_related_per_node": max(1, int(cfg.get("max_related_per_node", 8) or 8)),
        "min_score_simple": float(cfg.get("min_score_simple", 0.15) or 0.15),
        "min_score_multihop": float(cfg.get("min_score_multihop", 0.06) or 0.06),
    }


_INVALID_CONCEPT_STOPWORDS = frozenset(
    {
        "에서",
        "으로",
        "로",
        "대비",
        "기준",
        "전분기",
        "전기",
        "당기",
        "전년",
        "약",
        "총",
        "to",
        "in",
        "of",
        "for",
        "at",
        "by",
        "from",
        "and",
        "the",
    }
)
_INVALID_CONCEPT_FRAGMENTS = (
    "경우",
    "완료해",
    "되었으며",
    "지연될",
    "상승으로",
    "비용으로",
    "감소하였다",
    "성장하였다",
    "급등하였다",
    "decline to",
)


def validate_edge(
    src_kind: str,
    dst_kind: str,
    edge: dict[str, Any],
    *,
    edge_specs: dict[str, dict[str, Any]] | None = None,
) -> tuple[bool, str | None]:
    """Validate an ontology edge against resolved EDGE_RULE_SPECS."""
    specs = edge_specs or EDGE_RULE_SPECS
    rel = str(edge.get("relation", "") or "")
    spec = specs.get(rel)
    if spec is None:
        return False, f"unknown_relation:{rel}"
    if src_kind not in spec["allowed_src_kinds"]:
        return False, f"invalid_src_kind:{rel}:{src_kind}"
    if dst_kind not in spec["allowed_dst_kinds"]:
        return False, f"invalid_dst_kind:{rel}:{dst_kind}"
    if spec.get("requires_evidence_span") or edge.get("origin") == "induced":
        meta = edge.get("metadata") or {}
        if rel in ("caused_by", "derived_from") and edge.get("origin") == "induced":
            span = meta.get("evidence_span") or {}
            if not span.get("source_doc") or not span.get("quote"):
                return False, f"missing_evidence_span:{rel}"
    return True, None


def is_valid_concept_label(label: str) -> bool:
    """Guard against noisy/truncated strings entering the concept taxonomy."""
    clean = re.sub(r"\s+", " ", str(label or "")).strip()
    if len(clean) < 2 or len(clean) > 32:
        return False
    if "(" in clean or ")" in clean:
        return False
    if re.fullmatch(r"[\d.,\-+/%]+", clean):
        return False
    low = clean.lower()
    if low in _INVALID_CONCEPT_STOPWORDS:
        return False
    if any(frag in low for frag in _INVALID_CONCEPT_FRAGMENTS):
        return False
    return True
