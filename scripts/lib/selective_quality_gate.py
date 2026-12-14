"""Selective quality gate, initial-root range, and aggregate verdict helpers (A08-QUALITY-GIT / SPEC-0055).

Implements D07 selective quality rules without replacing existing CI workflows:
- Initial-root / tag-0 / zero-before-SHA vs truncated/missing-base distinction
- Always-concluding aggregate verdict separating unselected skips, required failures,
  and runner-unassigned execution unavailability
- Content-bound evidence reuse keys (never HEAD-string-only or failed/cancelled)
- Risk-tiered review classification (low / medium / high)
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Literal

SOURCE_TREES = ()

ZERO_SHA = "0" * 40

RangeKind = Literal[
    "INITIAL_ROOT",
    "STANDARD_DIFF",
    "BRANCH_DELETE",
    "ERROR_TRUNCATED_OR_UNRESOLVED",
]
AggregateOutcome = Literal["PASS", "FAIL", "EXECUTION_UNAVAILABLE"]
RiskTier = Literal["low", "medium", "high"]


@dataclass(frozen=True)
class GitRangeClassification:
    kind: RangeKind
    allow_empty_skip: bool
    reason: str


@dataclass(frozen=True)
class ObservedJob:
    leaf_id: str
    status: Literal["pass", "fail", "skipped", "cancelled", "not_run"]
    runner_id: int | None = 1
    steps_count: int = 1


@dataclass(frozen=True)
class AggregateVerdict:
    outcome: AggregateOutcome
    failed_leaves: tuple[str, ...]
    unavailable_leaves: tuple[str, ...]
    excluded_leaves: tuple[str, ...]
    reason: str


@dataclass(frozen=True)
class EvidenceFingerprint:
    tree_digest: str
    consumer_closure_digest: str
    validator_version: str
    policy_version: str
    os_platform: str
    outcome: Literal["pass", "fail", "cancelled", "not_run"]


def classify_git_range(
    *,
    before_sha: str | None,
    after_sha: str | None,
    has_parent: bool,
    diff_truncated: bool = False,
    base_resolved: bool = True,
) -> GitRangeClassification:
    """Distinguish valid initial-root states from unresolved or truncated diffs."""
    if diff_truncated:
        return GitRangeClassification(
            kind="ERROR_TRUNCATED_OR_UNRESOLVED",
            allow_empty_skip=False,
            reason="Diff exceeded truncation limit; must not treat as empty change.",
        )
    if after_sha == ZERO_SHA:
        return GitRangeClassification(
            kind="BRANCH_DELETE",
            allow_empty_skip=False,
            reason="Remote ref deletion; enforce protected-branch guard.",
        )
    if not has_parent or before_sha in (None, "", ZERO_SHA):
        return GitRangeClassification(
            kind="INITIAL_ROOT",
            allow_empty_skip=False,
            reason="Parentless initial root or absent before-SHA; evaluate full initial scope.",
        )
    if not base_resolved:
        return GitRangeClassification(
            kind="ERROR_TRUNCATED_OR_UNRESOLVED",
            allow_empty_skip=False,
            reason="Base SHA could not be resolved; fail closed instead of skipping.",
        )
    return GitRangeClassification(
        kind="STANDARD_DIFF",
        allow_empty_skip=True,
        reason="Resolved base..head range for selective impact evaluation.",
    )


def aggregate_ci_verdict(
    *,
    planned_required_leaves: set[str],
    planned_excluded_leaves: set[str],
    observed_jobs: list[ObservedJob],
    plan_valid: bool = True,
) -> AggregateVerdict:
    """Compute an always-concluding CI aggregate verdict per D07 section 5."""
    if not plan_valid:
        return AggregateVerdict(
            outcome="FAIL",
            failed_leaves=tuple(sorted(planned_required_leaves)),
            unavailable_leaves=(),
            excluded_leaves=tuple(sorted(planned_excluded_leaves)),
            reason="Plan parsing, identity, or permission validation failed.",
        )

    by_leaf = {job.leaf_id: job for job in observed_jobs}
    failed: list[str] = []
    unavailable: list[str] = []
    excluded: list[str] = []

    for leaf in sorted(planned_excluded_leaves):
        job = by_leaf.get(leaf)
        if job is None or job.status == "skipped":
            excluded.append(leaf)
        elif job.status == "fail":
            failed.append(leaf)

    for leaf in sorted(planned_required_leaves):
        job = by_leaf.get(leaf)
        if job is None:
            failed.append(leaf)
            continue
        if job.runner_id == 0 and job.steps_count == 0 and job.status != "pass":
            unavailable.append(leaf)
            continue
        if job.status != "pass":
            failed.append(leaf)

    if unavailable:
        return AggregateVerdict(
            outcome="EXECUTION_UNAVAILABLE",
            failed_leaves=tuple(failed),
            unavailable_leaves=tuple(unavailable),
            excluded_leaves=tuple(excluded),
            reason="Required job failed before execution (runner_id=0, steps=0); not a code PASS.",
        )
    if failed:
        return AggregateVerdict(
            outcome="FAIL",
            failed_leaves=tuple(failed),
            unavailable_leaves=(),
            excluded_leaves=tuple(excluded),
            reason="One or more required leaves failed, skipped, cancelled, or did not run.",
        )
    return AggregateVerdict(
        outcome="PASS",
        failed_leaves=(),
        unavailable_leaves=(),
        excluded_leaves=tuple(excluded),
        reason="All required leaves passed; unselected leaves matched plan exclusions.",
    )


def compute_reuse_key(fp: EvidenceFingerprint) -> str:
    """Compute a deterministic content-bound reuse key (excluding commit SHA)."""
    payload: dict[str, Any] = {
        "tree_digest": fp.tree_digest,
        "consumer_closure_digest": fp.consumer_closure_digest,
        "validator_version": fp.validator_version,
        "policy_version": fp.policy_version,
        "os_platform": fp.os_platform,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def can_reuse_evidence(
    prior: EvidenceFingerprint, current: EvidenceFingerprint
) -> bool:
    """Return True only when prior evidence passed and matches all content/env inputs."""
    if prior.outcome != "pass":
        return False
    return compute_reuse_key(prior) == compute_reuse_key(current)


def classify_change_risk(changed_paths: list[str]) -> RiskTier:
    """Classify changed paths into D07 risk tiers (low, medium, high)."""
    tier: RiskTier = "low"
    for raw in changed_paths:
        path = raw.replace("\\", "/")
        if path.startswith("./"):
            path = path[2:]
        if (
            path.startswith(".github/workflows/")
            or "approval-boundaries" in path
            or "security" in path
            or "cutover" in path
            or path.endswith("pre-push")
        ):
            return "high"
        if (
            path.startswith("scripts/")
            or path.startswith("tests/")
            or path.endswith(".json")
            or path.startswith(".agents/governance/")
        ):
            tier = "medium"
    return tier


if __name__ == "__main__":
    print("selective_quality_gate: OK")
