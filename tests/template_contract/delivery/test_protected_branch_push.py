"""The pre-push guard refuses main and dev and allows every other ref."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/harness/protected-branch-push.py"
Z40 = "0" * 40
SHA = "a" * 40


def run(stdin: str = "", remote: str | None = None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "PRE_COMMIT_REMOTE_BRANCH"}
    if remote is not None:
        env["PRE_COMMIT_REMOTE_BRANCH"] = remote
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=stdin,
        capture_output=True,
        text=True,
        env=env,
    )


class ProtectedBranchPushTests(unittest.TestCase):
    def test_git_stdin_refuses_main_dev_and_their_deletion(self) -> None:
        for line in (
            f"refs/heads/x {SHA} refs/heads/main {Z40}",
            f"refs/heads/dev {SHA} refs/heads/dev {SHA}",
            f"(delete) {Z40} refs/heads/main {SHA}",
            f"refs/heads/x {SHA} refs/heads/feat {Z40}\nrefs/heads/x {SHA} refs/heads/dev {Z40}",
        ):
            with self.subTest(line=line):
                result = run(line + "\n")
                self.assertEqual(1, result.returncode)
                self.assertIn("refused", result.stderr)

    def test_git_stdin_allows_work_branches_and_tags(self) -> None:
        for remote in (
            "refs/heads/docs/spec-0097-w04-generation-nine",
            "refs/heads/feature/main",
            "refs/heads/maintenance",
            "refs/tags/v1.2.3",
        ):
            with self.subTest(remote=remote):
                result = run(f"refs/heads/x {SHA} {remote} {Z40}\n")
                self.assertEqual(0, result.returncode, result.stderr)

    def test_pre_commit_environment(self) -> None:
        self.assertEqual(1, run(remote="refs/heads/main").returncode)
        self.assertEqual(1, run(remote="refs/heads/dev").returncode)
        self.assertEqual(0, run(remote="refs/heads/docs/x").returncode)
        self.assertEqual(0, run(remote="refs/tags/v1.0.0").returncode)

    def test_git_expands_every_spelling_to_the_protected_ref(self) -> None:
        """Git passes the fully qualified remote ref to pre-push, whatever the
        refspec spelling, so the guard sees refs/heads/main in each case."""

        import shlex
        import tempfile

        def git(cwd, *args):
            return subprocess.run(
                ["git", "-C", str(cwd), *args], capture_output=True, text=True
            )

        with tempfile.TemporaryDirectory() as tmp:
            remote, work = Path(tmp, "remote.git"), Path(tmp, "work")
            git(tmp, "init", "-q", "--bare", str(remote))
            git(tmp, "init", "-q", "-b", "main", str(work))
            for key, value in (("user.email", "t@example.invalid"), ("user.name", "t")):
                git(work, "config", key, value)
            hook = work / ".git/hooks/pre-push"
            hook.write_text(
                f"#!/bin/sh\nexec {shlex.quote(sys.executable)} "
                f"{shlex.quote(str(SCRIPT))}\n",
                encoding="utf-8",
            )
            hook.chmod(0o755)
            git(work, "commit", "-q", "--allow-empty", "-m", "c")
            git(work, "remote", "add", "origin", str(remote))
            git(work, "branch", "x")
            for args in (
                ("origin", "HEAD:main"),
                ("origin", "x:refs/heads/main"),
                ("origin", "main"),
                ("origin", "x:dev"),
            ):
                with self.subTest(refspec=" ".join(args)):
                    result = git(work, "push", *args)
                    self.assertNotEqual(0, result.returncode, result.stderr)
                    self.assertIn("refused", result.stderr)
            self.assertEqual(0, git(work, "push", "origin", "x:feat").returncode)

    def test_hook_is_installed_at_pre_push(self) -> None:
        config = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
        self.assertIn("entry: python3 scripts/harness/protected-branch-push.py", config)
        block = config.split("id: protected-branch-push", 1)[1].split("- repo:", 1)[0]
        self.assertIn("stages: [pre-push]", block)


if __name__ == "__main__":
    unittest.main()
