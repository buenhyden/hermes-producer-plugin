import copy
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_review_bundle import MEMBERS, archive_bytes, assemble, make_lock

ROOT = Path(__file__).resolve().parent


class ReviewAssembly(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for leaf, area in MEMBERS.items():
            target = self.root / "producer" / area / leaf
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(leaf.encode())
        # An Attester module lives beside the shared modules.
        (self.root / "producer/publisher/attester.py").write_bytes(b"attester")
        self.lock = make_lock(self.root)

    def row(self, leaf):
        path = f"producer/{MEMBERS[leaf]}/{leaf}"
        return next(row for row in self.lock["files"] if row["path"] == path)

    def test_deterministic_flat_zip_holds_exactly_the_members(self):
        m = assemble(self.root, self.lock)
        self.assertEqual(
            archive_bytes(m), archive_bytes(dict(reversed(tuple(m.items()))))
        )
        with ZipFile(BytesIO(archive_bytes(m))) as z:
            self.assertEqual(
                z.namelist(), sorted("research-report/" + leaf for leaf in MEMBERS)
            )
            self.assertIsNone(z.testzip())

    def test_the_committed_lock_matches_the_source_tree(self):
        lock = json.loads((ROOT / "source-lock.json").read_text(encoding="utf-8"))
        self.assertEqual(lock, make_lock(ROOT))
        self.assertEqual(20, len(assemble(ROOT, lock)))

    def test_modified_input_is_rejected(self):
        (self.root / "producer/publisher/source_fetch.py").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "source_digest_mismatch"):
            assemble(self.root, self.lock)

    def test_an_attester_module_cannot_join_or_replace_a_member(self):
        extra = {"path": "producer/publisher/attester.py", "bytes": 8}
        extra["sha256"] = "0" * 64
        joined = copy.deepcopy(self.lock)
        joined["files"].append(extra)
        replaced = copy.deepcopy(self.lock)
        replaced["files"][-1] = extra
        for lock in (joined, replaced):
            with self.subTest(rows=len(lock["files"])):
                with self.assertRaisesRegex(ValueError, "unsupported_input_path"):
                    assemble(self.root, lock)

    def test_missing_repeated_and_malformed_rows_are_rejected(self):
        for change, reason in (
            (lambda files: files.pop(), "unexpected_member_count"),
            (lambda files: files.append(dict(files[0])), "duplicate_lock_member"),
            (lambda files: files[0].update(path="producer/../x"), "unsupported_input"),
            (lambda files: files[0].update(bytes=True), "invalid_member_pin"),
            (lambda files: files[0].update(sha256="A" * 64), "invalid_member_pin"),
            (lambda files: files[0].update(kind="shared"), "invalid_lock_row"),
        ):
            with self.subTest(reason=reason):
                lock = copy.deepcopy(self.lock)
                change(lock["files"])
                with self.assertRaisesRegex(ValueError, reason):
                    assemble(self.root, lock)

    def test_a_lock_of_the_former_pin_is_rejected(self):
        for change in ({"schema": 1}, {"source_commit": "a" * 40}):
            with self.subTest(change=change):
                with self.assertRaisesRegex(ValueError, "invalid_review_lock"):
                    assemble(self.root, self.lock | change)

    def test_a_link_is_not_a_source(self):
        target = self.root / "producer/hermes-plugin/tools.py"
        target.unlink()
        try:
            target.symlink_to(self.root / "producer/publisher/attester.py")
        except OSError:
            self.skipTest("symbolic links are not permitted here")
        with self.assertRaisesRegex(ValueError, "not_regular_or_oversize"):
            assemble(self.root, self.lock)


if __name__ == "__main__":
    unittest.main(verbosity=2)
