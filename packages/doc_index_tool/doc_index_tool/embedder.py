"""Pluggable semantic embedders, tokenizer, and cosine similarity utilities (P1-W1).

Provides zero-dependency LocalHashEmbedder by default, plus OpenAICompatibleEmbedder
(stdlib urllib) and lazy-loaded FastEmbedLocalEmbedder (CPU ONNX).
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import os
import re
import urllib.error
import urllib.request
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)

_JOSA_SUFFIXES = (
    "에서는",
    "에서도",
    "으로",
    "에서",
    "까지",
    "부터",
    "에게",
    "한테",
    "은",
    "는",
    "이",
    "가",
    "을",
    "를",
    "의",
    "에",
    "로",
    "과",
    "와",
    "도",
    "만",
    "며",
)


def tokenize_text(text: str) -> list[str]:
    """Tokenize Korean/Latin text, strip common Korean particles, keep meaningful tokens."""
    if not text:
        return []
    text = text.lower()
    tokens = re.findall(r"[a-z0-9\uac00-\ud7af]+", text)
    filtered = [t for t in tokens if len(t) > 1 or (len(t) == 1 and ord(t) >= 0xAC00)]

    expanded: list[str] = []
    for t in filtered:
        expanded.append(t)
        if any(0xAC00 <= ord(c) <= 0xD7AF for c in t):
            for suffix in _JOSA_SUFFIXES:
                if t.endswith(suffix) and len(t) > len(suffix):
                    stem = t[: -len(suffix)]
                    if stem and stem not in expanded:
                        expanded.append(stem)
                    break

    return expanded


def cosine_similarity(v1: list[float], v2: list[float]) -> float:
    """Compute cosine similarity between two equal-length float vectors."""
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = math.sqrt(sum(a * a for a in v1))
    n2 = math.sqrt(sum(b * b for b in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


@runtime_checkable
class BaseEmbedder(Protocol):
    """Protocol for pluggable text embedding backends."""

    embedder_id: str
    dim: int

    def embed(self, text: str) -> list[float]: ...

    def embed_batch(self, texts: list[str]) -> list[list[float]]: ...


class LocalHashEmbedder:
    """Zero-dependency deterministic 128-dim signed-hash embedding for Korean/Latin text."""

    DIM = 128
    embedder_id = "local_hash_128"
    dim = 128

    @classmethod
    def embed(cls, text: str) -> list[float]:
        tokens = tokenize_text(text)
        if not tokens:
            return [0.0] * cls.DIM

        vec = [0.0] * cls.DIM
        features: list[tuple[str, float]] = [(t, 1.0) for t in tokens]
        for t in tokens:
            if len(t) >= 2:
                for i in range(len(t) - 1):
                    features.append((f"bg:{t[i : i + 2]}", 0.5))

        for feat, weight in features:
            digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
            idx = int.from_bytes(digest[:4], "little") % cls.DIM
            sign = 1.0 if (digest[4] & 1) == 0 else -1.0
            vec[idx] += sign * weight

        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [round(v / norm, 6) for v in vec]
        return vec

    @classmethod
    def embed_batch(cls, texts: list[str]) -> list[list[float]]:
        return [cls.embed(t) for t in texts]


class OpenAICompatibleEmbedder:
    """HTTP embeddings client for OpenAI-compatible `/embeddings` endpoints (stdlib only)."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        dim: int = 0,
        timeout: float = 30.0,
    ) -> None:
        self.base_url = (
            base_url
            or os.environ.get("DIA_EMBEDDING_BASE_URL")
            or os.environ.get("LLM_BASE_URL")
            or "http://localhost:11434/v1"
        ).rstrip("/")
        self.api_key = (
            api_key
            or os.environ.get("DIA_EMBEDDING_API_KEY")
            or os.environ.get("LLM_API_KEY")
            or "unused"
        )
        self.model = model or os.environ.get("DIA_EMBEDDING_MODEL") or "text-embedding-3-small"
        self.embedder_id = f"openai_compat:{self.model}"
        self.dim = int(dim)
        self.timeout = float(timeout)

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        url = f"{self.base_url}/embeddings"
        payload = json.dumps({"model": self.model, "input": texts}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            raise RuntimeError(f"OpenAICompatibleEmbedder request failed ({url}): {e}") from e

        data = raw.get("data") or []
        data_sorted = sorted(data, key=lambda x: int(x.get("index", 0)))
        vectors = [[float(v) for v in item.get("embedding", [])] for item in data_sorted]
        if len(vectors) != len(texts):
            raise RuntimeError(
                f"OpenAICompatibleEmbedder returned {len(vectors)} vectors for {len(texts)} inputs"
            )
        if vectors and vectors[0]:
            self.dim = len(vectors[0])
        return vectors

    def embed(self, text: str) -> list[float]:
        res = self.embed_batch([text])
        return res[0] if res else []


class FastEmbedLocalEmbedder:
    """Optional CPU ONNX embedder via lazy-imported `fastembed`."""

    def __init__(self, model_name: str | None = None, **kwargs: Any) -> None:
        self.model_name = model_name or os.environ.get(
            "DIA_FASTEMBED_MODEL", "BAAI/bge-small-en-v1.5"
        )
        self.embedder_id = f"fastembed:{self.model_name}"
        try:
            from fastembed import TextEmbedding  # type: ignore[import-not-found]
        except ImportError as e:
            raise ImportError(
                "fastembed is not installed. Install optional dependency `fastembed` "
                "or use DIA_EMBEDDER=hash."
            ) from e
        self._model = TextEmbedding(model_name=self.model_name, **kwargs)
        self.dim = 0

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vecs = [[float(v) for v in arr] for arr in self._model.embed(texts)]
        if vecs and vecs[0]:
            self.dim = len(vecs[0])
        return vecs

    def embed(self, text: str) -> list[float]:
        res = self.embed_batch([text])
        return res[0] if res else []


def create_embedder(
    kind: str | None = None,
    *,
    strict: bool = False,
    **kwargs: Any,
) -> BaseEmbedder:
    """Factory creating configured embedder from `kind` or `DIA_EMBEDDER` env var."""
    selected = (kind or os.environ.get("DIA_EMBEDDER") or "hash").strip().lower()
    if selected in ("hash", "local", "local_hash", "local_hash_128", ""):
        return LocalHashEmbedder()
    if selected in ("openai", "openai_compat", "http"):
        return OpenAICompatibleEmbedder(**kwargs)
    if selected == "fastembed":
        try:
            return FastEmbedLocalEmbedder(**kwargs)
        except ImportError as e:
            if strict:
                raise
            logger.warning("%s — falling back to LocalHashEmbedder.", e)
            return LocalHashEmbedder()
    if strict:
        raise ValueError(f"Unknown embedder kind: {selected}")
    logger.warning("Unknown DIA_EMBEDDER='%s' — falling back to LocalHashEmbedder.", selected)
    return LocalHashEmbedder()
