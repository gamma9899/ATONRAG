"""Harness Registry, Tier 1 Task-Level Recursion, and Tier 2 Meta Tools (P3-W1/W2)."""

from doc_insight_agent.harness.registry import (
    DEFAULT_H0_SPEC,
    HarnessRegistry,
    apply_harness_to_playbook,
    deep_merge_harness_spec,
)
from doc_insight_agent.harness.task_recursion import (
    MAX_TASK_RECURSION,
    needs_task_recursion,
    propose_contrastive_strategies,
    run_task_level_recursion,
    score_probe_candidate,
)

__all__ = [
    "DEFAULT_H0_SPEC",
    "MAX_TASK_RECURSION",
    "HarnessRegistry",
    "apply_harness_to_playbook",
    "deep_merge_harness_spec",
    "needs_task_recursion",
    "propose_contrastive_strategies",
    "run_task_level_recursion",
    "score_probe_candidate",
]
