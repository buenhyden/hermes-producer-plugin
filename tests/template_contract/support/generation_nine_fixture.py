"""Synthetic generation-9 Task bodies and a two-commit Git repository."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

RESULTS_HEADER = (
    "| Evidence | Criteria | Work Unit | Method | Candidate | Tool and Config "
    "| Command | Exit | Result | Location | Required | Resolves |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
)
DECISIONS_HEADER = (
    "| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By "
    "| Current Owner | Reassigned To |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
)


def result(
    evidence,
    candidate,
    *,
    result="PASS",
    method="automated",
    command=None,
    exit_code="0",
    location="[log](#results)",
    required="true",
    resolves="none",
    criteria="AC-0097-01",
) -> str:
    command = command or (
        "`python3 -m unittest x`" if method == "automated" else "review"
    )
    return (
        f"| {evidence} | {criteria} | WU1 | {method} | {candidate} | python3 3.12 "
        f"| {command} | {exit_code} | {result} | {location} | {required} | {resolves} |\n"
    )


def decision(
    criterion="AC-0097-01",
    *,
    intent="accept",
    acceptance="accepted",
    evidence="EVD-0001",
    accepted_by="Docs Governance",
    reassigned="none",
) -> str:
    return (
        f"| {criterion} | {intent} | {acceptance} | {evidence} | Met "
        f"| {accepted_by} | Docs Governance | {reassigned} |\n"
    )


def task(
    results: str,
    decisions: str,
    *,
    final: str | None,
    status="in-progress",
    items: str = "",
) -> str:
    final_row = f"| Final candidate | {final} | Branch head |\n" if final else ""
    status_line = f'status: "{status}"\n' if status else ""
    return f"""---
title: "Fixture"
version: "0.1.0"
type: "sdlc/task"
{status_line}owner: "Docs Governance"
updated: "2026-11-14"
layer: "specs"
artifact_id: "SPEC-0097-TSK-0001"
parent_ids: ["SPEC-0097-PLAN-0001"]
---

# Fixture

## Scope

### Objective and Parent

Fixture.

### Inputs and Authority

#### Ownership

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | Quality Standards |
{final_row}
## Execution Log

### Work Performed

Fixture.
{items}
### Blockers and Decisions

None.

## Verification Evidence

### Results

{RESULTS_HEADER}{results}
### Resolution Links

Independent review of the same guarantee.

## Acceptance Decision

### Criterion Decisions

{DECISIONS_HEADER}{decisions}
### Remaining Conditions

None.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

None.
"""


def git_repo(path: Path) -> tuple[str, str, str]:
    """Commits (base, final, unrelated): base is an ancestor of final."""

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(path), *args], capture_output=True, text=True, check=True
        ).stdout.strip()

    git("init", "-q")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "user.name", "Fixture")
    git("commit", "-q", "--allow-empty", "-m", "base")
    base = git("rev-parse", "HEAD")
    git("commit", "-q", "--allow-empty", "-m", "final")
    final = git("rev-parse", "HEAD")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    git("checkout", "-q", "--orphan", "other")
    git("commit", "-q", "--allow-empty", "-m", "unrelated")
    unrelated = git("rev-parse", "HEAD")
    git("checkout", "-q", branch)
    return base, final, unrelated
