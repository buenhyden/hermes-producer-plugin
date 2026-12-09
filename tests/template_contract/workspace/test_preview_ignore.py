"""Release previews remain transient even when they copy repository ignore rules."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
import workspace_paths as path_references

GUIDES = (
    "_workspace/README.md",
    "_workspace/diagnostics/README.md",
    "_workspace/diagnostics/ci/README.md",
    "_workspace/diagnostics/validation/README.md",
    "_workspace/repo-support/README.md",
    "_workspace/repo-support/analysis/README.md",
    "_workspace/repo-support/previews/README.md",
)


class PreviewIgnoreTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_copied_ignore_rules_cannot_expose_nested_preview_payload(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(0, self.git(root, "init", "-q").returncode)
            shutil.copyfile(ROOT / ".gitignore", root / ".gitignore")
            for relative in GUIDES:
                guide = root / relative
                guide.parent.mkdir(parents=True, exist_ok=True)
                guide.write_text("registered guide\n", encoding="utf-8")
            self.assertEqual(0, self.git(root, "add", ".gitignore", *GUIDES).returncode)
            self.assertEqual(
                0,
                self.git(
                    root,
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "commit",
                    "-qm",
                    "base",
                ).returncode,
            )

            preview = root / "_workspace/repo-support/previews/release-fixture"
            preview.mkdir(parents=True)
            shutil.copyfile(ROOT / ".gitignore", preview / ".gitignore")
            for relative in GUIDES:
                guide = preview / relative
                guide.parent.mkdir(parents=True, exist_ok=True)
                guide.write_text("copied guide\n", encoding="utf-8")
            (preview / "generated.txt").write_text(
                "generated payload\n", encoding="utf-8"
            )

            for relative in GUIDES:
                with self.subTest(root_guide=relative):
                    self.assertEqual(
                        1,
                        self.git(
                            root, "check-ignore", "-q", "--no-index", relative
                        ).returncode,
                    )
            for relative in (*GUIDES, "generated.txt", ".gitignore"):
                with self.subTest(preview_payload=relative):
                    path = (
                        f"_workspace/repo-support/previews/release-fixture/{relative}"
                    )
                    self.assertEqual(
                        0,
                        self.git(
                            root, "check-ignore", "-q", "--no-index", path
                        ).returncode,
                    )
            status = self.git(root, "status", "--porcelain=v1", "--untracked-files=all")
            self.assertEqual(0, status.returncode, status.stderr)
            self.assertEqual("", status.stdout)


class PreviewIgnoreClassifierTests(unittest.TestCase):
    def validate_fixture(self, relative: str, content: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "--", relative], check=True)
            return path_references.validate_tracked_references(root)

    def test_registered_preview_glob_in_gitignore_is_not_an_output_owner(self) -> None:
        self.assertEqual(
            [],
            self.validate_fixture(
                ".gitignore", "/_workspace/repo-support/previews/*/\n"
            ),
        )

    def test_unregistered_gitignore_glob_still_fails_topology(self) -> None:
        errors = self.validate_fixture(
            ".gitignore", "/_workspace/repo-support/unknown/*/\n"
        )
        self.assertTrue(any("[TRACKED_TOPOLOGY]" in error for error in errors), errors)

    def test_registered_glob_in_producer_or_document_still_needs_owner(self) -> None:
        for relative, content in (
            (
                "scripts/producer.py",
                'OUTPUT = "_workspace/repo-support/previews/*/"\n',
            ),
            (
                "docs/current.md",
                "Write to `_workspace/repo-support/previews/*/`.\n",
            ),
        ):
            with self.subTest(relative=relative):
                errors = self.validate_fixture(relative, content)
                self.assertTrue(
                    any("[PATH_OWNERSHIP]" in error for error in errors), errors
                )


if __name__ == "__main__":
    unittest.main()
