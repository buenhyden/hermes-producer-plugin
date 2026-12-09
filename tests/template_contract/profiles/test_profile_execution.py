#!/usr/bin/env python3
"""Verify the profile runner's failure aggregation and process boundaries."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import unittest
import json
import os
import signal
import subprocess
import tempfile
import time

from tests.template_contract.support.profile_support import *  # noqa: F401,F403


class ProfileExecutionTests(unittest.TestCase):
    def test_direct_command_sigterm_cleans_descendants_and_reports_cancelled(
        self,
    ) -> None:
        """Shared callers without the changed CLI still own their child tools."""
        with tempfile.TemporaryDirectory() as directory:
            root = _Path(directory)
            marker = root / "processes.json"
            validator = (
                "import json, os, subprocess, sys\n"
                "from pathlib import Path\n"
                "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
                "marker = Path(sys.argv[1])\n"
                "pending = marker.with_suffix('.tmp')\n"
                "pending.write_text(json.dumps({'leader': os.getpid(), 'child': child.pid}))\n"
                "pending.replace(marker)\n"
                "child.wait()\n"
            )
            driver = (
                "import os, profiles, sys\n"
                "from pathlib import Path\n"
                "with open(os.devnull, 'rb') as stdin:\n"
                "    raise SystemExit(profiles._run_command((sys.executable, '-c', sys.argv[1], sys.argv[2]), root=Path.cwd(), stdin=stdin))\n"
            )
            process = subprocess.Popen(
                [_sys.executable, "-c", driver, validator, str(marker)],
                cwd=root,
                env={
                    **os.environ,
                    "PYTHONPATH": str(ROOT / "scripts/validation"),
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
                self.assertTrue(marker.exists(), "shared command did not start")
                record = json.loads(marker.read_text())
                os.kill(process.pid, signal.SIGTERM)
                self.assertEqual(143, process.wait(timeout=6))
                _, errors = process.communicate(timeout=6)
                self.assertIn("CANCELLED:", errors)
                for name in ("leader", "child"):
                    stat = _Path(f"/proc/{record[name]}/stat")
                    self.assertFalse(
                        stat.exists() and stat.read_text().split()[2] != "Z",
                        f"cancelled shared command {name} remains running",
                    )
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
                process.communicate(timeout=3)

    def test_document_members_share_one_scope_and_preserve_failed_outcomes(
        self,
    ) -> None:
        import document_scope

        owner = profile_owner()
        members = (
            "document-contract-all",
            "cross-links",
            "document-relations",
            "lifecycle-corpus",
            "lifecycle-transitions",
        )
        entered = []
        observed = []

        @contextlib.contextmanager
        def scope(root, paths, *, base=None):
            entered.append((root, paths, base))
            yield

        def run(member, *, root, base=None):
            observed.append(member)
            return 1 if member == "cross-links" else 0

        with (
            mock.patch.object(document_scope, "document_scope", scope),
            mock.patch.object(document_scope, "run_document_member", run),
            mock.patch.object(owner, "_report_unexecuted"),
        ):
            result = owner.run_selected_members(
                members,
                base="fixture",
                revision_base="fixture",
                document_paths=("docs/fixture.md",),
            )
        self.assertEqual(1, result)
        self.assertEqual(1, len(entered))
        self.assertEqual(list(members), observed)
        self.assertEqual(("docs/fixture.md",), entered[0][1])
        self.assertEqual("fixture", entered[0][2])

    def test_unavailable_document_index_is_error_not_empty_success(self) -> None:
        import document_scope

        owner = profile_owner()

        @contextlib.contextmanager
        def unavailable(*args, **kwargs):
            raise ValueError("unsafe input")
            yield

        with mock.patch.object(document_scope, "document_scope", unavailable):
            self.assertEqual(
                1,
                owner.run_selected_members(
                    ("cross-links",),
                    document_paths=("../outside",),
                ),
            )

    def test_observer_reports_failed_leaf_and_never_reports_unexecuted_leaf(
        self,
    ) -> None:
        owner = profile_owner()
        first, second = "document-relations", "cross-links"
        runner = mock.Mock(return_value=7)
        observer = mock.Mock()
        with mock.patch.object(owner, "monotonic", side_effect=[2.0, 2.25]):
            result = owner.run_selected_members(
                (first, second),
                profile="fast",
                member_runner=runner,
                after_member=observer,
            )
        self.assertEqual(1, result)
        runner.assert_called_once()
        observer.assert_called_once_with(first, 7, 0.25)

    def test_selected_leaf_that_loses_its_tool_cannot_pass(self) -> None:
        owner = profile_owner()
        member = "tracked-markdown-lint"
        for profile, expected in (("changed", 1), ("fast", 0)):
            with self.subTest(profile=profile):
                output = io.StringIO()
                with (
                    mock.patch.object(
                        owner.shutil, "which", return_value="/fixture/markdownlint-cli2"
                    ) as which,
                    contextlib.redirect_stdout(output),
                ):
                    self.assertEqual(0, owner.check_selected_prerequisites((member,)))

                    def remove_tool(_member):
                        which.return_value = None

                    status = owner.run_selected_members(
                        (member,), profile=profile, before_member=remove_tool
                    )
                self.assertIn("did not run", output.getvalue())
                self.assertEqual(expected, status, output.getvalue())

    def test_only_hosted_transitions_receive_the_revision_baseline(self) -> None:
        owner = profile_owner()
        with mock.patch.object(owner, "_run_command", return_value=0) as runner:
            for revision_base, arguments in (
                (None, ()),
                ("b" * 40, ("--base", "b" * 40)),
            ):
                with self.subTest(revision_base=revision_base):
                    result = owner.run_selected_members(
                        ("lifecycle-transitions",),
                        base="a" * 40,
                        revision_base=revision_base,
                    )
                    self.assertEqual(0, result)
                    self.assertEqual(
                        ("python3", "scripts/validation/transitions.py", *arguments),
                        runner.call_args.args[0],
                    )

    def test_actions_public_documents_selector_propagates_link_scan_failure(
        self,
    ) -> None:
        from scripts.validation import documents

        output = io.StringIO()
        with (
            mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}),
            mock.patch.object(
                documents, "_validate_cross_links", return_value=7
            ) as scan,
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(output),
        ):
            status = documents.main(["cross-links"])
        self.assertEqual(7, status)
        scan.assert_called_once_with()

    def test_actions_direct_document_link_command_runs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = _Path(directory)
            (root / "README.md").write_text("# synthetic confined source\n")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            registry.write_text("{}\n")
            result = subprocess.run(
                [
                    _sys.executable,
                    "-c",
                    "from types import SimpleNamespace; "
                    "import documents; "
                    "documents.load_registry = lambda *_a, **_k: "
                    "(SimpleNamespace(profiles=()), []); "
                    "raise SystemExit(documents.main(['cross-links']))",
                ],
                cwd=root,
                env={
                    **os.environ,
                    "GITHUB_ACTIONS": "true",
                    "PROJECT_TEMPLATE_ROOT": str(root),
                    "PYTHONPATH": str(ROOT / "scripts/validation"),
                },
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Cross-Link Validation", result.stdout)

    def test_actions_profiles_include_cross_links(self) -> None:
        owner = profile_owner()
        with (
            mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}),
            mock.patch.object(owner, "_run_command", return_value=0) as execute,
            open(os.devnull, "rb") as stdin,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(0, owner.run_member("cross-links", root=ROOT, stdin=stdin))
            execute.assert_called_once()
            self.assertFalse(
                any(
                    name == "cross-links"
                    for name, _outcome, _reason in owner._unexecuted_members(
                        owner.PROFILES["full"], root=ROOT
                    )
                )
            )
            for profile in ("full", "release", "task"):
                seen = []
                status = owner.run_profile(
                    profile,
                    member_runner=lambda member, **_kwargs: seen.append(member) or 0,
                )
                self.assertEqual(0, status)
                self.assertIn("cross-links", seen)

    def test_template_test_members_require_valid_template_identity(self) -> None:
        import json

        owner = profile_owner()
        for member in (
            "contract-tests",
            "document-lifecycle-tests",
            "template-distribution",
        ):
            for mode in ("template", "derived", "invalid", "missing"):
                with (
                    self.subTest(member=member, mode=mode),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    if mode != "missing":
                        (root / ".project-template.json").write_text(
                            json.dumps(
                                {
                                    "schema_version": 1,
                                    "workspace_mode": mode,
                                    "project_name": "Project-Template"
                                    if mode == "template"
                                    else "Sample",
                                }
                            ),
                            encoding="utf-8",
                        )
                    with (
                        open(os.devnull, "rb") as stdin,
                        mock.patch.object(
                            owner, "_run_command", return_value=7
                        ) as execute,
                        # The runner names a skipped member on stdout and an
                        # unusable identity on stderr. This suite runs inside
                        # the aggregate validation, where an uncaptured report
                        # reads as a finding about this workspace.
                        contextlib.redirect_stdout(io.StringIO()),
                        contextlib.redirect_stderr(io.StringIO()),
                    ):
                        status = owner.run_member(member, root=root, stdin=stdin)
                    if mode == "template":
                        self.assertEqual(7, status)
                        execute.assert_called_once()
                    elif mode == "derived":
                        self.assertEqual(0, status)
                        execute.assert_not_called()
                        self.assertIn(
                            (
                                member,
                                "not-applicable",
                                "template-maintenance check in a derived workspace",
                            ),
                            owner._unexecuted_members((member,), root=root),
                        )
                    else:
                        self.assertEqual(1, status)
                        execute.assert_not_called()
                        self.assertEqual(
                            (), owner._unexecuted_members((member,), root=root)
                        )

    def test_profile_stops_before_a_duplicate_normalized_leaf_execution(self) -> None:
        owner = profile_owner()
        duplicate = owner.ValidationLeaf(argv=("python3", "fixture.py", "check"))
        executed: list[str] = []
        with (
            mock.patch.dict(
                owner.LEAVES,
                {"first": duplicate, "alias": duplicate},
                clear=True,
            ),
            mock.patch.dict(
                owner.PROFILES,
                {"task": ("first", "alias")},
                clear=True,
            ),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            status = owner.run_profile(
                "task",
                member_runner=lambda member, **_kwargs: executed.append(member) or 0,
            )

        self.assertEqual(1, status)
        self.assertEqual(["first"], executed)

    def test_unknown_profile_fails_before_executing_members(self) -> None:
        executed: list[str] = []
        status = profile_owner().run_profile(
            "unknown",
            member_runner=lambda member, **_kwargs: executed.append(member) or 0,
        )
        self.assertEqual(2, status)
        self.assertEqual([], executed)

    def test_full_profile_aggregates_member_failures(self) -> None:
        """A handoff needs the whole picture, not the earliest symptom."""
        executed: list[str] = []

        def member_runner(member: str, **_kwargs: object) -> int:
            executed.append(member)
            return int(member == "document-contract-all")

        with contextlib.redirect_stdout(io.StringIO()):
            status = profile_owner().run_profile("full", member_runner=member_runner)
        self.assertEqual(1, status)
        self.assertEqual(profile_members("full"), executed)

    def test_full_profile_aggregates_a_real_process_launch_failure(self) -> None:
        """An executable disappearing at launch is a governed member failure."""
        owner = profile_owner()
        executed: list[str] = []
        stderr = io.StringIO()

        def member_runner(member: str, *, root: Path, stdin: object) -> int:
            executed.append(member)
            if member == "document-contract-all":
                return owner._run_command(
                    ("project-template-command-that-does-not-exist",),
                    root=root,
                    stdin=stdin,
                )
            return 0

        with (
            contextlib.redirect_stderr(stderr),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            status = owner.run_profile("full", member_runner=member_runner)

        self.assertEqual(1, status)
        self.assertEqual(profile_members("full"), executed)
        self.assertIn("secret-scan", executed)
        self.assertIn("dependency-audit", executed)
        self.assertEqual(
            "ERROR: validation command could not be started.\n",
            stderr.getvalue(),
        )

    def test_process_argument_overflow_is_a_non_reflective_failure(self) -> None:
        owner = profile_owner()
        stderr = io.StringIO()
        error = OSError(errno.E2BIG, "credential=ghp_do-not-reflect")
        with (
            open(os.devnull, "rb") as member_stdin,
            mock.patch.object(owner.subprocess, "Popen", side_effect=error),
            contextlib.redirect_stderr(stderr),
        ):
            status = owner._run_command(
                ("markdownlint-cli2", "--", "fixture.md"),
                root=ROOT,
                stdin=member_stdin,
            )

        self.assertEqual(1, status)
        self.assertEqual(
            "ERROR: validation command could not be started.\n",
            stderr.getvalue(),
        )
        self.assertNotIn("ghp_", stderr.getvalue())

    def test_a_member_is_dispatched_directly_not_through_a_profile(self) -> None:
        owner = profile_owner()
        self.assertEqual(
            "tracked-markdown-lint",
            owner.LEAVES["tracked-markdown-lint"].adapter,
        )
        self.assertNotIn("full", owner.LEAVES)

    def test_fast_and_task_profiles_fail_fast(self) -> None:
        cases = {
            "fast": "workspace-paths",
            "task": "cross-links",
        }
        for profile, failing_member in cases.items():
            with self.subTest(profile=profile):
                executed: list[str] = []

                def member_runner(member: str, **_kwargs: object) -> int:
                    executed.append(member)
                    return int(member == failing_member)

                status = profile_owner().run_profile(
                    profile, member_runner=member_runner
                )
                self.assertEqual(1, status)
                members = profile_members(profile)
                stop = members.index(failing_member) + 1
                self.assertEqual(members[:stop], executed)

    def test_profile_runner_uses_root_and_devnull_for_every_member(self) -> None:
        owner = profile_owner()
        observations: list[tuple[str, Path, bytes, str | None]] = []

        def member_runner(member: str, *, root: Path, stdin: object) -> int:
            observations.append((member, root, stdin.read(1), os.environ.get("TMPDIR")))
            return 0

        caller_temp = "/fixture/caller-temp"
        expected_member_temp = (
            "/tmp" if os.name == "posix" and Path("/tmp").is_dir() else caller_temp
        )
        with mock.patch.dict(os.environ, {"TMPDIR": caller_temp}):
            status = owner.run_profile("task", member_runner=member_runner)
            self.assertEqual(caller_temp, os.environ["TMPDIR"])

        self.assertEqual(0, status)
        self.assertEqual(
            [
                (member, ROOT, b"", expected_member_temp)
                for member in profile_members("task")
            ],
            observations,
        )

    def test_member_subprocess_is_root_anchored_from_non_repository_cwd(self) -> None:
        owner = profile_owner()
        process = mock.Mock()
        process.wait.return_value = 0
        with tempfile.TemporaryDirectory() as directory:
            previous_cwd = Path.cwd()
            try:
                os.chdir(directory)
                with (
                    open(os.devnull, "rb") as member_stdin,
                    mock.patch.object(
                        owner.subprocess, "Popen", return_value=process
                    ) as run,
                ):
                    status = owner.run_member(
                        "document-contract-all", root=ROOT, stdin=member_stdin
                    )
            finally:
                os.chdir(previous_cwd)

        self.assertEqual(0, status)
        run.assert_called_once_with(
            (
                "python3",
                "scripts/validation/documents.py",
                "contracts",
                "--mode",
                "all",
            ),
            cwd=ROOT,
            stdin=member_stdin,
            start_new_session=True,
        )
        process.wait.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
