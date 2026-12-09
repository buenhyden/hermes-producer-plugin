"""P08 freshness at spawn and plan checks for provider workers.

Each case builds a temporary Git repository and a synthetic request record under
its private directory; no live file of this repository is read or written.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import provider_workers as workers

BINDING = "b" * 64
REF = f"native:claude:{BINDING}:1"
RECORD = f".dispatch/native-brief/{BINDING}/current-request.json"
DIGEST = "a" * 64
REQUEST = {"path": RECORD, "request_ref": REF, "request_digest": DIGEST}
PROVIDER_UNIT = {"id": "A", "provider": {"name": "claude", "model": "model-x"}}


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


def commit(repo: Path, message: str) -> None:
    git(
        repo,
        "-c",
        "user.name=test",
        "-c",
        "user.email=test@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        message,
    )


def record(digest: str = DIGEST, state: str = "active") -> dict:
    """A synthetic current-request record in the request_brief contract shape."""
    return {
        "request_ref": REF,
        "request_revision": "1",
        "request_digest": digest,
        "state": state,
    }


class FreshnessTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name) / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "symbolic-ref", "HEAD", "refs/heads/main")
        commit(self.repo, "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        self.private = self.repo / ".dispatch"
        (self.repo / RECORD).parent.mkdir(parents=True)
        self.write(record())
        self.plan = {"branch": "main", "request": REQUEST, "units": [PROVIDER_UNIT]}

    def write(self, value: dict) -> None:
        (self.repo / RECORD).write_text(json.dumps(value), encoding="utf-8")

    def reason(self, plan: dict | None = None, base: str | None = None) -> str | None:
        return workers.stale_reason(
            self.repo, plan or self.plan, base or self.base, git, self.private
        )

    def test_matching_request_branch_and_head_are_fresh(self) -> None:
        self.assertIsNone(self.reason())

    def test_changed_digest_gives_reason(self) -> None:
        self.write(record(digest="b" * 64))
        self.assertIn("changed", self.reason())

    def test_withdrawn_request_gives_reason(self) -> None:
        self.write(record(state="withdrawn"))
        self.assertIn("withdrawn", self.reason())

    def test_missing_record_gives_reason(self) -> None:
        (self.repo / RECORD).unlink()
        self.assertIn("unavailable", self.reason())

    def test_malformed_record_gives_reason(self) -> None:
        (self.repo / RECORD).write_text("{", encoding="utf-8")
        self.assertIn("unavailable", self.reason())

    def test_a_non_canonical_record_gives_reason(self) -> None:
        # A copy elsewhere, even inside the private directory, is not current.
        copy = self.private / "copy.json"
        copy.write_text((self.repo / RECORD).read_text(), encoding="utf-8")
        for path in ("request.json", ".dispatch/copy.json", RECORD + "/../x"):
            with self.subTest(path=path):
                plan = {**self.plan, "request": {**REQUEST, "path": path}}
                self.assertIn("canonical", self.reason(plan))

    def test_a_symlinked_record_gives_reason(self) -> None:
        target = self.private / "elsewhere.json"
        (self.repo / RECORD).rename(target)
        (self.repo / RECORD).symlink_to(target)
        self.assertIn("unavailable", self.reason())

    def test_a_fifo_record_gives_reason_without_blocking(self) -> None:
        (self.repo / RECORD).unlink()
        os.mkfifo(self.repo / RECORD)
        self.assertIn("regular file", self.reason())

    def test_a_symlinked_record_directory_gives_reason(self) -> None:
        directory = (self.repo / RECORD).parent
        moved = self.private / "moved"
        directory.rename(moved)
        directory.symlink_to(moved)
        self.assertIn("symlink", self.reason())

    def test_an_oversized_record_gives_reason(self) -> None:
        self.write({**record(), "pad": "x" * 5000})
        self.assertIn("exceeds", self.reason())

    def test_other_branch_gives_reason(self) -> None:
        git(self.repo, "switch", "-q", "-c", "other")
        self.assertIn("branch", self.reason())

    def test_head_different_from_base_gives_reason(self) -> None:
        commit(self.repo, "next")
        self.assertIn("HEAD", self.reason())


class PlanTests(unittest.TestCase):
    def test_provider_plan_needs_owner_request_and_branch(self) -> None:
        full = {
            "units": [PROVIDER_UNIT],
            "integration_owner": "lead",
            "request": REQUEST,
            "branch": "main",
            "base": "c" * 40,
        }
        workers.check_plan(full)
        for key in ("integration_owner", "request", "branch", "base"):
            with self.subTest(missing=key):
                plan = {k: v for k, v in full.items() if k != key}
                with self.assertRaises(workers.ContractError):
                    workers.check_plan(plan)
        bad = (
            ("base", "HEAD"),  # would follow a branch that moved after the brief
            ("branch", 7),
            ("request", {**REQUEST, "path": ["x"]}),
            ("request", {**REQUEST, "path": "a\0b"}),
        )
        for key, value in bad:
            with (
                self.subTest(key=key, value=value),
                self.assertRaises(workers.ContractError),
            ):
                workers.check_plan({**full, key: value})

    def test_plan_without_provider_units_is_ignored(self) -> None:
        workers.check_plan({"units": [{"id": "A", "command": ["true"]}]})


if __name__ == "__main__":
    unittest.main()
