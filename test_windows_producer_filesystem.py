from contextlib import ExitStack
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import subprocess
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts" / "lib"))
import windows_regular_file  # noqa: E402
from producer_transaction_recovery import recovery_disposition  # noqa: E402
from windows_producer_filesystem import (  # noqa: E402
    CopyEvidence,
    _full_descriptor_fingerprint,
    capture_flat_tree,
    capture_copy_tree,
    capture_tree,
    identify_sibling_directory,
    pinned_tree,
    rename_sibling_directory,
    verify_backup_copy,
)


@unittest.skipUnless(os.name == "nt", "requires native Windows SDDL conversion")
class FullSecurityFingerprintTests(unittest.TestCase):
    def descriptor(self, *, storage_padding=0, control=0, audit_mask=1, acl_revision=2):
        sid = bytes.fromhex("010100000000000100000000")
        audit = struct.pack("<BBHI", 2, 0x40, 8 + len(sid), audit_mask) + sid
        acl = struct.pack(
            "<BBHHH", acl_revision, 0, 8 + len(audit) + storage_padding, 1, 0
        )
        sacl = acl + audit + bytes(storage_padding)
        # The same SID and ACL may occupy different offsets in the buffer.
        owner_offset = 20 + storage_padding
        sacl_offset = owner_offset + len(sid)
        return (
            struct.pack(
                "<BBH4I", 1, 0, 0x8010 | control, owner_offset, 0, sacl_offset, 0
            )
            + bytes(storage_padding)
            + sid
            + sacl
        )

    def test_layout_and_default_provenance_do_not_change_fingerprint(self):
        self.assertEqual(
            _full_descriptor_fingerprint(self.descriptor()),
            _full_descriptor_fingerprint(
                self.descriptor(storage_padding=4, control=0x21, acl_revision=4)
            ),
        )

    def test_audit_ace_and_inheritance_protection_change_fingerprint(self):
        original = _full_descriptor_fingerprint(self.descriptor())
        self.assertNotEqual(
            original, _full_descriptor_fingerprint(self.descriptor(audit_mask=2))
        )
        self.assertNotEqual(
            original, _full_descriptor_fingerprint(self.descriptor(control=0x2000))
        )
        with self.assertRaisesRegex(OSError, "invalid_security_descriptor"):
            _full_descriptor_fingerprint(self.descriptor()[:19])


@unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
class RenameSiblingDirectory(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "current"
        self.source.mkdir()
        (self.source / "file.py").write_bytes(b"original")
        self.expected = self.identity(self.source)

    def identity(self, path):
        with ExitStack() as stack:
            _, info = windows_regular_file._open(stack, path, directory=True)
            return (info.volume, info.index_hi, info.index_lo)

    def test_renames_exact_directory_without_losing_contents(self):
        before = self.source.stat()
        evidence_before = capture_flat_tree(self.root, "current", ("file.py",))
        security_before = self.security(self.source)
        file_security_before = self.security(self.source / "file.py")
        rename_sibling_directory(
            self.root, "current", "backup", expected_identity=self.expected
        )
        after = (self.root / "backup").stat()
        self.assertFalse(self.source.exists())
        self.assertEqual((before.st_dev, before.st_ino), (after.st_dev, after.st_ino))
        self.assertEqual((self.root / "backup" / "file.py").read_bytes(), b"original")
        self.assertEqual(security_before, self.security(self.root / "backup"))
        self.assertEqual(
            file_security_before, self.security(self.root / "backup" / "file.py")
        )
        self.assertEqual(
            evidence_before, capture_flat_tree(self.root, "backup", ("file.py",))
        )

    def test_preflight_reads_pinned_directory_identity(self):
        self.assertEqual(
            identify_sibling_directory(self.root, "current"), self.expected
        )

    def test_flat_tree_evidence_detects_content_and_security_changes(self):
        before = capture_flat_tree(self.root, "current", ("file.py",))
        self.assertEqual(before.identity, self.expected)
        self.assertEqual(before, capture_flat_tree(self.root, "current", ("file.py",)))
        (self.source / "file.py").write_bytes(b"changed")
        content_changed = capture_flat_tree(self.root, "current", ("file.py",))
        self.assertNotEqual(before.tree_digest, content_changed.tree_digest)
        subprocess.run(
            ["icacls.exe", str(self.source / "file.py"), "/grant", "*S-1-1-0:(R)"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        acl_changed = capture_flat_tree(self.root, "current", ("file.py",))
        self.assertNotEqual(
            content_changed.security_digest, acl_changed.security_digest
        )

    def test_copy_evidence_compares_contents_without_matching_file_ids(self):
        copy = self.root / "copy"
        copy.mkdir()
        (copy / "file.py").write_bytes(b"original")
        original = capture_copy_tree(self.root, "current", {"": ("file.py",)})
        copied = capture_copy_tree(self.root, "copy", {"": ("file.py",)})
        self.assertEqual(original, copied)
        with self.assertRaises(ValueError):
            recovery_disposition(original, copied, None, None, None)
        self.assertNotEqual(
            identify_sibling_directory(self.root, "current"),
            identify_sibling_directory(self.root, "copy"),
        )
        (copy / "file.py").write_bytes(b"changed")
        self.assertNotEqual(
            original, capture_copy_tree(self.root, "copy", {"": ("file.py",)})
        )

    def test_copy_evidence_detects_permission_change(self):
        copy = self.root / "copy"
        copy.mkdir()
        (copy / "file.py").write_bytes(b"original")
        original = capture_copy_tree(self.root, "current", {"": ("file.py",)})
        subprocess.run(
            ["icacls.exe", str(copy / "file.py"), "/grant", "*S-1-1-0:(R)"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.assertNotEqual(
            original, capture_copy_tree(self.root, "copy", {"": ("file.py",)})
        )

    def test_backup_verification_requires_distinct_complete_equal_trees(self):
        copy = self.root / "copy"
        copy.mkdir()
        (copy / "file.py").write_bytes(b"original")
        with patch(
            "windows_producer_filesystem._full_security_digest", return_value="a" * 64
        ):
            verified = verify_backup_copy(
                self.root, "current", self.root, "copy", {"": ("file.py",)}
            )
            self.assertNotEqual(verified.original.identity, verified.backup.identity)
            self.assertTrue(verified.copy.sacl_verified)
            (copy / "file.py").write_bytes(b"changed")
            with self.assertRaisesRegex(OSError, "backup_content_or_security_mismatch"):
                verify_backup_copy(
                    self.root, "current", self.root, "copy", {"": ("file.py",)}
                )
            with self.assertRaisesRegex(ValueError, "backup_same_as_original"):
                verify_backup_copy(
                    self.root, "current", self.root, "current", {"": ("file.py",)}
                )

    def test_backup_verification_does_not_hide_sacl_denial(self):
        copy = self.root / "copy"
        copy.mkdir()
        (copy / "file.py").write_bytes(b"original")
        with patch(
            "windows_producer_filesystem._full_security_digest",
            side_effect=PermissionError("sacl_denied"),
        ):
            with self.assertRaisesRegex(PermissionError, "sacl_denied"):
                verify_backup_copy(
                    self.root, "current", self.root, "copy", {"": ("file.py",)}
                )

    def test_backup_verification_rejects_change_during_check(self):
        import windows_producer_filesystem as fs

        copy = self.root / "copy"
        copy.mkdir()
        (copy / "file.py").write_bytes(b"original")
        real_capture = fs.capture_copy_tree

        def capture_then_change(parent, name, layout, **kwargs):
            evidence = real_capture(parent, name, layout, **kwargs)
            if name == "copy":
                (copy / "file.py").write_bytes(b"changed")
            return evidence

        with (
            patch(
                "windows_producer_filesystem._full_security_digest",
                return_value="a" * 64,
            ),
            patch(
                "windows_producer_filesystem.capture_copy_tree",
                side_effect=capture_then_change,
            ),
        ):
            with self.assertRaisesRegex(OSError, "backup_changed_during_verification"):
                verify_backup_copy(
                    self.root, "current", self.root, "copy", {"": ("file.py",)}
                )

    def test_complete_copy_evidence_requires_sacl_access(self):
        with patch(
            "windows_producer_filesystem._full_security_digest",
            side_effect=PermissionError("sacl_denied"),
        ):
            with self.assertRaisesRegex(PermissionError, "sacl_denied"):
                capture_copy_tree(
                    self.root, "current", {"": ("file.py",)}, require_sacl=True
                )

    def test_sacl_evidence_is_distinct_and_rechecked(self):
        incomplete = capture_copy_tree(self.root, "current", {"": ("file.py",)})
        with patch(
            "windows_producer_filesystem._full_security_digest", return_value="a" * 64
        ) as digest:
            complete = capture_copy_tree(
                self.root, "current", {"": ("file.py",)}, require_sacl=True
            )
        self.assertFalse(incomplete.sacl_verified)
        self.assertTrue(complete.sacl_verified)
        self.assertNotEqual(incomplete, complete)
        self.assertEqual(digest.call_count, 4)

    def test_sacl_change_during_capture_is_rejected(self):
        with patch(
            "windows_producer_filesystem._full_security_digest",
            side_effect=["a" * 64, "b" * 64, "c" * 64, "b" * 64],
        ):
            with self.assertRaisesRegex(OSError, "sacl_changed_during_inspection"):
                capture_copy_tree(
                    self.root, "current", {"": ("file.py",)}, require_sacl=True
                )

    def test_sacl_requirement_must_be_explicit_boolean(self):
        with self.assertRaises(ValueError):
            capture_copy_tree(
                self.root, "current", {"": ("file.py",)}, require_sacl="yes"
            )

    def test_copy_evidence_rejects_non_boolean_sacl_claim(self):
        with self.assertRaises(ValueError):
            CopyEvidence("a" * 64, "b" * 64, "yes")

    def test_tree_evidence_detects_alternate_data_stream_changes(self):
        file_path = self.source / "file.py"
        stream = Path(str(file_path) + ":evidence")
        before = capture_flat_tree(self.root, "current", ("file.py",))
        before_copy = capture_copy_tree(self.root, "current", {"": ("file.py",)})
        stream.write_bytes(b"first")
        with_stream = capture_flat_tree(self.root, "current", ("file.py",))
        self.assertNotEqual(before.tree_digest, with_stream.tree_digest)
        self.assertNotEqual(
            before_copy, capture_copy_tree(self.root, "current", {"": ("file.py",)})
        )
        stream.write_bytes(b"other")
        self.assertNotEqual(
            with_stream.tree_digest,
            capture_flat_tree(self.root, "current", ("file.py",)).tree_digest,
        )

    def test_tree_evidence_detects_directory_alternate_stream(self):
        before = capture_flat_tree(self.root, "current", ("file.py",))
        stream = Path(str(self.source) + ":evidence")
        stream.write_bytes(b"directory metadata")
        after = capture_flat_tree(self.root, "current", ("file.py",))
        self.assertNotEqual(before.tree_digest, after.tree_digest)

    def test_tree_refuses_open_alternate_stream_writer(self):
        stream = Path(str(self.source / "file.py") + ":evidence")
        stream.write_bytes(b"content")
        with stream.open("r+b"):
            with self.assertRaises(OSError):
                capture_flat_tree(self.root, "current", ("file.py",))

    def test_copy_evidence_compares_alternate_stream_bytes(self):
        copy = self.root / "copy"
        copy.mkdir()
        (copy / "file.py").write_bytes(b"original")
        source_stream = Path(str(self.source / "file.py") + ":evidence")
        copied_stream = Path(str(copy / "file.py") + ":evidence")
        source_stream.write_bytes(b"same")
        copied_stream.write_bytes(b"same")
        before = capture_copy_tree(self.root, "current", {"": ("file.py",)})
        self.assertEqual(
            before, capture_copy_tree(self.root, "copy", {"": ("file.py",)})
        )
        copied_stream.write_bytes(b"else")
        self.assertNotEqual(
            before, capture_copy_tree(self.root, "copy", {"": ("file.py",)})
        )

    def test_flat_tree_refuses_extra_files_and_hardlinks(self):
        (self.source / "extra").write_bytes(b"other")
        with self.assertRaises(OSError):
            capture_flat_tree(self.root, "current", ("file.py",))
        (self.source / "extra").unlink()
        os.link(self.source / "file.py", self.root / "other-link")
        with self.assertRaises(OSError):
            capture_flat_tree(self.root, "current", ("file.py",))

    def test_flat_tree_refuses_existing_writer(self):
        with (self.source / "file.py").open("r+b"):
            with self.assertRaises(OSError):
                capture_flat_tree(self.root, "current", ("file.py",))

    def test_pinned_tree_blocks_existing_and_new_writers_until_exit(self):
        path = self.source / "file.py"
        with path.open("r+b"):
            with self.assertRaises(OSError):
                with pinned_tree(self.root, "current", {"": ("file.py",)}):
                    self.fail("existing writer must block inspection")
        with pinned_tree(self.root, "current", {"": ("file.py",)}) as evidence:
            self.assertEqual(evidence.identity, self.expected)
            with self.assertRaises(OSError):
                path.open("r+b")
        with path.open("r+b") as writer:
            writer.write(b"changed")

    def test_pinned_tree_does_not_fence_new_directory_entries(self):
        with pinned_tree(self.root, "current", {"": ("file.py",)}):
            (self.source / "new.py").write_bytes(b"new")
        with self.assertRaises(OSError):
            capture_flat_tree(self.root, "current", ("file.py",))

    def test_pinned_tree_releases_handles_after_exception(self):
        with self.assertRaisesRegex(RuntimeError, "interrupted"):
            with pinned_tree(self.root, "current", {"": ("file.py",)}):
                raise RuntimeError("interrupted")
        with (self.source / "file.py").open("r+b") as writer:
            writer.write(b"changed")

    def test_flat_tree_detects_replaced_file_with_identical_bytes(self):
        before = capture_flat_tree(self.root, "current", ("file.py",))
        old = self.source / "file.py"
        old.rename(self.root / "outside.py")
        old.write_bytes(b"original")
        after = capture_flat_tree(self.root, "current", ("file.py",))
        self.assertNotEqual(before.tree_digest, after.tree_digest)

    def test_nested_tree_detects_cache_changes_and_extra_entries(self):
        cache = self.source / "__pycache__"
        cache.mkdir()
        (cache / "module.cpython-314.pyc").write_bytes(b"cache")
        layout = {"": ("file.py",), "__pycache__": ("module.cpython-314.pyc",)}
        before = capture_tree(self.root, "current", layout)
        self.assertEqual(before, capture_tree(self.root, "current", layout))
        (cache / "module.cpython-314.pyc").write_bytes(b"changed")
        self.assertNotEqual(
            before.tree_digest, capture_tree(self.root, "current", layout).tree_digest
        )
        (cache / "extra.pyc").write_bytes(b"extra")
        with self.assertRaises(OSError):
            capture_tree(self.root, "current", layout)

    def test_nested_tree_rejects_traversal_and_missing_parent(self):
        for layout in (
            {"": ("file.py",), "../outside": ("x",)},
            {"": ("file.py",), "missing/child": ("x",)},
        ):
            with self.subTest(layout=layout), self.assertRaises(ValueError):
                capture_tree(self.root, "current", layout)

    def test_tree_rejects_unapproved_file_types_before_reading(self):
        for leaf in ("auth.json", "token.txt", "private.pem"):
            with self.subTest(leaf=leaf), self.assertRaises(ValueError):
                capture_tree(self.root, "current", {"": (leaf,)})

    def test_backup_and_install_observations_refuse_modified_backup(self):
        stage = self.root / "stage"
        stage.mkdir()
        (stage / "file.py").write_bytes(b"candidate")
        original = capture_flat_tree(self.root, "current", ("file.py",))
        candidate = capture_flat_tree(self.root, "stage", ("file.py",))
        rename_sibling_directory(
            self.root, "current", "backup", expected_identity=original.identity
        )
        backup = capture_flat_tree(self.root, "backup", ("file.py",))
        self.assertEqual(
            recovery_disposition(original, candidate, None, backup, candidate),
            "restore_original",
        )
        rename_sibling_directory(
            self.root, "stage", "current", expected_identity=candidate.identity
        )
        target = capture_flat_tree(self.root, "current", ("file.py",))
        self.assertEqual(
            recovery_disposition(original, candidate, target, backup, None),
            "candidate_installed",
        )
        (self.root / "backup" / "file.py").write_bytes(b"independent edit")
        changed = capture_flat_tree(self.root, "backup", ("file.py",))
        self.assertEqual(
            recovery_disposition(original, candidate, target, changed, None), "conflict"
        )

    def security(self, path):
        api = ctypes.WinDLL("advapi32", use_last_error=True)
        api.GetFileSecurityW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
        ]
        api.GetFileSecurityW.restype = wintypes.BOOL
        size = wintypes.DWORD()
        api.GetFileSecurityW(str(path), 7, None, 0, ctypes.byref(size))
        result = ctypes.create_string_buffer(size.value)
        if not api.GetFileSecurityW(str(path), 7, result, size, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        return result.raw

    def test_existing_destination_is_never_replaced(self):
        backup = self.root / "backup"
        backup.mkdir()
        (backup / "file.py").write_bytes(b"other")
        with self.assertRaises(OSError):
            rename_sibling_directory(
                self.root, "current", "backup", expected_identity=self.expected
            )
        self.assertEqual((backup / "file.py").read_bytes(), b"other")
        self.assertTrue(self.source.is_dir())

    def test_conflicting_directory_handle_refuses_rename(self):
        with ExitStack() as stack:
            windows_regular_file._open(stack, self.source, directory=True)
            with self.assertRaises(OSError):
                rename_sibling_directory(
                    self.root, "current", "backup", expected_identity=self.expected
                )
        self.assertTrue(self.source.is_dir())

    def test_untrusted_component_is_refused(self):
        with self.assertRaises(ValueError):
            rename_sibling_directory(
                self.root, "current", "../outside", expected_identity=self.expected
            )
        self.assertTrue(self.source.is_dir())

    def test_non_ascii_parent_uses_utf16_byte_length(self):
        parent = self.root / "한글😀"
        parent.mkdir()
        (parent / "current").mkdir()
        rename_sibling_directory(
            parent,
            "current",
            "backup",
            expected_identity=self.identity(parent / "current"),
        )
        self.assertTrue((parent / "backup").is_dir())

    def test_junction_source_is_refused(self):
        link = self.root / "junction"
        subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(link), str(self.source)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(os.rmdir, link)
        with self.assertRaises(OSError):
            rename_sibling_directory(
                self.root, "junction", "backup", expected_identity=self.expected
            )
        self.assertTrue(self.source.is_dir())

    def test_junction_parent_is_refused(self):
        link = self.root / "parent-link"
        subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(link), str(self.source)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(os.rmdir, link)
        with self.assertRaises(OSError):
            rename_sibling_directory(
                link, "current", "backup", expected_identity=self.expected
            )

    def test_replaced_source_is_not_moved(self):
        self.source.rename(self.root / "original-moved")
        self.source.mkdir()
        (self.source / "file.py").write_bytes(b"independent change")
        with self.assertRaisesRegex(OSError, "source_identity_changed"):
            rename_sibling_directory(
                self.root, "current", "backup", expected_identity=self.expected
            )
        self.assertEqual((self.source / "file.py").read_bytes(), b"independent change")
        self.assertFalse((self.root / "backup").exists())
