"""Verify per-file REUSE MIT licensing boundaries for Producer-owned files."""

from __future__ import annotations

import fnmatch
import subprocess
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED_PREFIXES = (
    "scripts/",
    "tests/template_contract/",
    ".github/",
    ".agents/",
    ".claude/",
    ".codex/",
    "docs/",
)


class ReuseLicensingTests(unittest.TestCase):
    def test_reuse_toml_covers_only_verified_producer_files(self) -> None:
        reuse_path = ROOT / "REUSE.toml"
        self.assertTrue(reuse_path.is_file(), "REUSE.toml must exist")
        self.assertFalse(
            (ROOT / "LICENSE").exists(),
            "Root LICENSE must not imply repo-wide MIT while template files are separate",
        )
        data = tomllib.loads(reuse_path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("version"), 1)
        annotations = data.get("annotations") or []
        self.assertTrue(annotations, "REUSE.toml must declare annotations")

        tracked = set(
            subprocess.check_output(
                ["git", "-C", str(ROOT), "ls-files"], text=True
            ).splitlines()
        )
        # Include unstaged/new root Producer test file during pre-commit checks
        tracked.add("test_reuse_licensing.py")

        matched: set[str] = set()
        for ann in annotations:
            lic = ann["SPDX-License-Identifier"]
            lic_file = ROOT / "LICENSES" / f"{lic}.txt"
            self.assertTrue(lic_file.is_file(), f"Missing license text {lic_file}")
            self.assertIn("Permission is hereby granted", lic_file.read_text("utf-8"))
            for pattern in ann["path"]:
                if pattern.endswith("/**"):
                    prefix = pattern[:-3] + "/"
                    hits = [f for f in tracked if f.startswith(prefix)]
                else:
                    hits = [f for f in tracked if fnmatch.fnmatch(f, pattern)]
                self.assertTrue(hits, f"REUSE.toml pattern matched 0 files: {pattern}")
                matched.update(hits)

        leaks = [f for f in sorted(matched) if f.startswith(EXCLUDED_PREFIXES)]
        self.assertEqual(leaks, [], f"Excluded files matched by REUSE.toml: {leaks}")
        self.assertIn("producer/hermes-plugin/tools.py", matched)
        self.assertIn("source-lock.json", matched)
        for path in (
            "producer/publisher/attester.py",
            "producer/attester/install.py",
            "prompt/research-submission-prompt.txt",
            "tests/application/attester/check-hermes-candidate.py",
        ):
            self.assertIn(path, matched)
        self.assertIn("install_producer_windows.py", matched)
        self.assertIn("test_reuse_licensing.py", matched)


if __name__ == "__main__":
    unittest.main(verbosity=2)
