"""Pluggable Vector Search Backends for Enterprise Scale (P4-W6).

Provides:
  - VectorBackend Protocol
  - SQLiteLinearVectorBackend (default zero-dependency exact cosine scan)
  - HNSWVectorBackend (optional hnswlib ANN index with graceful linear fallback)
  - ExternalVectorSearchAdapter (contract/HTTP adapter for external vector stores)

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from typing import Any, Callable, Protocol, runtime_checkable

from doc_index_tool.embedder import cosine_similarity

logger = logging.getLogger(__name__)


@runtime_checkable
class VectorBackend(Protocol):
    """Protocol implemented by all vector retrieval backends."""

    backend_id: str

    def search(
        self,
        query_vec: list[float],
        items: list[tuple[dict[str, Any], list[float]]],
        *,
        limit: int = 10,
        min_score: float = 0.0,
        id_key: str = "entity_id",
        filter_fn: Callable[[dict[str, Any]], bool] | None = None,
    ) -> list[tuple[dict[str, Any], float]]:
        """Return top-k `(record, cosine_score)` pairs sorted descending."""
        ...


class SQLiteLinearVectorBackend:
    """Exact cosine-similarity linear scan backend (default for local SQLite indices)."""

    backend_id = "sqlite_linear"

    def search(
        self,
        query_vec: list[float],
        items: list[tuple[dict[str, Any], list[float]]],
        *,
        limit: int = 10,
        min_score: float = 0.0,
        id_key: str = "entity_id",
        filter_fn: Callable[[dict[str, Any]], bool] | None = None,
    ) -> list[tuple[dict[str, Any], float]]:
        if not query_vec or not items:
            return []
        scored: list[tuple[dict[str, Any], float]] = []
        for rec, vec in items:
            if filter_fn is not None and not filter_fn(rec):
                continue
            if not vec:
                continue
            sim = max(0.0, cosine_similarity(query_vec, vec))
            if sim < min_score or sim <= 0.0:
                continue
            scored.append((rec, sim))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[: max(1, int(limit))]


class HNSWVectorBackend:
    """Approximate nearest-neighbor backend backed by optional `hnswlib`.

    Falls back transparently to exact linear cosine search when `hnswlib`
    is not installed or when the filtered corpus is smaller than `min_hnsw_items`.
    """

    def __init__(
        self,
        *,
        space: str = "cosine",
        ef_construction: int = 200,
        m: int = 16,
        ef_search: int = 64,
        min_hnsw_items: int = 64,
    ) -> None:
        self.space = space
        self.ef_construction = int(ef_construction)
        self.m = int(m)
        self.ef_search = int(ef_search)
        self.min_hnsw_items = int(min_hnsw_items)
        self._fallback = SQLiteLinearVectorBackend()
        try:
            import hnswlib  # type: ignore[import-not-found]

            self._hnswlib: Any = hnswlib
            self.backend_id = "hnswlib"
        except Exception:
            self._hnswlib = None
            self.backend_id = "hnswlib_fallback_linear"

    @property
    def has_hnswlib(self) -> bool:
        return self._hnswlib is not None

    def search(
        self,
        query_vec: list[float],
        items: list[tuple[dict[str, Any], list[float]]],
        *,
        limit: int = 10,
        min_score: float = 0.0,
        id_key: str = "entity_id",
        filter_fn: Callable[[dict[str, Any]], bool] | None = None,
    ) -> list[tuple[dict[str, Any], float]]:
        if not query_vec or not items:
            return []
        eligible = [
            (rec, vec)
            for rec, vec in items
            if vec and len(vec) == len(query_vec) and (filter_fn is None or filter_fn(rec))
        ]
        if not eligible:
            return []
        if self._hnswlib is None or len(eligible) < self.min_hnsw_items:
            return self._fallback.search(
                query_vec,
                eligible,
                limit=limit,
                min_score=min_score,
                id_key=id_key,
                filter_fn=None,
            )

        dim = len(query_vec)
        k = min(max(1, int(limit)), len(eligible))
        idx = self._hnswlib.Index(space=self.space, dim=dim)
        idx.init_index(max_elements=len(eligible), ef_construction=self.ef_construction, M=self.m)
        vecs = [vec for _rec, vec in eligible]
        ids = list(range(len(eligible)))
        idx.add_items(vecs, ids)
        idx.set_ef(max(self.ef_search, k))
        labels, distances = idx.knn_query([query_vec], k=k)
        scored: list[tuple[dict[str, Any], float]] = []
        for label, dist in zip(labels[0], distances[0]):
            sim = max(0.0, 1.0 - float(dist)) if self.space == "cosine" else max(0.0, -float(dist))
            if sim < min_score or sim <= 0.0:
                continue
            scored.append((eligible[int(label)][0], sim))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[: max(1, int(limit))]


class ExternalVectorSearchAdapter:
    """Contract/HTTP adapter for managed vector search services (e.g., Databricks Vector Search, pgvector).

    When `endpoint_url` is unset or a custom `query_fn` is injected, delegates cleanly
    to `query_fn` (or raises/falls back to `fallback_linear` if `allow_fallback=True`).
    """

    def __init__(
        self,
        *,
        backend_id: str = "external_vector_search",
        endpoint_url: str = "",
        api_token: str = "",
        index_name: str = "",
        timeout_sec: float = 10.0,
        query_fn: Callable[[list[float], int, dict[str, Any]], list[dict[str, Any]]] | None = None,
        allow_fallback: bool = True,
    ) -> None:
        self.backend_id = str(backend_id or "external_vector_search")
        self.endpoint_url = str(endpoint_url or "").strip()
        self.api_token = str(api_token or "").strip()
        self.index_name = str(index_name or "").strip()
        self.timeout_sec = float(timeout_sec)
        self.query_fn = query_fn
        self.allow_fallback = bool(allow_fallback)
        self._fallback = SQLiteLinearVectorBackend()

    def build_request_payload(
        self,
        query_vec: list[float],
        *,
        limit: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return {
            "index_name": self.index_name,
            "query_vector": query_vec,
            "num_results": max(1, int(limit)),
            "filters": dict(filters or {}),
        }

    def _invoke_remote(
        self,
        query_vec: list[float],
        *,
        limit: int,
        filters: dict[str, Any],
    ) -> list[dict[str, Any]]:
        if self.query_fn is not None:
            return list(self.query_fn(query_vec, limit, filters))
        if not self.endpoint_url:
            raise RuntimeError("ExternalVectorSearchAdapter has no endpoint_url or query_fn configured.")
        payload = self.build_request_payload(query_vec, limit=limit, filters=filters)
        req = urllib.request.Request(
            self.endpoint_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                **({"Authorization": f"Bearer {self.api_token}"} if self.api_token else {}),
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        if isinstance(body, dict):
            return list(body.get("results") or body.get("data") or [])
        return list(body) if isinstance(body, list) else []

    def search(
        self,
        query_vec: list[float],
        items: list[tuple[dict[str, Any], list[float]]],
        *,
        limit: int = 10,
        min_score: float = 0.0,
        id_key: str = "entity_id",
        filter_fn: Callable[[dict[str, Any]], bool] | None = None,
    ) -> list[tuple[dict[str, Any], float]]:
        if not query_vec:
            return []
        try:
            remote_hits = self._invoke_remote(query_vec, limit=limit, filters={})
        except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError) as exc:
            if self.allow_fallback:
                logger.warning("External vector backend '%s' unavailable (%s); falling back to linear scan.", self.backend_id, exc)
                return self._fallback.search(
                    query_vec,
                    items,
                    limit=limit,
                    min_score=min_score,
                    id_key=id_key,
                    filter_fn=filter_fn,
                )
            raise

        by_id = {str(rec.get(id_key, "")): rec for rec, _vec in items if rec.get(id_key)}
        scored: list[tuple[dict[str, Any], float]] = []
        for hit in remote_hits:
            rid = str(hit.get(id_key) or hit.get("id") or "")
            score = float(hit.get("score", 0.0) or 0.0)
            if score < min_score or score <= 0.0:
                continue
            rec = by_id.get(rid, hit)
            if filter_fn is not None and not filter_fn(rec):
                continue
            scored.append((rec, score))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[: max(1, int(limit))]
