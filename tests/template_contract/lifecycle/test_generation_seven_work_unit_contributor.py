"""Plan work units may bind live G7 contributor evidence without a second verdict."""

from __future__ import annotations

import tempfile
import unittest
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))
sys.path.insert(0, str(ROOT / "scripts/validation"))

from scripts.validation.spec_evidence_rows import work_unit_coverage


TASK = """---
type: "sdlc/task"
artifact_id: "SPEC-0180-TSK-0006"
parent_ids: ["SPEC-0180-PLAN-0001"]
---
## Work Log
### Execution Items
| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| ITEM-0001 | WU6 | QA Inspector | in-progress | none |
| ITEM-0002 | WU7 | QA Inspector | in-progress | none |
## Evidence
| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0180-04 | WU6 | Contract test | focused input | NOT_RUN | planned case | true | none |
| EVD-0002 | AC-0180-05 | WU7 | Other contract test | other input | FAIL | red receipt | true | none |
## Criterion Acceptance
The owning Task records the sole verdict for each criterion.
## Review and Completion
The contributor has no duplicate acceptance verdict.
"""


class GenerationSevenWorkUnitContributorTests(unittest.TestCase):
    def test_planned_or_red_contributor_covers_only_matching_live_work_unit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tsk-0006.md"
            path.write_text(TASK, encoding="utf-8")
            state = SimpleNamespace(acceptance_ids=("AC-0180-06",))
            wu6 = ["WU6", "AC-0180-04", "QA", "none", "Task 6", "Contract test"]
            wu7 = ["WU7", "AC-0180-05", "QA", "none", "Task 6", "Other contract test"]
            self.assertTrue(work_unit_coverage({"AC-0180-04"}, wu6, state, path))
            self.assertTrue(work_unit_coverage({"AC-0180-05"}, wu7, state, path))
            self.assertFalse(work_unit_coverage({"AC-0180-05"}, wu6, state, path))
            path.write_text(
                TASK.replace("| AC-0180-04 | WU6 |", "| AC-0180-09 | WU6 |"),
                encoding="utf-8",
            )
            self.assertFalse(work_unit_coverage({"AC-0180-04"}, wu6, state, path))

    def test_cancelled_work_unit_cannot_contribute_but_unrelated_live_unit_can(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tsk-0006.md"
            path.write_text(
                TASK.replace(
                    "---\n## Work Log",
                    'cancellation: {"reason":"scope changed",'
                    '"authorization_ref":"SPEC-0180-TSK-0001",'
                    '"criteria_disposition":"AC-0180-04 reassigned"}\n---\n## Work Log',
                ).replace(
                    "| ITEM-0001 | WU6 | QA Inspector | in-progress | none |",
                    "| ITEM-0001 | WU6 | QA Inspector | cancelled | none |",
                ),
                encoding="utf-8",
            )
            state = SimpleNamespace(acceptance_ids=("AC-0180-06",))
            wu6 = ["WU6", "AC-0180-04", "QA", "none", "Task 6", "Contract test"]
            wu7 = ["WU7", "AC-0180-05", "QA", "none", "Task 6", "Other contract test"]
            self.assertFalse(work_unit_coverage({"AC-0180-04"}, wu6, state, path))
            self.assertTrue(work_unit_coverage({"AC-0180-05"}, wu7, state, path))


if __name__ == "__main__":
    unittest.main()
