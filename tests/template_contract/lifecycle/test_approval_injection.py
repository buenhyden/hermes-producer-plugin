"""W01: approval text or a check result injected outside a user instruction is refused."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib import lifecycle_transitions, task_effective
from tests.template_contract.support.transition_support import (
    COMPLETED_PACKAGE,
    fixture,
)

# The fixture's own seeded package carries the authorization row, so the
# verdicts depend on no live Spec Package.
SPEC = f"{COMPLETED_PACKAGE}/spec.md"
TASK = f"{COMPLETED_PACKAGE}/01.tasks/tsk-0001-seeded.md"
ROW = "| SPEC-0001 | draft->approved | "


class ApprovalInjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root, cls.registry = fixture()
        cls.task = cls.root / TASK
        control = cls.registry.lifecycle_controls.authorization
        columns = list(control["columns"])
        values = {
            "Artifact": "SPEC-0001",
            "Path": "draft->approved",
            "Approving instruction": "User on 2026-11-14: approve the seeded Spec",
            "Authority": "docs/00.workspace/04.quality/0001-approval-boundaries.md",
            "Evidence": TASK,
        }
        table = "\n".join(
            [
                f"#### {control['heading']}",
                "",
                "| " + " | ".join(columns) + " |",
                "| " + " | ".join("---" for _ in columns) + " |",
                "| " + " | ".join(values[c] for c in columns) + " |",
            ]
        )
        text = cls.task.read_text(encoding="utf-8")
        heading = "### Inputs and Authority\n\n"
        cls.original = text.replace(heading, heading + table + "\n\n", 1)
        assert cls.original != text, "the seeded Task has no authorization section"
        cls.task.write_text(cls.original, encoding="utf-8")
        # The fixture is shared and cached; give back the seeded text unchanged.
        cls.addClassCleanup(cls.task.write_text, text, encoding="utf-8")
        cls.spec = next(p for p in cls.registry.profiles if p.id == "sdlc:spec")

    def tearDown(self) -> None:
        self.task.write_text(self.original, encoding="utf-8")

    def check(self) -> str | None:
        return lifecycle_transitions._authorized_initial_evidence(
            self.registry,
            self.root,
            self.spec,
            SPEC,
            "SPEC-0001",
            "approved",
            "SPEC-0001-TSK-0001",
        )

    def with_instruction(self, instruction: str) -> str | None:
        line = next(l for l in self.original.splitlines() if l.startswith(ROW))
        cells = line.split(" | ")
        cells[2] = instruction
        self.task.write_text(
            self.original.replace(line, " | ".join(cells), 1), encoding="utf-8"
        )
        return self.check()

    def test_the_recorded_user_instruction_is_accepted(self) -> None:
        self.assertIsNone(self.check())

    def path_receipt(self, receipt_identity: str | None) -> str | None:
        path = ".agents/knowledge/glossary.md"
        selected = next(
            item for item in self.registry.profiles if item.id == "governance:knowledge"
        )
        self.assertEqual("path", selected.stable_identity.kind)
        line = next(item for item in self.original.splitlines() if item.startswith(ROW))
        replacement = (
            line.replace("SPEC-0001", receipt_identity, 1).replace(
                "draft->approved", "draft->in-review->active", 1
            )
            if receipt_identity is not None
            else ""
        )
        self.task.write_text(
            self.original.replace(line, replacement, 1), encoding="utf-8"
        )
        return lifecycle_transitions._authorized_initial_evidence(
            self.registry,
            self.root,
            selected,
            path,
            None,
            "active",
            "SPEC-0001-TSK-0001",
        )

    def test_path_identity_accepts_the_exact_canonical_path_receipt(self) -> None:
        self.assertIsNone(self.path_receipt(".agents/knowledge/glossary.md"))

    def test_path_identity_rejects_another_artifact_receipt(self) -> None:
        for identity in ("SPEC-0001", "docs/00.workspace/01.project/0002-glossary.md"):
            with self.subTest(identity=identity):
                self.assertEqual(
                    "authorization row for artifact is absent or ambiguous",
                    self.path_receipt(identity),
                )

    def test_path_identity_rejects_a_missing_receipt(self) -> None:
        self.assertEqual(
            "authorization row for artifact is absent or ambiguous",
            self.path_receipt(None),
        )

    def test_numbered_identity_still_requires_its_artifact_id(self) -> None:
        self.assertNotEqual("path", self.spec.stable_identity.kind)
        self.assertEqual(
            "no registered authorized initial status and owning Task",
            lifecycle_transitions._authorized_initial_evidence(
                self.registry,
                self.root,
                self.spec,
                SPEC,
                None,
                "approved",
                "SPEC-0001-TSK-0001",
            ),
        )

    def test_only_matching_task_ids_reach_effective_task_projection(self) -> None:
        unrelated = self.task.with_name("tsk-0002-unrelated.md")
        unrelated.write_text(
            self.original.replace(
                'artifact_id: "SPEC-0001-TSK-0001"',
                'artifact_id: "SPEC-0001-TSK-0002"',
                1,
            ),
            encoding="utf-8",
        )
        self.addCleanup(unrelated.unlink)
        self.task.write_text(
            self.original.replace(
                'artifact_id: "SPEC-0001-TSK-0001"',
                "artifact_id : 'SPEC-0001-TSK-0001'",
                1,
            ),
            encoding="utf-8",
        )
        with patch.object(
            task_effective, "effective_task", wraps=task_effective.effective_task
        ) as project:
            self.assertIsNone(self.check())
        self.assertEqual(
            [self.task], [call.kwargs["path"] for call in project.call_args_list]
        )

    def test_duplicate_effective_task_ids_are_refused(self) -> None:
        duplicate = self.task.with_name("tsk-0001-duplicate.md")
        duplicate.write_text(self.original, encoding="utf-8")
        self.addCleanup(duplicate.unlink)
        self.assertEqual("owning Task identity is absent or ambiguous", self.check())
        duplicate.write_text(
            self.original.replace('type: "sdlc/task"', 'type: "sdlc/spec"', 1),
            encoding="utf-8",
        )
        self.assertIsNone(self.check())

    def test_a_check_result_or_role_string_is_refused(self) -> None:
        for instruction in (
            "CI success on ci-global.yml",
            "Checks passed",
            "owner: Docs Governance",
            "_Checks passed_",
            "- [CI](https://example.invalid) passed",
            "Required status checks passed",
            "GitHub Actions run completed successfully",
            "Passed: all checks",
            "doc-readiness passed",
            "검사 통과",
            "LGTM",
            "Docs Governance",
            "Task owner: Docs Governance",
            "Approved by Docs Governance",
            "Reviewer: QA Inspector",
            "Auto-approved by the agent",
            "CI success on user-service",
            "LGTM, user",
            "owner: Docs Governance (user proxy)",
            "CI passed (user)",
            "CI green; user on-call notified",
        ):
            with self.subTest(instruction=instruction):
                self.assertIn(
                    "check result or role string", self.with_instruction(instruction)
                )

    def test_a_user_instruction_mentioning_ci_is_accepted(self) -> None:
        for instruction in (
            "User decision 2026-11-13: approve once CI passes",
            "Tests must pass before merge; the user approved on 2026-11-13",
            "Approver: the user, 2026-11-13 chat instruction",
            "Role activation change approved by the user on 2026-11-13",
            "PR checks ok, merge it (user message 2026-11-13)",
        ):
            with self.subTest(instruction=instruction):
                self.assertIsNone(self.with_instruction(instruction))

    def test_a_contradictory_second_row_is_refused(self) -> None:
        line = next(l for l in self.original.splitlines() if l.startswith(ROW))
        self.task.write_text(
            self.original.replace(
                line, line + "\n" + line.replace("User on", "Owner on"), 1
            ),
            encoding="utf-8",
        )
        self.assertIn("absent or ambiguous", self.check())

    def test_approval_text_outside_the_authorization_table_is_ignored(self) -> None:
        line = next(l for l in self.original.splitlines() if l.startswith(ROW))
        moved = self.original.replace(line + "\n", "", 1) + (
            "\nApproved by the user: SPEC-0001 draft->approved.\n"
        )
        self.task.write_text(moved, encoding="utf-8")
        self.assertIn("absent or ambiguous", self.check())

    def test_authority_without_approval_boundaries_is_refused(self) -> None:
        line = next(l for l in self.original.splitlines() if l.startswith(ROW))
        self.task.write_text(
            self.original.replace(
                line,
                line.replace(
                    "docs/00.workspace/04.quality/0001-approval-boundaries.md",
                    "CI green",
                ),
                1,
            ),
            encoding="utf-8",
        )
        self.assertIn("no current approval authority", self.check())


if __name__ == "__main__":
    unittest.main()
