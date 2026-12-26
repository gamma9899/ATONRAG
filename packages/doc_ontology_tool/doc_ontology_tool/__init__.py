"""Search-oriented lightweight ontology package for SIGA-RAG / ATON-RAG v3."""

from doc_ontology_tool.builder import build_ontology_graph, decompose_fact_dimensions
from doc_ontology_tool.expander import expand_keywords_and_traverse
from doc_ontology_tool.graph_store import OntologyStore
from doc_ontology_tool.inductor import induce_ontology_from_corpus, verify_evidence_span
from doc_ontology_tool.matcher import KeyCluster, build_key_clusters, match_query_to_clusters
from doc_ontology_tool.quality_gate import run_ingest_kg_quality_gate
from doc_ontology_tool.rules import EDGE_RULE_SPECS, is_valid_concept_label, validate_edge
from doc_ontology_tool.schema import (
    EdgeOrigin,
    EdgeRelation,
    FactDimensions,
    GoldenEntry,
    NetworkTrace,
    NodeKind,
    OntologyEdge,
    OntologyNode,
    coerce_golden_entry,
)

__all__ = [
    "EDGE_RULE_SPECS",
    "EdgeOrigin",
    "EdgeRelation",
    "FactDimensions",
    "GoldenEntry",
    "KeyCluster",
    "NetworkTrace",
    "NodeKind",
    "OntologyEdge",
    "OntologyNode",
    "OntologyStore",
    "build_key_clusters",
    "build_ontology_graph",
    "coerce_golden_entry",
    "decompose_fact_dimensions",
    "expand_keywords_and_traverse",
    "induce_ontology_from_corpus",
    "is_valid_concept_label",
    "match_query_to_clusters",
    "run_ingest_kg_quality_gate",
    "validate_edge",
    "verify_evidence_span",
]
