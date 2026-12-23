"""Tests for T02 OS-neutral runtime and 3-OS scheduler adapters."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import execution_resources  # noqa: E402
import platform_scheduler  # noqa: E402
import validation_env_support  # noqa: E402
import workspace_platform  # noqa: E402


class PortableRuntimeTests(unittest.TestCase):
    def test_capabilities_and_windows_safe_imports(self) -> None:
        caps = workspace_platform.capabilities()
        self.assertIn(
            caps["scheduler_backend"],
            {
                "systemd-user",
                "launchd-agent",
                "windows-task-scheduler",
                "unsupported",
            },
        )
        self.assertEqual(sys.executable, workspace_platform.python_executable())
        # Verify execution_resources and validation_env_support imported cleanly on this OS.
        self.assertTrue(callable(execution_resources.signal_identity))
        self.assertTrue(callable(validation_env_support.hold_lock))

    def test_utf8_crlf_atomic_write_and_korean_path(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            target = workspace_platform.resolve_confined_path(
                root, "하위 폴더/테스트 파일.md"
            )
            workspace_platform.atomic_write_text_utf8_lf(target, "줄1\r\n줄2\r줄3\n")
            raw = target.read_bytes()
            self.assertNotIn(b"\r", raw)
            self.assertEqual(
                "줄1\n줄2\n줄3\n", workspace_platform.read_text_utf8_lf(target)
            )

    def test_resolve_confined_path_rejects_escapes_and_drives(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for bad in (
                "../escape.txt",
                "/etc/passwd",
                "C:/Windows/win.ini",
                r"\\srv\share\a",
            ):
                with self.subTest(bad=bad):
                    with self.assertRaises(ValueError):
                        workspace_platform.resolve_confined_path(root, bad)

    def test_advisory_lock_blocks_concurrent_handle(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            lock_dir = Path(td)
            fd = validation_env_support.hold_lock(lock_dir, exclusive=True)
            self.assertIsNotNone(fd)
            try:
                self.assertFalse(validation_env_support.lock_free(lock_dir))
                second = validation_env_support.hold_lock(lock_dir, exclusive=True)
                self.assertIsNone(second)
            finally:
                workspace_platform.release_file_lock(fd)
                os.close(fd)
            self.assertTrue(validation_env_support.lock_free(lock_dir))

    def test_shared_locks_coexist_and_exclude_a_writer(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            hold = validation_env_support.hold_lock
            readers = [hold(Path(td), exclusive=False) for _ in range(2)]
            try:
                self.assertNotIn(None, readers)
                self.assertIsNone(hold(Path(td)))
            finally:
                for fd in filter(None, readers):
                    os.close(fd)
            writer = hold(Path(td))
            self.assertIsNotNone(writer)
            try:
                self.assertIsNone(hold(Path(td), exclusive=False))
            finally:
                os.close(writer)

    def test_blocking_lock_outlasts_ten_seconds(self) -> None:
        # msvcrt.LK_LOCK gives up after ten attempts, one second apart.
        with tempfile.TemporaryDirectory() as td:
            held = validation_env_support.hold_lock(Path(td))
            threading.Timer(12, os.close, (held,)).start()
            started = time.monotonic()
            lock = Path(td) / validation_env_support.LOCK_FILE
            with workspace_platform.advisory_file_lock(lock, blocking=True):
                self.assertGreater(time.monotonic() - started, 11)

    def test_atomic_json_publishes_and_replaces_state(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "state.json"
            for state in ({"leases": {}}, {"leases": {"t": {"status": "reserved"}}}):
                validation_env_support.atomic_json(path, state)
                self.assertEqual(state, json.loads(path.read_text(encoding="utf-8")))
            self.assertEqual([path], list(Path(td).iterdir()))

    def test_no_lease_without_a_process_identity(self) -> None:
        # Recovery would take a lease without a creator for one of a dead process.
        with (
            tempfile.TemporaryDirectory() as td,
            mock.patch.object(execution_resources, "_identity", return_value=None),
        ):
            pool = Path(td) / "pool"
            with self.assertRaises(execution_resources.ResourceError) as caught:
                execution_resources.Lease.reserve(pool, "w", [Path(td) / "run"], 5)
            self.assertEqual("RESOURCE_RUNTIME", caught.exception.code)
            self.assertFalse(pool.exists())

    @unittest.skipUnless(os.name == "nt", "Windows error codes")
    def test_only_contention_counts_as_a_held_lock(self) -> None:
        with (
            tempfile.TemporaryDirectory() as td,
            mock.patch.object(workspace_platform, "_kernel") as kernel,
            mock.patch.object(workspace_platform.ct, "get_last_error", return_value=5),
        ):
            kernel.LockFileEx.return_value = 0
            with self.assertRaises(PermissionError):
                validation_env_support.hold_lock(Path(td))

    @unittest.skipUnless(os.name == "nt", "Windows access control lists")
    def test_private_dir_refuses_a_folder_others_can_open(self) -> None:
        def icacls(path: Path, *args: str) -> None:
            subprocess.run(
                ["icacls", str(path), *args], check=True, capture_output=True
            )

        with tempfile.TemporaryDirectory() as td:
            made = validation_env_support.private_dir(Path(td) / "made")
            self.assertEqual(made, validation_env_support.private_dir(made))
            for sid in ("S-1-1-0", "S-1-5-11", "S-1-5-32-545"):
                with self.subTest(sid=sid):
                    icacls(made, "/grant", f"*{sid}:(RX)")
                    with self.assertRaises(validation_env_support.EnvError) as caught:
                        validation_env_support.private_dir(made)
                    self.assertEqual("ENV_UNSAFE", caught.exception.code)
                    icacls(made, "/remove", f"*{sid}")
                    validation_env_support.private_dir(made)
            link = Path(td) / "junction"
            subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(link), str(made)],
                check=True,
                capture_output=True,
            )
            with self.assertRaises(validation_env_support.EnvError):
                validation_env_support.private_dir(link)

    @unittest.skipUnless(os.name == "nt", "Windows access control lists")
    def test_private_dir_refuses_a_foreign_owner(self) -> None:
        # The access list of a new folder names no user, so only its owner can fail.
        with tempfile.TemporaryDirectory() as td:
            made = validation_env_support.private_dir(Path(td) / "made")
            if workspace_platform.ct.windll.shell32.IsUserAnAdmin():
                self.skipTest("an elevated user creates folders for Administrators")
            with mock.patch.object(
                workspace_platform, "_current_user_sid", return_value="S-1-5-21-1-1-1-1"
            ):
                self.assertFalse(workspace_platform.windows_path_is_private(made))

    def test_three_os_scheduler_renders_declarative_plans_without_auto_register(
        self,
    ) -> None:
        spec = platform_scheduler.ScheduleSpec(
            workspace_id="hermes-producer-plugin",
            generation=1,
            job_id="session-analysis",
            executable=sys.executable,
            args=("-X", "utf8", "scripts/harness/session-analysis.py"),
            working_dir=str(ROOT),
            interval_minutes=60,
        )
        for backend in ("systemd-user", "launchd-agent", "windows-task-scheduler"):
            with self.subTest(backend=backend):
                plan = platform_scheduler.plan_schedule(spec, backend=backend)
                self.assertFalse(plan["auto_registered"])
                rendered = plan["rendered"]
                self.assertEqual(backend, rendered["backend"])
                self.assertEqual(
                    platform_scheduler.OWNERSHIP_MARKER, rendered["ownership_marker"]
                )


if __name__ == "__main__":
    unittest.main()
