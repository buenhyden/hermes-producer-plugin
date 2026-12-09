"""Shared admission contracts; mocked unit observations are not host enforcement."""

from __future__ import annotations

import contextlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))


class AdmissionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.er = importlib.import_module("execution_resources")
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.pool = self.base / "admission"
        self.leases = []
        self.addCleanup(self.release)

    def release(self) -> None:
        for lease in self.leases:
            lease.stop()
            self.assertTrue(lease.release())

    def reserve(self, workspace="one", **kwargs):
        lease = self.er.Lease.reserve(
            self.pool,
            workspace,
            [self.base / workspace],
            kwargs.pop("timeout", 30),
            **kwargs,
        )
        self.leases.append(lease)
        return lease

    def test_independent_concurrent_requests_share_atomic_capacity(self) -> None:
        barrier = threading.Barrier(3)

        def request(index):
            barrier.wait(timeout=5)
            try:
                return self.reserve(f"workspace-{index}")
            except self.er.ResourceError:
                return None

        with ThreadPoolExecutor(max_workers=3) as workers:
            results = list(workers.map(request, range(3)))
        admitted = [lease for lease in results if lease is not None]
        self.assertEqual(len(admitted), 2)
        self.assertEqual(len({lease.token for lease in admitted}), 2)
        self.assertEqual(
            {lease.state_path for lease in admitted}, {self.pool / "state.json"}
        )
        self.assertTrue(json.loads(admitted[0].state_path.read_text()))

    def test_invalid_budget_is_denied_before_owned_work_is_created(self) -> None:
        invalid = (
            {"cpu": float("nan")},
            {"cpu": float("inf")},
            {"cpu": 0},
            {"cpu": 2},
            {"memory_bytes": -1},
            {"memory_bytes": 5 << 30},
            {"disk_bytes": 3 << 30},
        )
        for fields in invalid:
            with self.subTest(fields=fields):
                with self.assertRaises(self.er.ResourceError):
                    self.reserve(budget=self.er.Budget(**fields))
                self.assertFalse((self.base / "one").exists())

    def test_expiry_never_releases_a_live_creators_reservation(self) -> None:
        first, second = self.reserve("first"), self.reserve("second")
        with mock.patch.object(
            self.er.time, "monotonic", return_value=time.monotonic() + 7201
        ):
            self.er.recover(self.pool, "first")
            with self.assertRaises(self.er.ResourceError):
                self.reserve("third")
        self.assertNotEqual(first.token, second.token)
        self.assertTrue(first.state_path.exists())

    def test_callers_cannot_split_the_pool_using_run_or_state_directories(self) -> None:
        original = self.er.pool_path()
        with mock.patch.dict(
            os.environ,
            {
                "VALIDATION_ENV_RUNS": str(self.base / "other-runs"),
                "TMPDIR": str(self.base / "other-temp"),
            },
        ):
            self.assertEqual(self.er.pool_path(), original)
        self.assertNotIn("_workspace", original.parts)

    def rewrite(self, lease, **changes) -> None:
        state = json.loads(lease.state_path.read_text())
        state["leases"][lease.token].update(changes)
        self.er.atomic_json(lease.state_path, state)

    def test_unknown_cleanup_keeps_capacity_and_owned_paths_reserved(self) -> None:
        lease = self.reserve()
        self.rewrite(
            lease,
            creator={"pid": os.getpid(), "start": "stale-birth"},
            unit="owned.scope",
        )
        with mock.patch.object(self.er, "unit_state", return_value="unknown"):
            result = self.er.recover(self.pool, "one")
            self.assertEqual(result["blocked"], [lease.token])
            self.assertIn(str(self.base / "one"), result["blocked_paths"])
            self.assertFalse(lease.release())
            self.assertTrue(lease.state)
            self.reserve("second")
            with self.assertRaises(self.er.ResourceError):
                self.reserve("third")
        self.rewrite(lease, unit=None)

    def test_unavailable_hard_limits_refuse_spawn_before_any_process(self) -> None:
        lease = self.reserve()
        with (
            mock.patch.object(
                self.er,
                "require_limits",
                side_effect=self.er.ResourceError("no manager"),
            ),
            mock.patch.object(self.er.subprocess, "Popen") as spawn,
            self.assertRaises(self.er.ResourceError),
        ):
            lease.spawn(["true"], self.base)
        spawn.assert_not_called()
        self.assertEqual(lease.state["status"], "reserved")

    def dead_execution_with_disk(self):
        lease = self.reserve()
        owned = self.base / "one"
        owned.mkdir()
        (owned / "result.txt").write_text("kept execution output", encoding="utf-8")
        self.addCleanup(lambda: shutil.rmtree(owned) if owned.exists() else None)
        self.rewrite(lease, creator={"pid": os.getpid(), "start": "stale-birth"})
        return lease, owned

    def test_dead_execution_keeps_disk_capacity_until_owned_tree_is_removed(
        self,
    ) -> None:
        lease, owned = self.dead_execution_with_disk()
        receipt = self.pool / f"{lease.token}.outcome.json"
        self.er.atomic_json(receipt, {"phase": 0, "reason": None})
        with mock.patch.object(self.er, "unit_state", return_value="dead"):
            result = self.er.recover(self.pool, "one")
            self.assertEqual(result["recovered"], [])
            self.assertFalse(lease.release())
            self.assertTrue(lease.state)
            shutil.rmtree(owned)
            self.assertEqual(
                self.er.recover(self.pool, "one")["recovered"], [lease.token]
            )
            self.assertFalse(receipt.exists())

    def test_new_admission_does_not_discard_dead_leases_with_owned_disk(self) -> None:
        lease, _owned = self.dead_execution_with_disk()
        self.reserve("second")
        with self.assertRaises(self.er.ResourceError):
            self.reserve("third")
        self.assertTrue(lease.state)

    def test_admission_counts_foreign_leases_without_recovering_their_resources(
        self,
    ) -> None:
        foreign = self.reserve("foreign")
        self.rewrite(foreign, creator={"pid": os.getpid(), "start": "dead-creator"})
        with mock.patch.object(self.er, "_stop_owned", return_value=False) as stop:
            self.reserve("mine")
            stop.assert_not_called()
        self.assertTrue(foreign.state)

    def test_linked_worktrees_share_identity_but_an_independent_clone_does_not(
        self,
    ) -> None:
        repo, linked, clone = (self.base / name for name in ("repo", "linked", "clone"))
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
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
            ["worktree", "add", "-q", "-b", "linked", str(linked)],
        ):
            subprocess.run(["git", "-C", str(repo), *args], check=True)
        subprocess.run(["git", "clone", "-q", str(repo), str(clone)], check=True)
        main_binding, linked_binding, clone_binding = map(
            self.er.binding, (repo, linked, clone)
        )
        self.assertEqual(main_binding["workspace"], linked_binding["workspace"])
        self.assertNotEqual(main_binding["binding"], linked_binding["binding"])
        self.assertNotEqual(main_binding["workspace"], clone_binding["workspace"])

    def test_corrupt_or_symlinked_admission_state_is_refused(self) -> None:
        for index, content in enumerate(("{", "[]", '{"leases":[]}')):
            pool = self.base / f"broken-{index}"
            pool.mkdir(mode=0o700)
            (pool / "state.json").write_text(content, encoding="utf-8")
            with (
                self.subTest(content=content),
                self.assertRaises(self.er.ResourceError),
            ):
                self.er.Lease.reserve(pool, "one", [], 30)
        target = self.base / "foreign-state"
        target.write_text('{"leases":{}}', encoding="utf-8")
        pool = self.base / "linked-state"
        pool.mkdir(mode=0o700)
        (pool / "state.json").symlink_to(target)
        with self.assertRaises(self.er.ResourceError):
            self.er.Lease.reserve(pool, "one", [], 30)
        self.assertEqual(target.read_text(), '{"leases":{}}')

    def test_unit_observation_requires_the_exact_owned_description(self) -> None:
        for fields, expected in (
            ("LoadState=not-found\n", "dead"),
            ("LoadState=loaded\nActiveState=active\nDescription=mine\n", "live"),
            ("LoadState=loaded\nActiveState=inactive\nDescription=mine\n", "dead"),
            ("LoadState=loaded\nActiveState=active\nDescription=foreign\n", "unknown"),
        ):
            result = subprocess.CompletedProcess([], 0, fields, "")
            with (
                self.subTest(expected=expected),
                mock.patch.object(self.er.subprocess, "run", return_value=result),
            ):
                self.assertEqual(self.er.unit_state("fixture.scope", "mine"), expected)
        with mock.patch.object(
            self.er.subprocess, "run", side_effect=OSError("manager unavailable")
        ):
            self.assertEqual(self.er.unit_state("fixture.scope", "mine"), "unknown")

    def test_supervisor_records_success_timeout_and_fast_disk_overflow(self) -> None:
        lease = self.reserve(budget=self.er.Budget(disk_bytes=64))
        owned = self.base / "one"
        owned.mkdir()
        self.addCleanup(lambda: shutil.rmtree(owned) if owned.exists() else None)
        cases = (
            ([sys.executable, "-c", "open('output','wb').write(b'x')"], 2, 0, None),
            (
                [sys.executable, "-c", "open('output','wb').write(b'x'*128)"],
                2,
                125,
                "owned disk limit exceeded",
            ),
            (["sleep", "30"], 0.1, 124, "technical timeout"),
        )
        for command, seconds, code, reason in cases:
            with self.subTest(reason=reason):
                (owned / "output").unlink(missing_ok=True)
                with mock.patch.object(self.er, "verify_limits", create=True):
                    result = self.er._supervise(
                        [
                            str(self.pool),
                            lease.token,
                            "0",
                            json.dumps(command),
                            str(owned),
                            str(time.monotonic() + seconds),
                        ]
                    )
                self.assertEqual(result, code)
                self.assertEqual(lease.failure_reason, reason)

    def test_owned_subtree_removed_before_scan_keeps_surviving_usage(self) -> None:
        owned = self.base / "owned"
        vanished = owned / "vanished"
        vanished.mkdir(parents=True)
        (owned / "surviving-data").write_bytes(b"x" * 37)
        original_scandir = self.er.os.scandir
        scanned = []

        def remove_before_child_scan(directory):
            path = Path(directory)
            if path == vanished:
                self.assertIn(owned, scanned)
                vanished.rmdir()
            scanned.append(path)
            return original_scandir(directory)

        with mock.patch.object(
            self.er.os, "scandir", side_effect=remove_before_child_scan
        ):
            self.assertEqual(37, self.er._usage([str(owned)]))
        self.assertEqual([owned, vanished], scanned)
        self.assertFalse(vanished.exists())

    def test_unreadable_owned_subtree_is_a_measurement_failure(self) -> None:
        owned = self.base / "owned"
        denied = owned / "unreadable"
        denied.mkdir(parents=True)
        (denied / "data").write_bytes(b"x" * 512)
        denied.chmod(0)
        self.addCleanup(denied.chmod, 0o700)
        with self.assertRaises(self.er.ResourceError):
            self.er._usage([str(owned)])

    def test_effective_limits_must_pass_before_payload_can_spawn(self) -> None:
        lease = self.reserve()
        with (
            mock.patch.object(
                self.er,
                "verify_limits",
                create=True,
                side_effect=self.er.ResourceError("missing controller"),
            ),
            mock.patch.object(
                self.er.subprocess,
                "Popen",
                side_effect=AssertionError("unverified payload started"),
            ) as spawn,
        ):
            code = self.er._supervise(
                [
                    str(self.pool),
                    lease.token,
                    "0",
                    '["true"]',
                    str(self.base),
                    str(time.monotonic() + 30),
                ]
            )
        self.assertEqual(code, 126)
        spawn.assert_not_called()
        self.assertEqual(lease.failure_reason, "prelaunch denied: missing controller")

    def test_missing_unbounded_or_excessive_effective_controllers_are_denied(
        self,
    ) -> None:
        cases = (
            ("max 100000", "67108864"),
            ("100000 100000", "67108864"),
            ("50000 100000", "max"),
            ("50000 100000", "134217728"),
            (None, "67108864"),
        )
        for cpu, memory in cases:

            def read(path, *args, cpu=cpu, memory=memory, **kwargs):
                if path.name == "cgroup":
                    return "0::/fixture.scope\n"
                if path.name == "cpu.max" and cpu is not None:
                    return cpu
                if path.name == "memory.max":
                    return memory
                raise FileNotFoundError(path)

            with (
                self.subTest(cpu=cpu, memory=memory),
                mock.patch.object(Path, "read_text", read),
                self.assertRaises(self.er.ResourceError),
            ):
                self.er.verify_limits({"cpu": 0.5, "memory_bytes": 64 << 20})

    def test_pidfd_signal_rechecks_birth_and_never_signals_a_reused_identity(
        self,
    ) -> None:
        expected = {"pid": 1234567, "start": "owned-birth"}
        for reused in (False, True):
            fd = os.open(os.devnull, os.O_RDONLY)
            observed = dict(expected)

            def opened(_pid, _flags, reused=reused, observed=observed, fd=fd):
                if reused:
                    observed["start"] = "foreign-birth"
                return fd

            try:
                with (
                    self.subTest(reused=reused),
                    mock.patch.object(self.er.os, "pidfd_open", opened),
                    mock.patch.object(self.er, "_identity", return_value=observed),
                    mock.patch.object(self.er.signal, "pidfd_send_signal") as send,
                    mock.patch.object(self.er.os, "killpg") as group_signal,
                ):
                    self.assertTrue(self.er.signal_identity(expected))
                    self.assertEqual(send.call_count, 0 if reused else 1)
                    group_signal.assert_not_called()
                    with self.assertRaises(OSError):
                        os.fstat(fd)
            finally:
                with contextlib.suppress(OSError):
                    os.close(fd)

    def test_cleanup_does_not_signal_numeric_groups_after_a_pid_birth_changes(
        self,
    ) -> None:
        lease = self.reserve()
        record = lease.state
        identity = {"pid": 1234567, "start": "owned-birth"}
        observed = dict(identity)
        fd = os.open(os.devnull, os.O_RDONLY)

        def reused(_pid, *_args):
            observed["start"] = "foreign-birth"
            return fd

        try:
            with (
                mock.patch.object(self.er, "unit_state", return_value="dead"),
                mock.patch.object(
                    self.er, "_token_processes", side_effect=[[identity], []]
                ),
                mock.patch.object(self.er, "_identity", return_value=observed),
                mock.patch.object(self.er.os, "pidfd_open", reused),
                mock.patch.object(self.er.os, "getpgid", reused),
                mock.patch.object(self.er.os, "killpg") as group_signal,
                mock.patch.object(self.er.os, "kill") as pid_signal,
                mock.patch.object(self.er.signal, "pidfd_send_signal") as stable_signal,
            ):
                self.er._stop_owned(record)
                group_signal.assert_not_called()
                pid_signal.assert_not_called()
                stable_signal.assert_not_called()
        finally:
            with contextlib.suppress(OSError):
                os.close(fd)

    def test_pidfd_signal_rechecks_token_or_cgroup_ownership(self) -> None:
        identity = {"pid": 1234567, "start": "owned-birth"}
        for proof in ({"owner_token": "owned-token"}, {"owner_cgroup": "/owned.scope"}):
            for valid in (True, False):
                fd = os.open(os.devnull, os.O_RDONLY)
                environment = (
                    f"{self.er.TOKEN_ENV}=owned-token\0".encode()
                    if valid
                    else b"FOREIGN=1\0"
                )
                cgroup = "0::/owned.scope\n" if valid else "0::/foreign.scope\n"
                try:
                    with (
                        self.subTest(proof=proof, valid=valid),
                        mock.patch.object(self.er.os, "pidfd_open", return_value=fd),
                        mock.patch.object(self.er, "_identity", return_value=identity),
                        mock.patch.object(Path, "read_bytes", return_value=environment),
                        mock.patch.object(Path, "read_text", return_value=cgroup),
                        mock.patch.object(self.er.signal, "pidfd_send_signal") as send,
                    ):
                        self.er.signal_identity(identity | proof)
                        self.assertEqual(send.call_count, int(valid))
                finally:
                    with contextlib.suppress(OSError):
                        os.close(fd)

    def test_recovery_preserves_foreign_and_reused_process_identities(self) -> None:
        stranger = subprocess.Popen(["sleep", "30"], start_new_session=True)
        self.addCleanup(stranger.wait)
        self.addCleanup(stranger.kill)
        lease = self.reserve("foreign")
        self.rewrite(
            lease,
            creator={"pid": os.getpid(), "start": "stale-birth"},
            current={"pid": stranger.pid, "start": "stale-birth"},
        )
        with mock.patch.object(self.er, "unit_state", return_value="dead"):
            self.assertEqual(self.er.recover(self.pool, "mine")["recovered"], [])
            self.assertTrue(lease.state)
            self.assertEqual(
                self.er.recover(self.pool, "foreign")["recovered"], [lease.token]
            )
        self.assertIsNone(stranger.poll())

    def test_recovery_finds_owned_descendants_without_a_recorded_leader(self) -> None:
        lease = self.reserve()
        child = subprocess.Popen(
            ["sleep", "30"],
            start_new_session=True,
            env={**os.environ, self.er.TOKEN_ENV: lease.token},
        )
        self.addCleanup(child.wait)
        self.addCleanup(lambda: child.kill() if child.poll() is None else None)
        self.rewrite(
            lease, creator={"pid": os.getpid(), "start": "stale-birth"}, current=None
        )
        with mock.patch.object(self.er, "unit_state", return_value="dead"):
            result = self.er.recover(self.pool, "one")
        self.assertEqual(result["recovered"], [lease.token])
        self.assertIsNotNone(child.wait(timeout=5))

    def test_failed_post_spawn_binding_closes_the_gate_before_payload(self) -> None:
        lease = self.reserve()
        payload = self.base / "payload-ran"
        real_write, real_spawn = self.er.atomic_json, self.er.subprocess.Popen
        observations, gates = [], []

        def interrupt_binding(path, state):
            if state.get("leases", {}).get(lease.token, {}).get("status") == "bound":
                raise OSError("interrupted immediately after spawn")
            return real_write(path, state)

        def observe_spawn(*args, **kwargs):
            observations.append(lease.state)
            process = real_spawn(*args, **kwargs)
            gates.append(process)
            return process

        with (
            mock.patch.object(self.er, "require_limits"),
            mock.patch.object(self.er, "unit_state", return_value="dead"),
            mock.patch.object(self.er, "atomic_json", interrupt_binding),
            mock.patch.object(self.er.subprocess, "Popen", observe_spawn),
            self.assertRaises(OSError),
        ):
            lease.spawn(
                ["sh", "-c", f"echo ran > {payload}"],
                self.base,
                stdout=subprocess.DEVNULL,
            )
        self.assertEqual(observations[0]["status"], "intent")
        self.assertTrue(observations[0]["unit"])
        self.assertIsNone(observations[0]["current"])
        self.assertEqual(gates[0].wait(timeout=5), 126)
        self.assertFalse(payload.exists())
        self.rewrite(lease, unit=None, current=None)


class HostResourceTests(unittest.TestCase):
    """Real scopes on capable hosts; a prerequisite skip proves no runtime boundary."""

    def setUp(self) -> None:
        self.er = importlib.import_module("execution_resources")
        try:
            self.er.require_limits()
        except (self.er.ResourceError, OSError, subprocess.SubprocessError) as error:
            self.skipTest(f"mandatory user-systemd runtime unavailable: {error}")
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.owned = self.base / "owned"
        self.owned.mkdir()
        self.pool = self.base / "admission"
        self.leases = []
        self.addCleanup(self.cleanup)

    def cleanup(self) -> None:
        for lease in self.leases:
            self.assertTrue(lease.stop())
        shutil.rmtree(self.owned, ignore_errors=True)
        for lease in self.leases:
            self.assertTrue(lease.release())

    def reserve(self, timeout=30, disk=1 << 20):
        lease = self.er.Lease.reserve(
            self.pool,
            "host-fixture",
            [self.owned],
            timeout,
            self.er.Budget(cpu=0.5, memory_bytes=64 << 20, disk_bytes=disk),
        )
        self.leases.append(lease)
        return lease

    def test_payload_observes_hard_cpu_and_memory_controls(self) -> None:
        lease = self.reserve()
        script = (
            "import json,pathlib; "
            "group=pathlib.Path('/sys/fs/cgroup') / "
            "pathlib.Path('/proc/self/cgroup').read_text().split('::',1)[1].strip().lstrip('/'); "
            "print(json.dumps({name:(group/name).read_text().strip() "
            "for name in ('cpu.max','memory.max')}))"
        )
        process = lease.spawn(
            [sys.executable, "-c", script], self.owned, stdout=subprocess.PIPE
        )
        output, _ = process.communicate(timeout=20)
        self.assertEqual(process.returncode, 0, output)
        limits = json.loads(output)
        quota, period = map(int, limits["cpu.max"].split())
        self.assertEqual(quota / period, 0.5)
        self.assertEqual(int(limits["memory.max"]), 64 << 20)

    def test_two_independent_live_requests_deny_a_third_before_startup(self) -> None:
        first = self.reserve()
        second = self.er.Lease.reserve(
            self.pool,
            "independent-fixture",
            [self.owned],
            30,
            self.er.Budget(cpu=0.5, memory_bytes=64 << 20, disk_bytes=1 << 20),
        )
        self.leases.append(second)
        for lease in (first, second):
            lease.spawn(["sleep", "30"], self.owned, stdout=subprocess.DEVNULL)
        with self.assertRaises(self.er.ResourceError):
            self.er.Lease.reserve(self.pool, "third-fixture", [self.base / "third"], 30)
        self.assertFalse((self.base / "third").exists())

    def test_owned_disk_watchdog_accepts_small_work_and_stops_overflow(self) -> None:
        lease = self.reserve(disk=4096)
        positive = lease.spawn(
            [sys.executable, "-c", "open('small','wb').write(b'x'*16)"],
            self.owned,
            stdout=subprocess.DEVNULL,
        )
        self.assertEqual(positive.wait(timeout=20), 0)
        overflowing = lease.spawn(
            [
                sys.executable,
                "-c",
                "import time;open('large','wb').write(b'x'*8192);time.sleep(30)",
            ],
            self.owned,
            stdout=subprocess.DEVNULL,
        )
        self.assertEqual(overflowing.wait(timeout=20), 125)
        self.assertEqual(lease.failure_reason, "owned disk limit exceeded")
        self.assertFalse(lease.release())

    def test_timeout_stops_owned_processes_and_retains_disk_until_cleanup(self) -> None:
        lease = self.reserve(timeout=2)
        process = lease.spawn(["sleep", "30"], self.owned, stdout=subprocess.DEVNULL)
        self.assertEqual(process.wait(timeout=15), 124)
        self.assertEqual(lease.failure_reason, "technical timeout")
        self.assertTrue(lease.stop())
        self.assertFalse(lease.release())

    def test_recovery_stops_a_descendant_after_its_payload_leader_exits(self) -> None:
        lease = self.reserve()
        script = (
            "import os,subprocess;child=subprocess.Popen(['sleep','30'],start_new_session=True);"
            "open('child.pid','w').write(str(child.pid));os._exit(0)"
        )
        process = lease.spawn(
            [sys.executable, "-c", script], self.owned, stdout=subprocess.DEVNULL
        )
        pid_file = self.owned / "child.pid"
        deadline = time.monotonic() + 15
        while not pid_file.exists():
            self.assertLess(time.monotonic(), deadline, "payload never started")
            time.sleep(0.05)
        child = int(pid_file.read_text())
        state = json.loads(lease.state_path.read_text())
        state["leases"][lease.token]["creator"]["start"] = "dead-creator"
        self.er.atomic_json(lease.state_path, state)
        self.er.recover(self.pool, "host-fixture")
        process.wait(timeout=15)
        self.assertIsNone(self.er._identity(child))
        self.assertTrue(lease.state, "owned disk is still reserved before cleanup")


if __name__ == "__main__":
    unittest.main()
