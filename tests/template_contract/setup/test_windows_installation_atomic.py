"""Windows toolset state publication works while its parent is pinned."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/lib"), str(ROOT / "scripts/setup")]
if os.name == "nt":
    import windows_validation_env as windows_env


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class WindowsInstallAtomicTests(unittest.TestCase):
    def test_redirected_parent_never_counts_as_an_absent_toolset(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-junction-", dir=ROOT
        ) as directory:
            root = Path(directory)
            target = root / "target"
            target.mkdir()
            junction = root / ".workspace-env"
            subprocess.run(
                ["cmd.exe", "/d", "/c", "mklink", "/j", str(junction), str(target)],
                capture_output=True,
                check=True,
            )
            try:
                with self.assertRaises(OSError):
                    windows_env._present(root)
            finally:
                junction.rmdir()

    def test_validation_does_not_fall_back_when_managed_toolset_is_absent(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-absent-", dir=ROOT
        ) as directory:
            with (
                patch.object(windows_env, "_git_root", return_value=Path(directory)),
                patch.object(windows_env.subprocess, "run") as run,
                self.assertRaises(windows_env.WindowsEnvError) as missing,
            ):
                windows_env.validate(
                    Path(directory) / "unused.lock", windows_env.inspect_acl, []
                )
            self.assertEqual(missing.exception.code, "ENV_INCOMPLETE")
            run.assert_not_called()

    def test_completed_interrupted_install_can_be_verified_and_recovered(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-recovery-", dir=ROOT
        ) as directory:
            root = Path(directory)
            parent = root / ".workspace-env"
            parent.mkdir()
            managed = parent / "windows-managed"
            windows_env._make_private(managed)
            scripts = managed / "venv" / "Scripts"
            scripts.mkdir(parents=True)
            (scripts / "python.exe").write_bytes(b"synthetic")
            lockfile = root / "validation.lock"
            lockfile.write_bytes(b"locked")
            owner = hashlib.sha256(
                os.path.normcase(str(root)).encode("utf-8")
            ).hexdigest()
            digest = hashlib.sha256(b"locked").hexdigest()
            (managed / "owner.json").write_text(
                json.dumps({"workspace": owner, "state": "installing"}),
                encoding="utf-8",
            )
            windows_env._publish_ready(managed / "owner.json.new", owner, digest)
            with (
                patch.object(windows_env, "_git_root", return_value=root),
                patch.object(windows_env, "_tools_ready", return_value=True),
            ):
                result = windows_env.install(True, lockfile, windows_env.inspect_acl)
                self.assertEqual(result["action"], "recover")
                self.assertEqual(
                    windows_env.install(True, lockfile, windows_env.inspect_acl)[
                        "action"
                    ],
                    "none",
                )

    def test_inspection_does_not_create_a_lock(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-no-lock-", dir=ROOT
        ) as directory:
            root = Path(directory)
            with self.assertRaises(windows_env.WindowsEnvError) as incomplete:
                windows_env._lock(root, create=False)
            self.assertEqual(incomplete.exception.code, "ENV_INCOMPLETE")
            self.assertFalse((root / "lock").exists())

    def test_concurrent_lock_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="toolset-lock-", dir=ROOT) as directory:
            root = Path(directory)
            descriptor = windows_env._lock(root)
            try:
                with self.assertRaises(windows_env.WindowsEnvError) as busy:
                    windows_env._lock(root)
                self.assertEqual(busy.exception.code, "ENV_BUSY")
            finally:
                os.close(descriptor)

    def test_pinned_parent_allows_exclusive_ready_marker(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-atomic-", dir=ROOT
        ) as directory:
            path = Path(directory)
            with ExitStack() as stack:
                windows_env._pin(stack, path)
                marker = path / "ready.json"
                windows_env._publish_ready(marker, "owner", "digest")
                self.assertEqual(windows_env._read_marker(marker)["state"], "ready")
                with self.assertRaises(FileExistsError):
                    windows_env._publish_ready(marker, "owner", "digest")

    def test_incomplete_or_hardlinked_marker_is_refused(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-marker-", dir=ROOT
        ) as directory:
            path = Path(directory) / "owner.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaises(windows_env.WindowsEnvError) as incomplete:
                windows_env._read_marker(path)
            self.assertEqual(incomplete.exception.code, "ENV_INCOMPLETE")
            path.write_text("{}", encoding="utf-8")
            os.link(path, path.with_name("other.json"))
            with self.assertRaises(windows_env.WindowsEnvError) as foreign:
                windows_env._read_marker(path)
            self.assertEqual(foreign.exception.code, "ENV_FOREIGN")

    def test_verified_toolset_cannot_be_renamed_during_use(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-pinned-", dir=ROOT
        ) as directory:
            root = Path(directory)
            parent = root / ".workspace-env"
            parent.mkdir()
            managed = parent / "windows-managed"
            windows_env._make_private(managed)
            scripts = managed / "venv" / "Scripts"
            scripts.mkdir(parents=True)
            (scripts / "python.exe").write_bytes(b"synthetic")
            lockfile = root / "validation.lock"
            lockfile.write_bytes(b"locked")
            owner = hashlib.sha256(
                os.path.normcase(str(root)).encode("utf-8")
            ).hexdigest()
            (managed / "owner.json").write_text(
                json.dumps({"workspace": owner, "state": "installing"}),
                encoding="utf-8",
            )
            windows_env._publish_ready(
                managed / "ready.json", owner, hashlib.sha256(b"locked").hexdigest()
            )
            descriptor = windows_env._lock(managed)
            os.close(descriptor)
            with (
                patch.object(windows_env, "_tools_ready", return_value=True),
                windows_env._verified(root, lockfile, windows_env.inspect_acl),
                self.assertRaises(PermissionError),
            ):
                os.rename(managed, parent / "renamed")
            self.assertTrue(managed.is_dir())
