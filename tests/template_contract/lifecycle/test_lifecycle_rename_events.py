"""A renamed document's status move is still checked against its event."""

from __future__ import annotations

import re
import shutil
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from scripts.lib.document_contracts import load_registry
from scripts.lib.lifecycle_events import range_findings
from scripts.lib.lifecycle_transitions import changed_transition_diagnostics
from scripts.validation.transitions import validate_transitions

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = "docs/99.templates/registry.json"
GUIDE = "docs/02.architecture/02.decisions/0031-canonical-hermes-source.md"
RENAMED = "docs/02.architecture/02.decisions/0031-canonical-source.md"


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=True
    ).stdout.strip()


class RenameEventTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._clone = tempfile.TemporaryDirectory()
        cls.source = Path(cls._clone.name) / "repo"
        subprocess.run(
            ["git", "clone", "-q", str(ROOT), str(cls.source)],
            check=True,
            capture_output=True,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls._clone.cleanup()

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "repo"
        shutil.copytree(self.source, self.root, symlinks=True)
        git(self.root, "config", "user.email", "test@example.invalid")
        git(self.root, "config", "user.name", "Test")
        # The moves below start from a proposal, whatever the real record says now.
        guide = self.root / GUIDE
        guide.write_text(
            re.sub(
                r'^status: "[a-z]+"',
                'status: "proposed"',
                guide.read_text(encoding="utf-8"),
                count=1,
                flags=re.M,
            ),
            encoding="utf-8",
        )
        git(self.root, "commit", "-q", "--allow-empty", "-am", "start from a proposal")
        self.base = git(self.root, "rev-parse", "HEAD")
        self.registry, diagnostics = load_registry(
            self.root / REGISTRY, repo_root=self.root
        )
        assert self.registry is not None, diagnostics

    def rename_and_move(self, *, owner_change: bool) -> None:
        git(self.root, "mv", GUIDE, RENAMED)
        path = self.root / RENAMED
        text = path.read_text(encoding="utf-8").replace(
            'status: "proposed"', 'status: "rejected"', 1
        )
        if owner_change:
            # A raised version, so only the event check can object.
            text = text.replace('owner: "', 'owner: "Someone else, was ', 1)
            version = text.split('version: "', 1)[1].split('"', 1)[0]
            major, minor, _ = version.split(".")
            text = text.replace(
                f'version: "{version}"', f'version: "{major}.{int(minor) + 1}.0"', 1
            )
        path.write_text(text, encoding="utf-8")

    def test_rename_with_an_undeclared_field_change_is_rejected(self) -> None:
        self.rename_and_move(owner_change=True)
        reasons = [
            str(item.message) + str(item.actual)
            for item in changed_transition_diagnostics(self.registry, self.root)
        ]
        self.assertTrue(any("may not change" in r for r in reasons), reasons)

    def test_rename_with_only_a_status_move_passes(self) -> None:
        self.rename_and_move(owner_change=False)
        self.assertEqual([], changed_transition_diagnostics(self.registry, self.root))

    def test_range_check_sees_a_downgrade_across_commits(self) -> None:
        path = self.root / GUIDE
        text = path.read_text(encoding="utf-8")
        version = text.split('version: "', 1)[1].split('"', 1)[0]
        path.write_text(
            text.replace(f'version: "{version}"', 'version: "0.0.1"', 1),
            encoding="utf-8",
        )
        git(self.root, "-c", "core.hooksPath=/dev/null", "commit", "-qam", "down")
        findings = range_findings(self.root, self.base)
        self.assertTrue(any("never goes down" in f for f in findings), findings)

    def test_range_check_compares_from_the_merge_base(self) -> None:
        """M10: a base branch that moved ahead is not read as a downgrade."""
        git(self.root, "checkout", "-q", "-b", "moved-base")
        path = self.root / GUIDE
        text = path.read_text(encoding="utf-8")
        version = text.split('version: "', 1)[1].split('"', 1)[0]
        major, minor, _ = version.split(".")
        path.write_text(
            text.replace(
                f'version: "{version}"', f'version: "{major}.{int(minor) + 1}.0"', 1
            )
            + "\nA later base-only paragraph.\n",
            encoding="utf-8",
        )
        git(self.root, "-c", "core.hooksPath=/dev/null", "commit", "-qam", "ahead")
        git(self.root, "checkout", "-q", self.base)
        self.assertEqual([], range_findings(self.root, "moved-base"))

    def test_clean_candidate_rejects_an_authored_invalid_increment(self) -> None:
        path = self.root / GUIDE
        text = path.read_text(encoding="utf-8")
        previous = text.split('version: "', 1)[1].split('"', 1)[0]
        major = int(previous.split(".", 1)[0])
        path.write_text(
            text.replace(f'version: "{previous}"', f'version: "{major + 1}.1.0"', 1),
            encoding="utf-8",
        )
        git(self.root, "-c", "core.hooksPath=/dev/null", "commit", "-qam", "increment")
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        output = StringIO()
        with redirect_stdout(output):
            status = validate_transitions(self.root, base=self.base)
        self.assertEqual(1, status, output.getvalue())
        self.assertIn("must reset MINOR and PATCH", output.getvalue())

    def test_clean_candidate_checks_each_valid_revision_as_its_own_increment(
        self,
    ) -> None:
        path = self.root / GUIDE
        text = path.read_text(encoding="utf-8")
        previous = text.split('version: "', 1)[1].split('"', 1)[0]
        major = int(previous.split(".", 1)[0]) + 1
        for current in (f"{major}.0.0", f"{major}.0.1"):
            path.write_text(
                text.replace(f'version: "{previous}"', f'version: "{current}"'),
                encoding="utf-8",
            )
            git(self.root, "-c", "core.hooksPath=/dev/null", "commit", "-qam", current)
        head = git(self.root, "rev-parse", "HEAD")
        git(self.root, "checkout", "--detach", self.base)
        git(
            self.root,
            "-c",
            "core.hooksPath=/dev/null",
            "merge",
            "--no-ff",
            "-m",
            "preview",
            head,
        )
        self.assertEqual([], range_findings(self.root, self.base, replay=True))

    def test_merge_cannot_keep_a_lower_version_than_either_parent(self) -> None:
        path = self.root / GUIDE
        text = path.read_text(encoding="utf-8")
        previous = text.split('version: "', 1)[1].split('"', 1)[0]
        major = int(previous.split(".", 1)[0])
        for level, name in ((major + 1, "lower"), (major + 2, "higher")):
            git(self.root, "checkout", "-b", name, self.base)
            path.write_text(
                text.replace(f'version: "{previous}"', f'version: "{level}.0.0"'),
                encoding="utf-8",
            )
            git(self.root, "-c", "core.hooksPath=/dev/null", "commit", "-qam", name)
        git(self.root, "checkout", "lower")
        git(
            self.root,
            "-c",
            "core.hooksPath=/dev/null",
            "merge",
            "-s",
            "ours",
            "-m",
            "keep lower",
            "higher",
        )
        findings = range_findings(self.root, self.base, replay=True)
        self.assertTrue(
            any("never goes down" in finding for finding in findings), findings
        )

    def test_a_missing_base_ref_names_the_fetch(self) -> None:
        findings = range_findings(self.root, "origin/no-such-branch")
        self.assertEqual(1, len(findings), findings)
        self.assertIn("is not available", findings[0])
        self.assertIn("git fetch", findings[0])

    def test_replay_uses_the_registry_before_a_skill_format_change(self) -> None:
        registry_path = self.root / REGISTRY
        native_registry = registry_path.read_text(encoding="utf-8")
        flat_registry = json.loads(native_registry)
        skill = next(
            p for p in flat_registry["profiles"] if p["id"] == "governance:skill"
        )
        del skill["frontmatter"]
        registry_path.write_text(json.dumps(flat_registry), encoding="utf-8")
        path = self.root / ".agents/skills/sample/SKILL.md"
        path.parent.mkdir(parents=True)
        flat = '---\nversion: "2.0.0"\n---\nBody.\n'
        path.write_text(flat, encoding="utf-8")
        git(self.root, "add", ".")
        git(
            self.root,
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "flat baseline",
        )
        base = git(self.root, "rev-parse", "HEAD")
        path.write_text(flat.replace('"2.0.0"', '"1.0.0"'), encoding="utf-8")
        git(self.root, "-c", "core.hooksPath=/dev/null", "commit", "-qam", "downgrade")
        path.write_text(
            '---\nname: "sample"\ndescription: "Sample."\nmetadata:\n  version: "3.0.0"\n---\nBody.\n',
            encoding="utf-8",
        )
        registry_path.write_text(native_registry, encoding="utf-8")
        git(
            self.root,
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qam",
            "migrate to nested",
        )
        findings = range_findings(self.root, base, replay=True)
        self.assertTrue(
            any("1.0.0 lowers 2.0.0" in finding for finding in findings), findings
        )


if __name__ == "__main__":
    unittest.main()
