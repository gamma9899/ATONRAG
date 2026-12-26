"""doc_index_tool — SQLite-based document & entity vector index for L2 search."""

from doc_index_tool.embedder import (
    BaseEmbedder,
    FastEmbedLocalEmbedder,
    LocalHashEmbedder,
    OpenAICompatibleEmbedder,
    cosine_similarity,
    create_embedder,
    tokenize_text,
)
from doc_index_tool.index_db import IndexDB
from doc_index_tool.vector_backend import (
    ExternalVectorSearchAdapter,
    HNSWVectorBackend,
    SQLiteLinearVectorBackend,
    VectorBackend,
)

__all__ = [
    "BaseEmbedder",
    "ExternalVectorSearchAdapter",
    "FastEmbedLocalEmbedder",
    "HNSWVectorBackend",
    "IndexDB",
    "LocalHashEmbedder",
    "OpenAICompatibleEmbedder",
    "SQLiteLinearVectorBackend",
    "VectorBackend",
    "cosine_similarity",
    "create_embedder",
    "tokenize_text",
]
