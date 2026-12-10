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
    import windows_toolset_lifecycle as lifecycle


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class WindowsInstallAtomicTests(unittest.TestCase):
    def owned_fixture(self, root, *, real_acl=False):
        parent = root / ".workspace-env"
        parent.mkdir()
        managed = parent / "windows-managed"
        if real_acl:
            windows_env._make_private(managed)
        else:
            # Recovery fixtures contain only synthetic data. ACL enforcement
            # is covered separately and by the real-ACL update case below.
            managed.mkdir()
            acl = patch.object(
                windows_env,
                "inspect_acl",
                return_value={
                    "owner_is_current": True,
                    "untrusted_write": False,
                    "inheritance_protected": True,
                },
            )
            acl.start()
            self.addCleanup(acl.stop)
        venv = managed / "venv"
        (venv / "Scripts").mkdir(parents=True)
        (venv / "Scripts/python.exe").write_bytes(b"original")
        lockfile = root / "validation.lock"
        lockfile.write_bytes(b"old lock")
        owner = hashlib.sha256(os.path.normcase(str(root)).encode("utf-8")).hexdigest()
        (managed / "owner.json").write_text(
            json.dumps({"workspace": owner, "state": "installing"}), encoding="utf-8"
        )
        windows_env._publish_ready(
            managed / "ready.json", owner, hashlib.sha256(b"old lock").hexdigest()
        )
        descriptor = windows_env._lock(managed)
        windows_env._unlock(descriptor)
        return managed, lockfile, owner

    def test_update_installs_new_lock_and_removes_owned_backup(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-update-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, owner = self.owned_fixture(root, real_acl=True)
            lockfile.write_bytes(b"new lock")

            def install(venv, _lockfile):
                (venv / "Scripts").mkdir(parents=True)
                (venv / "Scripts/python.exe").write_bytes(b"updated")

            with (
                patch.object(windows_env, "_git_root", return_value=root),
                patch.object(windows_env, "_install_payload", side_effect=install),
                patch.object(windows_env, "_tools_ready", return_value=True),
            ):
                self.assertEqual(
                    lifecycle.operate("update", False, lockfile)["action"], "update"
                )
                self.assertEqual(
                    lifecycle.operate("update", True, lockfile)["action"], "update"
                )
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"updated"
            )
            self.assertEqual(
                windows_env._read_marker(managed / "ready.json"),
                {
                    "workspace": owner,
                    "state": "ready",
                    "lock_sha256": hashlib.sha256(b"new lock").hexdigest(),
                },
            )
            self.assertFalse((managed / "venv-backup").exists())
            self.assertFalse((managed / "transaction.json").exists())

    def test_failed_update_restores_previous_environment_and_marker(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-rollback-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, _owner = self.owned_fixture(root)
            lockfile.write_bytes(b"new lock")

            def fail(venv, _lockfile):
                venv.mkdir()
                (venv / "partial").write_bytes(b"partial")
                raise windows_env.WindowsEnvError("ENV_INSTALL", "synthetic failure")

            with (
                patch.object(windows_env, "_git_root", return_value=root),
                patch.object(windows_env, "_install_payload", side_effect=fail),
                self.assertRaises(windows_env.WindowsEnvError),
            ):
                lifecycle.operate("update", True, lockfile)
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"original"
            )
            self.assertEqual(
                windows_env._read_marker(managed / "ready.json")["lock_sha256"],
                hashlib.sha256(b"old lock").hexdigest(),
            )
            self.assertFalse((managed / "transaction.json").exists())

    def test_remove_and_reinstall_owned_toolset(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-remove-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, owner = self.owned_fixture(root)
            windows_env._publish_ready(
                managed / "owner.json.new",
                owner,
                hashlib.sha256(b"old lock").hexdigest(),
            )

            def install(venv, _lockfile):
                (venv / "Scripts").mkdir(parents=True)
                (venv / "Scripts/python.exe").write_bytes(b"reinstalled")

            with (
                patch.object(windows_env, "_git_root", return_value=root),
                patch.object(windows_env, "_install_payload", side_effect=install),
                patch.object(windows_env, "_tools_ready", return_value=True),
            ):
                self.assertEqual(
                    lifecycle.operate("remove", False, lockfile)["action"], "remove"
                )
                self.assertTrue((managed / "venv").is_dir())
                self.assertEqual(
                    lifecycle.operate("remove", True, lockfile)["action"], "remove"
                )
                self.assertFalse((managed / "venv").exists())
                self.assertEqual(
                    windows_env.status(lockfile, windows_env.inspect_acl)["status"],
                    "removed",
                )
                self.assertEqual(
                    lifecycle.operate("remove", True, lockfile)["action"], "none"
                )
                lockfile.write_bytes(b"new lock")
                self.assertEqual(
                    windows_env.install(True, lockfile, windows_env.inspect_acl)[
                        "action"
                    ],
                    "recover",
                )
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"reinstalled"
            )
            self.assertFalse((managed / "removed.json").exists())
            self.assertFalse((managed / "owner.json.new").exists())

    def test_remove_refuses_hardlinks_to_external_files(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-hardlink-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, _ = self.owned_fixture(root)
            external = root / "unrelated"
            external.write_bytes(b"preserve")
            os.link(external, managed / "venv/link")
            with (
                patch.object(windows_env, "_git_root", return_value=root),
                self.assertRaises(windows_env.WindowsEnvError) as rejected,
            ):
                lifecycle.operate("remove", True, lockfile)
            self.assertEqual(rejected.exception.code, "ENV_UNSAFE")
            self.assertEqual(external.read_bytes(), b"preserve")

    def test_interrupted_update_rolls_back_before_commit(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-crash-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, owner = self.owned_fixture(root)
            old = hashlib.sha256(b"old lock").hexdigest()
            lockfile.write_bytes(b"new lock")
            new = hashlib.sha256(b"new lock").hexdigest()
            lifecycle._write_exclusive(
                managed / "transaction.json",
                {
                    "workspace": owner,
                    "action": "update",
                    "previous": old,
                    "target": new,
                },
            )
            os.rename(managed / "venv", managed / "venv-backup")
            (managed / "venv").mkdir()
            (managed / "venv/partial").write_bytes(b"partial")
            with patch.object(windows_env, "_git_root", return_value=root):
                with lifecycle._owned(lockfile) as (directory, current_owner):
                    lifecycle.recover_locked(directory, current_owner, lockfile)
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"original"
            )
            self.assertFalse((managed / "venv-backup").exists())
            self.assertFalse((managed / "transaction.json").exists())

    def test_unfinished_journal_write_is_cleaned_without_mutating_ready_toolset(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-journal-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, _ = self.owned_fixture(root)
            (managed / "transaction.json.next").write_bytes(b"{")
            with patch.object(windows_env, "_git_root", return_value=root):
                self.assertEqual(
                    lifecycle.operate("remove", False, lockfile)["action"], "recover"
                )
                self.assertTrue((managed / "transaction.json.next").exists())
                with lifecycle._owned(lockfile) as (path, owner):
                    lifecycle.recover_locked(path, owner, lockfile)
            self.assertFalse((managed / "transaction.json.next").exists())
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"original"
            )

    def test_partial_first_install_can_be_retried(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-partial-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, _ = self.owned_fixture(root)
            (managed / "ready.json").unlink()
            (managed / "ready.json.next").write_bytes(b"{")

            def install(venv, _lockfile):
                (venv / "Scripts").mkdir(parents=True)
                (venv / "Scripts/python.exe").write_bytes(b"retried")

            with (
                patch.object(windows_env, "_git_root", return_value=root),
                patch.object(windows_env, "_install_payload", side_effect=install),
            ):
                self.assertEqual(
                    windows_env.install(True, lockfile, windows_env.inspect_acl)[
                        "action"
                    ],
                    "recover",
                )
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"retried"
            )
            self.assertFalse((managed / "ready.json.next").exists())

    def test_interrupted_committed_update_finishes_cleanup(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-commit-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, owner = self.owned_fixture(root)
            old = hashlib.sha256(b"old lock").hexdigest()
            lockfile.write_bytes(b"new lock")
            new = hashlib.sha256(b"new lock").hexdigest()
            lifecycle._write_exclusive(
                managed / "transaction.json",
                {
                    "workspace": owner,
                    "action": "update",
                    "previous": old,
                    "target": new,
                },
            )
            os.rename(managed / "venv", managed / "venv-backup")
            (managed / "venv/Scripts").mkdir(parents=True)
            (managed / "venv/Scripts/python.exe").write_bytes(b"updated")
            lifecycle._replace_ready(managed, owner, new)
            with (
                patch.object(windows_env, "_git_root", return_value=root),
                patch.object(windows_env, "_tools_ready", return_value=True),
            ):
                with lifecycle._owned(lockfile) as (directory, current_owner):
                    lifecycle.recover_locked(directory, current_owner, lockfile)
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"updated"
            )
            self.assertFalse((managed / "venv-backup").exists())
            self.assertFalse((managed / "transaction.json").exists())

    def test_interrupted_removal_finishes_owned_cleanup(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-remove-crash-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, owner = self.owned_fixture(root)
            digest = hashlib.sha256(b"old lock").hexdigest()
            lifecycle._write_exclusive(
                managed / "transaction.json",
                {
                    "workspace": owner,
                    "action": "remove",
                    "previous": digest,
                    "target": digest,
                },
            )
            os.rename(managed / "venv", managed / "venv-removed")
            with patch.object(windows_env, "_git_root", return_value=root):
                self.assertEqual(
                    lifecycle.operate("remove", True, lockfile)["action"], "none"
                )
            self.assertFalse((managed / "venv-removed").exists())
            self.assertEqual(
                windows_env._read_marker(managed / "removed.json"),
                {"workspace": owner, "state": "removed"},
            )
            self.assertFalse((managed / "transaction.json").exists())

    def test_foreign_owner_and_busy_lock_do_not_change_toolset(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-authority-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, _ = self.owned_fixture(root)
            marker = managed / "owner.json"
            original = marker.read_bytes()
            marker.write_text(
                json.dumps({"workspace": "foreign", "state": "installing"}),
                encoding="utf-8",
            )
            with patch.object(windows_env, "_git_root", return_value=root):
                with self.assertRaises(windows_env.WindowsEnvError) as foreign:
                    lifecycle.operate("remove", True, lockfile)
                self.assertEqual(foreign.exception.code, "ENV_FOREIGN")
                marker.write_bytes(original)
                descriptor = windows_env._lock(managed)
                try:
                    with self.assertRaises(windows_env.WindowsEnvError) as busy:
                        lifecycle.operate("remove", True, lockfile)
                    self.assertEqual(busy.exception.code, "ENV_BUSY")
                finally:
                    windows_env._unlock(descriptor)
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"original"
            )

    def test_update_refuses_insecure_acl_and_wrong_interpreter(self):
        with tempfile.TemporaryDirectory(
            prefix="toolset-permissions-", dir=ROOT
        ) as directory:
            root = Path(directory)
            managed, lockfile, _ = self.owned_fixture(root)
            lockfile.write_bytes(b"new lock")
            with (
                patch.object(windows_env, "_git_root", return_value=root),
                patch.object(
                    windows_env,
                    "inspect_acl",
                    return_value={
                        "owner_is_current": True,
                        "untrusted_write": True,
                        "inheritance_protected": True,
                    },
                ),
            ):
                for action in ("update", "remove"):
                    with self.subTest(action=action):
                        with self.assertRaises(windows_env.WindowsEnvError) as unsafe:
                            lifecycle.operate(action, True, lockfile)
                        self.assertEqual(unsafe.exception.code, "ENV_UNSAFE")
            with (
                patch.object(lifecycle.sys, "version_info", (3, 13)),
                self.assertRaises(windows_env.WindowsEnvError) as version,
            ):
                lifecycle.operate("update", True, lockfile)
            self.assertEqual(version.exception.code, "ENV_INTERPRETER")
            self.assertEqual(
                (managed / "venv/Scripts/python.exe").read_bytes(), b"original"
            )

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
