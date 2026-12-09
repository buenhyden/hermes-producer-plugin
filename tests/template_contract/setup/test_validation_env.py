"""Contracts for the workspace validation environment.

The hash lock agrees with the repository's tool pins; install, update and
remove act only with `--apply`, only on the venv this workspace owns, and roll
back a failed install; the sandbox shows no host home, runtime socket,
network or secret variable while its positive controls work; a stopped run
removes its own directory; and cleanup removes only this workspace's orphans.
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/setup/validation-env.py"
_SPEC = importlib.util.spec_from_file_location("validation_env", SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
ve = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = ve
_SPEC.loader.exec_module(ve)

ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.invalid",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.invalid",
    "PATH": "/usr/bin:/bin",
}


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        env={**ENV, "HOME": str(cwd)},
    )


def _sandbox_works() -> bool:
    from execution_resources import require_limits

    try:
        require_limits()
        return ve.isolation_probe()["probe"] == "ok"
    except Exception:  # noqa: BLE001 - any failure means the host cannot sandbox
        return False


SANDBOX = _sandbox_works()


class LockTests(unittest.TestCase):
    def pins(self) -> dict[str, str]:
        text = ve.LOCK.read_text(encoding="utf-8")
        return {
            m.group(1).lower(): m.group(2)
            for m in re.finditer(r"^([A-Za-z0-9_.-]+)==(\S+) \\$", text, re.MULTILINE)
        }

    def test_every_locked_requirement_carries_a_hash(self) -> None:
        text = ve.LOCK.read_text(encoding="utf-8")
        blocks = [
            b for b in re.split(r"\n(?=[a-z0-9])", text) if re.match(r"[a-z0-9]", b)
        ]
        self.assertGreater(len(blocks), 5)
        for block in blocks:
            self.assertIn("--hash=sha256:", block, block.splitlines()[0])

    def test_the_lock_agrees_with_the_repository_pins(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts/validation"))
        sys.path.insert(0, str(ROOT / "scripts/lib"))
        import profiles
        from detect_secrets_policy import DETECT_SECRETS_VERSION

        pins = self.pins()
        config = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
        ruff = re.search(r"ruff-pre-commit\s*\n\s*rev: v(\S+)", config)
        yamllint = re.search(r"yamllint\.git\s*\n\s*rev: v(\S+)", config)
        self.assertEqual(pins["pyyaml"], profiles.PYYAML_VERSION)
        self.assertEqual(pins["jsonschema"], profiles.JSONSCHEMA_VERSION)
        self.assertEqual(pins["detect-secrets"], DETECT_SECRETS_VERSION)
        self.assertEqual(pins["pre-commit"], "4.6.2")
        self.assertEqual(pins["ruff"], ruff.group(1) if ruff else None)
        self.assertEqual(pins["yamllint"], yamllint.group(1) if yamllint else None)


class Fixture(unittest.TestCase):
    def setUp(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.base = Path(self._temp.name)
        self.root = self.base / "main"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        (self.root / "a.md").write_text("a\n", encoding="utf-8")
        git(self.root, "add", "a.md")
        git(self.root, "commit", "-q", "-m", "init")
        self.runs = self.base / "runs"
        self._saved = os.environ.get("VALIDATION_ENV_RUNS")
        os.environ["VALIDATION_ENV_RUNS"] = str(self.runs)

    def tearDown(self) -> None:
        if self._saved is None:
            os.environ.pop("VALIDATION_ENV_RUNS", None)
        else:
            os.environ["VALIDATION_ENV_RUNS"] = self._saved
        for path in self.base.rglob("*"):
            if path.is_dir() and not path.is_symlink():
                path.chmod(0o700)
        self._temp.cleanup()

    def fake_venv(self, workspace: str | None = None, path: Path | None = None) -> Path:
        venv = path or ve.venv_path(self.root)
        (venv / "bin").mkdir(parents=True)
        venv.parent.chmod(0o700)
        ve.write_marker(venv, {"workspace": workspace or ve.workspace_id(self.root)})
        return venv


class ToolsetTests(Fixture):
    def test_plans_change_nothing_without_apply(self) -> None:
        self.assertEqual(ve.install(self.root, False)["action"], "install")
        self.assertEqual(ve.remove(self.root, False)["action"], "none")
        self.assertFalse((self.root / ve.ENV_DIR).exists())

    def test_a_foreign_venv_is_refused(self) -> None:
        # Refused before the interpreter matters, wherever the test's Python lives.
        self.fake_venv("someone-else")
        for action in (
            lambda: ve.install(self.root, True),
            lambda: ve.remove(self.root, True),
        ):
            with self.assertRaises(ve.EnvError) as raised:
                action()
            self.assertEqual(raised.exception.code, "ENV_FOREIGN")
        self.assertTrue(ve.venv_path(self.root).exists())

    def test_remove_deletes_only_the_owned_venv(self) -> None:
        self.fake_venv()
        keep = self.root / ve.ENV_DIR / "notes.txt"
        keep.write_text("user file\n", encoding="utf-8")
        self.assertEqual(ve.remove(self.root, True)["action"], "remove")
        self.assertFalse(ve.venv_path(self.root).exists())
        self.assertTrue(keep.exists())

    def test_a_failed_install_restores_the_previous_venv_and_pins_its_pip_call(
        self,
    ) -> None:
        venv = self.fake_venv()
        (venv / "previous").write_text("x", encoding="utf-8")
        offline = {**ve._pip_env(), "PIP_NO_INDEX": "1"}
        calls: list[list[str]] = []
        real = subprocess.run

        def recording(argv, *args, **kwargs):
            calls.append(list(argv))
            return real(argv, *args, **kwargs)

        system = Path(ve.sys.executable)
        with (
            unittest.mock.patch.object(ve, "_base_interpreter", return_value=system),
            unittest.mock.patch.object(ve, "_pip_env", return_value=offline),
            unittest.mock.patch.object(ve.subprocess, "run", recording),
            self.assertRaises(ve.EnvError) as raised,
        ):
            ve.install(self.root, True, update=True)
        self.assertEqual(raised.exception.code, "ENV_INSTALL")
        self.assertTrue((venv / "previous").exists())
        entries = sorted(p.name for p in (self.root / ve.ENV_DIR).iterdir())
        self.assertEqual(entries, ["lock", "venv"])
        pip = next(c for c in calls if "pip" in c)
        for flag in ("--require-hashes", "--no-deps", "--only-binary=:all:"):
            self.assertIn(flag, pip)

    def test_an_interpreter_outside_usr_is_refused(self) -> None:
        with (
            unittest.mock.patch.object(
                ve.sys, "_base_executable", "/opt/py/bin/python3"
            ),
            self.assertRaises(ve.EnvError) as raised,
        ):
            ve.install(self.root, True)
        self.assertEqual(raised.exception.code, "ENV_INTERPRETER")
        self.assertFalse(ve.venv_path(self.root).exists())

    def test_a_venv_creation_failure_is_reported(self) -> None:
        with (
            unittest.mock.patch.object(
                ve, "_base_interpreter", return_value=Path("/bin/false")
            ),
            self.assertRaises(ve.EnvError) as raised,
        ):
            ve.install(self.root, True)
        self.assertEqual(raised.exception.code, "ENV_INSTALL")

    def test_an_interrupted_install_is_recovered(self) -> None:
        good = self.fake_venv(path=self.root / ve.ENV_DIR / "venv.old-1234")
        marker = {"workspace": ve.workspace_id(self.root), "lock_sha256": "x"}
        ve.write_marker(good, marker)
        (good / "kept").write_text("x", encoding="utf-8")
        partial = ve.venv_path(self.root)
        partial.mkdir()
        ve._recover(self.root)
        self.assertTrue((partial / "kept").exists())
        self.assertEqual([p.name for p in (self.root / ve.ENV_DIR).iterdir()], ["venv"])

    def test_recovery_waits_for_the_toolset_lock(self) -> None:
        good = self.fake_venv(path=self.root / ve.ENV_DIR / "venv.old-1234")
        ve.write_marker(good, {"workspace": ve.workspace_id(self.root)})
        building = self.fake_venv()
        held = ve.hold_lock(self.root / ve.ENV_DIR)
        try:
            with (
                unittest.mock.patch.object(
                    ve, "_base_interpreter", return_value=Path("/x")
                ),
                self.assertRaises(ve.EnvError) as raised,
            ):
                ve.install(self.root, True)
        finally:
            os.close(held)
        self.assertEqual(raised.exception.code, "ENV_BUSY")
        self.assertTrue(good.exists() and building.exists())

    def test_recovery_keeps_the_good_copy_when_it_cannot_restore_it(self) -> None:
        good = self.fake_venv(path=self.root / ve.ENV_DIR / "venv.old-1234")
        marker = {"workspace": ve.workspace_id(self.root), "lock_sha256": "x"}
        ve.write_marker(good, marker)
        target = self.base / "elsewhere"
        target.mkdir()
        ve.venv_path(self.root).symlink_to(target)
        ve._recover(self.root)
        self.assertTrue(good.exists())
        self.assertTrue(target.exists())

    def test_a_stop_before_the_rename_keeps_the_previous_venv(self) -> None:
        venv = self.fake_venv()
        (venv / "previous").write_text("x", encoding="utf-8")
        real = Path.rename

        def stopped(path, target):
            if path == venv:
                raise ve._Stop
            return real(path, target)

        system = Path(ve.sys.executable)
        with (
            unittest.mock.patch.object(ve, "_base_interpreter", return_value=system),
            unittest.mock.patch.object(Path, "rename", stopped),
            self.assertRaises(ve.EnvError) as raised,
        ):
            ve.install(self.root, True, update=True)
        self.assertEqual(raised.exception.code, "ENV_STOPPED")
        self.assertTrue((venv / "previous").exists())

    def test_ignored_signals_stay_ignored(self) -> None:
        previous = signal.signal(signal.SIGHUP, signal.SIG_IGN)
        try:
            with ve._stoppable():
                self.assertIs(signal.getsignal(signal.SIGHUP), signal.SIG_IGN)
                self.assertIs(signal.getsignal(signal.SIGTERM), ve._raise_stop)
        finally:
            signal.signal(signal.SIGHUP, previous)

    def test_a_broken_tool_does_not_match_the_lock(self) -> None:
        venv = self.fake_venv()
        marker = {
            "workspace": ve.workspace_id(self.root),
            "lock_sha256": ve._sha256(ve.LOCK),
        }
        ve.write_marker(venv, marker)
        script = venv / "bin" / "pre-commit"
        script.write_text("#!/nonexistent/python\n", encoding="utf-8")
        script.chmod(0o755)
        state = ve.env_state(self.root)
        self.assertIsNone(state["tools"]["pre-commit"])
        self.assertFalse(state["matches_lock"])

    def test_pip_ignores_user_configuration_and_caches(self) -> None:
        with unittest.mock.patch.dict(
            os.environ, {"PIP_INDEX_URL": "http://x.invalid"}
        ):
            env = ve._pip_env()
        self.assertNotIn("PIP_INDEX_URL", env)
        self.assertEqual(env["PIP_CONFIG_FILE"], os.devnull)
        self.assertEqual(env["PIP_NO_CACHE_DIR"], "1")

    def test_a_run_needs_the_installed_toolset(self) -> None:
        with self.assertRaises(ve.EnvError) as raised:
            ve.run(self.root, "fast", "HEAD", False, 60)
        self.assertEqual(raised.exception.code, "ENV_TOOLSET")
        self.assertFalse(self.runs.exists())

    def test_an_ambient_git_dir_cannot_redirect_the_workspace(self) -> None:
        other = self.base / "other"
        other.mkdir()
        git(other, "init", "-q")
        with unittest.mock.patch.dict(os.environ, {"GIT_DIR": str(other / ".git")}):
            self.assertEqual(ve.main_root(self.root), self.root)

    def test_a_shared_run_base_must_be_private(self) -> None:
        base = ve.runs_base()
        base.mkdir(parents=True)
        base.chmod(0o777)
        with self.assertRaises(ve.EnvError) as raised:
            ve._new_run(self.root, "0" * 40)
        self.assertEqual(raised.exception.code, "ENV_UNSAFE")


class SandboxShapeTests(unittest.TestCase):
    def command(self, venv: Path | None) -> list[str]:
        with unittest.mock.patch.object(
            ve.shutil, "which", return_value="/usr/bin/bwrap"
        ):
            return ve.sandbox_command(Path("/tmp/clone"), venv, ["true"])

    def test_the_sandbox_binds_no_host_home_socket_or_network(self) -> None:
        command = self.command(None)
        for flag in ("--unshare-all", "--clearenv", "--die-with-parent"):
            self.assertIn(flag, command)
        self.assertEqual(command[command.index("--remount-ro") + 1], "/")
        binds = {
            command[i + 1]
            for i, a in enumerate(command)
            if a in ("--bind", "--ro-bind")
        }
        allowed = {"/usr", "/tmp/clone", "/bin", "/sbin", "/lib", "/lib32", "/lib64"}
        self.assertTrue(binds <= allowed, binds)
        etc = {command[i + 1] for i, a in enumerate(command) if a == "--ro-bind-try"}
        self.assertNotIn("/etc", etc)
        self.assertFalse({"/etc/environment", "/etc/profile.d", "/etc/pip.conf"} & etc)
        tmpfs = {command[i + 1] for i, a in enumerate(command) if a == "--tmpfs"}
        self.assertEqual(tmpfs, {"/tmp", "/home"})

    def test_the_toolset_is_the_only_extra_bind_and_is_read_only(self) -> None:
        venv = Path("/srv/ws/.workspace-env/venv")
        command = self.command(venv)
        bound = [
            (a, b)
            for a, b in itertools.pairwise(command)
            if b == str(venv) and a.startswith("--")
        ]
        self.assertEqual(bound, [("--ro-bind", str(venv))])
        rw = [command[i + 1] for i, a in enumerate(command) if a == "--bind"]
        self.assertEqual(rw, ["/tmp/clone"])


class CleanupTests(Fixture):
    def test_kept_output_holds_disk_reservation_until_explicit_cleanup(self) -> None:
        pool = self.base / "admission"

        def completed(_command, log, _lease):
            log.write_text("completed\n", encoding="utf-8")
            return 0

        with (
            unittest.mock.patch.object(ve, "pool_path", return_value=pool),
            unittest.mock.patch.object(ve, "_execute", side_effect=completed),
        ):
            result = ve._sandboxed(self.root, "HEAD", True, 30, ["true"], False)
            kept = Path(result["kept"])
            self.assertTrue(kept.is_dir())
            token = ve.read_marker(kept)["resource_token"]
            self.assertIn(
                token, json.loads((pool / "state.json").read_text())["leases"]
            )
            self.assertFalse(result["reservation_released"])
            cleanup = ve.cleanup(self.root, True)
        self.assertIn(kept.name, cleanup["removed"])
        self.assertFalse(kept.exists())
        self.assertNotIn(token, json.loads((pool / "state.json").read_text())["leases"])

    def test_interrupted_marker_write_preserves_the_previous_complete_owner(
        self,
    ) -> None:
        run = self.base / "run"
        run.mkdir()
        previous = {"workspace": ve.workspace_id(self.root), "token": "previous"}
        ve.write_marker(run, previous)
        real = Path.write_text

        def interrupted(path, text, *args, **kwargs):
            if path.parent == run:
                real(path, "{", encoding="utf-8")
                raise OSError("interrupted owner write")
            return real(path, text, *args, **kwargs)

        with (
            unittest.mock.patch.object(Path, "write_text", interrupted),
            self.assertRaises(OSError),
        ):
            ve.write_marker(run, {**previous, "token": "replacement"})
        self.assertEqual(ve.read_marker(run), previous)

    def test_invalid_timeout_is_refused_before_creating_a_run(self) -> None:
        for timeout in (float("nan"), float("inf"), 0, -1, 3601):
            with (
                self.subTest(timeout=timeout),
                unittest.mock.patch.object(
                    ve,
                    "_new_run",
                    side_effect=ve.EnvError("TEST_STARTUP", "startup reached"),
                ) as create,
            ):
                with self.assertRaises(ve.EnvError):
                    ve._sandboxed(self.root, "HEAD", False, timeout, ["true"], False)
                create.assert_not_called()

    def test_cleanup_removes_only_this_workspaces_orphans(self) -> None:
        base = ve.private_dir(ve.runs_base())
        mine = ve.workspace_id(self.root)
        for name, owner in (("dead", mine), ("live", mine), ("foreign", "other")):
            (base / name).mkdir()
            ve.write_marker(base / name, {"workspace": owner, "pid": 1})
        (base / "unmarked").mkdir()
        held = ve.hold_lock(base / "live")
        try:
            plan = ve.cleanup(self.root, False)
            self.assertEqual((plan["orphans"], plan["removed"]), (["dead"], []))
            self.assertEqual(ve.cleanup(self.root, True)["removed"], ["dead"])
        finally:
            os.close(held)
        self.assertEqual(
            sorted(p.name for p in base.iterdir()), ["foreign", "live", "unmarked"]
        )

    def test_removal_never_follows_a_link_out_of_the_run(self) -> None:
        base = ve.private_dir(ve.runs_base())
        run = base / "run"
        run.mkdir()
        ve.write_marker(run, {"workspace": ve.workspace_id(self.root)})
        victim = self.base / "victim"
        victim.write_text("keep\n", encoding="utf-8")
        victim.chmod(0o640)
        trap = run / "clone" / "trap"
        trap.mkdir(parents=True)
        (trap / "link").symlink_to(victim)
        trap.chmod(0o555)
        self.assertTrue(ve.remove_owned(run, ve.workspace_id(self.root)))
        self.assertEqual(victim.stat().st_mode & 0o777, 0o640)
        self.assertEqual(victim.read_text(encoding="utf-8"), "keep\n")

    def test_removal_survives_an_unreadable_directory(self) -> None:
        base = ve.private_dir(ve.runs_base())
        run = base / "run"
        run.mkdir()
        ve.write_marker(run, {"workspace": ve.workspace_id(self.root)})
        hidden = run / "clone" / "a" / "hidden"
        hidden.mkdir(parents=True)
        (hidden / "f").write_text("x", encoding="utf-8")
        hidden.chmod(0)
        self.assertTrue(ve.remove_owned(run, ve.workspace_id(self.root)))
        self.assertFalse(run.exists())

    def test_observing_runs_creates_no_lock_file(self) -> None:
        base = ve.private_dir(ve.runs_base())
        run = base / "run"
        run.mkdir()
        ve.write_marker(run, {"workspace": ve.workspace_id(self.root)})
        self.assertEqual(ve.owned_runs(self.root)[0]["state"], "orphan")
        self.assertEqual([p.name for p in run.iterdir()], ["owner.json"])

    def test_removal_clears_a_read_only_tree_and_drops_the_marker_last(self) -> None:
        base = ve.private_dir(ve.runs_base())
        run = base / "run"
        run.mkdir()
        ve.write_marker(run, {"workspace": ve.workspace_id(self.root)})
        locked = run / "clone" / "locked"
        locked.mkdir(parents=True)
        (locked / "f").write_text("x", encoding="utf-8")
        locked.chmod(0o555)
        self.assertTrue(ve.remove_owned(run, ve.workspace_id(self.root)))
        self.assertFalse(run.exists())

    def test_a_run_being_removed_keeps_its_lock_until_its_marker(self) -> None:
        base = ve.private_dir(ve.runs_base())
        run = base / "run"
        run.mkdir()
        ve.write_marker(run, {"workspace": ve.workspace_id(self.root)})
        held = ve.hold_lock(run)
        (run / "clone").mkdir()
        seen: list[bool] = []
        real = ve.remove_owned.__globals__["_clear"]

        def observing(path):
            seen.append((run / "lock").exists())
            return real(path)

        try:
            with unittest.mock.patch.dict(
                ve.remove_owned.__globals__, {"_clear": observing}
            ):
                self.assertTrue(ve.remove_owned(run, ve.workspace_id(self.root)))
        finally:
            os.close(held)
        self.assertEqual(seen, [True])


@unittest.skipUnless(SANDBOX, "bubblewrap or mandatory user-systemd limits unavailable")
class SandboxTests(Fixture):
    def test_selftest_holds_every_boundary_with_working_controls(self) -> None:
        result = ve.selftest(self.root, "HEAD")
        self.assertTrue(result["passed"], result["failures"])
        self.assertEqual(result["probe"]["work_write"], "allowed")
        self.assertTrue(result["probe"]["stdin_is_null"])
        self.assertTrue(result["removed"])
        self.assertEqual(list(ve.runs_base().iterdir()), [])

    def test_the_clone_holds_only_the_commit_and_its_history(self) -> None:
        (self.root / ".workspace-memory").mkdir()
        (self.root / ".workspace-capture").mkdir()
        (self.root / ".env").write_text("SYNTHETIC=1\n", encoding="utf-8")
        git(self.root, "checkout", "-q", "-b", "other")
        (self.root / "other.md").write_text("o\n", encoding="utf-8")
        git(self.root, "add", "other.md")
        git(self.root, "commit", "-q", "-m", "other")
        git(self.root, "checkout", "-q", "main")
        argv = [
            "sh",
            "-c",
            "ls -A /work/repo; git -C /work/repo rev-list --all | wc -l",
        ]
        result = ve._sandboxed(self.root, "main", False, 60, argv, False)
        self.assertEqual(result["log_tail"].split(), [".git", "a.md", "1"])

    def test_the_clone_carries_only_the_published_main_ref(self) -> None:
        head = subprocess.run(
            ["git", "-C", str(self.root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        git(self.root, "update-ref", "refs/remotes/origin/main", head)
        git(self.root, "update-ref", "refs/remotes/origin/feature", head)
        argv = ["git", "for-each-ref", "--format=%(refname)"]
        result = ve._sandboxed(self.root, "HEAD", False, 60, argv, False)
        self.assertEqual(result["log_tail"].split(), ["refs/remotes/origin/main"])

    def test_a_commit_that_is_not_a_ref_tip_can_be_validated(self) -> None:
        first = subprocess.run(
            ["git", "-C", str(self.root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        (self.root / "b.md").write_text("b\n", encoding="utf-8")
        git(self.root, "add", "b.md")
        git(self.root, "commit", "-q", "-m", "second")
        result = ve._sandboxed(
            self.root, "HEAD~1", False, 60, ["ls", "/work/repo"], False
        )
        self.assertEqual((result["ref"], result["log_tail"].split()), (first, ["a.md"]))

    def test_a_linked_worktree_validates_its_own_head(self) -> None:
        linked = self.base / "linked"
        git(self.root, "worktree", "add", "-q", "-b", "side", str(linked))
        (linked / "b.md").write_text("b\n", encoding="utf-8")
        git(linked, "add", "b.md")
        git(linked, "commit", "-q", "-m", "side")
        head = subprocess.run(
            ["git", "-C", str(linked), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        result = ve._sandboxed(linked, "HEAD", False, 60, ["true"], False)
        self.assertEqual(result["ref"], head)

    def test_a_timed_out_run_removes_its_directory(self) -> None:
        with self.assertRaises(ve.EnvError) as raised:
            ve._sandboxed(self.root, "HEAD", False, 1, ["sleep", "30"], False)
        self.assertEqual(raised.exception.code, "ENV_TIMEOUT")
        self.assertEqual(list(ve.runs_base().iterdir()), [])

    def terminate(self, sig: int) -> dict:
        code = (
            "import importlib.util as u, json, pathlib;"
            f"spec = u.spec_from_file_location('v', {str(SCRIPT)!r});"
            "v = u.module_from_spec(spec); spec.loader.exec_module(v);"
            f"print(json.dumps(v._sandboxed(pathlib.Path({str(self.root)!r}), 'HEAD',"
            " False, 60, ['sleep', '30'], False)))"
        )
        proc = subprocess.Popen(
            [sys.executable, "-c", code], stdout=subprocess.PIPE, text=True
        )
        deadline = time.monotonic() + 20
        while not (ve.runs_base().exists() and any(ve.runs_base().iterdir())):
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.05)
        time.sleep(1)
        proc.send_signal(sig)
        out, _ = proc.communicate(timeout=30)
        return json.loads(out)

    def test_a_terminated_or_interrupted_run_removes_its_directory(self) -> None:
        for sig in (signal.SIGTERM, signal.SIGINT):
            result = self.terminate(sig)
            self.assertEqual(
                (result["exit"], result["stopped"], result["removed"]),
                (130, True, True),
            )
            self.assertEqual(list(ve.runs_base().iterdir()), [])


if __name__ == "__main__":
    unittest.main()
