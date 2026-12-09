"""A generation-9 Task resolves a FAIL and completes with a real review row."""

from __future__ import annotations

import unittest

from tests.template_contract.support import generation_nine_fixture as f

import task_evidence  # noqa: E402

SHA = "a" * 40
REVIEW = "Independent read-only review by code-reviewer of EVD-0001 and EVD-0002"


def rows(review_tool: str = REVIEW) -> str:
    return (
        f.result("EVD-0001", SHA, result="FAIL", exit_code="1")
        + f.result("EVD-0002", SHA, resolves="EVD-0001")
        + f.result("EVD-0003", SHA, method="review", exit_code="n/a").replace(
            "python3 3.12", review_tool
        )
    )


def completed(review_tool: str = REVIEW) -> str:
    text = f.task(
        rows(review_tool),
        f.decision(evidence="EVD-0002; EVD-0003"),
        final=SHA,
        status="completed",
    )
    return text.replace(
        "Independent review of the same guarantee.",
        "Independent review by code-reviewer confirmed that EVD-0002 resolves "
        "EVD-0001 for the same guarantee and input.",
    ).replace("| Met |", "| EVD-0002 resolves EVD-0001, reviewed by EVD-0003 |")


class GenerationNineCompletionTests(unittest.TestCase):
    def test_fail_pass_and_independent_review_complete(self) -> None:
        task = task_evidence.effective_task(completed())
        self.assertTrue(task.valid, task.issues)
        self.assertEqual(("completed", True), (task.state, task.complete))
        self.assertNotIn(
            True,
            ["lacks independent semantic review" in i for i in task.issues],
        )

    def test_a_review_row_that_names_no_independent_reviewer_does_not_resolve(
        self,
    ) -> None:
        task = task_evidence.effective_task(completed("code-reviewer notes"))
        self.assertTrue(
            any("lacks independent semantic review" in i for i in task.issues),
            task.issues,
        )


if __name__ == "__main__":
    unittest.main()
