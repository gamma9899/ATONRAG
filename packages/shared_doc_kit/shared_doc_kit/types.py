"""Common types and path/hash utilities for SIGA-RAG."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any


def sha1_16(data: bytes) -> str:
    """Return first 16 hex chars of SHA-1 digest — content-based cache key."""
    return hashlib.sha1(data).hexdigest()[:16]


def sha1_16_file(path: str | Path) -> str:
    """SHA-1 (16-char) of file contents."""
    return sha1_16(Path(path).read_bytes())


def safe_rel_path(full: str | Path, base: str | Path) -> str:
    """Return a relative POSIX path string from *base* to *full*."""
    return str(Path(full).relative_to(base))


def ensure_dir(path: str | Path) -> Path:
    """Create directory (and parents) if needed, return Path."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


# Generic JSON-friendly dict type
JsonDict = dict[str, Any]
