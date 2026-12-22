"""A generation-seven package has one current Task-owned Promotion receipt."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from tests.template_contract.support.revision_checkers import close_revision_checkers  # noqa: E402


PACKAGE = "docs/03.specs/9001-fixture"
TARGET = "docs/01.requirements/9001-fixture.md"


def _task(
    number: str,
    *,
    parent: str = "SPEC-9001-PLAN-0001",
    status: str = "completed",
    promotion: str = "",
    items: str = "",
) -> str:
    status_field = f'status: "{status}"\n' if not items else ""
    return (
        f'---\ntype: "sdlc/task"\nartifact_id: "SPEC-9001-TSK-{number}"\n'
        f'parent_ids: ["{parent}"]\n{status_field}---\n'
        "## Work Log\n" + (items or "Observed work.\n") + "## Evidence\n"
        "| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
        "| EVD-0001 | AC-9001-01 | WU1 | Integration check | `true` | PASS | receipt | true | none |\n"
        "## Criterion Acceptance\n"
        "| Criterion | Acceptance | Evidence | Decision | Current Owner |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| AC-9001-01 | accepted | EVD-0001 | Integration proof accepted | QA Inspector |\n"
        "## Review and Completion\n### Delivery\nObserved.\n"
        + promotion
        + "## Related Documents\n"
    )


PROMOTION = (
    "### Promotion\n| Durable contract | Promoted to | Where |\n"
    "| --- | --- | --- |\n"
    f"| Requirement ownership | `{TARGET}` | REQ-9001-FR-0001 |\n"
)


class GenerationSevenPromotionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.addCleanup(close_revision_checkers, self.root)
        self.package = self.root / PACKAGE
        (self.package / "01.tasks").mkdir(parents=True)
        (self.package / "plan.md").write_text(
            '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-9001-PLAN-0001"\n---\n',
            encoding="utf-8",
        )
        target = self.root / TARGET
        target.parent.mkdir(parents=True)
        target.write_text(
            '---\ntype: "sdlc/requirement"\nartifact_id: "REQ-9001"\nstatus: "approved"\n---\n'
            "- **REQ-9001-FR-0001**: Preserve current ownership.\n",
            encoding="utf-8",
        )
        self.write_task("0001", promotion=PROMOTION)

    def write_task(self, number: str, **kwargs: str) -> None:
        (self.package / "01.tasks" / f"tsk-{number}-work.md").write_text(
            _task(number, **kwargs), encoding="utf-8"
        )

    def findings(self) -> list[str]:
        from scripts.lib.task_promotion import promotion_findings

        return promotion_findings(self.root, self.package)

    def test_one_current_task_receipt_and_retained_revision_are_valid(self) -> None:
        from scripts.lib.task_promotion import revision_promotion_valid

        self.assertEqual([], self.findings())
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.test",
                "commit",
                "-qm",
                "G7 promotion",
            ],
            cwd=self.root,
            check=True,
        )
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.root,
            check=True,
            text=True,
            capture_output=True,
        ).stdout.strip()
        self.assertTrue(
            revision_promotion_valid(self.root, revision, f"{PACKAGE}/plan.md")
        )

    def test_duplicate_cancelled_or_foreign_task_owner_is_rejected(self) -> None:
        self.write_task("0002", promotion=PROMOTION)
        self.assertTrue(
            any("exactly one integration Task" in item for item in self.findings())
        )
        (self.package / "01.tasks/tsk-0002-work.md").unlink()
        self.write_task("0001", promotion=PROMOTION, status="cancelled")
        self.assertTrue(any("cancelled" in item for item in self.findings()))
        self.write_task("0001", promotion=PROMOTION, parent="SPEC-9002-PLAN-0001")
        self.assertTrue(any("direct Plan parent" in item for item in self.findings()))

    def test_missing_or_noncurrent_target_and_wrong_promotion_parent_are_rejected(
        self,
    ) -> None:
        target = self.root / TARGET
        target.unlink()
        self.assertTrue(any("unavailable" in item for item in self.findings()))
        target.write_text('---\nstatus: "draft"\n---\n', encoding="utf-8")
        self.assertTrue(any("not current" in item for item in self.findings()))
        self.write_task(
            "0001", promotion=PROMOTION.replace("### Promotion", "## Promotion")
        )
        self.assertTrue(any("malformed" in item for item in self.findings()))

    def test_statusless_two_completed_items_can_own_promotion(self) -> None:
        self.write_task(
            "0001",
            promotion=PROMOTION,
            items=(
                "### Execution Items\n"
                "| Item | Work Unit | Owner | Status | Blocker |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| ITEM-0001 | WU1 | QA Inspector | completed | none |\n"
                "| ITEM-0002 | WU1 | Platform Engineer | completed | none |\n"
            ),
        )
        self.assertEqual([], self.findings())


if __name__ == "__main__":
    unittest.main()
