"""Test Config.from_env() defaults match §9.1 table exactly."""

import os
import pytest
from doc_insight_agent.config import Config, Budget


class TestConfigDefaults:
    """Verify §9.1 exact default values."""

    def test_defaults_match_spec(self, env_defaults):
        cfg = Config.from_env()
        assert cfg.use_llm is True          # DIA_USE_LLM=1
        assert cfg.lookup is False          # DIA_LOOKUP=0
        assert cfg.notes is True            # DIA_NOTES=1
        assert cfg.plan_tree is True        # DIA_PLAN_TREE=1
        assert cfg.normalize_pdf is True    # DIA_NORMALIZE_PDF=1
        assert cfg.normalize_live is True   # DIA_NORMALIZE_LIVE=1
        assert cfg.write_ledger is False    # DIA_WRITE_LEDGER=0
        assert cfg.open_decompose is False  # DIA_OPEN_DECOMPOSE=0

    def test_budget_defaults(self, env_defaults):
        cfg = Config.from_env()
        assert cfg.max_passes == 5
        assert cfg.max_plan_rounds == 3
        assert cfg.max_replans == 2
        assert cfg.max_llm_calls == 1500
        assert cfg.max_seconds == 7200
        assert cfg.context_chars == 60000

    def test_no_max_files(self, env_defaults):
        """§1.3 invariant #4: max_files must not exist."""
        cfg = Config.from_env()
        assert not hasattr(cfg, "max_files")

    def test_env_override(self, monkeypatch):
        monkeypatch.setenv("DIA_LOOKUP", "1")
        monkeypatch.setenv("DIA_NOTES", "0")
        monkeypatch.setenv("MAX_PASSES", "10")
        cfg = Config.from_env()
        assert cfg.lookup is True
        assert cfg.notes is False
        assert cfg.max_passes == 10


class TestBudget:
    def test_from_config(self, env_defaults):
        cfg = Config.from_env()
        b = Budget.from_config(cfg)
        assert b.max_passes == 5
        assert b.llm_calls == 0
        assert not b.exhausted

    def test_exhaustion(self):
        b = Budget(max_llm_calls=2)
        b.track_llm_call()
        b.track_llm_call()
        assert b.llm_exhausted
        assert b.exhausted
        assert b.stop_reason == "budget_exhausted_llm"

    def test_passes_exhaustion(self):
        b = Budget(max_passes=1)
        b.track_pass()
        assert b.passes_exhausted
        assert b.stop_reason == "budget_exhausted_passes"

    def test_reset(self):
        b = Budget(max_llm_calls=10)
        b.track_llm_call()
        b.track_pass()
        b.reset()
        assert b.llm_calls == 0
        assert b.passes == 0
