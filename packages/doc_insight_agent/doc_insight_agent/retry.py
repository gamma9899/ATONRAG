"""LLM retry with exponential backoff — budget-aware."""

from __future__ import annotations

import logging
import time
from typing import Any, Callable, TypeVar

from doc_insight_agent.config import Budget

logger = logging.getLogger(__name__)

T = TypeVar("T")


def retry_llm_call(
    fn: Callable[..., T],
    *args: Any,
    budget: Budget,
    max_retries: int = 3,
    base_delay: float = 1.0,
    **kwargs: Any,
) -> T:
    """Retry an LLM call with exponential backoff.

    Respects budget — will not retry if budget exhausted.
    """
    last_exc: Exception | None = None
    for attempt in range(max_retries):
        if budget.exhausted:
            raise RuntimeError(f"Budget exhausted before retry attempt {attempt}")
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            last_exc = exc
            delay = base_delay * (2 ** attempt)
            logger.warning(
                "LLM call failed (attempt %d/%d), retrying in %.1fs: %s",
                attempt + 1, max_retries, delay, exc,
            )
            if attempt < max_retries - 1:
                time.sleep(delay)

    raise RuntimeError(f"LLM call failed after {max_retries} retries") from last_exc
