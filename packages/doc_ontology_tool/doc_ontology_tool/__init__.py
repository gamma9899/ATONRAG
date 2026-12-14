"""Search-oriented lightweight ontology package for SIGA-RAG v2."""

from doc_ontology_tool.builder import build_ontology_graph
from doc_ontology_tool.expander import expand_keywords_and_traverse
from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.schema import (
    EdgeOrigin,
    EdgeRelation,
    GoldenEntry,
    NetworkTrace,
    NodeKind,
    OntologyEdge,
    OntologyNode,
    coerce_golden_entry,
)

__all__ = [
    "EdgeOrigin",
    "EdgeRelation",
    "GoldenEntry",
    "NetworkTrace",
    "NodeKind",
    "OntologyEdge",
    "OntologyNode",
    "OntologyStore",
    "build_ontology_graph",
    "coerce_golden_entry",
    "expand_keywords_and_traverse",
]
