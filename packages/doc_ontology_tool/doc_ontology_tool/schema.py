"""Schema contracts for search-oriented lightweight ontology graphs."""

from __future__ import annotations

from typing import Any, Literal, TypedDict

NodeKind = Literal["concept", "a_fact", "a_table", "b_chunk", "clause"]
EdgeRelation = Literal[
    "has_metric",
    "derived_from",
    "caused_by",
    "part_of",
    "related_to",
    "same_source_doc",
    "supersedes",
    "golden_hint",
    "defines_rule",
    "has_exception",
    "applies_to",
]
EdgeOrigin = Literal["exp", "golden_set", "structural", "playbook", "induced"]


class FactDimensions(TypedDict):
    entity_scope: str
    metric_concept: str
    measure_type: Literal["actual", "target", "guidance", "estimate", "budget"]
    as_of: str


class OntologyNode(TypedDict, total=False):
    node_id: str
    kind: NodeKind
    label: str
    source_doc: str
    loc: str
    exp: str
    status: str
    as_of: str
    payload: dict[str, Any]


class OntologyEdge(TypedDict, total=False):
    src: str
    dst: str
    relation: EdgeRelation
    weight: float
    origin: EdgeOrigin
    metadata: dict[str, Any]


class GoldenEntry(TypedDict, total=False):
    id: str
    question: str
    source_paths: list[str]
    recommended_answer: str
    keywords: list[str]


class NetworkTrace(TypedDict, total=False):
    query_keywords: list[str]
    derived_keywords: list[str]
    nodes: list[OntologyNode]
    edges: list[OntologyEdge]
    visited_hops: dict[str, int]


def coerce_golden_entry(raw: dict[str, Any] | None) -> GoldenEntry:
    """Safely coerce an incomplete/partial Golden Set entry without raising errors."""
    if not isinstance(raw, dict):
        return {
            "id": "",
            "question": "",
            "source_paths": [],
            "recommended_answer": "",
            "keywords": [],
        }

    raw_paths = raw.get("source_paths") or raw.get("paths") or []
    if isinstance(raw_paths, str):
        raw_paths = [raw_paths] if raw_paths.strip() else []
    elif not isinstance(raw_paths, list):
        raw_paths = []

    raw_kw = raw.get("keywords") or []
    if isinstance(raw_kw, str):
        raw_kw = [k.strip() for k in raw_kw.split(",") if k.strip()]
    elif not isinstance(raw_kw, list):
        raw_kw = []

    return {
        "id": str(raw.get("id") or ""),
        "question": str(raw.get("question") or "").strip(),
        "source_paths": [str(p).strip() for p in raw_paths if str(p).strip()],
        "recommended_answer": str(raw.get("recommended_answer") or raw.get("answer") or "").strip(),
        "keywords": [str(k).strip() for k in raw_kw if str(k).strip()],
    }
