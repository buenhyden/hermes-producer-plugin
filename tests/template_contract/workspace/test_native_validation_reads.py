"""Exercise the validation read paths against actual Windows NTFS files."""

from __future__ import annotations

import ctypes as ct
from ctypes import wintypes as wt
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.lib import pending_merge_parent, project_template_identity

SOURCE_TREES = ()

_IDENTITY = (
    b'{"schema_version":1,"workspace_mode":"derived","project_name":"Example"}\n'
)


@unittest.skipUnless(os.name == "nt", "requires Windows Native and NTFS")
class NativeValidationReads(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="validation-read-")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.manifest = self.root / project_template_identity.MANIFEST_NAME
        self.manifest.write_bytes(_IDENTITY)

    def git(self, *arguments):
        return subprocess.run(
            ["git", *arguments],
            cwd=self.root,
            capture_output=True,
            check=True,
        ).stdout

    def test_staged_blob_read_rejects_hard_links(self):
        from tests.template_contract.profiles.test_changed_profile_selection import (
            impact,
        )
        from index_snapshot import _read_confined_blob

        self.assertIsNotNone(impact)
        blob = self.root / "candidate.txt"
        blob.write_bytes(b"staged bytes\n")
        self.assertEqual(
            _read_confined_blob(self.root, blob.name)[1], b"staged bytes\n"
        )
        os.link(blob, self.root / "second-link.txt")
        with self.assertRaisesRegex(OSError, "single-link regular file"):
            _read_confined_blob(self.root, blob.name)

    def test_identity_read_validates_without_enabling_mutation(self):
        self.assertEqual(
            project_template_identity.load_identity(self.root).project_name, "Example"
        )
        with self.assertRaisesRegex(ValueError, "requires POSIX filesystem support"):
            project_template_identity.transition_identity(
                self.root,
                expected_mode="derived",
                new_mode="template",
                project_name="Project-Template",
            )
        self.assertEqual(list(self.root.iterdir()), [self.manifest])
        self.assertEqual(self.manifest.read_bytes(), _IDENTITY)
        self.manifest.write_bytes(
            _IDENTITY.replace(b'"schema_version":1', b'"schema_version":true')
        )
        with self.assertRaisesRegex(ValueError, "schema_version must be integer"):
            project_template_identity.load_identity(self.root)

    def test_identity_rejects_linked_file_and_redirected_ancestor(self):
        other = self.root / "other.json"
        os.link(self.manifest, other)
        with self.assertRaisesRegex(OSError, "single-link regular file"):
            project_template_identity.load_identity(self.root)
        other.unlink()
        junction = self.root / "junction"
        target = self.root / "target"
        nested = target / "workspace"
        nested.mkdir(parents=True)
        (nested / self.manifest.name).write_bytes(_IDENTITY)
        subprocess.run(
            ["cmd.exe", "/d", "/c", "mklink", "/j", str(junction), str(target)],
            check=True,
            capture_output=True,
        )
        self.addCleanup(junction.rmdir)
        with self.assertRaisesRegex(OSError, "unredirected directory"):
            project_template_identity.load_identity(junction / "workspace")

    def test_identity_reader_refuses_an_open_writer(self):
        kernel = ct.WinDLL("kernel32", use_last_error=True)
        kernel.CreateFileW.argtypes = [
            wt.LPCWSTR,
            wt.DWORD,
            wt.DWORD,
            ct.c_void_p,
            wt.DWORD,
            wt.DWORD,
            wt.HANDLE,
        ]
        kernel.CreateFileW.restype = wt.HANDLE
        kernel.CloseHandle.argtypes = [wt.HANDLE]
        kernel.CloseHandle.restype = wt.BOOL
        writer = kernel.CreateFileW(
            str(self.manifest), 0x40000000, 7, None, 3, 0x80, None
        )
        self.assertNotIn(writer, (None, ct.c_void_p(-1).value))
        try:
            with self.assertRaisesRegex(OSError, "WinError 32"):
                project_template_identity.load_identity(self.root)
        finally:
            kernel.CloseHandle(writer)
        self.assertEqual(
            project_template_identity.load_identity(self.root).project_name, "Example"
        )

    def test_merge_marker_distinguishes_absence_from_unsafe_content(self):
        self.git("init", "-q")
        marker = self.root / ".git" / "MERGE_HEAD"
        self.assertEqual(pending_merge_parent.merge_marker(self.root), (marker, None))
        marker.write_bytes(b"0" * 40 + b"\n")
        self.assertEqual(
            pending_merge_parent.merge_marker(self.root), (marker, marker.read_bytes())
        )
        self.assertIsNone(pending_merge_parent.merge_parent(self.root))
        other = self.root / "linked-marker"
        os.link(marker, other)
        self.assertIsNone(pending_merge_parent.merge_marker(self.root))
        other.unlink()
        marker.write_bytes(b"0" * 129)
        self.assertIsNone(pending_merge_parent.merge_marker(self.root))
        marker.unlink()
        marker.mkdir()
        self.assertIsNone(pending_merge_parent.merge_marker(self.root))

    def test_retained_blob_requires_exact_stage_zero_and_working_bytes(self):
        leaf = self.root / "incoming.md"
        content = b"incoming fixture\n"
        leaf.write_bytes(content)
        commit = b"a" * 40
        oid = b"b" * 40
        mode_oid = b"100644 " + oid
        staged = mode_oid + b" 0\tincoming.md\0"
        index_keys = (
            "--literal-pathspecs",
            "ls-files",
            "--stage",
            "-z",
            "--",
            "incoming.md",
        )
        objects = {
            ("ls-tree", "-z", "--full-tree", "HEAD", "--", "incoming.md"): b"",
            ("ls-tree", "-z", "--full-tree", commit.decode(), "--", "incoming.md"): (
                b"100644 blob " + oid + b"\tincoming.md\0"
            ),
            ("show", commit.decode() + ":incoming.md"): content,
        }
        with (
            patch.object(
                pending_merge_parent, "merge_parent", return_value=commit.decode()
            ),
            patch.object(
                pending_merge_parent, "_git", side_effect=lambda _, *args: objects[args]
            ),
        ):
            objects[index_keys] = staged
            self.assertEqual(
                pending_merge_parent.retained_merge_parent(self.root, leaf),
                commit.decode(),
            )
            for entry in (
                b"",
                staged.replace(b" 0\t", b" 2\t"),
                staged.replace(b"100644", b"100755"),
            ):
                with self.subTest(entry=entry):
                    objects[index_keys] = entry
                    self.assertIsNone(
                        pending_merge_parent.retained_merge_parent(self.root, leaf)
                    )
            objects[index_keys] = staged
            leaf.write_bytes(content + b"changed\n")
            self.assertIsNone(
                pending_merge_parent.retained_merge_parent(self.root, leaf)
            )
