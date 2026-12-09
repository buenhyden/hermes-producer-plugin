"""P04 Task evidence identifies dependencies without universal SHA pins."""

from __future__ import annotations

import re
from pathlib import Path
import tempfile
import unittest

from tests.template_contract.documents.test_common_identifier_semantics import envelope
from tests.template_contract.support import generation_nine_fixture as fixture
import task_evidence
import task_generation9

SOURCE_TREES = ()


def wrapped(source: str) -> str:
    _, fields, body = source.split("---", 2)
    payload = re.sub(r"(?m)^(#{2,4})(?= )", lambda match: "##" + match[1], body)
    payload = re.sub(r"(?m)^# .+\n", "", payload, count=1)
    return "---" + fields + "---\n\n" + envelope(payload)


class CommonEvidenceInputTests(unittest.TestCase):
    def source(
        self, target="fixture: input-boundary; parser settings unchanged", **kwargs
    ):
        decision = fixture.decision(
            intent="undecided", acceptance="pending", accepted_by="none"
        )
        return wrapped(
            fixture.task(
                fixture.result("EVD-0001", target, **kwargs), decision, final=None
            )
        )

    def test_description_identifies_input_without_final_candidate_or_sha(self):
        task = task_evidence.effective_task(self.source())
        self.assertTrue(task.valid, task.issues)
        self.assertFalse(task.complete)

    def test_unidentified_input_is_rejected(self):
        for value in ("none", "HEAD", "latest", "{{INPUT}}", "TBD"):
            with self.subTest(value=value):
                task = task_evidence.effective_task(self.source(value))
                self.assertFalse(task.valid)
                self.assertTrue(
                    any("identified input" in issue for issue in task.issues),
                    task.issues,
                )

    def test_unexecuted_pass_and_nonzero_exit_remain_rejected(self):
        for kwargs in ({"command": "none"}, {"exit_code": "1"}):
            with self.subTest(kwargs=kwargs):
                task = task_evidence.effective_task(self.source(**kwargs))
                self.assertFalse(task.valid)

    def test_explicit_git_inputs_are_checked_when_a_commit_is_supplied(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _base, final, _unrelated = fixture.git_repo(root)
            good = self.source(final)
            checked = task_generation9.apply_generation9(
                good, task_evidence.effective_task(good), root=root
            )
            self.assertTrue(checked.valid, checked.issues)
            bad = self.source("b" * 40)
            checked = task_generation9.apply_generation9(
                bad, task_evidence.effective_task(bad), root=root
            )
            self.assertFalse(checked.valid)
            self.assertTrue(
                any(
                    "input commit" in issue and "does not exist" in issue
                    for issue in checked.issues
                ),
                checked.issues,
            )

    def test_missing_tool_and_settings_are_not_an_observed_pass(self):
        source = self.source().replace("python3 3.12", "none")
        task = task_evidence.effective_task(source)
        self.assertFalse(task.valid)
        self.assertTrue(
            any("tools and settings" in issue for issue in task.issues), task.issues
        )

    def test_explicit_git_labels_cannot_hide_a_malformed_identity(self):
        for value in ("commit:abc", "tree:abc"):
            with self.subTest(value=value):
                task = task_evidence.effective_task(self.source(value))
                self.assertFalse(task.valid)
                self.assertTrue(
                    any("malformed Git input" in issue for issue in task.issues),
                    task.issues,
                )

    def test_document_activity_or_pass_does_not_accept_a_criterion(self):
        task = task_evidence.effective_task(self.source())
        self.assertTrue(task.valid, task.issues)
        self.assertFalse(task.complete)
        self.assertTrue(
            all(decision[1] == "pending" for decision in task.criterion_decisions)
        )

    def test_required_failure_and_missing_decider_remain_invalid(self):
        failed = fixture.result(
            "EVD-0001", "fixture: negative-boundary", result="FAIL", exit_code="1"
        )
        for decision in (fixture.decision(), fixture.decision(accepted_by="none")):
            with self.subTest(decision=decision):
                source = wrapped(fixture.task(failed, decision, final=None))
                task = task_evidence.effective_task(source)
                self.assertFalse(task.valid)
                self.assertTrue(
                    any(
                        "required EVD-0001 is open" in issue or "Accepted By" in issue
                        for issue in task.issues
                    ),
                    task.issues,
                )

    def test_a_partial_outer_cannot_bypass_legacy_evidence_guards(self):
        source = (
            fixture.task(
                fixture.result("EVD-0001", "fixture: concrete-input"),
                fixture.decision(
                    intent="undecided", acceptance="pending", accepted_by="none"
                ),
                final=None,
            )
            + "\n## 문서 개요\n"
        )
        task = task_evidence.effective_task(source)
        self.assertFalse(task.valid)
        self.assertTrue(
            any("common outer" in issue for issue in task.issues), task.issues
        )

    def test_local_criterion_cannot_be_reassigned_to_another_specs_same_number(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for number in ("0001", "0002"):
                package = root / f"docs/03.specs/{number}-synthetic"
                package.mkdir(parents=True)
                (package / "spec.md").write_text(
                    f"artifact_id: SPEC-{number}\nAC-0001 is this Spec's criterion.\n"
                )
                peer = package / "01.tasks/tsk-0002-peer.md"
                peer.parent.mkdir()
                peer.write_text(
                    fixture.task(
                        fixture.result(
                            "EVD-0001", "fixture: bounded-input", criteria="AC-0001"
                        ),
                        fixture.decision(
                            criterion="AC-0001",
                            intent="undecided",
                            acceptance="pending",
                            accepted_by="none",
                        ),
                        final=None,
                    ).replace("SPEC-0097", f"SPEC-{number}")
                )
            decision = dict(
                zip(
                    (
                        "Criterion",
                        "Intent",
                        "Acceptance",
                        "Evidence",
                        "Decision",
                        "Accepted By",
                        "Current Owner",
                        "Reassigned To",
                    ),
                    (
                        "AC-0001",
                        "not-required",
                        "not-required",
                        "none",
                        "Move scope",
                        "Human owner",
                        "Docs Governance",
                        "SPEC-0002-TSK-0002",
                    ),
                )
            )
            issues, _reassigned, _unowned = task_generation9._decision_issues(
                [decision], [], root, set(), "SPEC-0001-TSK-0001"
            )
            self.assertTrue(any("owning Spec" in issue for issue in issues), issues)
            decision["Reassigned To"] = "SPEC-0001-TSK-0002"
            self.assertEqual(
                [],
                task_generation9._decision_issues(
                    [decision], [], root, set(), "SPEC-0001-TSK-0001"
                )[0],
            )

    def test_cross_task_evidence_cannot_borrow_another_specs_same_local_criterion(self):
        from scripts.lib.task_generation7 import _qualified_evidence
        from tests.template_contract.lifecycle.test_generation_seven_task_rows import (
            TASK,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture.git_repo(root)
            for number in ("0001", "0002"):
                package = root / f"docs/03.specs/{number}-synthetic"
                tasks = package / "01.tasks"
                tasks.mkdir(parents=True)
                (package / "spec.md").write_text(
                    f'---\ntype: "sdlc/spec"\nartifact_id: "SPEC-{number}"\nstatus: "approved"\n---\n'
                    "## Acceptance Criteria\n| ID | Observable result | Requirement ID |\n"
                    "| --- | --- | --- |\n| AC-0001 | Its own check. | REQ-0001-FR-0001 |\n",
                    encoding="utf-8",
                )
                (package / "plan.md").write_text(
                    f'---\ntype: "sdlc/plan"\nartifact_id: "SPEC-{number}-PLAN-0001"\n'
                    f'parent_ids: ["SPEC-{number}"]\nstatus: "approved"\n---\n'
                    "## Work Breakdown\n### Work Units\n"
                    "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                    "| --- | --- | --- | --- | --- | --- |\n"
                    "| WU4 | AC-0001 | Bounded check | none | Task 4 | unit check |\n",
                    encoding="utf-8",
                )
                peer = tasks / "tsk-0004-peer.md"
                peer.write_text(
                    TASK.replace("AC-0180-04", "AC-0001").replace(
                        "SPEC-0180", f"SPEC-{number}"
                    ),
                    encoding="utf-8",
                )
            owner = root / "docs/03.specs/0001-synthetic/01.tasks/tsk-0001-owner.md"
            same = _qualified_evidence(
                "SPEC-0001-TSK-0004::EVD-0002", "AC-0001", root, owner, None
            )
            self.assertIsNotNone(same)
            foreign = _qualified_evidence(
                "SPEC-0002-TSK-0004::EVD-0002", "AC-0001", root, owner, None
            )
            self.assertIsNone(foreign)

    def test_legacy_generation_nine_keeps_its_original_commit_requirement(self):
        source = fixture.task(
            fixture.result("EVD-0001", "fixture: input-boundary"),
            fixture.decision(),
            final=None,
        )
        task = task_evidence.effective_task(source)
        self.assertTrue(any("40-hex" in issue for issue in task.issues), task.issues)


if __name__ == "__main__":
    unittest.main()
