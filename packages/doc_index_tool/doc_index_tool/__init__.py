"""doc_index_tool — SQLite-based document index for L2 search.

Provides:
    - Term/alias indexing for L1↔L2 bridging
    - Prose chunk storage for L2 retrieval
    - BM25-style keyword search (no embedding dependency)
"""

from doc_index_tool.index_db import IndexDB

__all__ = ["IndexDB"]
