import os
import ctypes
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from ctypes import wintypes
import hashlib
from io import StringIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from install_producer_windows import (
    _enable_security_privileges,
    copy_verified_tree,
    create_private_stage,
    execute_prepared_transaction,
    inspect_prepared_transaction,
    main,
    prepare_transaction,
    stage_review_bundle,
)
import test_verify_review_bundle as fixtures
from windows_producer_filesystem import (
    _full_descriptor_fingerprint,
    identify_sibling_directory,
)

_FIXTURE_AUDIT_SDDL = "S:(AU;SAFA;FA;;;WD)"


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class SaclFixtureTests(unittest.TestCase):
    def test_audit_descriptor_is_valid(self):
        api = ctypes.WinDLL("advapi32", use_last_error=True)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        api.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.c_void_p,
        ]
        api.ConvertStringSecurityDescriptorToSecurityDescriptorW.restype = wintypes.BOOL
        kernel.LocalFree.argtypes = [ctypes.c_void_p]
        kernel.LocalFree.restype = ctypes.c_void_p
        descriptor = ctypes.c_void_p()
        self.assertTrue(
            api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                _FIXTURE_AUDIT_SDDL, 1, ctypes.byref(descriptor), None
            )
        )
        kernel.LocalFree(descriptor)


@unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
class WindowsStagingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name)
        self.name = "producer-stage-" + "1" * 32
        self.stage = self.parent / self.name
        self.stage.mkdir()
        self.identity = identify_sibling_directory(self.parent, self.name)
        self.fixture = fixtures.ReviewBundleVerification()
        self.fixture.setUp()
        self.bundle = self.fixture.archive(self.fixture.members.items())

    def test_exact_bundle_is_staged_without_touching_target(self):
        target = self.parent / "research-report"
        target.mkdir()
        (target / "original.py").write_bytes(b"original")
        evidence = stage_review_bundle(
            self.parent, self.name, self.identity, self.bundle, self.fixture.lock
        )
        self.assertEqual(evidence.identity, self.identity)
        self.assertEqual(
            {p.name: p.read_bytes() for p in self.stage.iterdir()},
            {Path(name).name: data for name, data in self.fixture.members.items()},
        )
        self.assertEqual((target / "original.py").read_bytes(), b"original")

    def test_rejects_modified_bundle_before_writing(self):
        entries = list(self.fixture.members.items())
        entries[0] = (entries[0][0], b"changed")
        with self.assertRaises(ValueError):
            stage_review_bundle(
                self.parent,
                self.name,
                self.identity,
                self.fixture.archive(entries),
                self.fixture.lock,
            )
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_write_failure_leaves_stage_and_target_for_inspection(self):
        target = self.parent / "research-report"
        target.mkdir()
        (target / "original.py").write_bytes(b"original")
        with patch("install_producer_windows.os.fsync", side_effect=OSError("failed")):
            with self.assertRaisesRegex(OSError, "failed"):
                stage_review_bundle(
                    self.parent,
                    self.name,
                    self.identity,
                    self.bundle,
                    self.fixture.lock,
                )
        self.assertEqual(len(list(self.stage.iterdir())), 1)
        self.assertEqual((target / "original.py").read_bytes(), b"original")
        with self.assertRaisesRegex(OSError, "stage_not_empty"):
            stage_review_bundle(
                self.parent, self.name, self.identity, self.bundle, self.fixture.lock
            )

    def test_rejects_nonempty_or_replaced_stage(self):
        (self.stage / "other.py").write_bytes(b"other")
        with self.assertRaises(OSError):
            stage_review_bundle(
                self.parent, self.name, self.identity, self.bundle, self.fixture.lock
            )
        self.assertEqual((self.stage / "other.py").read_bytes(), b"other")
        self.stage.rename(self.parent / "old")
        self.stage.mkdir()
        with self.assertRaises(OSError):
            stage_review_bundle(
                self.parent, self.name, self.identity, self.bundle, self.fixture.lock
            )
        self.assertEqual(list(self.stage.iterdir()), [])

    def test_new_stage_has_protected_dacl_and_refuses_replacement(self):
        name = "producer-stage-" + "2" * 32
        identity = create_private_stage(self.parent, name)
        self.assertEqual(identity, identify_sibling_directory(self.parent, name))
        path = self.parent / name
        advapi = ctypes.WinDLL("advapi32", use_last_error=True)
        advapi.GetFileSecurityW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
        ]
        advapi.GetFileSecurityW.restype = wintypes.BOOL
        advapi.GetSecurityDescriptorControl.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(wintypes.WORD),
            ctypes.POINTER(wintypes.DWORD),
        ]
        advapi.GetSecurityDescriptorControl.restype = wintypes.BOOL
        size = wintypes.DWORD()
        advapi.GetFileSecurityW(str(path), 7, None, 0, ctypes.byref(size))
        descriptor = ctypes.create_string_buffer(size.value)
        self.assertTrue(
            advapi.GetFileSecurityW(str(path), 7, descriptor, size, ctypes.byref(size))
        )
        control, revision = wintypes.WORD(), wintypes.DWORD()
        self.assertTrue(
            advapi.GetSecurityDescriptorControl(
                descriptor, ctypes.byref(control), ctypes.byref(revision)
            )
        )
        self.assertTrue(control.value & 0x1000)  # SE_DACL_PROTECTED
        advapi.ConvertSecurityDescriptorToStringSecurityDescriptorW.argtypes = [
            ctypes.c_void_p,
            wintypes.DWORD,
            wintypes.DWORD,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.POINTER(wintypes.DWORD),
        ]
        advapi.ConvertSecurityDescriptorToStringSecurityDescriptorW.restype = (
            wintypes.BOOL
        )
        text_pointer = ctypes.c_void_p()
        self.assertTrue(
            advapi.ConvertSecurityDescriptorToStringSecurityDescriptorW(
                descriptor, 1, 7, ctypes.byref(text_pointer), None
            )
        )
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.LocalFree.argtypes = [ctypes.c_void_p]
        kernel.LocalFree.restype = ctypes.c_void_p
        try:
            sddl = ctypes.wstring_at(text_pointer)
        finally:
            kernel.LocalFree(text_pointer)
        owner = sddl.split("O:", 1)[1].split("G:", 1)[0]
        self.assertEqual(sddl.count("(A;"), 3)
        self.assertIn(";;;" + owner + ")", sddl)
        self.assertIn(";;;SY)", sddl)
        self.assertIn(";;;BA)", sddl)
        with self.assertRaises(OSError):
            create_private_stage(self.parent, name)
        self.assertEqual(identity, identify_sibling_directory(self.parent, name))

    def test_new_private_stage_accepts_verified_bundle(self):
        name = "producer-stage-" + "3" * 32
        identity = create_private_stage(self.parent, name)
        evidence = stage_review_bundle(
            self.parent, name, identity, self.bundle, self.fixture.lock
        )
        self.assertEqual(evidence.identity, identity)
        self.assertEqual(len(list((self.parent / name).iterdir())), 19)

    def test_backup_copy_stops_before_writing_if_sacl_unavailable(self):
        source = self.parent / "research-report"
        source.mkdir()
        (source / "file.py").write_bytes(b"original")
        destination = self.parent / ("producer-copy-" + "4" * 32)
        source_identity = identify_sibling_directory(self.parent, source.name)
        parent_identity = identify_sibling_directory(
            self.parent.parent, self.parent.name
        )
        with (
            patch(
                "windows_producer_filesystem._full_security_digest",
                side_effect=PermissionError("sacl_denied"),
            ),
            patch("install_producer_windows.subprocess.run") as run,
        ):
            with self.assertRaisesRegex(PermissionError, "sacl_denied"):
                copy_verified_tree(
                    self.parent,
                    source.name,
                    source_identity,
                    self.parent,
                    destination.name,
                    parent_identity,
                    {"": ("file.py",)},
                )
        run.assert_not_called()
        self.assertFalse(destination.exists())
        self.assertEqual((source / "file.py").read_bytes(), b"original")

    def test_backup_copy_refuses_existing_destination(self):
        source = self.parent / "research-report"
        source.mkdir()
        (source / "file.py").write_bytes(b"original")
        destination = self.parent / ("producer-copy-" + "4" * 32)
        destination.mkdir()
        source_identity = identify_sibling_directory(self.parent, source.name)
        parent_identity = identify_sibling_directory(
            self.parent.parent, self.parent.name
        )
        for empty in (True, False):
            if not empty:
                (destination / "existing.py").write_bytes(b"independent")
            with (
                self.subTest(empty=empty),
                self.assertRaisesRegex(OSError, "copy_destination_exists"),
            ):
                copy_verified_tree(
                    self.parent,
                    source.name,
                    source_identity,
                    self.parent,
                    destination.name,
                    parent_identity,
                    {"": ("file.py",)},
                )
        self.assertEqual((destination / "existing.py").read_bytes(), b"independent")

    def test_copy_and_restore_data_in_isolated_ntfs_fixture(self):
        source = self.parent / "research-report"
        source.mkdir()
        (source / "file.py").write_bytes(b"original")
        Path(str(source / "file.py") + ":evidence").write_bytes(b"stream")
        backup = self.parent / ("producer-copy-" + "4" * 32)
        restore = self.parent / ("producer-restore-" + "5" * 32)
        parent_identity = identify_sibling_directory(
            self.parent.parent, self.parent.name
        )

        def identity(path):
            return identify_sibling_directory(self.parent, path.name)

        real_run = subprocess.run

        def data_only(command, **kwargs):
            return real_run(
                [
                    "/copy:DAT" if item == "/copyall" else item
                    for item in command
                    if item != "/b"
                ],
                **kwargs,
            )

        with (
            patch(
                "windows_producer_filesystem._full_security_digest",
                return_value="a" * 64,
            ),
            patch("install_producer_windows.subprocess.run", side_effect=data_only),
        ):
            copied = copy_verified_tree(
                self.parent,
                source.name,
                identity(source),
                self.parent,
                backup.name,
                parent_identity,
                {"": ("file.py",)},
            )
            restored = copy_verified_tree(
                self.parent,
                backup.name,
                identity(backup),
                self.parent,
                restore.name,
                parent_identity,
                {"": ("file.py",)},
            )
        self.assertEqual(copied.copy, restored.copy)
        self.assertEqual((restore / "file.py").read_bytes(), b"original")
        self.assertEqual(
            Path(str(restore / "file.py") + ":evidence").read_bytes(), b"stream"
        )

    def test_copy_failure_keeps_partial_destination(self):
        source = self.parent / "research-report"
        source.mkdir()
        (source / "file.py").write_bytes(b"original")
        backup = self.parent / ("producer-copy-" + "4" * 32)

        def fail_after_writing(*args, **kwargs):
            backup.mkdir()
            (backup / "partial.py").write_bytes(b"partial")
            return subprocess.CompletedProcess(args[0], 8)

        with (
            patch(
                "windows_producer_filesystem._full_security_digest",
                return_value="a" * 64,
            ),
            patch(
                "install_producer_windows.subprocess.run",
                side_effect=fail_after_writing,
            ),
        ):
            with self.assertRaisesRegex(OSError, "backup_copy_failed_8"):
                copy_verified_tree(
                    self.parent,
                    source.name,
                    identify_sibling_directory(self.parent, source.name),
                    self.parent,
                    backup.name,
                    identify_sibling_directory(self.parent.parent, self.parent.name),
                    {"": ("file.py",)},
                )
        self.assertEqual((backup / "partial.py").read_bytes(), b"partial")
        self.assertEqual((source / "file.py").read_bytes(), b"original")

    def test_prepare_creates_backup_and_confirmation_before_switch(self):
        home = self.parent / "hermes"
        target = home / "plugins" / "research-report"
        target.mkdir(parents=True)
        (target / "file.py").write_bytes(b"original")
        root = self.parent / "backups"
        root.mkdir()
        lock = json.dumps(self.fixture.lock).encode()
        bundle_file = self.parent / "bundle.zip"
        lock_file = self.parent / "source-lock.json"
        layout_file = self.parent / "layout.json"
        bundle_file.write_bytes(self.bundle)
        lock_file.write_bytes(lock)
        layout_file.write_text('{"":["file.py"]}', encoding="utf-8")
        real_run = subprocess.run

        def copy_data(command, **kwargs):
            return real_run(
                [
                    "/copy:DAT" if item == "/copyall" else item
                    for item in command
                    if item != "/b"
                ],
                **kwargs,
            )

        with (
            patch(
                "windows_producer_filesystem._full_security_digest",
                return_value="a" * 64,
            ),
            patch("install_producer_windows.subprocess.run", side_effect=copy_data),
            patch(
                "install_producer_windows._enable_security_privileges",
                return_value=nullcontext(),
            ),
            redirect_stdout(StringIO()) as output,
        ):
            main(
                [
                    "prepare",
                    "--home",
                    str(home),
                    "--backup-root",
                    str(root),
                    "--original-layout",
                    str(layout_file),
                    "--bundle",
                    str(bundle_file),
                    "--lock",
                    str(lock_file),
                    "--maintenance-confirmed",
                ]
            )
            result = json.loads(output.getvalue())
            journal = Path(result["journal_dir"])
            identity = tuple(map(int, result["journal_identity"].split(":")))
            args = (root, journal.name, identity, result["confirmation"], lock)
            self.assertEqual(journal.parent, root)
            self.assertEqual((target / "file.py").read_bytes(), b"original")
            self.assertEqual(
                next(journal.glob("producer-copy-*/file.py")).read_bytes(),
                b"original",
            )
            self.assertEqual(inspect_prepared_transaction(*args), "original_present")
            interrupted = real_run(
                [
                    sys.executable,
                    "-B",
                    "-c",
                    """
import os
import sys
from pathlib import Path
from unittest.mock import patch
import install_producer_windows as installer

rename = installer.fs.rename_sibling_directory

def exit_after_rename(*args, **kwargs):
    rename(*args, **kwargs)
    os._exit(73)

parent, name, identity, confirmation, lock = sys.argv[1:]
with (
    patch.object(installer.fs, "_full_security_digest", return_value="a" * 64),
    patch.object(installer.fs, "rename_sibling_directory", exit_after_rename),
):
    installer.execute_prepared_transaction(
        Path(parent),
        name,
        tuple(map(int, identity.split(":"))),
        confirmation,
        Path(lock).read_bytes(),
        "install",
        maintenance_confirmed=True,
    )
""",
                    str(root),
                    journal.name,
                    result["journal_identity"],
                    result["confirmation"],
                    str(lock_file),
                ],
                cwd=Path(__file__).resolve().parent,
                stdin=subprocess.DEVNULL,
                timeout=30,
                check=False,
            )
            self.assertEqual(interrupted.returncode, 73)
            self.assertFalse(target.exists())
            self.assertEqual(inspect_prepared_transaction(*args), "restore_original")
            self.assertEqual(
                execute_prepared_transaction(
                    *args, "recover", maintenance_confirmed=True
                ),
                "original_present",
            )
            self.assertEqual(
                execute_prepared_transaction(
                    *args, "install", maintenance_confirmed=True
                ),
                "candidate_installed",
            )
            self.assertEqual(
                execute_prepared_transaction(
                    *args, "rollback", maintenance_confirmed=True
                ),
                "original_present",
            )

    def test_prepare_sacl_denial_leaves_backup_root_empty(self):
        home = self.parent / "hermes"
        target = home / "plugins" / "research-report"
        target.mkdir(parents=True)
        (target / "file.py").write_bytes(b"original")
        root = self.parent / "backups"
        root.mkdir()
        with patch(
            "windows_producer_filesystem._full_security_digest",
            side_effect=PermissionError("sacl_denied"),
        ):
            with self.assertRaisesRegex(PermissionError, "sacl_denied"):
                prepare_transaction(
                    home,
                    root,
                    {"": ("file.py",)},
                    self.bundle,
                    json.dumps(self.fixture.lock).encode(),
                    maintenance_confirmed=True,
                )
        self.assertEqual(list(root.iterdir()), [])
        self.assertEqual(list(target.parent.iterdir()), [target])

    def test_inspect_tracks_interrupted_and_installed_states(self):
        import windows_producer_filesystem as fs
        from producer_transaction_journal import encode_prepared_journal, write_journal

        target = self.parent / "research-report"
        target.mkdir()
        (target / "file.py").write_bytes(b"original")
        (target / "__pycache__").mkdir()
        (target / "__pycache__" / "module.pyc").write_bytes(b"cache")
        external_name = "producer-copy-" + "4" * 32
        external = self.parent / external_name
        external.mkdir()
        (external / "file.py").write_bytes(b"original")
        (external / "__pycache__").mkdir()
        (external / "__pycache__" / "module.pyc").write_bytes(b"cache")
        stage_review_bundle(
            self.parent, self.name, self.identity, self.bundle, self.fixture.lock
        )
        candidate_layout = {
            "": tuple(sorted(Path(name).name for name in self.fixture.members))
        }
        original_layout = {"": ("file.py",), "__pycache__": ("module.pyc",)}
        original = fs.capture_tree(self.parent, target.name, original_layout)
        candidate = fs.capture_tree(self.parent, self.name, candidate_layout)
        lock_payload = json.dumps(self.fixture.lock, sort_keys=True).encode("utf-8")
        lock_digest = hashlib.sha256(lock_payload).hexdigest()
        backup_name = "producer-backup-" + "5" * 32
        (self.parent / "journal").mkdir()
        journal_identity = identify_sibling_directory(self.parent, "journal")
        with patch(
            "windows_producer_filesystem._full_security_digest", return_value="a" * 64
        ):
            verified = fs.verify_backup_copy(
                self.parent, target.name, self.parent, external_name, original_layout
            )
            payload = encode_prepared_journal(
                original,
                candidate,
                self.name,
                backup_name,
                lock_digest,
                str(self.parent),
                str(self.parent),
                external_name,
                verified,
                fs.capture_copy_tree(
                    self.parent, self.name, candidate_layout, require_sacl=True
                ),
                (("", ("file.py",)), ("__pycache__", ("module.pyc",))),
            )
            digest = hashlib.sha256(payload).hexdigest()
            write_journal(self.parent, "journal", journal_identity, payload, digest)

            def inspect():
                return inspect_prepared_transaction(
                    self.parent, "journal", journal_identity, digest, lock_payload
                )

            self.assertEqual(inspect(), "original_present")
            with self.assertRaises(ValueError):
                inspect_prepared_transaction(
                    self.parent, "journal", journal_identity, "0" * 64, lock_payload
                )
            with self.assertRaises(ValueError):
                inspect_prepared_transaction(
                    self.parent, "journal", journal_identity, digest, b"{}"
                )
            with (self.parent / self.name / "producer_0.py").open("r+b"):
                with self.assertRaises(OSError):
                    inspect()
            with self.assertRaises(ValueError):
                execute_prepared_transaction(
                    self.parent,
                    "journal",
                    journal_identity,
                    "0" * 64,
                    lock_payload,
                    "install",
                    maintenance_confirmed=True,
                )
            self.assertFalse((self.parent / ".producer-operation.lock").exists())
            with (target / "file.py").open("r+b"):
                with self.assertRaises(OSError):
                    execute_prepared_transaction(
                        self.parent,
                        "journal",
                        journal_identity,
                        digest,
                        lock_payload,
                        "install",
                        maintenance_confirmed=True,
                    )
            self.assertTrue((target / "file.py").is_file())
            fs.rename_sibling_directory(
                self.parent,
                target.name,
                backup_name,
                expected_identity=original.identity,
            )
            self.assertEqual(inspect(), "restore_original")
            fs.rename_sibling_directory(
                self.parent,
                self.name,
                target.name,
                expected_identity=candidate.identity,
            )
            self.assertEqual(inspect(), "candidate_installed")

            def execute(action):
                return execute_prepared_transaction(
                    self.parent,
                    "journal",
                    journal_identity,
                    digest,
                    lock_payload,
                    action,
                    maintenance_confirmed=True,
                )

            with self.assertRaises(ValueError):
                execute_prepared_transaction(
                    self.parent,
                    "journal",
                    journal_identity,
                    digest,
                    lock_payload,
                    "rollback",
                    maintenance_confirmed=False,
                )
            real_rename = fs.rename_sibling_directory

            def interrupt_rollback(*args, **kwargs):
                real_rename(*args, **kwargs)
                raise RuntimeError("rollback interruption")

            with patch(
                "windows_producer_filesystem.rename_sibling_directory",
                side_effect=interrupt_rollback,
            ):
                with self.assertRaisesRegex(RuntimeError, "rollback interruption"):
                    execute("rollback")
            self.assertEqual(inspect(), "restore_original")
            self.assertEqual(execute("recover"), "original_present")
            self.assertEqual(execute("install"), "candidate_installed")
            self.assertEqual(execute("rollback"), "original_present")
            fs.rename_sibling_directory(
                self.parent,
                target.name,
                backup_name,
                expected_identity=original.identity,
            )
            self.assertEqual(inspect(), "restore_original")
            self.assertEqual(execute("recover"), "original_present")

            def add_independent_target(*args, **kwargs):
                real_rename(*args, **kwargs)
                target.mkdir()
                (target / "independent.py").write_bytes(b"independent")

            with patch(
                "windows_producer_filesystem.rename_sibling_directory",
                side_effect=add_independent_target,
            ):
                with self.assertRaisesRegex(
                    OSError, "unexpected_transaction_directory_identity"
                ):
                    execute("install")
            self.assertEqual((target / "independent.py").read_bytes(), b"independent")
            self.assertTrue((self.parent / backup_name / "file.py").is_file())
            (target / "independent.py").unlink()
            target.rmdir()
            self.assertEqual(execute("recover"), "original_present")

            def interrupt_after_move(*args, **kwargs):
                real_rename(*args, **kwargs)
                raise RuntimeError("simulated interruption")

            with patch(
                "windows_producer_filesystem.rename_sibling_directory",
                side_effect=interrupt_after_move,
            ):
                with self.assertRaisesRegex(RuntimeError, "simulated interruption"):
                    execute("install")
            self.assertEqual(inspect(), "restore_original")
            self.assertEqual(execute("recover"), "original_present")
            lock_handle = fs.win._kernel.CreateFileW(
                "\\\\?\\" + str(self.parent / ".producer-operation.lock"),
                0xC0000000,
                0,
                None,
                3,
                fs.win._OPEN_FLAGS,
                None,
            )
            self.assertNotIn(lock_handle, (None, fs.win._INVALID))
            try:
                with self.assertRaises(OSError):
                    execute("install")
            finally:
                fs.win._kernel.CloseHandle(lock_handle)
            self.assertEqual(inspect(), "original_present")
            move_count = [0]

            def interrupt_after_second_move(*args, **kwargs):
                real_rename(*args, **kwargs)
                move_count[0] += 1
                if move_count[0] == 2:
                    raise RuntimeError("second interruption")

            with patch(
                "windows_producer_filesystem.rename_sibling_directory",
                side_effect=interrupt_after_second_move,
            ):
                with self.assertRaisesRegex(RuntimeError, "second interruption"):
                    execute("install")
            self.assertEqual(inspect(), "candidate_installed")
            self.assertEqual(execute("rollback"), "original_present")
            self.assertEqual(execute("install"), "candidate_installed")
            with (target / "producer_0.py").open("r+b"):
                with self.assertRaises(OSError):
                    execute("rollback")
            (external / "file.py").write_bytes(b"modified")
            with self.assertRaises(OSError):
                inspect()
            with self.assertRaises(OSError):
                execute("rollback")
            self.assertTrue((target / "producer_0.py").is_file())

    def test_cli_requires_maintenance_and_rejects_conflict(self):
        args = [
            "--journal-dir",
            r"C:\fixture\journal",
            "--journal-identity",
            "1:2:3",
            "--confirmation",
            "a" * 64,
            "--lock",
            r"C:\fixture\source-lock.json",
        ]
        with redirect_stderr(StringIO()):
            with self.assertRaises(SystemExit):
                main(["install", *args])
        with (
            patch(
                "install_producer_windows._enable_security_privileges",
                return_value=nullcontext(),
            ),
            patch(
                "install_producer_windows.fs.win.read_regular_file", return_value=b"{}"
            ),
            patch(
                "install_producer_windows.inspect_prepared_transaction",
                return_value="conflict",
            ),
            redirect_stderr(StringIO()),
        ):
            with self.assertRaises(SystemExit) as stopped:
                main(["verify", *args])
        self.assertEqual(stopped.exception.code, 1)
        with (
            patch(
                "install_producer_windows._enable_security_privileges",
                return_value=nullcontext(),
            ),
            patch(
                "install_producer_windows.fs.win.read_regular_file", return_value=b"{}"
            ),
            patch(
                "install_producer_windows.inspect_prepared_transaction",
                return_value="original_present",
            ),
            redirect_stdout(StringIO()) as output,
        ):
            main(["verify", *args])
        self.assertEqual(json.loads(output.getvalue())["status"], "original_present")


@unittest.skipUnless(
    os.name == "nt" and os.environ.get("HERMES_REQUIRE_PRIVILEGED_NTFS") == "1",
    "requires dedicated privileged Windows NTFS test",
)
class PrivilegedSaclCopyTests(unittest.TestCase):
    def _metadata_differences(self, source, destination):
        api = ctypes.WinDLL("advapi32", use_last_error=True)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        api.GetFileSecurityW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
        ]
        api.GetFileSecurityW.restype = wintypes.BOOL
        api.ConvertSecurityDescriptorToStringSecurityDescriptorW.argtypes = [
            ctypes.c_void_p,
            wintypes.DWORD,
            wintypes.DWORD,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.c_void_p,
        ]
        api.ConvertSecurityDescriptorToStringSecurityDescriptorW.restype = wintypes.BOOL
        kernel.LocalFree.argtypes = [ctypes.c_void_p]
        kernel.LocalFree.restype = ctypes.c_void_p

        def describe(path, field):
            size = wintypes.DWORD()
            api.GetFileSecurityW(str(path), field, None, 0, ctypes.byref(size))
            descriptor = ctypes.create_string_buffer(size.value)
            if not api.GetFileSecurityW(
                str(path), field, descriptor, size, ctypes.byref(size)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            if field == 15:
                return _full_descriptor_fingerprint(descriptor.raw), 0
            pointer = ctypes.c_void_p()
            if not api.ConvertSecurityDescriptorToStringSecurityDescriptorW(
                descriptor, 1, field, ctypes.byref(pointer), None
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                control = struct.unpack_from("<H", descriptor, 2)[0]
                return ctypes.wstring_at(pointer), control
            finally:
                kernel.LocalFree(pointer)

        differences = []
        for relative in (".", "file.py", "__pycache__", "__pycache__/module.pyc"):
            old, new = source / relative, destination / relative
            if not new.exists():
                differences.append((relative, "missing"))
                continue
            if old.stat().st_file_attributes != new.stat().st_file_attributes:
                differences.append((relative, "attributes"))
            for flag, label in (
                (1, "owner"),
                (2, "group"),
                (4, "DACL"),
                (8, "SACL"),
                (15, "combined descriptor"),
            ):
                old_descriptor, old_flags = describe(old, flag)
                new_descriptor, new_flags = describe(new, flag)
                if old_descriptor != new_descriptor:
                    differences.append((relative, label))
                if old_flags != new_flags:
                    differences.append((relative, f"{label} flags differ"))
        return differences

    def test_real_sacl_and_stream_copy_and_restore(self):
        api = ctypes.WinDLL("advapi32", use_last_error=True)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        api.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.c_void_p,
        ]
        api.ConvertStringSecurityDescriptorToSecurityDescriptorW.restype = wintypes.BOOL
        api.SetFileSecurityW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.c_void_p,
        ]
        api.SetFileSecurityW.restype = wintypes.BOOL
        kernel.LocalFree.argtypes = [ctypes.c_void_p]
        kernel.LocalFree.restype = ctypes.c_void_p
        with (
            _enable_security_privileges(
                "SeSecurityPrivilege", "SeBackupPrivilege", "SeRestorePrivilege"
            ),
            tempfile.TemporaryDirectory() as temp,
        ):
            root = Path(temp)
            home = root / "hermes"
            source = home / "plugins" / "research-report"
            backup_root = root / "backups"
            rehearsal = root / "rehearsal"
            restore = rehearsal / ("producer-restore-" + "5" * 32)
            (source / "__pycache__").mkdir(parents=True)
            backup_root.mkdir()
            rehearsal.mkdir()
            (source / "file.py").write_bytes(b"original")
            (source / "__pycache__" / "module.pyc").write_bytes(b"cache")
            Path(str(source / "file.py") + ":evidence").write_bytes(b"stream")
            descriptor = ctypes.c_void_p()
            if not api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                _FIXTURE_AUDIT_SDDL, 1, ctypes.byref(descriptor), None
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                for path in (
                    source,
                    source / "file.py",
                    source / "__pycache__",
                    source / "__pycache__" / "module.pyc",
                ):
                    if not api.SetFileSecurityW(str(path), 8, descriptor):
                        raise ctypes.WinError(ctypes.get_last_error())
            finally:
                kernel.LocalFree(descriptor)
            layout = {"": ("file.py",), "__pycache__": ("module.pyc",)}
            bundle = fixtures.ReviewBundleVerification()
            bundle.setUp()
            lock = json.dumps(bundle.lock).encode()

            try:
                prepared = prepare_transaction(
                    home,
                    backup_root,
                    layout,
                    bundle.archive(bundle.members.items()),
                    lock,
                    maintenance_confirmed=True,
                )
            except OSError as error:
                backup = next(
                    backup_root.glob("producer-journal-*/producer-copy-*"), None
                )
                details = self._metadata_differences(source, backup) if backup else []
                self.fail(f"{error}; metadata: {details}")
            journal = Path(prepared["journal_dir"])
            backup = next(journal.glob("producer-copy-*"))
            restored = copy_verified_tree(
                journal,
                backup.name,
                identify_sibling_directory(journal, backup.name),
                rehearsal,
                restore.name,
                identify_sibling_directory(root, rehearsal.name),
                layout,
            )
            self.assertTrue(restored.copy.sacl_verified)
            self.assertEqual(self._metadata_differences(source, restore), [])
            self.assertEqual((restore / "file.py").read_bytes(), b"original")
            self.assertEqual(
                Path(str(restore / "file.py") + ":evidence").read_bytes(), b"stream"
            )
            args = (
                backup_root,
                journal.name,
                tuple(map(int, prepared["journal_identity"].split(":"))),
                prepared["confirmation"],
                lock,
            )
            self.assertEqual(inspect_prepared_transaction(*args), "original_present")
            for action, expected in (
                ("install", "candidate_installed"),
                ("rollback", "original_present"),
            ):
                self.assertEqual(
                    execute_prepared_transaction(
                        *args, action, maintenance_confirmed=True
                    ),
                    expected,
                )
