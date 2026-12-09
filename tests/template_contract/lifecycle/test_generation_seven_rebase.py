#!/usr/bin/env python3
"""Verify the owner-reviewed generation-7 rebase of a completed Task's proof."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts.lib.task_rebase_v7 import rebased_proof

PACKAGE = "docs/03.specs/0099-sample"
TARGET = f"{PACKAGE}/01.tasks/tsk-0001-done.md"
OWNER = f"{PACKAGE}/01.tasks/tsk-0002-owner.md"
EVIDENCE_HEADER = (
    "| Evidence | Criteria | Work Unit | Check | Input | Result | Location "
    "| Required | Resolves |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
)


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True
    ).stdout.strip()


def _task(status: str, body: str = "") -> str:
    return f'---\nstatus: "{status}"\n---\n\n## Work Log\n\n{body}\n'


def _owner(rows: str, result: str = "PASS") -> str:
    return (
        '---\nstatus: "in-progress"\n---\n\n## Work Log\n\n### Authority Rebase\n\n'
        "| Task | Proof | Rebased | Review |\n| --- | --- | --- | --- |\n"
        f"{rows}\n## Evidence\n\n{EVIDENCE_HEADER}"
        f"| EVD-0001 | AC-0099-01 | WU1 | Owner review | rebase | {result} "
        "| [Work Log](#work-log) | true | none |\n"
    )


class GenerationSevenRebaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        _git(self.root, "init", "-q")
        _git(self.root, "config", "user.email", "t@example.invalid")
        _git(self.root, "config", "user.name", "t")
        self.commit(TARGET, _task("completed", "first"))
        self.proof = _git(self.root, "rev-parse", "HEAD")
        self.commit(TARGET, _task("completed", "first, with a later row"))
        self.rebased = _git(self.root, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def commit(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", relative)

    def row(self, task: str = "SPEC-0099-TSK-0001", proof: str | None = None) -> str:
        proof = proof or self.proof[:8]
        return f"| {task} | `{proof}` | `{self.rebased[:8]}` | EVD-0001 |\n"

    def resolve(self) -> str | None:
        return rebased_proof(self.root, self.root / TARGET, self.proof)

    def test_a_reviewed_row_moves_the_proof_to_the_later_revision(self) -> None:
        self.assertIsNone(self.resolve())
        self.commit(OWNER, _owner(self.row()))
        self.assertEqual(self.rebased, self.resolve())
        head = _git(self.root, "rev-parse", "HEAD")
        self.assertEqual(
            self.rebased,
            rebased_proof(self.root, self.root / TARGET, self.proof, head),
        )

    def test_a_failed_review_or_a_wrong_proof_rebases_nothing(self) -> None:
        self.commit(OWNER, _owner(self.row(), result="FAIL"))
        self.assertIsNone(self.resolve())
        self.commit(OWNER, _owner(self.row(proof=self.rebased[:8])))
        self.assertIsNone(self.resolve())

    def test_self_duplicate_and_nested_rebases_are_rejected(self) -> None:
        self.commit(OWNER, _owner(self.row() + self.row()))
        self.assertIsNone(self.resolve())
        self.commit(OWNER, _owner(self.row() + self.row(task="SPEC-0099-TSK-0002")))
        self.assertIsNone(self.resolve())

    def test_a_rebased_revision_where_the_task_is_unfinished_is_rejected(self) -> None:
        self.commit(TARGET, _task("in-progress", "reopened"))
        self.rebased = _git(self.root, "rev-parse", "HEAD")
        self.commit(OWNER, _owner(self.row()))
        self.assertIsNone(self.resolve())


if __name__ == "__main__":
    unittest.main()
