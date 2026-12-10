"""Contracts for the workspace validation environment.

The hash lock agrees with repository tool pins; install, update and remove
act only on the owned venv and roll back failures. Cleanup removes only this
workspace's orphaned runs from earlier versions.
"""

from __future__ import annotations

import importlib.util
import os
import re
import signal
import subprocess
import sys
import tempfile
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

    def test_an_ambient_git_dir_cannot_redirect_the_workspace(self) -> None:
        other = self.base / "other"
        other.mkdir()
        git(other, "init", "-q")
        with unittest.mock.patch.dict(os.environ, {"GIT_DIR": str(other / ".git")}):
            self.assertEqual(ve.main_root(self.root), self.root)


class CleanupTests(Fixture):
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


if __name__ == "__main__":
    unittest.main()
