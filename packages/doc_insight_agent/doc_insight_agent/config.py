"""Configuration & budget — §9.1 env var contracts.

Config.from_env() reads all DIA_* vars with exact defaults from §9.1.
Budget tracks LLM calls, seconds, passes — no max_files (§1.3 #4).
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path


def _env_int(name: str, default: int) -> int:
    return int(os.environ.get(name, str(default)))


def _env_bool(name: str, default: bool) -> bool:
    val = os.environ.get(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes")


def _env_str(name: str, default: str) -> str:
    return os.environ.get(name, default)


@dataclass
class Config:
    """All DIA configuration from environment, per §9.1."""

    # Core flags
    use_llm: bool = True
    lookup: bool = False
    write_ledger: bool = False
    normalize_pdf: bool = True
    normalize_live: bool = True
    open_decompose: bool = False
    plan_tree: bool = True
    notes: bool = True
    cache_dir: str = ""

    # Budget caps (§9.1 — no max_files!)
    max_passes: int = 5
    max_plan_rounds: int = 3
    max_replans: int = 2
    max_llm_calls: int = 1500
    max_seconds: int = 7200
    context_chars: int = 60000

    # LLM (§9.4)
    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = "unused"
    llm_model: str = "qwen3:235b"

    # App (§9.3)
    response_plugins: bool = False
    corpus_sync_strict: bool = False

    # v2 Agentic + Ontology flags
    engine_mode: str = "v1"
    max_hops: int = 3
    ontology_max_expansions: int = 12

    @classmethod
    def from_env(cls) -> Config:
        """Build config from environment variables with §9.1 exact defaults."""
        cache_dir = _env_str("DIA_CACHE_DIR", "")
        if not cache_dir:
            cache_dir = str(Path(__file__).parent / ".cache")

        return cls(
            use_llm=_env_bool("DIA_USE_LLM", True),
            lookup=_env_bool("DIA_LOOKUP", False),
            write_ledger=_env_bool("DIA_WRITE_LEDGER", False),
            normalize_pdf=_env_bool("DIA_NORMALIZE_PDF", True),
            normalize_live=_env_bool("DIA_NORMALIZE_LIVE", True),
            open_decompose=_env_bool("DIA_OPEN_DECOMPOSE", False),
            plan_tree=_env_bool("DIA_PLAN_TREE", True),
            notes=_env_bool("DIA_NOTES", True),
            cache_dir=cache_dir,
            max_passes=_env_int("MAX_PASSES", 5),
            max_plan_rounds=_env_int("MAX_PLAN_ROUNDS", 3),
            max_replans=_env_int("MAX_REPLANS", 2),
            max_llm_calls=_env_int("MAX_LLM_CALLS", 1500),
            max_seconds=_env_int("MAX_SECONDS", 7200),
            context_chars=_env_int("CONTEXT_CHARS", 60000),
            llm_base_url=_env_str("LLM_BASE_URL", "http://localhost:11434/v1"),
            llm_api_key=_env_str("LLM_API_KEY", "unused"),
            llm_model=_env_str("LLM_MODEL", "qwen3:235b"),
            response_plugins=_env_bool("SIGA_RESPONSE_PLUGINS", False),
            corpus_sync_strict=_env_bool("CORPUS_SYNC_STRICT", False),
            engine_mode=_env_str("SIGA_ENGINE_MODE", "v1"),
            max_hops=_env_int("MAX_HOPS", 3),
            ontology_max_expansions=_env_int("ONTOLOGY_MAX_EXPANSIONS", 12),
        )


@dataclass
class Budget:
    """Runtime budget tracker — §9.1 caps, no max_files (§1.3 #4).

    Tracks LLM calls, wall-clock seconds, and extraction passes.
    Exhaustion signals stop_reason for the check node.
    """

    max_passes: int = 5
    max_plan_rounds: int = 3
    max_replans: int = 2
    max_llm_calls: int = 1500
    max_seconds: int = 7200
    context_chars: int = 60000

    # Runtime counters
    llm_calls: int = field(default=0, init=False)
    passes: int = field(default=0, init=False)
    plan_rounds: int = field(default=0, init=False)
    replans: int = field(default=0, init=False)
    _start_time: float = field(default_factory=time.time, init=False)

    @classmethod
    def from_config(cls, cfg: Config) -> Budget:
        return cls(
            max_passes=cfg.max_passes,
            max_plan_rounds=cfg.max_plan_rounds,
            max_replans=cfg.max_replans,
            max_llm_calls=cfg.max_llm_calls,
            max_seconds=cfg.max_seconds,
            context_chars=cfg.context_chars,
        )

    def reset(self) -> None:
        self.llm_calls = 0
        self.passes = 0
        self.plan_rounds = 0
        self.replans = 0
        self._start_time = time.time()

    @property
    def elapsed_seconds(self) -> float:
        return time.time() - self._start_time

    @property
    def llm_exhausted(self) -> bool:
        return self.llm_calls >= self.max_llm_calls

    @property
    def time_exhausted(self) -> bool:
        return self.elapsed_seconds >= self.max_seconds

    @property
    def passes_exhausted(self) -> bool:
        return self.passes >= self.max_passes

    @property
    def exhausted(self) -> bool:
        return self.llm_exhausted or self.time_exhausted or self.passes_exhausted

    @property
    def stop_reason(self) -> str | None:
        """Return first exhaustion reason, or None if budget remains."""
        if self.llm_exhausted:
            return "budget_exhausted_llm"
        if self.time_exhausted:
            return "budget_exhausted_time"
        if self.passes_exhausted:
            return "budget_exhausted_passes"
        return None

    def track_llm_call(self) -> None:
        self.llm_calls += 1

    def track_pass(self) -> None:
        self.passes += 1

    def track_replan(self) -> None:
        self.replans += 1
