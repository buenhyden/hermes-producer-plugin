import hashlib
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_review_bundle import archive_bytes, assemble


class ReviewAssembly(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.shared = self.root / "shared"
        self.shared.mkdir()
        self.rows: list[dict[str, str | int]] = []
        self.lock = dict(
            schema=1,
            status="local_review_only",
            source_commit="a" * 40,
            bundle_members=2,
            files=self.rows,
        )
        for name, kind, target in [
            (
                "hermes-plugin/tools.py",
                "producer",
                self.root / "producer/hermes-plugin/tools.py",
            ),
            ("publisher/source_fetch.py", "shared", self.shared / "source_fetch.py"),
            (
                "deploy/research-submission-prompt.txt",
                "review_prompt",
                self.root / "prompt/research-submission-prompt.txt",
            ),
        ]:
            target.parent.mkdir(parents=True, exist_ok=True)
            raw = name.encode()
            target.write_bytes(raw)
            self.rows.append(
                dict(
                    canonical_path=name,
                    kind=kind,
                    sha256=hashlib.sha256(raw).hexdigest(),
                    bytes=len(raw),
                )
            )

    def test_deterministic_flat_zip_excludes_prompt(self):
        m = assemble(self.root, self.shared, self.lock)
        self.assertEqual(
            archive_bytes(m), archive_bytes(dict(reversed(tuple(m.items()))))
        )
        with ZipFile(BytesIO(archive_bytes(m))) as z:
            self.assertEqual(
                z.namelist(),
                ["research-report/source_fetch.py", "research-report/tools.py"],
            )
            self.assertIsNone(z.testzip())

    def test_modified_shared_input_is_rejected(self):
        (self.shared / "source_fetch.py").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "source_digest_mismatch"):
            assemble(self.root, self.shared, self.lock)

    def test_shared_windows_patch_requires_both_verified_inputs_and_output(self):
        original = b"original shared bytes\n"
        patch = b"reviewed local patch\n"
        (self.shared / "winfs.py").write_bytes(original)
        local_patch = self.root / "producer/patches/winfs_local_admin.py"
        local_patch.parent.mkdir(parents=True)
        local_patch.write_bytes(patch)
        row = {
            "kind": "shared",
            "canonical_path": "publisher/winfs.py",
            "bytes": len(original),
            "sha256": hashlib.sha256(original).hexdigest(),
            "patch_bytes": len(patch),
            "patch_sha256": hashlib.sha256(patch).hexdigest(),
            "assembled_bytes": len(original + patch),
            "assembled_sha256": hashlib.sha256(original + patch).hexdigest(),
        }
        self.rows.append(row)
        self.lock["bundle_members"] = 3
        self.assertEqual(
            assemble(self.root, self.shared, self.lock)["research-report/winfs.py"],
            original + patch,
        )
        local_patch.write_bytes(patch + b"tampered")
        with self.assertRaisesRegex(ValueError, "shared_patch_digest_mismatch"):
            assemble(self.root, self.shared, self.lock)
        local_patch.write_bytes(patch)
        row["assembled_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "assembled_digest_mismatch"):
            assemble(self.root, self.shared, self.lock)
        row["patch_bytes"] = True
        with self.assertRaisesRegex(ValueError, "invalid_shared_patch"):
            assemble(self.root, self.shared, self.lock)
        del row["patch_bytes"]
        with self.assertRaisesRegex(ValueError, "invalid_shared_patch"):
            assemble(self.root, self.shared, self.lock)

    def test_reviewed_local_producer_change_uses_explicit_local_pin(self):
        target = self.root / "producer/hermes-plugin/tools.py"
        local = b"reviewed local compatibility fix"
        target.write_bytes(local)
        self.rows[0]["local_bytes"] = len(local)
        self.rows[0]["local_sha256"] = hashlib.sha256(local).hexdigest()
        self.assertEqual(
            assemble(self.root, self.shared, self.lock)["research-report/tools.py"],
            local,
        )
        self.assertNotEqual(self.rows[0]["local_sha256"], self.rows[0]["sha256"])
        target.write_bytes(local + b" tampered")
        with self.assertRaisesRegex(ValueError, "source_digest_mismatch"):
            assemble(self.root, self.shared, self.lock)
        del self.rows[0]["local_bytes"]
        with self.assertRaisesRegex(ValueError, "invalid_local_producer_pin"):
            assemble(self.root, self.shared, self.lock)
        self.rows[0].pop("local_sha256")
        target.write_bytes(b"hermes-plugin/tools.py")
        self.rows[1]["local_bytes"] = 1
        self.rows[1]["local_sha256"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "invalid_local_producer_pin"):
            assemble(self.root, self.shared, self.lock)

    def test_unsafe_pins_and_name_collision_rejected(self):
        self.rows.append(dict(self.rows[1], canonical_path="publisher/Tools.py"))
        with self.assertRaisesRegex(ValueError, "member_collision"):
            assemble(self.root, self.shared, self.lock)
        self.rows[-1]["canonical_path"] = "publisher/../tools.py"
        with self.assertRaisesRegex(ValueError, "unsupported_input"):
            assemble(self.root, self.shared, self.lock)


if __name__ == "__main__":
    unittest.main(verbosity=2)
