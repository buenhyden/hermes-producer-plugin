"""Generation 9 changes only the Task and Plan tables and projects onto 8."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import form_generation_nine as nine  # noqa: E402
import form_generations  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

SHA = "a" * 40
TASK8 = f"""# Task

## Scope

### Objective and Parent

Text.

## Execution Log

### Work Performed

Text.

## Verification Evidence

### Results

| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0097-01 | WU1 | `python3 -m unittest x` | {SHA} | PASS | [log](#x) | true | none |

## Acceptance Decision

### Criterion Decisions

| Criterion | Acceptance | Evidence | Decision | Current Owner |
| --- | --- | --- | --- | --- |
| AC-0097-01 | accepted | EVD-0001 | Met | Docs Governance |

## Handoff

### Promotion Receipt

| Durable contract | Promoted to | Where |
| --- | --- | --- |
| The rule | `docs/00.workspace/03.process/0006-sdlc.md` | SDLC Stages |
"""
RESULTS9 = (
    "| Evidence | Criteria | Work Unit | Method | Candidate | Tool and Config "
    "| Command | Exit | Result | Location | Required | Resolves |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
    f"| EVD-0001 | AC-0097-01 | WU1 | automated | {SHA} | python3 3.12 "
    "| `python3 -m unittest x` | 0 | PASS | [log](#x) | true | none |\n"
)
DECISIONS9 = (
    "| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By "
    "| Current Owner | Reassigned To |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
    "| AC-0097-01 | accept | accepted | EVD-0001 | Met | Docs Governance "
    "| Docs Governance | none |\n"
)
RECEIPT9 = (
    "| Promotion ID | Durable contract | Promoted to | Where | Target Commit "
    "| Consumer Updated | Verification Result | Accepted By | Residual |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
    f"| PRM-0097-01 | The rule | `docs/00.workspace/03.process/0006-sdlc.md` | SDLC Stages | {SHA} "
    "| yes | PASS | Governance Architect | none |\n"
)


def _table(body: str, header: str) -> str:
    start = body.index(header)
    end = body.find("\n\n", start)
    return body[start:] if end < 0 else body[start : end + 1]


def task9(results=True, decisions=True, receipt=True) -> str:
    body = TASK8
    if results:
        body = body.replace(_table(TASK8, "| Evidence | Criteria"), RESULTS9)
    if decisions:
        body = body.replace(_table(TASK8, "| Criterion | Acceptance"), DECISIONS9)
    if receipt:
        body = body.replace(_table(TASK8, "| Durable contract"), RECEIPT9)
    return body


PLAN8 = """# Plan

## Overview

Text.

## Implementation Strategy

Text.

## Promotion Map

### Owner and Receipt

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PRM-0097-01 | Governance Architect | AC-0097-01 | SPEC-0097-TSK-0001 |
| PRM-0097-02 | Docs Governance | none | SPEC-0097-TSK-0001 |
"""
PLAN9 = PLAN8.replace(
    _table(PLAN8, "| Promotion ID"),
    "| Promotion ID | Origin | Target Owner | Target Document | Consumer Update "
    "| Verification | Receipt Task |\n"
    "| --- | --- | --- | --- | --- | --- | --- |\n"
    "| PRM-0097-01 | AC-0097-01 | Governance Architect | `docs/00.workspace/03.process/0006-sdlc.md` "
    "| none | contracts pass | SPEC-0097-TSK-0001 |\n"
    "| PRM-0097-02 | SPEC-0097 | Docs Governance | `docs/99.templates/README.md` "
    "| registry readers | contracts pass | SPEC-0097-TSK-0001 |\n",
)


class GenerationNineTests(unittest.TestCase):
    def test_receipt_entries_keep_generation_eight(self) -> None:
        with mock.patch.object(form_generations, "CURRENT_GENERATION", "9.0.0"):
            entries = form_generations.receipt()
        self.assertEqual(["8.0.0", "8.0.0"], [e["generation"] for e in entries[:2]])

    def test_generation_eight_bodies_round_trip(self) -> None:
        self.assertEqual("8.0.0", nine.generation_of_body("sdlc:task", TASK8))
        self.assertIs(TASK8, nine.generation8_view(TASK8))
        for package in nine.FROZEN_GENERATION8:
            for path in sorted((ROOT / package).rglob("*.md")):
                body = path.read_text(encoding="utf-8")
                with self.subTest(path=str(path.relative_to(ROOT))):
                    self.assertEqual(body, nine.generation8_view(body))
                    profile = form_generations.profile_of(body)
                    if profile:
                        self.assertEqual(
                            "8.0.0", nine.generation_of_body(profile, body)
                        )

    def test_generation_nine_view_equals_its_generation_eight_projection(
        self,
    ) -> None:
        self.assertEqual("9.0.0", nine.generation_of_body("sdlc:task", task9()))
        self.assertEqual(TASK8, nine.generation8_view(task9()))
        # Applying the view twice changes nothing more.
        self.assertEqual(TASK8, nine.generation8_view(nine.generation8_view(task9())))

    def test_the_live_generation_nine_task_reads_through_the_view(self) -> None:
        import task_evidence

        tasks = [
            path
            for path in sorted((ROOT / "docs/03.specs").glob("*/01.tasks/*.md"))
            if nine.generation_of_body("sdlc:task", path.read_text(encoding="utf-8"))
            == "9.0.0"
        ]
        if not tasks:
            self.skipTest("no live generation-9 Task")
        for path in tasks:
            body = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                view = nine.generation8_view(body)
                self.assertEqual("8.0.0", nine.generation_of_body("sdlc:task", view))
                self.assertTrue(task_evidence.effective_task(body).valid)
        self.assertEqual("9.0.0", nine.generation_of_body("sdlc:plan", PLAN9))
        self.assertEqual(PLAN8, nine.generation8_view(PLAN9))

    def test_mixed_headers_have_no_generation(self) -> None:
        mixed = task9(decisions=False)
        self.assertIsNone(nine.generation_of_body("sdlc:task", mixed))
        self.assertEqual(mixed, nine.generation8_view(mixed))

    def test_accepted_columns_name_each_generation(self) -> None:
        path = ("Verification Evidence", "Results")
        self.assertEqual(9, len(nine.accepted_columns(path, "8.0.0")))
        self.assertEqual(12, len(nine.accepted_columns(path, "9.0.0")))
        self.assertIsNone(nine.accepted_columns(("Scope",), "9.0.0"))
        self.assertIsNone(nine.accepted_columns(path, "7.0.0"))


if __name__ == "__main__":
    unittest.main()
