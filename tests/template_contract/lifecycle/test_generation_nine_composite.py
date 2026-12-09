"""Generation-9 cancellation and not-required decisions keep an owner."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tests.template_contract.support import generation_nine_fixture as f

import task_generation7  # noqa: E402
import task_generation9  # noqa: E402
from task_evidence import EffectiveTask  # noqa: E402

SHA = "a" * 40
SPEC = """---
type: "sdlc/spec"
---
## Acceptance Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0097-01 | One | REQ-0001-FR-0002 |
| AC-0097-02 | Two | REQ-0001-FR-0002 |
"""


def base(items=(("ITEM-0001", "completed"), ("ITEM-0002", "cancelled"))):
    return EffectiveTask(
        "completed",
        True,
        True,
        (),
        tuple(item for item, _ in items),
        ("AC-0097-01", "AC-0097-02"),
        tuple(items),
        (("ITEM-0001", ("AC-0097-01",)), ("ITEM-0002", ("AC-0097-02",))),
    )


def decisions(second: str) -> str:
    return f.decision() + second


class GenerationNineCompositeTests(unittest.TestCase):
    def apply(self, second: str, root: Path | None = None):
        text = f.task(f.result("EVD-0001", SHA), decisions(second), final=SHA)
        return task_generation9.apply_generation9(text, base(), root=root)

    def test_cancelled_item_criterion_without_owner_blocks_completion(self) -> None:
        task = self.apply(
            f.decision("AC-0097-02", intent="undecided", acceptance="pending")
        )
        self.assertFalse(task.complete)
        self.assertTrue(
            any("AC-0097-02 of a cancelled item" in i for i in task.issues),
            task.issues,
        )

    def test_reassignment_to_a_task_that_does_not_hold_it_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task = self.apply(
                f.decision(
                    "AC-0097-02",
                    intent="not-required",
                    acceptance="not-required",
                    reassigned="SPEC-0097-TSK-0009",
                ),
                Path(tmp),
            )
        self.assertTrue(any("does not hold it" in i for i in task.issues), task.issues)

    def test_reassignment_to_a_holding_task_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _base, final, _other = f.git_repo(Path(tmp))
            holder = Path(tmp) / "docs/03.specs/0097-x/01.tasks/tsk-0002-y.md"
            holder.parent.mkdir(parents=True)
            holder.write_text(
                f.task(
                    f.result("EVD-0001", SHA, criteria="AC-0097-02"),
                    f.decision("AC-0097-02"),
                    final=SHA,
                ),
                encoding="utf-8",
            )
            text = f.task(
                f.result("EVD-0001", final),
                decisions(
                    f.decision(
                        "AC-0097-02",
                        intent="not-required",
                        acceptance="not-required",
                        reassigned="SPEC-0097-TSK-0002",
                    )
                ),
                final=final,
            )
            task = task_generation9.apply_generation9(text, base(), root=Path(tmp))
        self.assertTrue(task.valid, task.issues)
        self.assertEqual(("AC-0097-02",), task.reassigned)

    def test_package_counts_not_required_only_when_reassigned(self) -> None:
        owner = EffectiveTask(
            "completed",
            True,
            True,
            (),
            criterion_decisions=(
                ("AC-0097-01", "accepted", (), "", ""),
                ("AC-0097-02", "not-required", (), "", ""),
            ),
        )
        self.assertEqual(
            (), task_generation7.package_criterion_issues_v7(SPEC, [owner])
        )
        unowned = EffectiveTask(
            **{**owner.__dict__, "unowned_not_required": ("AC-0097-02",)}
        )
        self.assertIn(
            "AC-0097-02 is not-required without a reassigned owner",
            task_generation7.package_criterion_issues_v7(SPEC, [unowned]),
        )
        holder = EffectiveTask(
            "completed",
            True,
            True,
            (),
            criterion_decisions=(("AC-0097-02", "accepted", (), "", ""),),
        )
        moved = EffectiveTask(**{**owner.__dict__, "reassigned": ("AC-0097-02",)})
        self.assertEqual(
            (), task_generation7.package_criterion_issues_v7(SPEC, [moved, holder])
        )


if __name__ == "__main__":
    unittest.main()
