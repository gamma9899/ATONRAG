"""doc_normalize_tool — cache-first document normalization."""
from doc_normalize_tool.normalize import normalize_file
from doc_normalize_tool.block_store import BlockStore

__all__ = ["normalize_file", "BlockStore"]
