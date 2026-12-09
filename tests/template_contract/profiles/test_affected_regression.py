"""A bounded Python change runs its affected contract tests, not the whole suite."""

from __future__ import annotations

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
import affected_tests  # noqa: E402
import validation_impact as impact  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts/lib"))
import test_impact  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()
TESTS = "tests/template_contract/area"


def write(root: Path, path: str, content: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def git(root: Path, *arguments: str) -> None:
    subprocess.run(
        ["git", "-C", str(root), *arguments], check=True, capture_output=True
    )


def tree(root: Path) -> None:
    """A library, its bare-name and dotted importers, and invoked scripts."""
    write(root, "scripts/lib/core.py", "VALUE = 1\n")
    write(root, "scripts/lib/other.py", "OTHER = 1\n")
    write(
        root,
        "scripts/validation/check.py",
        "import sys\nsys.path.insert(0, 'lib')\nfrom core import VALUE\n",
    )
    write(root, "scripts/validation/run.py", "print('run')\n")
    write(root, "scripts/validation/module.py", "print('module')\n")
    write(
        root,
        "scripts/entry.sh",
        "# SOURCE_TREES:\npython3 scripts/validation/run.py\n",
    )
    write(root, f"{TESTS}/__init__.py", "")
    write(
        root,
        f"{TESTS}/test_import.py",
        "from scripts.validation import check\n",
    )
    write(root, f"{TESTS}/test_shell.py", "COMMAND = 'scripts/entry.sh'\n")
    write(
        root,
        f"{TESTS}/test_module.py",
        "ARGS = ('python3', '-m', 'scripts.validation.module')\n",
    )
    write(root, f"{TESTS}/support.py", "from scripts.lib import other\n")
    write(root, f"{TESTS}/test_support.py", "from . import support\n")
    write(root, f"{TESTS}/test_unrelated.py", "X = 1\n")
    write(
        root,
        "scripts/setup/prep.sh",
        "# SOURCE_TREES:\npython3 - <<'PY'\nimport sys\nfrom other import OTHER\nPY\n",
    )
    write(root, f"{TESTS}/test_prep.py", "COMMAND = 'scripts/setup/prep.sh'\n")
    write(root, f"{TESTS}/sub/__init__.py", "")
    write(root, f"{TESTS}/sub/test_relative.py", "from .. import support\n")
    scan = "from pathlib import Path\nFILES = list(Path('.').rglob('*.py'))\n"
    write(root, f"{TESTS}/test_scan_all.py", scan)
    write(
        root,
        f"{TESTS}/test_scan_lib.py",
        "SOURCE_TREES = ('scripts/lib',)\n" + scan,
    )
    write(root, f"{TESTS}/test_scan_none.py", "SOURCE_TREES = ()\n" + scan)
    write(
        root,
        "scripts/lister.sh",
        "# SOURCE_TREES: scripts/validation\nfind scripts -print\ngit ls-files -z\n",
    )
    write(root, f"{TESTS}/test_lister.py", "COMMAND = 'scripts/lister.sh'\n")
    # Reads files a data file names: no scan, only a declaration.
    write(root, f"{TESTS}/test_registry_read.py", "SOURCE_TREES = ('scripts/hooks',)\n")
    write(root, "scripts/hooks/guard.py", "print('guard')\n")
    write(
        root,
        "scripts/hooks/pre-push",
        "#!/bin/sh\n# SOURCE_TREES:\nexec scripts/hooks/guard.py\n",
    )
    write(root, f"{TESTS}/test_hook.py", "HOOK = 'scripts/install.sh'\n")
    write(
        root,
        "scripts/install.sh",
        "# SOURCE_TREES:\ncp scripts/hooks/pre-push .git/hooks/\n",
    )
    write(
        root,
        f"{TESTS}/test_copy.py",
        "SOURCE_TREES = ('scripts/validation',)\nimport shutil\n"
        "shutil.copytree('scripts/validation', 'copy')\n",
    )


def dotted(name: str) -> str:
    return f"{TESTS.replace('/', '.')}.{name}"


class AffectedTestModuleTests(unittest.TestCase):
    def test_closure_follows_imports_invocations_and_support_modules(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tree(root)
            # The undeclared scanner reads every tree, so it always runs.
            for changed, expected in (
                ("scripts/lib/core.py", {"test_import", "test_scan_lib"}),
                (
                    "scripts/validation/run.py",
                    {"test_shell", "test_lister", "test_copy"},
                ),
                (
                    "scripts/validation/module.py",
                    {"test_module", "test_lister", "test_copy"},
                ),
                ("scripts/hooks/guard.py", {"test_registry_read", "test_hook"}),
                (
                    "scripts/lib/other.py",
                    {"test_support", "sub.test_relative", "test_prep", "test_scan_lib"},
                ),
                (f"{TESTS}/test_unrelated.py", {"test_unrelated"}),
            ):
                with self.subTest(changed=changed):
                    self.assertEqual(
                        tuple(
                            sorted(
                                dotted(name) for name in {*expected, "test_scan_all"}
                            )
                        ),
                        test_impact.affected_test_modules({changed}, set(), root),
                    )

    def test_declarations_parse_only_literal_relative_trees(self) -> None:
        import ast

        for source, expected in (
            (
                "SOURCE_TREES = ('scripts/lib', 'tests/x/')\n",
                ("scripts/lib", "tests/x"),
            ),
            ("SOURCE_TREES = ()\n", ()),
            ("SOURCE_TREES = ('/abs',)\n", None),
            ("SOURCE_TREES = (NAME,)\n", None),
            ("SOURCE_TREES = ['scripts']\n", None),
            ("X = 1\n", None),
        ):
            with self.subTest(source=source):
                self.assertEqual(expected, test_impact.source_trees(ast.parse(source)))

    def test_an_unbounded_change_keeps_the_full_regression(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tree(root)
            write(root, "scripts/lib/orphan.py", "X = 1\n")
            write(root, "scripts/validation/profiles.py", "X = 1\n")
            for changed, deletions in (
                ({"scripts/lib/orphan.py"}, set()),
                ({"scripts/lib/core.py"}, {"scripts/lib/core.py"}),
                ({"scripts/validation/profiles.py"}, set()),
                ({"scripts/lib/core.py", ".github/workflows/ci.yml"}, set()),
                ({"docs/README.md"}, set()),
                ({"scripts/lib/missing.py"}, set()),
                ({f"{TESTS}/sub/__init__.py"}, set()),
                ({"scripts/lib/test_impact.py"}, set()),
                (set(), set()),
            ):
                with self.subTest(changed=sorted(changed)):
                    self.assertIsNone(
                        test_impact.affected_test_modules(changed, deletions, root)
                    )


class AffectedAuthorPlanTests(unittest.TestCase):
    def plan_for(self, change: str, *also: str) -> impact.ImpactPlan:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
            tree(root)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            )
            write(root, change, "# changed\n")
            for path in also:
                write(root, path, "# changed\n")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                author = impact.select_impact("HEAD", root=root)
                pr = impact.select_impact("HEAD", root=root, stage="pr")
            self.assertEqual((), pr.affected_tests)
            self.assertNotIn(impact.AFFECTED_REGRESSION, pr.members)
            self.assertNotIn("contract-tests", pr.members)
            return author

    def test_a_bounded_change_replaces_the_whole_regression(self) -> None:
        plan = self.plan_for("scripts/lib/core.py")
        self.assertEqual(
            (dotted("test_import"), dotted("test_scan_all"), dotted("test_scan_lib")),
            plan.affected_tests,
        )
        self.assertIn(impact.AFFECTED_REGRESSION, plan.members)
        self.assertNotIn("contract-tests", plan.members)
        self.assertLessEqual(set(impact.profiles.PROFILES["full"]), set(plan.members))
        self.assertIn("jsonschema", {tool.name for tool in plan.required_tools})
        self.assertEqual(list(plan.affected_tests), plan.as_dict()["affected_tests"])

    def test_an_unbounded_or_mixed_change_selects_the_whole_regression(self) -> None:
        for plan in (
            self.plan_for("scripts/lib/orphan.py"),
            self.plan_for("scripts/lib/core.py", "docs/README.md"),
        ):
            with self.subTest(paths=plan.changed_paths):
                self.assertEqual((), plan.affected_tests)
                self.assertEqual(1, plan.members.count("contract-tests"))
                self.assertNotIn(impact.AFFECTED_REGRESSION, plan.members)


class AffectedLeafTests(unittest.TestCase):
    def test_the_leaf_rejects_a_plan_without_affected_tests(self) -> None:
        empty = SimpleNamespace(affected_tests=())
        error = io.StringIO()
        with (
            patch.object(affected_tests, "select_impact", return_value=empty),
            patch.object(affected_tests.subprocess, "run") as run,
            contextlib.redirect_stderr(error),
        ):
            self.assertEqual(1, affected_tests.main(["--base", "HEAD"]))
            self.assertEqual(2, affected_tests.main([]))
        run.assert_not_called()
        self.assertIn("no affected test modules", error.getvalue())

    def test_the_leaf_runs_exactly_the_planned_modules(self) -> None:
        planned = SimpleNamespace(affected_tests=("tests.a.test_x", "tests.b.test_y"))
        with (
            patch.object(affected_tests, "select_impact", return_value=planned),
            patch.object(
                affected_tests.subprocess,
                "run",
                return_value=SimpleNamespace(returncode=3),
            ) as run,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(3, affected_tests.main(["--base", "HEAD"]))
        self.assertEqual(
            ("-m", "unittest", "tests.a.test_x", "tests.b.test_y"),
            run.call_args.args[0][1:],
        )


if __name__ == "__main__":
    unittest.main()
