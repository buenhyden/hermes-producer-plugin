"""Regression tests for the changed validation profile entrypoint."""

from __future__ import annotations

import contextlib
import io
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests.template_contract.profiles.test_changed_profile_selection import (
    git,
    impact,
    write,
)
from tests.template_contract.support.profile_support import cli_owner


def _selected_plan() -> SimpleNamespace:
    """A valid selected plan independent of the runner's branch identity."""

    payload = {
        "base": "HEAD",
        "resolved_base": "fixture-revision",
        "input": "worktree",
        "changed_paths": ["docs/03.specs/0999-fixture/spec.md"],
        "members": ["document-contract-all"],
        "reasons": ["fixture document selected"],
        "fallback": False,
        "fallback_profile": None,
        "required_tools": [],
    }
    return SimpleNamespace(
        **payload,
        as_dict=lambda: payload,
    )


class ChangedProfileCliTests(unittest.TestCase):
    def test_commit_sigterm_removes_snapshot_and_validator_descendants(self) -> None:
        """Cancelling the local CLI reclaims its own candidate and child tools."""
        from tests.template_contract.profiles.test_changed_profile_selection import git

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repository"
            root.mkdir()
            git(root, "init", "-q", "-b", "feature")
            (root / "notes.txt").write_text("baseline\n")
            git(root, "add", "notes.txt")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "baseline",
            )
            (root / "notes.txt").write_text("staged\n")
            git(root, "add", "notes.txt")
            before_index = (root / ".git/index").read_bytes()
            (root / "notes.txt").write_text("user unstaged\n")
            marker = Path(directory) / "processes.json"
            validator = Path(directory) / "validator.py"
            validator.write_text(
                "import json, os, subprocess, sys\n"
                "from pathlib import Path\n"
                "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
                "Path(sys.argv[1]).write_text(json.dumps({'leader': os.getpid(), 'child': child.pid, 'snapshot': os.getcwd()}))\n"
                "child.wait()\n"
            )
            driver = Path(directory) / "driver.py"
            driver.write_text(
                "import cli, sys\n"
                "from pathlib import Path\n"
                "from types import SimpleNamespace\n"
                "cli.profiles.ROOT = Path(sys.argv[1])\n"
                "cli.profiles.load_identity = lambda root: SimpleNamespace(workspace_mode='derived')\n"
                "cli.profiles.check_selected_prerequisites = lambda *args, **kwargs: 0\n"
                "aggregate = cli.profiles.run_selected_members\n"
                "def run(members, **kwargs):\n"
                "    def member_runner(member, *, root, stdin, **options):\n"
                "        return cli.profiles._run_command((sys.executable, sys.argv[2], sys.argv[3]), root=root, stdin=stdin)\n"
                "    return aggregate(('document-contract-all',), member_runner=member_runner, **kwargs)\n"
                "cli.profiles.run_selected_members = run\n"
                "raise SystemExit(cli.main(['--profile', 'changed', '--base', 'HEAD', '--stage', 'commit']))\n"
            )
            process = subprocess.Popen(
                [sys.executable, str(driver), str(root), str(validator), str(marker)],
                cwd=root,
                env={
                    **{
                        name: value
                        for name, value in os.environ.items()
                        if not name.startswith("GIT_")
                    },
                    "PYTHONPATH": str(
                        Path(__file__).resolve().parents[3] / "scripts/validation"
                    ),
                },
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                start_new_session=True,
            )
            record = None
            try:
                deadline = time.monotonic() + 5
                while not marker.exists() and time.monotonic() < deadline:
                    if process.poll() is not None:
                        break
                    time.sleep(0.02)
                self.assertTrue(marker.exists(), "selected validator did not start")
                record = json.loads(marker.read_text())
                snapshot = Path(record["snapshot"])
                self.assertTrue(snapshot.is_dir())
                os.kill(process.pid, signal.SIGTERM)
                _, errors = process.communicate(timeout=6)
                self.assertEqual(143, process.returncode)
                self.assertIn("CANCELLED:", errors)
                for name in ("leader", "child"):
                    stat = Path(f"/proc/{record[name]}/stat")
                    self.assertFalse(
                        stat.exists() and stat.read_text().split()[2] != "Z",
                        f"cancelled validator {name} remains running",
                    )
                self.assertFalse(snapshot.exists(), "cancelled staged snapshot remains")
                self.assertEqual(before_index, (root / ".git/index").read_bytes())
                self.assertEqual("user unstaged\n", (root / "notes.txt").read_text())
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)
                if record is not None:
                    for name in ("child", "leader"):
                        try:
                            os.kill(record[name], signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                    snapshot = Path(record["snapshot"])
                    if snapshot.exists():
                        shutil.rmtree(snapshot.parent)

    def test_unmapped_new_path_errors_instead_of_selecting_repository_full(
        self,
    ) -> None:
        from types import SimpleNamespace
        from tests.template_contract.profiles.test_changed_profile_selection import (
            git,
            write,
            impact,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            write(root, "fixture.txt", "initial\n")
            registry = "docs/99.templates/registry.json"
            write(
                root,
                registry,
                (Path(__file__).resolve().parents[3] / registry).read_text(),
            )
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
            write(root, "unmapped/data.bin", "new input\n")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                with self.assertRaisesRegex(impact.ImpactError, "unmapped"):
                    impact.select_impact("HEAD", root=root)
            # A release candidate's base (main) can predate a mapped root file.
            write(root, ".gitleaksignore", "# reviewed exact findings\n")
            (root / "unmapped/data.bin").unlink()
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                impact.select_impact("HEAD", root=root)

            write(root, "producer/hermes-plugin/tools.py", "# product input\n")
            write(root, "install_producer_windows.py", "# product installer\n")
            write(root, "test_install_producer_windows.py", "# installer tests\n")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(
                    workspace_mode="derived", project_name="hermes-producer-plugin"
                ),
            ):
                plan = impact.select_impact("HEAD", root=root)
                self.assertEqual(plan.fallback_profile, "full")
                self.assertIn("install_producer_windows.py", plan.changed_paths)
                self.assertIn("test_install_producer_windows.py", plan.changed_paths)
                write(root, "unmapped/data.bin", "new input\n")
                with self.assertRaisesRegex(impact.ImpactError, "unmapped"):
                    impact.select_impact("HEAD", root=root)

    def test_phase_is_forwarded_and_unknown_phase_does_not_execute(self) -> None:
        cli = cli_owner()
        for stage in ("author", "commit", "pr"):
            with (
                self.subTest(stage=stage),
                patch.object(cli, "prepared_index") as prepared_index,
                patch.object(
                    cli, "select_impact", return_value=_selected_plan()
                ) as select,
                contextlib.redirect_stdout(io.StringIO()),
            ):
                prepared_index.return_value.__enter__.return_value = (
                    "fixture-tree",
                    Path("/fixture/index"),
                )
                self.assertEqual(
                    0,
                    cli.main(
                        [
                            "--profile",
                            "changed",
                            "--base",
                            "HEAD",
                            "--stage",
                            stage,
                            "--plan",
                        ]
                    ),
                )
                select.assert_called_once()
                self.assertEqual(("HEAD",), select.call_args.args)
                self.assertEqual(stage, select.call_args.kwargs["stage"])
                if stage == "commit":
                    self.assertEqual(
                        ("fixture-tree", Path("/fixture/index")),
                        select.call_args.kwargs["prepared"],
                    )
                else:
                    self.assertNotIn("prepared", select.call_args.kwargs)

    def test_commit_plan_and_run_materialize_the_index_once_each(self) -> None:
        """One command invocation shares its actual staged snapshot end to end."""
        cli = cli_owner()
        impact = sys.modules[cli.prepared_index.__module__]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for command in (
                ("init", "-q"),
                ("add", "notes.txt"),
                (
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "commit",
                    "-qm",
                    "baseline",
                ),
                ("add", "notes.txt"),
            ):
                if (
                    command == ("add", "notes.txt")
                    and not (root / "notes.txt").exists()
                ):
                    (root / "notes.txt").write_text("baseline\n")
                elif command == ("add", "notes.txt"):
                    (root / "notes.txt").write_text("staged\n")
                __import__("subprocess").run(
                    ["git", *command], cwd=root, check=True, capture_output=True
                )
            selection = _selected_plan()
            selection.input = "index"
            selection.members = ()
            selection.fallback_profile = None
            for extra in (("--plan",), ()):
                with (
                    self.subTest(extra=extra),
                    patch.object(cli.profiles, "ROOT", root),
                    patch.object(
                        impact, "_clone_index", wraps=impact._clone_index
                    ) as clone,
                    patch.object(
                        impact, "_raw_index_checkout", wraps=impact._raw_index_checkout
                    ) as checkout,
                    patch.object(
                        cli, "select_impact", return_value=selection
                    ) as select,
                    patch.object(
                        cli.profiles, "check_selected_prerequisites", return_value=0
                    ),
                    patch.object(cli.profiles, "run_selected_members", return_value=0),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    status = cli.main(
                        [
                            "--profile",
                            "changed",
                            "--base",
                            "HEAD",
                            "--stage",
                            "commit",
                            *extra,
                        ]
                    )
                self.assertEqual(0, status)
                clone.assert_called_once()
                self.assertEqual(2 if not extra else 1, checkout.call_count)
                self.assertEqual({}, checkout.call_args_list[0].kwargs)
                if not extra:
                    self.assertEqual(
                        {"verify_only": True}, checkout.call_args_list[1].kwargs
                    )
                self.assertEqual(root, clone.call_args.args[0])
                self.assertEqual(
                    clone.call_args.args[1], select.call_args.kwargs["prepared"][1]
                )

        with (
            patch.object(cli, "select_impact") as select,
            contextlib.redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(
                2,
                cli.main(
                    [
                        "--profile",
                        "changed",
                        "--base",
                        "HEAD",
                        "--stage",
                        "publish",
                        "--plan",
                    ]
                ),
            )
            select.assert_not_called()

    def test_execution_waits_for_selected_prerequisites_and_propagates_failure(
        self,
    ) -> None:
        cli = cli_owner()
        selected = ("document-contract-all",)
        plan = SimpleNamespace(
            input="worktree",
            base="HEAD",
            resolved_base="fixture",
            fallback_profile=None,
            changed_paths=("docs/03.specs/0999-fixture/spec.md",),
            members=selected,
            reasons=("fixture",),
            required_tools=(),
        )
        events: list[str] = []

        def prerequisite(members: tuple[str, ...]) -> int:
            self.assertEqual(selected, members)
            events.append("prerequisite")
            return 1

        def runner(members: tuple[str, ...], **_kwargs: object) -> int:
            self.assertEqual(selected, members)
            events.append("member")
            return 7

        with (
            patch.object(cli, "select_impact", return_value=plan),
            patch.object(cli.profiles, "check_selected_prerequisites", prerequisite),
            patch.object(cli.profiles, "run_selected_members", runner),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            status = cli.main(["--profile", "changed", "--base", "HEAD"])
        self.assertEqual(1, status)
        self.assertEqual(["prerequisite"], events)

        def ready(_members: tuple[str, ...]) -> int:
            events.append("ready")
            return 0

        with (
            patch.object(cli, "select_impact", return_value=plan),
            patch.object(cli.profiles, "check_selected_prerequisites", ready),
            patch.object(cli.profiles, "run_selected_members", runner),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            status = cli.main(["--profile", "changed", "--base", "HEAD"])
        self.assertEqual(7, status)
        self.assertEqual(["prerequisite", "ready", "member"], events)

    def test_author_fallback_requires_optional_leaf_tools_and_full_schema(self) -> None:
        cli = cli_owner()
        plan = SimpleNamespace(
            input="worktree",
            base="HEAD",
            resolved_base="fixture",
            fallback_profile="full",
            changed_paths=("scripts/validation/new-check.py",),
            members=("yaml-lint", "contract-tests"),
            reasons=("implementation fallback",),
            required_tools=(),
        )
        with (
            patch.object(cli, "select_impact", return_value=plan),
            patch.object(cli.profiles, "check_prerequisites", return_value=0) as full,
            patch.object(
                cli.profiles, "check_selected_prerequisites", return_value=1
            ) as selected,
            patch.object(cli.profiles, "run_selected_members") as runner,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            status = cli.main(["--profile", "changed", "--base", "HEAD"])
        self.assertEqual(1, status)
        full.assert_called_once_with("full")
        selected.assert_called_once_with(plan.members)
        runner.assert_not_called()

    def test_missing_and_unresolvable_base_fail_without_execution(self) -> None:
        cli = cli_owner()
        for arguments, expected in (
            (["--profile", "changed", "--plan"], 2),
            (["--profile", "changed", "--base", "missing-ref", "--plan"], 1),
        ):
            with (
                self.subTest(arguments=arguments),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(expected, cli.main(arguments))

    def test_text_plan_and_repeated_format_boundary(self) -> None:
        cli = cli_owner()
        output = io.StringIO()
        errors = io.StringIO()
        with (
            patch.object(cli, "select_impact", return_value=_selected_plan()) as select,
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(errors),
        ):
            status = cli.main(
                ["--profile", "changed", "--base", "HEAD", "--plan", "--format", "text"]
            )
        self.assertEqual(0, status, errors.getvalue())
        select.assert_called_once_with("HEAD")
        self.assertIn("validation input: worktree", output.getvalue())
        self.assertIn("selected leaves:", output.getvalue())
        self.assertIn("document-contract-all", output.getvalue())

        output = io.StringIO()
        errors = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            status = cli.main(
                [
                    "--profile",
                    "changed",
                    "--base",
                    "HEAD",
                    "--plan",
                    "--format",
                    "text",
                    "--format",
                    "json",
                ]
            )
        self.assertEqual(2, status)
        self.assertEqual("", output.getvalue())
        self.assertIn("duplicate", errors.getvalue())

    def test_json_plan_does_not_execute_prerequisites_or_members(self) -> None:
        cli = cli_owner()
        calls: list[str] = []

        def check(_profile: str) -> int:
            calls.append("prerequisite")
            return 97

        def run(_profile: str, **_kwargs: object) -> int:
            calls.append("member")
            return 98

        stdout = io.StringIO()
        stderr = io.StringIO()

        def forbidden(*_args: object, **_kwargs: object) -> int:
            raise AssertionError("planning executed a prerequisite or member")

        with (
            patch.object(cli, "select_impact", return_value=_selected_plan()) as select,
            patch.object(cli.profiles, "check_prerequisites", forbidden),
            patch.object(cli.profiles, "check_selected_prerequisites", forbidden),
            patch.object(cli.profiles, "run_selected_members", forbidden),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            status = cli.main(
                [
                    "--profile",
                    "changed",
                    "--base",
                    "HEAD",
                    "--plan",
                    "--format",
                    "json",
                ],
                prerequisite_checker=check,
                profile_runner=run,
            )

        self.assertEqual(0, status, stderr.getvalue())
        select.assert_called_once_with("HEAD")
        self.assertEqual([], calls)
        plan = json.loads(stdout.getvalue())
        self.assertEqual("HEAD", plan["base"])
        self.assertEqual("worktree", plan["input"])
        self.assertEqual(["document-contract-all"], plan["members"])
        self.assertIsInstance(plan["changed_paths"], list)
        self.assertIsInstance(plan["members"], list)
        self.assertIsInstance(plan["fallback"], bool)
        self.assertIsInstance(plan["required_tools"], list)
        self.assertEqual("", stderr.getvalue())


class UnbornCommitSelectionTests(unittest.TestCase):
    def test_unborn_commit_selects_staged_derived_inputs_without_history(self) -> None:
        """A new project validates its first index, not absent template history."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q", "-b", "main")
            path = "docs/first note.md"
            write(root, path, "first staged content\n")
            git(root, "add", path)
            before_index = (root / ".git/index").read_bytes()
            write(root, path, "different unstaged content\n")
            with (
                patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="derived"),
                ),
                impact.prepared_index(root) as prepared,
            ):
                plan = impact.select_impact(
                    "HEAD", root=root, stage="commit", prepared=prepared
                )
                self.assertEqual(
                    "first staged content\n", (prepared[1] / path).read_text()
                )
                self.assertEqual(prepared[0], plan.candidate)
                self.assertEqual("index", plan.input)
                self.assertEqual((path,), plan.changed_paths)
                self.assertEqual("full", plan.fallback_profile)
                self.assertFalse(plan.application_required)
                self.assertIn("final-index-style", plan.members)
            self.assertEqual(before_index, (root / ".git/index").read_bytes())
            self.assertEqual("different unstaged content\n", (root / path).read_text())

    def test_unborn_commit_does_not_turn_other_missing_bases_into_empty_history(
        self,
    ) -> None:
        """Only the first commit's HEAD may stand for an empty predecessor."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q", "-b", "feature")
            write(root, "docs/first.md", "staged\n")
            git(root, "add", ".")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="derived"),
            ):
                for base, stage in (
                    ("missing-base", "commit"),
                    ("HEAD", "author"),
                    ("HEAD", "pr"),
                ):
                    with (
                        self.subTest(base=base, stage=stage),
                        self.assertRaises(impact.ImpactError),
                    ):
                        impact.select_impact(base, root=root, stage=stage)

    def test_staged_snapshot_preserves_space_and_non_utf8_path_boundaries(self) -> None:
        """Git's NUL records retain filenames without interpreting them as code."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q", "-b", "feature")
            paths = (
                "docs/space ; $(literal).md",
                os.fsdecode(b"docs/non-utf8-\xff.md"),
            )
            for path in paths:
                write(root, path, "staged bytes\n")
            git(root, "add", ".")
            with (
                patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="derived"),
                ),
                impact.prepared_index(root) as prepared,
            ):
                plan = impact.select_impact(
                    "HEAD", root=root, stage="commit", prepared=prepared
                )
                self.assertEqual(set(paths), set(plan.changed_paths))
                for path in paths:
                    self.assertEqual(
                        b"staged bytes\n", (prepared[1] / path).read_bytes()
                    )

    def test_corrupted_head_ref_is_not_classified_as_an_unborn_commit(self) -> None:
        """A broken branch reference is a base error, not an empty predecessor."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q", "-b", "feature")
            write(root, "docs/first.md", "staged\n")
            git(root, "add", ".")
            candidate = impact.index_candidate(root)
            (root / ".git/refs/heads/feature").write_text("not-an-object\n")
            with (
                patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="derived"),
                ),
                self.assertRaises(impact.ImpactError),
            ):
                impact.select_impact(
                    "HEAD", root=root, stage="commit", prepared=(candidate, root)
                )

    def test_failed_ref_lookup_is_not_classified_as_an_unborn_commit(self) -> None:
        """A Git lookup error cannot stand in for a missing branch reference."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repository"
            root.mkdir()
            git(root, "init", "-q", "-b", "feature")
            write(root, "docs/first.md", "staged\n")
            git(root, "add", ".")
            candidate = impact.index_candidate(root)
            binary = Path(directory) / "bin"
            binary.mkdir()
            wrapper = binary / "git"
            wrapper.write_text(
                '#!/bin/sh\nif [ "$1" = show-ref ]; then exit 128; fi\n'
                f'exec {shlex.quote(shutil.which("git"))} "$@"\n'
            )
            wrapper.chmod(0o755)
            with (
                patch.dict(
                    os.environ,
                    {"PATH": str(binary) + os.pathsep + os.environ["PATH"]},
                ),
                patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="derived"),
                ),
                self.assertRaises(impact.ImpactError),
            ):
                impact.select_impact(
                    "HEAD", root=root, stage="commit", prepared=(candidate, root)
                )

    def test_unborn_commit_rejects_linebreak_paths_without_changing_index(self) -> None:
        """Unsupported path controls are an error, never an empty successful diff."""
        for path in ("docs/line\nbreak.md", "docs/carriage\rreturn.md"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                git(root, "init", "-q", "-b", "feature")
                write(root, path, "staged\n")
                git(root, "add", ".")
                before_index = (root / ".git/index").read_bytes()
                with (
                    patch.object(
                        impact.profiles,
                        "load_identity",
                        return_value=SimpleNamespace(workspace_mode="derived"),
                    ),
                    self.assertRaisesRegex(impact.ImpactError, "path|unsafe"),
                ):
                    impact.select_impact("HEAD", root=root, stage="commit")
                self.assertEqual(before_index, (root / ".git/index").read_bytes())


if __name__ == "__main__":
    unittest.main()
