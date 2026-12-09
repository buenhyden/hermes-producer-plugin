"""The parallel dispatcher runs work units in isolated worktrees under leases.

Every case builds a temporary Git repository and runs the real dispatcher with
shell workers; no live file of this repository is read or written.
"""

from __future__ import annotations

import fcntl
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/harness/parallel-dispatch.py"
sys.path.insert(0, str(ROOT / "scripts/lib"))


def runtime_unavailable() -> str | None:
    from execution_resources import ResourceError, require_limits

    try:
        require_limits()
    except (ResourceError, OSError, subprocess.SubprocessError) as error:
        return str(error)
    return None


RUNTIME_UNAVAILABLE = runtime_unavailable()


class PlanBudgetTests(unittest.TestCase):
    def test_invalid_budgets_are_refused_before_execution(self) -> None:
        spec = importlib.util.spec_from_file_location("parallel_budget_test", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temporary:
            plan_path = Path(temporary) / "plan.json"
            cases = (
                ("unit", float("nan")),
                ("unit", float("inf")),
                ("unit", 0),
                ("unit", -1),
                ("unit", 3601),
                ("integration_timeout", float("nan")),
                ("integration_timeout", 3601),
                ("lease_seconds", float("inf")),
                ("lease_seconds", 7201),
                ("max_workers", 0),
                ("max_workers", 3),
                ("max_workers", 1.5),
            )
            for key, value in cases:
                with self.subTest(key=key, value=value):
                    plan = {"units": [{"id": "A", "command": ["true"]}]}
                    if key == "unit":
                        plan["units"][0]["timeout"] = value
                    else:
                        plan[key] = value
                    plan_path.write_text(json.dumps(plan), encoding="utf-8")
                    with self.assertRaises(module.PlanError):
                        module.load_plan(plan_path)


class PatchTransferTests(unittest.TestCase):
    def setUp(self) -> None:
        spec = importlib.util.spec_from_file_location("parallel_patch_test", SCRIPT)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.run = self.base / "run-fixture"
        self.owned = self.run / "integration"
        self.owned.mkdir(parents=True)
        self.dispatcher = self.module.Dispatcher.__new__(self.module.Dispatcher)
        self.dispatcher.run_dir = self.run
        self.dispatcher.base = "fixture-base"
        self.dispatcher.plan = {"integration_timeout": 30}
        self.dispatcher.accepted = []
        self.dispatcher.reservations = {
            "integration": SimpleNamespace(
                state={
                    "owned_paths": [str(self.owned)],
                    "budget": {"disk_bytes": 64},
                }
            )
        }
        self.dispatcher.reserve = mock.Mock()
        self.dispatcher.worktree = mock.Mock(return_value=(self.owned, "fixture-tree"))
        self.dispatcher.retire = mock.Mock(
            side_effect=lambda _name: shutil.rmtree(self.owned)
        )
        self.patch = self.base / "run-fixture.patch"

    def test_oversized_patch_is_refused_before_destination_write(self) -> None:
        with mock.patch.object(self.module, "git_raw", return_value=b"x" * 65):
            result = self.dispatcher.integrate()
        self.assertEqual(result["state"], "failed")
        self.assertFalse(self.patch.exists())
        self.dispatcher.retire.assert_called_once_with("integration")

    def test_interrupted_transfer_leaves_no_unowned_partial_patch(self) -> None:
        observed = []

        def interrupted(source, destination):
            observed.append(Path(source))
            self.assertTrue(Path(source).is_relative_to(self.owned))
            self.assertEqual(Path(destination), self.patch)
            raise OSError("interrupted patch publication")

        with (
            mock.patch.object(self.module, "git_raw", return_value=b"patch"),
            mock.patch.object(self.module.os, "replace", interrupted),
        ):
            result = self.dispatcher.integrate()
        self.assertEqual(result["state"], "failed")
        self.assertTrue(observed)
        self.assertFalse(self.patch.exists())
        self.assertFalse(self.owned.exists())

    def test_completed_patch_survives_owned_worktree_cleanup(self) -> None:
        with mock.patch.object(self.module, "git_raw", return_value=b"patch"):
            result = self.dispatcher.integrate()
        self.assertEqual(result["state"], "not-run")
        self.assertEqual(self.patch.read_bytes(), b"patch")
        self.assertFalse(self.owned.exists())

    def test_owned_symlink_never_selects_a_foreign_registered_worktree(self) -> None:
        repo, foreign = self.base / "repo", self.base / "foreign"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / "seed").write_text("fixture", encoding="utf-8")
        for args in (
            ["add", "seed"],
            [
                "-c",
                "user.name=fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            ],
            ["worktree", "add", "-q", "--detach", str(foreign)],
        ):
            subprocess.run(["git", "-C", str(repo), *args], check=True)
        link = self.owned / "foreign-link"
        link.symlink_to(foreign)
        with mock.patch.object(self.module, "git", wraps=self.module.git) as query:
            self.module.remove_worktree(repo, link)
            query.assert_not_called()
        self.assertFalse(link.is_symlink())
        self.assertEqual((foreign / "seed").read_text(), "fixture")
        registration = subprocess.check_output(
            ["git", "-C", str(repo), "worktree", "list", "--porcelain"], text=True
        )
        self.assertIn(f"worktree {foreign}", registration)


@unittest.skipIf(
    RUNTIME_UNAVAILABLE, f"hard-limit runtime unavailable: {RUNTIME_UNAVAILABLE}"
)
class DispatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        base = Path(self._tmp.name)
        self.repo, self.state = base / "repo", base / "state"
        self.repo.mkdir()
        for args in (
            ("init", "-q"),
            ("config", "user.email", "t@example.invalid"),
            ("config", "user.name", "t"),
            ("config", "commit.gpgsign", "false"),
            ("config", "core.autocrlf", "false"),
        ):
            self.git(*args)
        (self.repo / "seed.txt").write_text("seed\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "seed")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.repo, check=True, capture_output=True, text=True
        ).stdout

    def unit(self, uid, script, owned=(), deps=(), resources=(), timeout=30):
        return {
            "id": uid,
            "command": ["sh", "-c", script],
            "depends_on": list(deps),
            "owned_paths": list(owned),
            "resources": list(resources),
            "timeout": timeout,
        }

    def plan(self, units, integration=None, workers=2, lease=30, base="HEAD") -> Path:
        path = self.state.parent / "run.json"
        path.write_text(
            json.dumps(
                {
                    "base": base,
                    "max_workers": workers,
                    "lease_seconds": lease,
                    "integration": integration,
                    "integration_timeout": 30,
                    "units": units,
                }
            ),
            encoding="utf-8",
        )
        return path

    def run_plan(self, *args, **kwargs) -> tuple[int, dict]:
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "run",
                str(self.plan(*args, **kwargs)),
                "--repo",
                str(self.repo),
                "--state-dir",
                str(self.state),
            ],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        try:
            report = json.loads(result.stdout)
        except json.JSONDecodeError:
            self.fail(result.stdout + result.stderr)
        return result.returncode, report

    def spawn(self, plan: Path) -> subprocess.Popen:
        return subprocess.Popen(
            [
                sys.executable,
                str(SCRIPT),
                "run",
                str(plan),
                "--repo",
                str(self.repo),
                "--state-dir",
                str(self.state),
            ],
            stdout=subprocess.PIPE,
            text=True,
        )

    def wait_for(self, path: Path) -> int:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if path.exists() and path.read_text().strip():
                return int(path.read_text().strip())
            time.sleep(0.1)
        self.fail(f"{path} was never written")

    def assert_dead(self, pid: int) -> None:
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            stat = Path(f"/proc/{pid}/stat")
            if stat.exists() and stat.read_text().split(")")[-1].split()[0] == "Z":
                return
            time.sleep(0.1)
        self.fail(f"process {pid} is still alive")

    def assert_clean(self) -> None:
        self.assertEqual(len(self.git("worktree", "list").splitlines()), 1)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_independent_units_overlap_and_integrate_once(self) -> None:
        code, report = self.run_plan(
            [
                self.unit("A", "sleep 1; echo a > a.txt", ["a.txt"]),
                self.unit("B", "sleep 1; echo b > b.txt", ["b.txt"]),
            ],
            integration=["sh", "-c", "test -f a.txt && test -f b.txt"],
        )
        self.assertEqual(code, 0, report)
        a, b = report["units"]["A"], report["units"]["B"]
        self.assertEqual((a["state"], b["state"]), ("accepted", "accepted"))
        self.assertTrue(a["started"] < b["finished"] and b["started"] < a["finished"])
        self.assertEqual(report["integration"]["state"], "passed")
        self.assertAlmostEqual(
            report["timing"]["serial_run_seconds"],
            sum(entry["run_seconds"] for entry in (a, b)),
            places=3,
        )
        for key in ("setup_seconds", "integration_seconds"):
            self.assertIn(key, report["timing"])
        self.assertNotEqual(a["token"], b["token"])
        self.assert_clean()

    def test_overlapping_paths_are_serialized_and_see_earlier_results(self) -> None:
        script = "sleep 1; echo {0} >> shared/log.txt"
        code, report = self.run_plan(
            [
                self.unit("A", "mkdir -p shared; " + script.format("a"), ["shared"]),
                self.unit(
                    "B", "mkdir -p shared; " + script.format("b"), ["shared/log.txt"]
                ),
            ],
            integration=["sh", "-c", "test $(wc -l < shared/log.txt) -eq 2"],
        )
        self.assertEqual(code, 0, report)
        a, b = report["units"]["A"], report["units"]["B"]
        self.assertTrue(a["finished"] <= b["started"] or b["finished"] <= a["started"])
        self.assertEqual(report["integration"]["state"], "passed")

    def test_a_shared_resource_serializes_disjoint_paths(self) -> None:
        code, report = self.run_plan(
            [
                self.unit(
                    "A", "sleep 1; echo a > a.txt", ["a.txt"], resources=["registry"]
                ),
                self.unit(
                    "B", "sleep 1; echo b > b.txt", ["b.txt"], resources=["registry"]
                ),
            ]
        )
        self.assertEqual(code, 0, report)
        a, b = report["units"]["A"], report["units"]["B"]
        self.assertTrue(a["finished"] <= b["started"] or b["finished"] <= a["started"])

    def test_a_write_outside_owned_paths_is_rejected(self) -> None:
        code, report = self.run_plan(
            [self.unit("A", "echo x > a.txt; echo y > seed.txt", ["a.txt"])]
        )
        self.assertEqual(code, 1)
        self.assertEqual(report["units"]["A"]["state"], "rejected")
        self.assertIn("seed.txt", report["units"]["A"]["reason"])
        self.assertEqual(report["integration"]["applied"], [])
        self.assert_clean()

    def test_a_failure_blocks_only_its_dependents(self) -> None:
        code, report = self.run_plan(
            [
                self.unit("A", "exit 3", ["a.txt"]),
                self.unit("B", "echo b > b.txt", ["b.txt"], deps=["A"]),
                self.unit("C", "echo c > c.txt", ["c.txt"]),
            ]
        )
        self.assertEqual(code, 1)
        states = {k: v["state"] for k, v in report["units"].items()}
        self.assertEqual(states, {"A": "failed", "B": "blocked", "C": "accepted"})
        self.assertEqual(report["integration"]["applied"], ["C"])

    def test_a_dependent_starts_from_its_dependency_result(self) -> None:
        code, report = self.run_plan(
            [
                self.unit("A", "echo a > a.txt", ["a.txt"]),
                self.unit("B", "cp a.txt b.txt", ["b.txt"], deps=["A"]),
            ]
        )
        self.assertEqual(code, 0, report)
        self.assertEqual(report["units"]["B"]["state"], "accepted")

    def test_an_expired_lease_rejects_the_late_result(self) -> None:
        code, report = self.run_plan(
            [self.unit("A", "sleep 4; echo a > a.txt", ["a.txt"])], lease=1
        )
        self.assertEqual(code, 1)
        self.assertEqual(report["units"]["A"]["state"], "stale")
        self.assertEqual(report["integration"]["applied"], [])
        self.assert_clean()

    def test_a_worker_that_dies_leaves_nothing_behind(self) -> None:
        code, report = self.run_plan([self.unit("A", "kill -9 $$", ["a.txt"])])
        self.assertEqual(code, 1)
        self.assertEqual(report["units"]["A"]["state"], "failed")
        self.assert_clean()

    def test_cancel_stops_workers_and_their_children_and_cleans_up(self) -> None:
        for sig in (signal.SIGTERM, signal.SIGINT):
            with self.subTest(sig=sig):
                pid_file = self.state.parent / f"child-{int(sig)}.pid"
                script = f"sleep 60 & echo $! > {pid_file}; sleep 60"
                proc = self.spawn(self.plan([self.unit("A", script, ["a.txt"])]))
                child = self.wait_for(pid_file)
                proc.send_signal(sig)
                out, _ = proc.communicate(timeout=20)
                self.assertEqual(proc.returncode, 130)
                self.assertEqual(json.loads(out)["units"]["A"]["state"], "cancelled")
                self.assert_dead(child)
                self.assert_clean()
                self.assertEqual(list(self.state.glob("run-*")), [])

    def test_cancel_during_integration_stops_the_check(self) -> None:
        pid_file = self.state.parent / "integration.pid"
        proc = self.spawn(
            self.plan(
                [self.unit("A", "echo a > a.txt", ["a.txt"])],
                integration=["sh", "-c", f"echo $$ > {pid_file}; sleep 60"],
            )
        )
        checker = self.wait_for(pid_file)
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=20)
        self.assertEqual(proc.returncode, 130)
        self.assertEqual(json.loads(out)["integration"]["state"], "cancelled")
        self.assert_dead(checker)
        self.assert_clean()

    def test_a_killed_dispatcher_is_recovered_by_the_next_run(self) -> None:
        pid_file = self.state.parent / "orphan.pid"
        proc = self.spawn(
            self.plan([self.unit("A", f"echo $$ > {pid_file}; sleep 60", ["a.txt"])])
        )
        worker = self.wait_for(pid_file)
        proc.kill()
        proc.wait(timeout=10)
        code, report = self.run_plan([self.unit("B", "echo b > b.txt", ["b.txt"])])
        self.assertEqual(code, 0, report)
        self.assertEqual(report["recovered"], 1)
        self.assert_dead(worker)
        self.assert_clean()

    def test_recovery_spares_a_group_that_is_not_ours(self) -> None:
        stranger = subprocess.Popen(["sleep", "60"], start_new_session=True)
        try:
            meta = self.state / "run-0-0" / "_meta"
            meta.mkdir(parents=True)
            for place in (meta, meta.parent):
                (place / "A.pgid").write_text(str(stranger.pid), encoding="utf-8")
            code, report = self.run_plan([self.unit("B", "echo b > b.txt", ["b.txt"])])
            self.assertEqual((code, report["recovered"]), (0, 0))
            self.assertIsNone(stranger.poll())
            self.assertTrue(meta.is_dir())
        finally:
            stranger.kill()
            stranger.wait()

    def test_a_rename_out_of_an_unowned_path_is_rejected(self) -> None:
        code, report = self.run_plan([self.unit("A", "mv seed.txt a.txt", ["a.txt"])])
        self.assertEqual(code, 1)
        self.assertEqual(report["units"]["A"]["state"], "rejected")
        self.assertIn("seed.txt", report["units"]["A"]["reason"])

    def test_paths_with_spaces_and_crlf_bytes_survive(self) -> None:
        check = (
            "import sys; "
            "sys.exit(open('dir a/f.txt', 'rb').read() != b'a\\r\\nb\\r\\n')"
        )
        code, report = self.run_plan(
            [
                self.unit(
                    "A",
                    "mkdir -p 'dir a'; printf 'a\\r\\nb\\r\\n' > 'dir a/f.txt'",
                    ["dir a"],
                )
            ],
            integration=["python3", "-c", check],
        )
        self.assertEqual(code, 0, report)
        self.assertEqual(report["units"]["A"]["changed"], ["dir a/f.txt"])
        self.assertEqual(report["integration"]["state"], "passed")

    def test_a_failing_integration_check_fails_the_run(self) -> None:
        code, report = self.run_plan(
            [self.unit("A", "echo a > a.txt", ["a.txt"])],
            integration=["sh", "-c", "echo broken >&2; exit 4"],
        )
        self.assertEqual(code, 1)
        integration = report["integration"]
        self.assertEqual((integration["state"], integration["exit"]), ("failed", 4))
        self.assertIn("broken", integration["output_tail"])
        self.assert_clean()

    def test_a_technical_timeout_fails_the_unit(self) -> None:
        code, report = self.run_plan(
            [self.unit("A", "sleep 30", ["a.txt"], timeout=8)], lease=60
        )
        self.assertEqual(code, 1)
        self.assertEqual(report["units"]["A"]["reason"], "technical timeout")
        self.assert_clean()

    def test_one_worker_runs_units_in_turn_and_joins_two_dependencies(self) -> None:
        code, report = self.run_plan(
            [
                self.unit("A", "sleep 1; echo a > a.txt", ["a.txt"]),
                self.unit("B", "sleep 1; echo b > b.txt", ["b.txt"]),
                self.unit("C", "cat a.txt b.txt > c.txt", ["c.txt"], deps=["A", "B"]),
            ],
            workers=1,
            integration=["sh", "-c", "test $(wc -l < c.txt) -eq 2"],
        )
        self.assertEqual(code, 0, report)
        a, b = report["units"]["A"], report["units"]["B"]
        self.assertTrue(a["finished"] <= b["started"] or b["finished"] <= a["started"])

    def test_a_worker_that_cannot_start_fails_alone(self) -> None:
        code, report = self.run_plan(
            [
                {
                    "id": "A",
                    "command": ["/nonexistent/command"],
                    "owned_paths": ["a.txt"],
                },
                self.unit("B", "echo b > b.txt", ["b.txt"]),
            ]
        )
        self.assertEqual(code, 1)
        self.assertEqual(report["units"]["A"]["state"], "failed")
        self.assertEqual(report["units"]["B"]["state"], "accepted")
        self.assert_clean()

    def test_an_unknown_base_is_refused_before_any_run(self) -> None:
        code, report = self.run_plan([self.unit("A", "true")], base="no-such-ref")
        self.assertEqual(code, 2)
        self.assertIn("error", report)
        self.assertEqual(list(self.state.glob("run-*")), [])

    def test_a_second_dispatcher_on_the_same_lease_store_is_refused(self) -> None:
        self.state.mkdir(parents=True, exist_ok=True)
        with open(self.state / ".lock", "w") as held:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
            code, report = self.run_plan([self.unit("A", "true", ["a.txt"])])
        self.assertEqual(code, 2)
        self.assertIn("another dispatcher", report["error"])
        self.assert_clean()

    def test_invalid_plans_are_refused(self) -> None:
        for units in (
            [self.unit("A", "true", deps=["B"]), self.unit("B", "true", deps=["A"])],
            [self.unit("A", "true", ["../outside"])],
            [self.unit("A", "true"), self.unit("A", "true")],
            [self.unit("../escape", "true")],
            [self.unit("integration", "true")],
        ):
            with self.subTest(units=[u["id"] for u in units]):
                code, report = self.run_plan(units)
                self.assertEqual(code, 2)
                self.assertIn("error", report)


FAKE_CLAUDE = """#!{python}
import json, os, pathlib, sys
prompt = sys.stdin.read()
pathlib.Path({env_out!r}).write_text(json.dumps(dict(os.environ)))
pathlib.Path({argv_out!r}).write_text(json.dumps(sys.argv))
session = sys.argv[sys.argv.index("--session-id") + 1]
print(json.dumps({{"type": "system", "session_id": session, "tools": ["Edit"]}}))
pathlib.Path("owned.txt").write_text(prompt.splitlines()[0] + "\\n")
print(json.dumps({{"type": "result", "subtype": "success", "is_error": {error},
                  "session_id": session, "num_turns": 2, "total_cost_usd": 0.01}}))
sys.exit(1 if {error} else 0)
"""


@unittest.skipIf(
    RUNTIME_UNAVAILABLE, f"hard-limit runtime unavailable: {RUNTIME_UNAVAILABLE}"
)
class ProviderDispatchTests(unittest.TestCase):
    """Provider units with a stand-in `claude` on PATH; not a native observation."""

    setUp, tearDown, git = (
        DispatchTests.setUp,
        DispatchTests.tearDown,
        DispatchTests.git,
    )

    def prepare(self, error=False) -> dict:
        (self.repo / ".gitignore").write_text("_workspace/\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "ignore workspace")
        record = {
            "request_ref": f"native:claude:{'f' * 64}:1",
            "request_revision": "1",
            "request_digest": "0" * 64,
            "state": "active",
        }
        relative = f"_workspace/repo-support/dispatch/native-brief/{'f' * 64}/current-request.json"
        self.request = self.repo / relative
        self.request.parent.mkdir(parents=True)
        self.request.write_text(json.dumps(record), encoding="utf-8")
        bin_dir = self.state.parent / "bin"
        bin_dir.mkdir()
        self.env_out, self.argv_out = bin_dir / "env.json", bin_dir / "argv.json"
        fake = bin_dir / "claude"
        fake.write_text(
            FAKE_CLAUDE.format(
                python=sys.executable,
                env_out=str(self.env_out),
                argv_out=str(self.argv_out),
                error=error,
            ),
            encoding="utf-8",
        )
        fake.chmod(0o755)
        return {
            "base": self.git("rev-parse", "HEAD").strip(),
            "branch": self.git("symbolic-ref", "--short", "HEAD").strip(),
            "integration_owner": "platform-engineer",
            "request": {
                "path": relative,
                "request_ref": record["request_ref"],
                "request_digest": record["request_digest"],
            },
            "units": [
                {
                    "id": "W",
                    "provider": {
                        "name": "claude",
                        "model": "fixture-model",
                        "max_budget_usd": 0.1,
                    },
                    "goal": "write owned.txt",
                    "inputs": ["seed.txt"],
                    "owned_paths": ["owned.txt"],
                    "verification": [["test", "-s", "owned.txt"]],
                    "timeout": 60,
                }
            ],
        }

    def dispatch(self, plan: dict) -> tuple[int, dict]:
        path = self.state.parent / "run.json"
        path.write_text(json.dumps(plan), encoding="utf-8")
        env = dict(
            os.environ,
            PATH=f"{self.state.parent / 'bin'}:{os.environ['PATH']}",
            CLAUDECODE="1",
            ANTHROPIC_API_KEY="fixture-only",  # pragma: allowlist secret
            FIXTURE_PARENT_SECRET="must-not-leak",  # pragma: allowlist secret
        )
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "run", str(path), "--repo", str(self.repo)]
            + ["--state-dir", str(self.state)],
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
            check=False,
        )
        return result.returncode, json.loads(result.stdout)

    def test_a_provider_worker_is_mapped_bounded_and_verified(self) -> None:
        code, report = self.dispatch(self.prepare())
        self.assertEqual(code, 0, report)
        unit = report["units"]["W"]
        self.assertEqual(unit["state"], "accepted")
        self.assertEqual(unit["changed"], ["owned.txt"])
        self.assertEqual(unit["verification"][0]["exit"], 0)
        argv = json.loads(self.argv_out.read_text())
        self.assertIn("--restricted", argv)
        self.assertEqual(
            unit["provider"]["session"], argv[argv.index("--session-id") + 1]
        )
        self.assertEqual(unit["provider"]["cost_usd"], 0.01)
        env = json.loads(self.env_out.read_text())
        self.assertNotIn("CLAUDECODE", env)
        self.assertNotIn("FIXTURE_PARENT_SECRET", env)
        self.assertEqual(report["integration"]["owner"], "platform-engineer")

    def test_a_reported_provider_failure_is_not_accepted(self) -> None:
        code, report = self.dispatch(self.prepare(error=True))
        self.assertEqual(code, 1)
        unit = report["units"]["W"]
        self.assertEqual(unit["state"], "failed")
        # The provider's own outcome is reported even when the worker exits 1.
        self.assertIs(unit["provider"]["ok"], False)
        self.assertEqual(unit["provider"]["cost_usd"], 0.01)

    def test_a_failing_unit_check_is_rejected_with_its_output(self) -> None:
        plan = self.prepare()
        plan["units"][0]["verification"] = [["sh", "-c", "echo check-said-no; false"]]
        code, report = self.dispatch(plan)
        self.assertEqual(code, 1)
        unit = report["units"]["W"]
        self.assertEqual(unit["reason"], "unit verification failed")
        self.assertIn("check-said-no", unit["verification"][0]["output_tail"])

    def test_unit_checks_run_worker_output_with_the_worker_environment(self) -> None:
        plan = self.prepare()
        probe = self.state.parent / "check-env.txt"
        plan["units"][0]["verification"] = [
            ["sh", "-c", f'env > "{probe}"'],
        ]
        code, report = self.dispatch(plan)
        self.assertEqual(code, 0, report)
        seen = probe.read_text()
        self.assertNotIn("FIXTURE_PARENT_SECRET", seen)
        self.assertNotIn("CLAUDECODE", seen)
        self.assertNotIn("ANTHROPIC_API_KEY", seen)

    def test_a_cancel_during_a_unit_check_stops_it_at_once(self) -> None:
        plan = self.prepare()
        started = self.state.parent / "check-started"
        plan["units"][0]["verification"] = [
            ["sh", "-c", f'touch "{started}"; sleep 60'],
        ]
        path = self.state.parent / "run.json"
        path.write_text(json.dumps(plan), encoding="utf-8")
        env = dict(os.environ, PATH=f"{self.state.parent / 'bin'}:{os.environ['PATH']}")
        process = subprocess.Popen(
            [sys.executable, str(SCRIPT), "run", str(path), "--repo", str(self.repo)]
            + ["--state-dir", str(self.state)],
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
        deadline = time.monotonic() + 60
        while not started.exists() and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertTrue(started.exists())
        t0 = time.monotonic()
        process.send_signal(signal.SIGTERM)
        out, _ = process.communicate(timeout=30)
        self.assertLess(time.monotonic() - t0, 15)
        self.assertEqual(process.returncode, 130, out)
        self.assertEqual(len(self.git("worktree", "list").splitlines()), 1)

    def test_a_stale_request_never_spawns_the_worker(self) -> None:
        plan = self.prepare()
        plan["request"]["request_digest"] = "1" * 64
        code, report = self.dispatch(plan)
        self.assertEqual(code, 1)
        self.assertIn("brief stale", report["units"]["W"]["reason"])
        self.assertFalse(self.argv_out.exists())

    def test_a_moved_branch_never_spawns_the_worker(self) -> None:
        plan = self.prepare()
        plan["branch"] = "another-branch"
        code, report = self.dispatch(plan)
        self.assertEqual(code, 1)
        self.assertIn("branch or HEAD moved", report["units"]["W"]["reason"])
        self.assertFalse(self.argv_out.exists())

    def test_an_incomplete_work_unit_contract_is_refused(self) -> None:
        plan = self.prepare()
        for field in ("goal", "inputs", "verification", "integration_owner"):
            with self.subTest(field=field):
                broken = json.loads(json.dumps(plan))
                broken.pop(field, None)
                broken["units"][0].pop(field, None)
                code, report = self.dispatch(broken)
                self.assertEqual(code, 2)
                self.assertIn("error", report)
                self.assertFalse(self.argv_out.exists())


if __name__ == "__main__":
    unittest.main()
