"""Lease.run keeps one short phase inside an owned scope and stops it on cancel.

Each case reserves a Lease in a temporary pool with a temporary owned path and
releases it afterwards; the class is skipped where user systemd limits are absent.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

from execution_resources import Lease, ResourceError, require_limits


def runtime_unavailable() -> str | None:
    try:
        require_limits()
    except (ResourceError, OSError, subprocess.SubprocessError) as error:
        return str(error)
    return None


RUNTIME_UNAVAILABLE = runtime_unavailable()


@unittest.skipIf(
    RUNTIME_UNAVAILABLE, f"execution limits unavailable: {RUNTIME_UNAVAILABLE}"
)
class LeaseRunTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.pool = self.root / "pool"
        self.workdir = self.root / "work"
        self.workdir.mkdir()

    def reserve(self) -> Lease:
        lease = Lease.reserve(
            self.pool, "lease-run-test", [self.root / "owned"], timeout=20
        )
        self.addCleanup(lease.release)
        return lease

    def test_run_returns_exit_code_and_stdout(self) -> None:
        lease = self.reserve()
        code, stdout, _stderr = lease.run(
            ["sh", "-c", "echo hello"], self.workdir, None
        )
        self.assertEqual(code, 0)
        self.assertEqual(stdout, b"hello\n")

    def test_non_zero_exit_code_is_returned(self) -> None:
        lease = self.reserve()
        code, _stdout, _stderr = lease.run(["sh", "-c", "exit 7"], self.workdir, None)
        self.assertEqual(code, 7)

    def test_cancelled_run_stops_long_command(self) -> None:
        lease = self.reserve()
        started = time.monotonic()
        with self.assertRaises(ResourceError) as raised:
            lease.run(["sleep", "30"], self.workdir, None, cancelled=lambda: True)
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(raised.exception.code, "RESOURCE_CANCELLED")

    def test_release_frees_the_lease(self) -> None:
        lease = self.reserve()
        lease.run(["sh", "-c", "true"], self.workdir, None)
        self.assertTrue(lease.release())
        self.assertEqual(lease.state, {})
