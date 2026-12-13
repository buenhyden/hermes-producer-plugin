"""Tests for A04-MEMORY-SESSIONS state fencing, purpose guard, TTL, and Antigravity envelope."""

from __future__ import annotations

import hashlib
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import memory_state_guard as guard  # noqa: E402


class MemoryStateGuardTests(unittest.TestCase):
    def test_generation_fencing_and_verify_only_token(self) -> None:
        now = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
        active = guard.StoreIdentity("hermes", 2, "active", "workspace-memory")
        guard.admit_write(
            active, writer_workspace_id="hermes", writer_generation=2, operation="write"
        )
        with self.assertRaises(guard.StoreGuardError) as stale:
            guard.admit_write(
                active,
                writer_workspace_id="hermes",
                writer_generation=1,
                operation="stop",
            )
        self.assertEqual("GENERATION_MISMATCH", stale.exception.code)

        verify_id = guard.StoreIdentity("hermes", 2, "verify_only", "session-capture")
        with self.assertRaises(guard.StoreGuardError):
            guard.admit_write(
                verify_id,
                writer_workspace_id="hermes",
                writer_generation=2,
                operation="capture",
                now=now,
            )
        token = guard.VerifyToken(
            workspace_id="hermes",
            generation=2,
            purpose="session-capture",
            allowed_ops=frozenset({"capture"}),
            expires_at=now + timedelta(minutes=5),
        )
        guard.admit_write(
            verify_id,
            writer_workspace_id="hermes",
            writer_generation=2,
            operation="capture",
            verify_token=token,
            now=now,
        )

    def test_foreign_db_and_hot_journal_rejected_without_mutating_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "foreign.sqlite3"
            conn = sqlite3.connect(db)
            conn.execute("CREATE TABLE store_meta(key TEXT PRIMARY KEY, value TEXT)")
            conn.execute("INSERT INTO store_meta VALUES('purpose', 'session-capture')")
            conn.execute("INSERT INTO store_meta VALUES('workspace_id', 'other-repo')")
            conn.commit()
            conn.close()
            journal = Path(str(db) + "-journal")
            journal.write_bytes(b"hot-journal-bytes")

            before_db = hashlib.sha256(db.read_bytes()).hexdigest()
            before_j = hashlib.sha256(journal.read_bytes()).hexdigest()

            with self.assertRaises(guard.StoreGuardError) as err:
                guard.inspect_sqlite_purpose(
                    db,
                    expected_purpose="workspace-memory",
                    expected_workspace_id="hermes",
                    registered_owner=False,
                )
            self.assertEqual("FOREIGN_HOT_JOURNAL", err.exception.code)
            self.assertEqual(before_db, hashlib.sha256(db.read_bytes()).hexdigest())
            self.assertEqual(before_j, hashlib.sha256(journal.read_bytes()).hexdigest())

            journal.unlink()
            with self.assertRaises(guard.StoreGuardError) as err2:
                guard.inspect_sqlite_purpose(
                    db,
                    expected_purpose="workspace-memory",
                    expected_workspace_id="hermes",
                    registered_owner=True,
                )
            self.assertEqual("PURPOSE_MISMATCH", err2.exception.code)

    def test_candidate_ttl_never_extended_by_pending_outbox(self) -> None:
        created = datetime(2026, 9, 1, 0, 0, tzinfo=timezone.utc)
        decided = created + timedelta(days=58)
        now_day89 = created + timedelta(days=89)  # decided 31 days ago
        self.assertTrue(
            guard.is_candidate_expired(
                created, now=now_day89, decided_at=decided, outbox_state="pending"
            )
        )
        now_day91 = created + timedelta(days=91)
        self.assertTrue(
            guard.is_candidate_expired(created, now=now_day91, outbox_state="pending")
        )
        early_source = created + timedelta(days=20)
        self.assertTrue(
            guard.is_candidate_expired(
                created,
                now=created + timedelta(days=21),
                source_expires_at=early_source,
                outbox_state="pending",
            )
        )
        self.assertFalse(
            guard.is_candidate_expired(
                created,
                now=created + timedelta(days=10),
                decided_at=created + timedelta(days=5),
                outbox_state="pending",
            )
        )

    def test_antigravity_envelope_maps_fields_and_rejects_legacy_gemini_and_wrong_root(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as td:
            other = Path(td) / "other"
            target = Path(td) / "target"
            other.mkdir()
            target.mkdir()

            env = guard.normalize_antigravity_event(
                {
                    "hookEventName": "PreToolUse",
                    "conversationId": "conv-123",
                    "workspacePaths": [str(other), str(target)],
                    "cwd": str(target),
                    "transcriptPath": str(target / "t.jsonl"),
                    "modelName": "gemini-2.5-pro",
                    "lastUserInput": "run checks",
                    "toolCall": {"id": "tc-1", "name": "run_command", "args": {}},
                },
                canonical_workspace_root=target,
                provider_surface="ide",
            )
            self.assertEqual("antigravity", env["provider"])
            self.assertEqual("ide", env["provider_surface"])
            self.assertEqual(str(target.resolve()), env["workspace_root"])
            self.assertIsNone(env["exit_code"])
            self.assertIsNone(env["parent_id"])

            with self.assertRaises(guard.StoreGuardError) as legacy:
                guard.normalize_antigravity_event(
                    {"hookEventName": "BeforeTool", "conversationId": "c1"},
                    canonical_workspace_root=target,
                )
            self.assertEqual("LEGACY_GEMINI_EVENT", legacy.exception.code)


if __name__ == "__main__":
    unittest.main()
