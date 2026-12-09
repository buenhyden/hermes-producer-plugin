"""Generation-9 acceptance names its decider and never outruns an open FAIL."""

from __future__ import annotations

import unittest

from tests.template_contract.support import generation_nine_fixture as f

import task_evidence  # noqa: E402

SHA = "a" * 40
FAIL = f.result("EVD-0001", SHA, result="FAIL", exit_code="1")


class GenerationNineAcceptanceTests(unittest.TestCase):
    def test_accepted_beside_an_open_required_fail_is_rejected_at_any_status(
        self,
    ) -> None:
        for status in ("in-progress", "ready", "blocked", "draft"):
            with self.subTest(status=status):
                text = f.task(FAIL, f.decision(), final=SHA, status=status)
                task = task_evidence.effective_task(text)
                self.assertFalse(task.valid)
                self.assertTrue(
                    any("required EVD-0001 is open" in i for i in task.issues),
                    task.issues,
                )

    def test_accept_intent_with_pending_acceptance_is_valid(self) -> None:
        text = f.task(FAIL, f.decision(acceptance="pending"), final=SHA)
        task = task_evidence.effective_task(text)
        self.assertTrue(task.valid, task.issues)

    def test_later_pass_resolving_the_fail_allows_acceptance(self) -> None:
        rows = FAIL + f.result("EVD-0002", SHA, resolves="EVD-0001")
        text = f.task(rows, f.decision(evidence="EVD-0002"), final=SHA)
        self.assertTrue(task_evidence.effective_task(text).valid)

    def test_decision_without_accepted_by_is_rejected(self) -> None:
        text = f.task(
            f.result("EVD-0001", SHA), f.decision(accepted_by="none"), final=SHA
        )
        issues = task_evidence.effective_task(text).issues
        self.assertTrue(any("names no Accepted By" in i for i in issues), issues)

    def test_undecided_intent_needs_no_decider(self) -> None:
        text = f.task(
            FAIL,
            f.decision(intent="undecided", acceptance="pending", accepted_by="none"),
            final=SHA,
        )
        self.assertTrue(task_evidence.effective_task(text).valid)

    def test_accepted_without_accept_intent_is_rejected(self) -> None:
        text = f.task(f.result("EVD-0001", SHA), f.decision(intent="reject"), final=SHA)
        issues = task_evidence.effective_task(text).issues
        self.assertTrue(any("without accept intent" in i for i in issues), issues)

    def test_accepted_with_no_result_row_is_rejected(self) -> None:
        other = f.result("EVD-0001", SHA, criteria="AC-0097-02")
        text = f.task(other, f.decision(), final=SHA)
        issues = task_evidence.effective_task(text).issues
        self.assertTrue(any("no result row" in i for i in issues), issues)

    def test_reassignment_to_self_or_while_accepted_is_rejected(self) -> None:
        row = f.result("EVD-0001", SHA)
        for decision, message in (
            (
                f.decision(
                    intent="not-required",
                    acceptance="not-required",
                    reassigned="SPEC-0097-TSK-0001",
                ),
                "reassigned to its own Task",
            ),
            (
                f.decision(reassigned="SPEC-0097-TSK-0002"),
                "both accepted and reassigned",
            ),
        ):
            with self.subTest(message=message):
                issues = task_evidence.effective_task(
                    f.task(row, decision, final=SHA)
                ).issues
                self.assertTrue(any(message in i for i in issues), issues)

    def test_a_pass_for_another_scope_does_not_resolve_a_failure(self) -> None:
        rows = FAIL + f.result(
            "EVD-0002", SHA, resolves="EVD-0001", criteria="AC-0097-02"
        )
        text = f.task(rows, f.decision(evidence="EVD-0002"), final=SHA)
        issues = task_evidence.effective_task(text).issues
        self.assertTrue(any("required EVD-0001 is open" in i for i in issues), issues)


if __name__ == "__main__":
    unittest.main()
