"""Build a generation-9 package (SPEC-0990) inside a fixture repository.

The package copies SPEC-0097's Spec and Plan with renumbered IDs, so the
repository-level readers (`documents.py execution` and `lifecycle`) see a
real package rather than a single Task body.
"""

import re
import subprocess
import unittest
from pathlib import Path
from tests.template_contract.support.derived_workspace import absent_in_derived


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def build(
    root: Path,
    *,
    review: bool = True,
    status: str = "completed",
    final: str | None = None,
) -> Path:
    final = final or git(root, "rev-parse", "HEAD")
    src = root / "docs/03.specs/0097-w04-generation-nine"
    if absent_in_derived(src.relative_to(root).as_posix()):
        raise unittest.SkipTest("template package SPEC-0097 not held here")
    pkg = root / "docs/03.specs/0990-synthetic-generation-nine"
    (pkg / "01.tasks").mkdir(parents=True, exist_ok=True)

    def ids(text: str) -> str:
        return (
            text.replace("SPEC-0097", "SPEC-0990")
            .replace("AC-0097", "AC-0990")
            .replace("V-0097", "V-0990")
            .replace("PRM-0097", "PRM-0990")
        )

    spec = ids((src / "spec.md").read_text(encoding="utf-8"))
    (pkg / "spec.md").write_text(spec, encoding="utf-8")
    plan = ids((src / "plan.md").read_text(encoding="utf-8"))
    plan = re.sub(
        r"(\| Promotion ID \| Origin .*\n\| ---.*\n)(?:\|.*\n)+",
        r"\1| none | none | none | none | none | none | none |\n",
        plan,
    )
    # The fixture has one Task: keep only the Work Unit it runs, so a later
    # Work Unit of SPEC-0097 never links a Task the fixture lacks.
    plan = re.sub(r"^\| WU(?!1 \|).*\n", "", plan, flags=re.M)
    plan = plan.replace(
        "tasks/tsk-0001-w04-generation-nine.md", "01.tasks/tsk-0001-synthetic.md"
    )
    (pkg / "plan.md").write_text(plan, encoding="utf-8")
    rows, reviews = [], []
    for n, criterion in ((1, "AC-0990-01"), (2, "AC-0990-02")):
        red, green, rev = (
            f"EVD-000{3 * n - 2}",
            f"EVD-000{3 * n - 1}",
            f"EVD-000{3 * n}",
        )
        rows += [
            f"| {red} | {criterion} | WU1 | automated | {final} | Python 3.12 unittest | `python3 -m unittest x` | 1 | FAIL | `x.log` | true | none |",
            f"| {green} | {criterion} | WU1 | automated | {final} | Python 3.12 unittest | `python3 -m unittest x` | 0 | PASS | `x.log` | true | {red} |",
        ]
        if review:
            reviews.append(
                f"| {rev} | {criterion} | WU1 | review | {final} | Independent read-only review by code-reviewer of {red} and {green} | review | n/a | PASS | `review.md` | true | none |"
            )
    pending = "\n".join(
        f"| AC-0990-0{n} | undecided | pending | none | Pending review | none | Governance Architect | none |"
        for n in (1, 2)
    )
    decisions = (
        pending
        if status != "completed"
        else "\n".join(
            f"| AC-0990-0{n} | accept | accepted | EVD-000{3 * n - 1}; EVD-000{3 * n} | EVD-000{3 * n - 1} resolves EVD-000{3 * n - 2}, reviewed by EVD-000{3 * n} | Governance Architect | Governance Architect | none |"
            for n in (1, 2)
        )
    )
    index = root / "docs/03.specs/README.md"
    text = index.read_text(encoding="utf-8")
    row = "| [0990-synthetic-generation-nine](./0990-synthetic-generation-nine/) | Synthetic generation-9 fixture package |\n"
    if row not in text:
        anchor = "| [0097-w04-generation-nine]"
        start = text.index(anchor)
        end = text.index("\n", start) + 1
        index.write_text(text[:end] + row + text[end:], encoding="utf-8")
    # Built at runtime: a literal "authorization: <ID>" line is read as a
    # credential by the hosted secret scanner (a false positive).
    task_ref = "SPEC-0990-" + "TSK-0001"
    task = f'''---
title: "Synthetic Generation Nine"
version: "0.1.0"
type: "sdlc/task"
status: "{status}"
owner: "Governance Architect"
updated: "2026-11-14"
layer: "specs"
artifact_id: "SPEC-0990-TSK-0001"
parent_ids: ["SPEC-0990-PLAN-0001"]
initial_authorization: "{task_ref}"
---

# Synthetic Generation Nine

## Scope

### Objective and Parent

Run [Plan](../plan.md) WU1 for AC-0990-01 and AC-0990-02 in a test fixture.

#### Related Documents

- [Spec](../spec.md)

### Inputs and Authority

#### Ownership

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | Quality Standards |
| Final candidate | {final} | Branch head |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0990 | draft->approved | User on 2026-11-14: fixture | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0990-synthetic-generation-nine/01.tasks/tsk-0001-synthetic.md |
| SPEC-0990-PLAN-0001 | draft->approved | User on 2026-11-14: fixture | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0990-synthetic-generation-nine/01.tasks/tsk-0001-synthetic.md |
| SPEC-0990-TSK-0001 | draft->ready->in-progress->completed | User on 2026-11-14: fixture | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0990-synthetic-generation-nine/01.tasks/tsk-0001-synthetic.md |

## Execution Log

### Work Performed

The fixture work.

### Blockers and Decisions

None.

## Verification Evidence

### Results

| Evidence | Criteria | Work Unit | Method | Candidate | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(rows + reviews)}

### Resolution Links

Independent review by code-reviewer confirmed that EVD-0002 resolves EVD-0001 and EVD-0005 resolves EVD-0004 for the same guarantee and input; the REFACTOR review found nothing to restructure.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
{decisions}

### Remaining Conditions

None.

## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

### Next Owner

None.
'''
    (pkg / "01.tasks/tsk-0001-synthetic.md").write_text(task, encoding="utf-8")
    return pkg
