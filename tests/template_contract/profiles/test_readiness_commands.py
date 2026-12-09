#!/usr/bin/env python3
"""Verify the TDD coverage summary and DESIGN.md initialization commands."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import unittest
import subprocess

from tests.template_contract.support.current_registry import current_registry

from tests.template_contract.support.workspace_support import *  # noqa: F401,F403
from tests.template_contract.support.workspace_support import (  # noqa: F401
    WorkspacePathTestCase,
    _build_workspace,
    _fixture_inventory,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ("scripts/lib", "scripts/validation")


def run_tdd_fixture(
    command: list[str], *, cwd: Path
) -> subprocess.CompletedProcess[str]:
    """Run the real CLI with each synthetic Task bound to its own Git root."""

    tasks_dir = Path(command[command.index("--tasks-dir") + 1])
    fixture_root = tasks_dir.parents[1]
    registry = fixture_root / "docs/99.templates/registry.json"
    registry.parent.mkdir(parents=True, exist_ok=True)
    registry.write_text(current_registry(cwd), encoding="utf-8")
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=fixture_root, check=True)
    subprocess.run(["git", "add", "--all"], cwd=fixture_root, check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "commit",
            "-qm",
            "fixture",
        ],
        cwd=fixture_root,
        check=True,
    )
    script = (
        "import sys; from pathlib import Path; "
        "from scripts.validation import readiness; "
        "readiness.spec_evidence.ROOT = Path(sys.argv[1]); "
        "raise SystemExit(readiness.cli(['tdd-coverage', '--fail-on-missing', "
        "'--tasks-dir', sys.argv[2]]))"
    )
    return run(
        [sys.executable, "-c", script, str(fixture_root), str(tasks_dir)], cwd=cwd
    )


class TddCoverageSummaryTests(unittest.TestCase):
    @staticmethod
    def write_task(
        path: Path,
        *,
        task_id: str,
        status: str = "completed",
        kind: str = "behavior",
        source: str = "Quality Standards",
        red: str = "FAIL, reproduced",
        green: str = "PASS",
        review: str = "REFACTOR review found no remaining issue.",
    ) -> None:
        path.parent.mkdir(parents=True)
        spec_id = "SPEC-" + path.parent.parent.name.split("-", 1)[0]
        spec = path.parent.parent / "spec.md"
        if not spec.exists():
            spec.write_text(
                f'---\ntype: "sdlc/spec"\nstatus: "approved"\nartifact_id: "{spec_id}"\n---\n',
                encoding="utf-8",
            )
        red_result = (
            "FAIL" if red == "FAIL, reproduced" else red.replace("NOT RUN", "NOT_RUN")
        )
        green_result = green.replace("NOT RUN", "NOT_RUN")
        cancellation = (
            'cancellation: {"reason":"synthetic cancellation","authorization_ref":"fixture-only approval","criteria_disposition":"AC-1 reassigned in fixture"}\n'
            if status == "cancelled"
            else ""
        )
        decision = "accepted" if status == "completed" else "pending"
        mapped = "RED; GREEN" if kind == "behavior" else "GREEN"
        path.write_text(
            f'---\ntitle: "Task fixture"\ntype: "sdlc/task"\nstatus: "{status}"\nartifact_id: "{spec_id}-{task_id}"\nparent_ids: ["{spec_id}-PLAN-0001"]\n{cancellation}---\n\n'
            "# Task fixture\n\n## Authorization and Inputs\n\n"
            "| Input | Required state | Source |\n| --- | --- | --- |\n"
            f"| `Change kind` | `{kind}` | {source} |\n\n"
            "## Acceptance Criteria\n\n| ID | Criterion | Acceptance |\n| --- | --- | --- |\n"
            f"| AC-1 | Verify the fixture. | {decision} |\n\n"
            "## Acceptance Evidence\n\n| Acceptance | Checks |\n| --- | --- |\n"
            f"| AC-1 | {mapped} |\n\n"
            "## Verification Evidence\n\n| Check | Command or review | Result | Evidence |\n| --- | --- | --- | --- |\n"
            f"| RED | focused negative test | {red_result} | {red} |\n"
            f"| GREEN | focused corrective test | {green_result} | {green} |\n\n"
            f"## Review and Completion\n\n{review}\n\n"
            "| Failed Check | Resolution Check | Input/Scope |\n| --- | --- | --- |\n"
            "| RED | GREEN | AC-1: same fixture input after corrective change |\n",
            encoding="utf-8",
        )

    def test_missing_or_unknown_change_kind_fails_instead_of_becoming_na(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            specs = Path(directory) / "docs/03.specs"
            self.write_task(
                specs / "0001-case/01.tasks/tsk-0001-case.md",
                task_id="TSK-0001",
                kind="unknown",
            )

            result = run_tdd_fixture(
                [
                    sys.executable,
                    str(READINESS_VALIDATOR),
                    "tdd-coverage",
                    "--fail-on-missing",
                    "--tasks-dir",
                    str(specs),
                ],
                cwd=ROOT,
            )

        self.assertNotEqual(0, result.returncode)
        self.assertIn("Total in-scope Tasks: 1", result.stdout)
        self.assertNotIn("N/A", result.stdout)
        self.assertIn("unknown Change kind", result.stderr)


class DesignInitializationTests(unittest.TestCase):
    def test_full_profile_owns_design_initialization_once(self) -> None:
        self.assertNotIn("design-initialization", validation_profile_members("fast"))
        self.assertEqual(
            1,
            validation_profile_members("full").count("design-initialization"),
        )
        self.assertEqual(
            (
                "python3",
                "scripts/validation/readiness.py",
                "design-initialization",
            ),
            profile_authority.LEAVES["design-initialization"].argv,
        )

    def make_fixture(
        self,
        root: Path,
        *,
        mode: str,
        design: str,
        frontend_spec: bool,
    ) -> None:
        # Copy whole module directories rather than a hand-listed set, so a
        # validator that gains a sibling module keeps working here.
        shutil.copytree(
            ROOT / "scripts/lib",
            root / "scripts/lib",
            dirs_exist_ok=True,
        )
        validation = root / "scripts/validation"
        validation.mkdir(parents=True, exist_ok=True)
        for source in sorted((ROOT / "scripts/validation").glob("*.py")):
            shutil.copy2(source, validation / source.name)
        schema = Path("docs/99.templates/01.contracts/document-frontmatter.schema.json")
        (root / schema.parent).mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / schema, root / schema)
        write_identity(
            root,
            mode=mode,
            project_name="Project-Template" if mode == "template" else "Derived",
        )
        (root / "DESIGN.md").write_text(design, encoding="utf-8")
        specs = root / "docs/03.specs/0001-ui-fixture"
        specs.mkdir(parents=True)
        if frontend_spec:
            (specs / "feature.md").write_text(
                "# Feature\n\n## Frontend Design Contract\n", encoding="utf-8"
            )
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)

    def test_template_identity_skips_design_initialization(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_fixture(
                root,
                mode="template",
                design="version: ready\nname: already-ready\n",
                frontend_spec=True,
            )
            result = run(
                [
                    sys.executable,
                    str(root / DESIGN_VALIDATOR.relative_to(ROOT)),
                    "design-initialization",
                ],
                cwd=root,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_derived_non_ui_workspace_does_not_use_design_as_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_fixture(
                root,
                mode="derived",
                design="version: <string>\nname: <string>\n",
                frontend_spec=False,
            )
            result = run(
                [
                    sys.executable,
                    str(root / DESIGN_VALIDATOR.relative_to(ROOT)),
                    "design-initialization",
                ],
                cwd=root,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_derived_ui_workspace_enforces_only_design_token_readiness(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_fixture(
                root,
                mode="derived",
                design="version: <string>\nname: <string>\nprimary-base\n",
                frontend_spec=True,
            )
            result = run(
                [
                    sys.executable,
                    str(root / DESIGN_VALIDATOR.relative_to(ROOT)),
                    "design-initialization",
                ],
                cwd=root,
            )
            self.assertNotEqual(0, result.returncode)

        initialized = """---
version: 1.0.0
name: Derived UI
---
primary-base: '#123456'
surface-base: '#ffffff'
text-primary: '#111111'
body-md: 1rem
heading-md: 1.5rem
button-primary: primary-base
fontFamily: system-ui
"""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_fixture(
                root,
                mode="derived",
                design=initialized,
                frontend_spec=True,
            )
            result = run(
                [
                    sys.executable,
                    str(root / DESIGN_VALIDATOR.relative_to(ROOT)),
                    "design-initialization",
                ],
                cwd=root,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_design_version_accepts_only_ascii_x_y_z_in_front_matter(self) -> None:
        """DESIGN.md Usage Guidance, Front matter: `version` is X.Y.Z only."""
        tokens = (
            "primary-base: '#123456'\nsurface-base: '#ffffff'\n"
            "text-primary: '#111111'\nbody-md: 1rem\nheading-md: 1.5rem\n"
            "button-primary: primary-base\n"
        )

        def design(version_line: str, newline: str = "\n") -> str:
            head = f"---\n{version_line}\nname: Derived UI\n---\n"
            return (head + tokens).replace("\n", newline)

        cases = {
            "bare": (design("version: 1.0.0"), True),
            "quoted with comment": (design('version: "1.0.0" # first release'), True),
            "bare with comment": (design("version: 10.2.30 # note"), True),
            "CRLF": (design("version: 1.0.0", "\r\n"), True),
            "stage label": (design("version: alpha"), False),
            "two parts": (design("version: 1.0"), False),
            "suffix": (design("version: 2.0-beta"), False),
            "prerelease": (design("version: 1.0.0-rc.1"), False),
            "leading zero": (design("version: 01.0.0"), False),
            "non-ASCII digit": (design("version: 1\u0662.0.0"), False),
            "hash glued to value": (design("version: 1.0.0#beta"), False),
            "comment inside quotes": (design('version: "1.0.0 #1"'), False),
            "unbalanced quote": (design('version: "1.0.0'), False),
            "unterminated front matter": (
                "---\nversion: 1.0.0\nname: Derived UI\n" + tokens,
                False,
            ),
            "trailing no-break space": (design("version: 1.0.0\u00a0"), False),
            "form feed before key": (
                "---\nname: x\x0cversion: 1.0.0\n---\n" + tokens,
                False,
            ),
            "only in body": (
                "---\nname: Derived UI\n---\nversion: 1.0.0\n" + tokens,
                False,
            ),
        }
        for name, (text, accepted) in cases.items():
            with (
                self.subTest(case=name),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.make_fixture(root, mode="derived", design=text, frontend_spec=True)
                result = run(
                    [
                        sys.executable,
                        str(root / DESIGN_VALIDATOR.relative_to(ROOT)),
                        "design-initialization",
                    ],
                    cwd=root,
                )
                if accepted:
                    self.assertEqual(0, result.returncode, result.stdout)
                else:
                    self.assertNotEqual(0, result.returncode, result.stdout)
                    self.assertIn("X.Y.Z", result.stdout)


if __name__ == "__main__":
    unittest.main()
