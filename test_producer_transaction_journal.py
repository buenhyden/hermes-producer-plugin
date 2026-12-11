import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from producer_transaction_journal import (
    classify_journal,
    decode_journal,
    decode_prepared_journal,
    encode_journal,
    encode_prepared_journal,
    read_journal,
    write_journal,
)
from producer_transaction_recovery import TreeEvidence
from windows_producer_filesystem import CopyEvidence, VerifiedBackup


class TransactionJournalTests(unittest.TestCase):
    def setUp(self):
        self.original = TreeEvidence((1, 2, 3), "a" * 64, "b" * 64)
        self.candidate = TreeEvidence((1, 2, 4), "c" * 64, "d" * 64)
        self.stage = "producer-stage-" + "1" * 32
        self.backup = "producer-backup-" + "2" * 32
        self.lock_digest = "e" * 64

    def encoded(self):
        return encode_journal(
            self.original, self.candidate, self.stage, self.backup, self.lock_digest
        )

    def test_roundtrip_requires_an_independent_digest(self):
        raw = self.encoded()
        digest = hashlib.sha256(raw).hexdigest()
        result = decode_journal(raw, digest)
        self.assertEqual(result.original, self.original)
        self.assertEqual(result.candidate, self.candidate)
        self.assertEqual(result.stage, self.stage)
        self.assertEqual(result.backup, self.backup)
        self.assertEqual(result.lock_digest, self.lock_digest)
        self.assertEqual(
            classify_journal(result, None, self.original, self.candidate),
            "restore_original",
        )
        changed = TreeEvidence(
            self.original.identity, "f" * 64, self.original.security_digest
        )
        self.assertEqual(
            classify_journal(result, None, changed, self.candidate), "conflict"
        )
        with self.assertRaises(ValueError):
            decode_journal(raw + b" ", digest)

    def test_invalid_names_and_cross_volume_are_rejected(self):
        for stage in ("../stage", "producer-stage-" + "G" * 32, self.backup):
            with self.subTest(stage=stage), self.assertRaises(ValueError):
                encode_journal(
                    self.original, self.candidate, stage, self.backup, self.lock_digest
                )
        with self.assertRaises(ValueError):
            encode_journal(
                self.original,
                TreeEvidence((2, 2, 4), "c" * 64, "d" * 64),
                self.stage,
                self.backup,
                self.lock_digest,
            )

    def test_duplicate_keys_and_noncanonical_input_are_rejected(self):
        raw = self.encoded()
        altered = raw.replace(b'"schema":1', b'"schema":1,"schema":1')
        self.assertNotEqual(raw, altered)
        with self.assertRaises(ValueError):
            decode_journal(altered, hashlib.sha256(altered).hexdigest())
        spaced = raw + b"\n"
        with self.assertRaises(ValueError):
            decode_journal(spaced, hashlib.sha256(spaced).hexdigest())

    def test_invalid_digest_and_oversize_are_rejected(self):
        with self.assertRaises(ValueError):
            decode_journal(self.encoded(), "not-a-digest")
        with self.assertRaises(ValueError):
            decode_journal(b"x" * 16385, "a" * 64)

    def prepared(self, *, verified=None, backup_parent=r"D:\backups"):
        verified = verified or VerifiedBackup(
            self.original,
            TreeEvidence((2, 3, 4), "1" * 64, "2" * 64),
            CopyEvidence("3" * 64, "4" * 64, True),
        )
        return encode_prepared_journal(
            self.original,
            self.candidate,
            self.stage,
            self.backup,
            self.lock_digest,
            r"C:\hermes\plugins",
            backup_parent,
            "producer-copy-" + "3" * 32,
            verified,
            CopyEvidence("5" * 64, "6" * 64, True),
            (("", ("file.py",)),),
        )

    def test_prepared_journal_binds_backup_and_layout_to_confirmation(self):
        raw = self.prepared()
        result = decode_prepared_journal(raw, hashlib.sha256(raw).hexdigest())
        self.assertEqual(result.verified_backup.original, self.original)
        self.assertEqual(result.verified_backup.backup.identity, (2, 3, 4))
        self.assertEqual(result.layout, (("", ("file.py",)),))
        self.assertTrue(result.candidate_copy.sacl_verified)
        self.assertEqual(
            classify_journal(
                result,
                None,
                self.original,
                self.candidate,
                external_verified=result.verified_backup,
            ),
            "restore_original",
        )
        changed_backup = TreeEvidence(self.original.identity, "f" * 64, "b" * 64)
        self.assertEqual(
            classify_journal(
                result,
                None,
                changed_backup,
                self.candidate,
                external_verified=result.verified_backup,
            ),
            "conflict",
        )
        self.assertEqual(
            classify_journal(result, None, self.original, self.candidate), "conflict"
        )
        changed_external = VerifiedBackup(
            self.original,
            TreeEvidence((2, 3, 4), "f" * 64, "2" * 64),
            result.verified_backup.copy,
        )
        self.assertEqual(
            classify_journal(
                result,
                None,
                self.original,
                self.candidate,
                external_verified=changed_external,
            ),
            "conflict",
        )
        with self.assertRaises(ValueError):
            decode_prepared_journal(
                raw.replace(b"file.py", b"evil.py"), hashlib.sha256(raw).hexdigest()
            )

    def test_prepared_journal_rejects_incomplete_or_wrong_backup(self):
        invalid = VerifiedBackup(
            self.original,
            TreeEvidence((2, 3, 4), "1" * 64, "2" * 64),
            CopyEvidence("3" * 64, "4" * 64, False),
        )
        with self.assertRaises(ValueError):
            self.prepared(verified=invalid)
        with self.assertRaises(ValueError):
            self.prepared(backup_parent=r"C:\hermes\plugins\research-report\inside")
        raw = self.prepared()
        tampered = raw.replace(b'"sacl_verified":true', b'"sacl_verified":false')
        self.assertNotEqual(raw, tampered)
        with self.assertRaises(ValueError):
            decode_prepared_journal(tampered, hashlib.sha256(tampered).hexdigest())
        for schema in (2, 3):
            with self.subTest(schema=schema), self.assertRaises(ValueError):
                legacy = raw.replace(b'"schema":4', f'"schema":{schema}'.encode())
                self.assertNotEqual(raw, legacy)
                decode_prepared_journal(legacy, hashlib.sha256(legacy).hexdigest())

    @unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
    def test_prepared_journal_persists_and_requires_confirmation(self):
        from windows_producer_filesystem import identify_sibling_directory

        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)
            (parent / "journal").mkdir()
            identity = identify_sibling_directory(parent, "journal")
            payload = self.prepared()
            digest = hashlib.sha256(payload).hexdigest()
            write_journal(parent, "journal", identity, payload, digest)
            loaded = read_journal(parent, "journal", identity, digest, self.lock_digest)
            self.assertEqual(loaded.verified_backup.backup.identity, (2, 3, 4))
            with self.assertRaises(ValueError):
                read_journal(parent, "journal", identity, "0" * 64, self.lock_digest)

    @unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
    def test_journal_is_exclusive_and_verified_against_external_digest(self):
        from windows_producer_filesystem import identify_sibling_directory

        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)
            (parent / "journal").mkdir()
            identity = identify_sibling_directory(parent, "journal")
            payload = self.encoded()
            digest = hashlib.sha256(payload).hexdigest()
            write_journal(parent, "journal", identity, payload, digest)
            self.assertEqual((parent / "journal" / "intent.json").read_bytes(), payload)
            with self.assertRaises(OSError):
                write_journal(parent, "journal", identity, payload, digest)
            self.assertEqual((parent / "journal" / "intent.json").read_bytes(), payload)

    @unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
    def test_journal_refuses_wrong_digest_or_replaced_directory(self):
        from windows_producer_filesystem import identify_sibling_directory

        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)
            (parent / "journal").mkdir()
            identity = identify_sibling_directory(parent, "journal")
            payload = self.encoded()
            with self.assertRaises(ValueError):
                write_journal(parent, "journal", identity, payload, "0" * 64)
            (parent / "journal").rename(parent / "old")
            (parent / "journal").mkdir()
            with self.assertRaises(OSError):
                write_journal(
                    parent,
                    "journal",
                    identity,
                    payload,
                    hashlib.sha256(payload).hexdigest(),
                )
            self.assertFalse((parent / "journal" / "intent.json").exists())

    @unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
    def test_flush_failure_retains_record_and_refuses_retry(self):
        import windows_producer_filesystem as fs

        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)
            (parent / "journal").mkdir()
            identity = fs.identify_sibling_directory(parent, "journal")
            payload = self.encoded()
            digest = hashlib.sha256(payload).hexdigest()
            with patch.object(fs.win._kernel, "FlushFileBuffers", return_value=0):
                with self.assertRaises(OSError):
                    write_journal(parent, "journal", identity, payload, digest)
            self.assertTrue((parent / "journal" / "intent.json").exists())
            with self.assertRaises(OSError):
                write_journal(parent, "journal", identity, payload, digest)

    @unittest.skipUnless(os.name == "nt", "requires native Windows NTFS")
    def test_read_requires_trusted_directory_and_independent_digest(self):
        from windows_producer_filesystem import identify_sibling_directory

        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)
            (parent / "journal").mkdir()
            identity = identify_sibling_directory(parent, "journal")
            payload = self.encoded()
            digest = hashlib.sha256(payload).hexdigest()
            write_journal(parent, "journal", identity, payload, digest)
            result = read_journal(parent, "journal", identity, digest, self.lock_digest)
            self.assertEqual(result.original, self.original)
            with self.assertRaises(ValueError):
                read_journal(parent, "journal", identity, "0" * 64, self.lock_digest)
            with self.assertRaisesRegex(ValueError, "journal_lock_mismatch"):
                read_journal(parent, "journal", identity, digest, "0" * 64)
            (parent / "journal" / "intent.json").write_bytes(payload + b" ")
            with self.assertRaises(ValueError):
                read_journal(parent, "journal", identity, digest, self.lock_digest)
            (parent / "journal").rename(parent / "old")
            (parent / "journal").mkdir()
            (parent / "journal" / "intent.json").write_bytes(payload)
            with self.assertRaises(OSError):
                read_journal(parent, "journal", identity, digest, self.lock_digest)
