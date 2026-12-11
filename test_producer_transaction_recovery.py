import unittest

from producer_transaction_recovery import TreeEvidence, recovery_disposition


class RecoveryDisposition(unittest.TestCase):
    def setUp(self):
        self.original = TreeEvidence((1, 2, 3), "a" * 64, "b" * 64)
        self.candidate = TreeEvidence((1, 2, 4), "c" * 64, "d" * 64)

    def decide(self, target, backup, stage):
        return recovery_disposition(
            self.original, self.candidate, target, backup, stage
        )

    def test_original_with_staging_requires_no_rollback(self):
        self.assertEqual(
            self.decide(self.original, None, self.candidate), "original_present"
        )
        self.assertEqual(self.decide(self.original, None, None), "original_present")

    def test_missing_target_can_restore_only_the_verified_original(self):
        self.assertEqual(
            self.decide(None, self.original, self.candidate), "restore_original"
        )
        self.assertEqual(self.decide(None, self.original, None), "restore_original")

    def test_installed_candidate_and_backup_require_separate_rollback(self):
        self.assertEqual(
            self.decide(self.candidate, self.original, None), "candidate_installed"
        )

    def test_independent_target_or_modified_backup_is_conflict(self):
        changed_target = TreeEvidence((1, 2, 5), "c" * 64, "d" * 64)
        changed_backup = TreeEvidence(self.original.identity, "e" * 64, "b" * 64)
        changed_acl = TreeEvidence(self.original.identity, "a" * 64, "f" * 64)
        for backup in (self.original, changed_backup, changed_acl):
            self.assertEqual(self.decide(changed_target, backup, None), "conflict")
        self.assertEqual(self.decide(None, changed_backup, self.candidate), "conflict")
        self.assertEqual(self.decide(self.candidate, changed_acl, None), "conflict")

    def test_missing_or_duplicated_evidence_is_conflict(self):
        for observed in (
            (None, None, self.candidate),
            (self.original, self.original, self.candidate),
            (self.candidate, self.original, self.candidate),
        ):
            self.assertEqual(self.decide(*observed), "conflict")

    def test_invalid_expected_and_malformed_evidence_are_rejected(self):
        with self.assertRaises(ValueError):
            recovery_disposition(self.original, self.original, None, None, None)
        with self.assertRaises(ValueError):
            recovery_disposition(
                self.original, self.candidate, "unreadable", None, None
            )
        with self.assertRaises(ValueError):
            recovery_disposition(
                self.original,
                TreeEvidence((2, 2, 4), "c" * 64, "d" * 64),
                None,
                None,
                None,
            )
        for identity, tree, security in (
            ((1, 2, True), "a" * 64, "b" * 64),
            ((1, 2, 3), "X" * 64, "b" * 64),
            ((1, 2, 3), "a" * 64, "bad"),
        ):
            with (
                self.subTest(identity=identity, security=security),
                self.assertRaises(ValueError),
            ):
                TreeEvidence(identity, tree, security)
