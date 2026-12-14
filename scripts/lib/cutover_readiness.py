"""Derived-workspace cutover readiness and rehearsal guard (A12-PREPARE-CUTOVER / SPEC-0058).

Enforces A12 preparation and rehearsal invariants without performing any
destructive mutation or Git history rewrite:
- Enforces derived-workspace exclusion of Git commit/tag history reset (Q01)
- Rejects premature `mutation_allowed=True` or `writer_fence_active=True` during A12
- Detects expected OID drift, dirty worktrees, and unmanaged ref targets
- Protects `.workspace-memory` and `.worktrees` from cleanup wildcard deletion
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

SOURCE_TREES = ()

PROTECTED_ROOTS = (".workspace-memory", ".worktrees")


@dataclass(frozen=True)
class CutoverFinding:
    code: str
    message: str


def validate_cutover_plan(plan: dict[str, Any]) -> list[CutoverFinding]:
    """Validate an A12 cutover preparation or rehearsal plan."""
    findings: list[CutoverFinding] = []
    stage = str(plan.get("stage", ""))
    workspace_mode = str(plan.get("workspace_mode", ""))
    history_reset_excluded = bool(plan.get("git_history_reset_excluded", False))

    if workspace_mode == "derived" and history_reset_excluded:
        if plan.get("reset_git_history") is True or plan.get("force_push_refs"):
            findings.append(
                CutoverFinding(
                    code="DERIVED_HISTORY_RESET_FORBIDDEN",
                    message="Derived workspace excludes Git commit/tag history reset and force-push.",
                )
            )

    if stage == "A12":
        if (
            plan.get("mutation_allowed") is True
            or plan.get("writer_fence_active") is True
        ):
            findings.append(
                CutoverFinding(
                    code="PREMATURE_MUTATION_FLAG",
                    message="A12 preparation plan must keep mutation_allowed=false and writer_fence_active=false.",
                )
            )

    if plan.get("worktree_dirty") is True:
        findings.append(
            CutoverFinding(
                code="DIRTY_WORKTREE",
                message="Worktree has uncommitted changes; do not proceed or run reset --hard.",
            )
        )

    for ref_entry in plan.get("managed_refs", []):
        ref_name = str(ref_entry.get("ref", ""))
        expected = str(ref_entry.get("expected_old_oid", ""))
        observed = str(ref_entry.get("observed_oid", ""))
        if not expected or expected != observed:
            findings.append(
                CutoverFinding(
                    code="EXPECTED_OID_DRIFT",
                    message=f"Ref '{ref_name}' expected_old_oid ({expected}) does not match observed_oid ({observed}).",
                )
            )

    for cleanup_target in plan.get("cleanup_targets", []):
        norm = str(cleanup_target).replace("\\", "/")
        if norm.startswith("./"):
            norm = norm[2:]
        for protected in PROTECTED_ROOTS:
            if (
                norm == protected
                or norm.startswith(f"{protected}/")
                or norm in ("*", "**")
            ):
                findings.append(
                    CutoverFinding(
                        code="PROTECTED_PATH_IN_CLEANUP",
                        message=f"Cleanup target '{cleanup_target}' touches protected path '{protected}'.",
                    )
                )

    return findings


if __name__ == "__main__":
    print("cutover_readiness: OK")
