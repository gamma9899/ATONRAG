"""OpenAI-compatible LLM client — §9.4.

Budget-tracked calls. Shared by plan/extract/synthesize.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI

from doc_insight_agent.config import Budget, Config

logger = logging.getLogger(__name__)


class LLMClient:
    """Thin wrapper around OpenAI-compatible chat completion.

    All calls are budget-tracked via Budget.track_llm_call().
    """

    def __init__(self, config: Config, budget: Budget) -> None:
        self.config = config
        self.budget = budget
        self._client = OpenAI(
            base_url=config.llm_base_url,
            api_key=config.llm_api_key,
        )

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        json_mode: bool = False,
    ) -> str:
        """Single chat completion call. Budget tracked.

        Raises RuntimeError if budget exhausted before call.
        """
        if self.budget.llm_exhausted:
            raise RuntimeError("LLM budget exhausted")
        if not self.config.use_llm:
            raise RuntimeError("LLM disabled (DIA_USE_LLM=0)")

        kwargs: dict[str, Any] = {
            "model": self.config.llm_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        self.budget.track_llm_call()
        logger.debug(
            "LLM call #%d (model=%s, msgs=%d)",
            self.budget.llm_calls, self.config.llm_model, len(messages),
        )

        response = self._client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content or ""
        return content

    def chat_json(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.1,
        max_tokens: int = 4096,
    ) -> dict[str, Any]:
        """Chat completion expecting JSON response. Parses and returns dict."""
        raw = self.chat(
            messages, temperature=temperature,
            max_tokens=max_tokens, json_mode=True,
        )
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("LLM returned non-JSON, attempting extraction")
            # Try to find JSON in the response
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(raw[start:end])
            return {"raw": raw, "error": "json_parse_failed"}
