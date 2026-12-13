"""Tests for T02 OS-neutral runtime and 3-OS scheduler adapters."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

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
