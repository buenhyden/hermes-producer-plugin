import hashlib
from io import BytesIO
import unittest
import warnings
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from verify_review_bundle import verify_bundle


class ReviewBundleVerification(unittest.TestCase):
    def setUp(self):
        self.members = {}
        self.rows = []
        for kind, count in (("producer", 12), ("shared", 8)):
            for index in range(count):
                name = f"{kind}_{index}.py"
                raw = name.encode()
                self.members[f"research-report/{name}"] = raw
                self.rows.append(
                    {
                        "kind": kind,
                        "canonical_path": f"{'publisher' if kind == 'shared' else 'hermes-plugin'}/{name}",
                        "bytes": len(raw),
                        "sha256": hashlib.sha256(raw).hexdigest(),
                    }
                )
        self.rows.append(
            {
                "kind": "review_prompt",
                "canonical_path": "deploy/research-submission-prompt.txt",
            }
        )
        self.lock = {
            "schema": 1,
            "status": "local_review_only",
            "source_commit": "a" * 40,
            "bundle_members": 20,
            "files": self.rows,
        }

    def archive(self, entries):
        result = BytesIO()
        with ZipFile(result, "w", compression=ZIP_STORED) as archive:
            for name, raw in entries:
                info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, raw)
        return result.getvalue()

    def test_exact_candidate_passes(self):
        verify_bundle(self.archive(self.members.items()), self.lock)

    def test_changed_missing_extra_and_duplicate_members_fail(self):
        entries = list(self.members.items())
        first_name, _ = entries[0]
        for case in (
            [(first_name, b"changed"), *entries[1:]],
            entries[1:],
            [*entries, ("research-report/extra.py", b"extra")],
            [*entries, entries[0]],
        ):
            with self.subTest(case=len(case)), self.assertRaises(ValueError):
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    blob = self.archive(case)
                verify_bundle(blob, self.lock)

    def test_local_and_assembled_pins_are_used(self):
        for index, prefix in ((0, "local"), (12, "assembled")):
            row = self.rows[index]
            name = row["canonical_path"].split("/")[-1]
            raw = b"different bytes"
            self.members[f"research-report/{name}"] = raw
            row[f"{prefix}_bytes"] = len(raw)
            row[f"{prefix}_sha256"] = hashlib.sha256(raw).hexdigest()
        verify_bundle(self.archive(self.members.items()), self.lock)

    def test_unexpected_review_status_is_rejected(self):
        self.lock["status"] = "released"
        with self.assertRaises(ValueError):
            verify_bundle(self.archive(self.members.items()), self.lock)

    def test_incomplete_pin_is_rejected(self):
        self.rows[0]["local_bytes"] = 1
        with self.assertRaises(ValueError):
            verify_bundle(self.archive(self.members.items()), self.lock)

    def test_symlink_member_is_rejected(self):
        result = BytesIO()
        with ZipFile(result, "w", compression=ZIP_STORED) as archive:
            for index, (name, raw) in enumerate(self.members.items()):
                info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = (0o120777 if index == 0 else 0o100644) << 16
                archive.writestr(info, raw)
        with self.assertRaises(ValueError):
            verify_bundle(result.getvalue(), self.lock)
