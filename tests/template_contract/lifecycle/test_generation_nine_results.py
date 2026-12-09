"""Generation-9 Results bind every PASS to the candidate it actually ran on."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.template_contract.support import generation_nine_fixture as f

import task_evidence  # noqa: E402
import task_generation9  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


def check(text: str, root: Path | None = None):
    return task_generation9.apply_generation9(
        text, task_evidence.effective_task(text), root=root
    )


class GenerationNineResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name)
        cls.base, cls.final, cls.unrelated = f.git_repo(cls.root)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def issues(self, row: str, final: str | None = None) -> tuple[str, ...]:
        text = f.task(row, f.decision(), final=final or self.final)
        return check(text, self.root).issues

    def test_ancestor_and_equal_candidates_pass(self) -> None:
        for candidate in (self.base, self.final):
            with self.subTest(candidate=candidate):
                self.assertEqual((), self.issues(f.result("EVD-0001", candidate)))

    def test_pass_from_a_different_candidate_is_rejected(self) -> None:
        issues = self.issues(f.result("EVD-0001", self.unrelated))
        self.assertTrue(any("not an ancestor" in issue for issue in issues), issues)

    def test_nonexistent_candidate_is_rejected(self) -> None:
        issues = self.issues(f.result("EVD-0001", "b" * 40))
        self.assertTrue(any("does not exist" in issue for issue in issues), issues)

    def test_hand_written_pass_without_command_or_exit_is_rejected(self) -> None:
        issues = self.issues(
            f.result("EVD-0001", self.final, command="none", exit_code="n/a")
        )
        self.assertTrue(any("names no command" in issue for issue in issues), issues)
        self.assertTrue(any("Exit must be" in issue for issue in issues), issues)

    def test_a_run_that_did_not_happen_may_have_no_exit(self) -> None:
        not_run = f.result("EVD-0001", self.final, result="NOT_RUN", exit_code="n/a")
        self.assertFalse(
            any("Exit must be" in issue for issue in self.issues(not_run)),
        )
        failed = f.result("EVD-0001", self.final, result="FAIL", exit_code="n/a")
        self.assertTrue(
            any("Exit must be" in issue for issue in self.issues(failed)),
        )

    def test_automated_row_cannot_claim_independent_review(self) -> None:
        row = f.result("EVD-0001", self.final).replace(
            "python3 3.12", "independent review by code-reviewer"
        )
        self.assertTrue(
            any("cannot claim independent review" in i for i in self.issues(row))
        )

    def test_automated_command_must_be_one_command(self) -> None:
        for command in ("see the log", "`a` and `b`", "`python3 -m x && python3 -m y`"):
            with self.subTest(command=command):
                row = f.result(
                    "EVD-0001",
                    self.final,
                    result="FAIL",
                    exit_code="1",
                    command=command,
                )
                self.assertTrue(
                    any("one command" in i for i in self.issues(row)), self.issues(row)
                )

    def test_pass_with_nonzero_exit_is_rejected(self) -> None:
        issues = self.issues(f.result("EVD-0001", self.final, exit_code="1"))
        self.assertTrue(
            any("exit 1 is not a pass" in issue for issue in issues), issues
        )

    def test_tree_candidate_on_an_automated_pass_is_rejected(self) -> None:
        issues = self.issues(f.result("EVD-0001", "tree:" + "c" * 40))
        self.assertTrue(any("40-hex candidate commit" in i for i in issues), issues)

    def test_pass_citing_an_adr_as_run_record_is_rejected(self) -> None:
        location = "[ADR](../../../02.architecture/decisions/0001-x.md)"
        issues = self.issues(f.result("EVD-0001", self.final, location=location))
        self.assertTrue(any("ADR as its run record" in i for i in issues), issues)

    def test_pass_without_final_candidate_is_rejected(self) -> None:
        text = f.task(f.result("EVD-0001", self.base), f.decision(), final=None)
        issues = check(text, self.root).issues
        self.assertTrue(any("no Final candidate" in i for i in issues), issues)

    def test_shallow_clone_reports_unavailable(self) -> None:
        import subprocess

        with tempfile.TemporaryDirectory() as clone:
            subprocess.run(
                ["git", "clone", "-q", "--depth", "1", f"file://{self.root}", clone],
                check=True,
                capture_output=True,
            )
            text = f.task(
                f.result("EVD-0001", self.base), f.decision(), final=self.final
            )
            issues = check(text, Path(clone)).issues
        self.assertTrue(any("shallow clone" in i for i in issues), issues)

    def _tree(self) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), "rev-parse", f"{self.final}^{{tree}}"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    def test_review_cites_its_reviewed_commit_and_a_real_tree(self) -> None:
        ok = f.result(
            "EVD-0001",
            f"{self.final}; tree:{self._tree()}",
            method="review",
            exit_code="n/a",
        )
        self.assertEqual((), self.issues(ok))
        for candidate, message in (
            ("tree:" + "c" * 40, "cites no reviewed candidate commit"),
            (f"{self.final}; tree:{'c' * 40}", "does not resolve to a tree"),
            (self.unrelated, "not an ancestor of the Final candidate"),
        ):
            with self.subTest(candidate=candidate):
                row = f.result("EVD-0001", candidate, method="review", exit_code="n/a")
                issues = self.issues(row)
                self.assertTrue(any(message in i for i in issues), issues)

    def test_a_review_pass_with_a_failing_exit_is_rejected(self) -> None:
        row = f.result("EVD-0001", self.final, method="review", exit_code="3")
        self.assertTrue(any("n/a or 0" in i for i in self.issues(row)))

    def test_final_candidate_is_a_full_sha_reachable_from_head(self) -> None:
        row = f.result("EVD-0001", self.base)
        for final, message in (
            ("HEAD", "full 40-hex commit SHA"),
            (self.unrelated, "not reachable from HEAD"),
        ):
            with self.subTest(final=final):
                issues = self.issues(row, final=final)
                self.assertTrue(any(message in i for i in issues), issues)

    def test_an_older_candidate_cannot_close_a_newer_failure(self) -> None:
        rows = f.result("EVD-0001", self.final, result="FAIL", exit_code="1")
        older = rows + f.result("EVD-0002", self.base, resolves="EVD-0001")
        issues = check(
            f.task(older, f.decision(acceptance="pending"), final=self.final), self.root
        ).issues
        self.assertTrue(any("does not descend from" in i for i in issues), issues)
        same = rows + f.result("EVD-0002", self.final, resolves="EVD-0001")
        issues = check(
            f.task(same, f.decision(acceptance="pending"), final=self.final), self.root
        ).issues
        self.assertFalse(any("does not descend from" in i for i in issues), issues)

    def test_generation_eight_body_is_untouched(self) -> None:
        text = f.task(f.result("EVD-0001", "b" * 40), f.decision(), final=None)
        eight = text.replace(f.RESULTS_HEADER, "").replace(f.DECISIONS_HEADER, "")
        base = task_evidence.effective_task(eight)
        self.assertIs(
            base, task_generation9.apply_generation9(eight, base, root=self.root)
        )


if __name__ == "__main__":
    unittest.main()
