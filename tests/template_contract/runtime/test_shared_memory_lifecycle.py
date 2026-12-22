"""Scoped retry, erasure and retrieval contracts on disposable SQLite stores."""

from __future__ import annotations

import shutil
import sqlite3
import json
import os
from unittest import mock
from pathlib import Path

from tests.template_contract.runtime.test_shared_memory_baseline import (
    StoreCase,
    TASK_REF,
    ms,
)
from tests.template_contract.runtime.test_shared_memory_store import SHORT
from tests.template_contract.runtime.test_session_analysis import sc

SOURCE_TREES = ()


class MemoryLifecycleTests(StoreCase):
    def test_primary_erase_sql_failure_restores_good_backup_and_main_store(self):
        self.put("victim")
        backup = Path(ms.backup(self.root)["backup"])
        before_main = ms.store_path(self.root).read_bytes()
        before_backup = backup.read_bytes()
        original_connect = ms._connect
        denied = []

        def deny_real_primary_delete(*args, **kwargs):
            connection = original_connect(*args, **kwargs)

            def authorize(action, table, second, database, trigger):
                if action == sqlite3.SQLITE_DELETE and table == "revision":
                    denied.append(table)
                    return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK

            connection.set_authorizer(authorize)
            return connection

        with mock.patch.object(ms, "_connect", side_effect=deny_real_primary_delete):
            with self.assertRaises(ms.StoreError):
                ms.erase(self.root, "victim", expected_revision=1, apply=True)
        self.assertIn("revision", denied)
        self.assertTrue(before_main == ms.store_path(self.root).read_bytes())
        self.assertTrue(before_backup == backup.read_bytes())
        self.assertEqual(0o600, backup.stat().st_mode & 0o777)
        self.assertEqual(1, len(self.history("victim")))

    def test_unsafe_backup_entries_block_erasure_before_tombstone(self):
        self.put("victim")
        for kind in ("symlink", "directory", "hardlink"):
            with self.subTest(kind=kind):
                backup = Path(ms.backup(self.root)["backup"])
                foreign = self.root.parent / f"foreign-{kind}.sqlite3"
                shutil.copyfile(backup, foreign)
                before_foreign = foreign.read_bytes()
                before_main = ms.store_path(self.root).read_bytes()
                backup.unlink()
                if kind == "symlink":
                    backup.symlink_to(foreign)
                elif kind == "directory":
                    backup.mkdir()
                else:
                    os.link(foreign, backup)
                try:
                    with self.assertRaises(ms.StoreError):
                        ms.erase(self.root, "victim", expected_revision=1, apply=True)
                    self.assertTrue(
                        before_main == ms.store_path(self.root).read_bytes()
                    )
                    self.assertTrue(before_foreign == foreign.read_bytes())
                    with sqlite3.connect(ms.store_path(self.root)) as db:
                        self.assertIsNone(
                            db.execute(
                                "SELECT memory_id FROM tombstone WHERE memory_id='victim'"
                            ).fetchone()
                        )
                finally:
                    backup.rmdir() if kind == "directory" else backup.unlink()

    def test_interrupted_erase_fences_an_existing_unsanitized_backup(self):
        self.put("kept")
        owner = ms.lifecycle.owner_module("session-analysis.py")
        original_open = ms._open

        class VacuumFailure:
            def __init__(self, connection):
                self.connection = connection

            def __getattr__(self, name):
                return getattr(self.connection, name)

            def execute(self, sql, *arguments):
                if sql == "VACUUM":
                    raise sqlite3.DatabaseError("synthetic vacuum failure")
                return self.connection.execute(sql, *arguments)

        def open_with_vacuum_failure(cwd):
            connection, workspace_id = original_open(cwd)
            return VacuumFailure(connection), workspace_id

        failures = {
            "cancel": mock.patch.object(
                owner,
                "cancel_memory_promotions",
                side_effect=RuntimeError("synthetic analysis cancellation failure"),
            ),
            "vacuum": mock.patch.object(
                ms, "_open", side_effect=open_with_vacuum_failure
            ),
            "backup": mock.patch.object(
                ms,
                "_backup_without_lock",
                side_effect=sqlite3.DatabaseError("synthetic fixed-backup failure"),
            ),
        }
        for boundary, failure in failures.items():
            memory_id = f"victim-{boundary}"
            self.put(memory_id, idempotency_key=f"old-{boundary}")
            backup = Path(ms.backup(self.root)["backup"])
            with sqlite3.connect(backup) as db:
                envelope = db.execute(
                    "SELECT envelope FROM revision WHERE memory_id=?", (memory_id,)
                ).fetchone()[0]
            self.assertEqual(
                self.history(memory_id)[0]["body"], json.loads(envelope)["body"]
            )
            with failure:
                with self.assertRaises(ms.StoreError) as pending:
                    ms.erase(self.root, memory_id, expected_revision=1, apply=True)
            self.assertEqual("MEMORY_ERASE_PENDING", pending.exception.code)
            self.assertEqual([], self.history(memory_id))
            connection = None
            readable = False
            try:
                connection = sqlite3.connect(backup.as_uri() + "?mode=ro", uri=True)
                connection.execute("SELECT count(*) FROM revision").fetchone()
                readable = True
            except (sqlite3.Error, OSError):
                pass
            finally:
                if connection is not None:
                    connection.close()
            with self.subTest(boundary=boundary):
                self.assertFalse(readable, "unsanitized fixed backup remained readable")
            with self.assertRaises(ms.StoreError) as blocked:
                self.put(memory_id, idempotency_key=f"old-{boundary}")
            self.assertEqual("MEMORY_ERASED", blocked.exception.code)
            self.assertFalse(
                ms.erase(self.root, memory_id, expected_revision=1, apply=True)[
                    "cleanup_pending"
                ]
            )
            with sqlite3.connect(backup) as db:
                self.assertEqual(
                    0,
                    db.execute(
                        "SELECT count(*) FROM revision WHERE memory_id=?", (memory_id,)
                    ).fetchone()[0],
                )
                self.assertEqual(
                    "ok", db.execute("PRAGMA integrity_check").fetchone()[0]
                )

    def test_schema_two_migration_preserves_bodies_and_rolls_back_failure(self):
        self.put("legacy", idempotency_key="legacy-key")
        path = ms.store_path(self.root)
        with sqlite3.connect(path) as db:
            db.execute("DROP TABLE request_log")
            db.execute("DROP TABLE tombstone")
            db.execute("UPDATE meta SET value='2' WHERE key='schema_version'")
        before = path.read_bytes()
        history = self.history("legacy")
        dry = ms.migrate(self.root, to_schema=3)
        self.assertFalse(dry["applied"])
        self.assertEqual(2, dry["from_schema"])
        self.assertEqual(before, path.read_bytes())
        with mock.patch.object(
            ms.lifecycle,
            "record_result",
            side_effect=sqlite3.DatabaseError("synthetic retry-log migration failure"),
        ) as interrupted:
            with self.assertRaises(ms.StoreError):
                ms.migrate(self.root, to_schema=3, apply=True)
        interrupted.assert_called_once()
        self.assertEqual(before, path.read_bytes())
        self.assertEqual(history, self.history("legacy"))
        with sqlite3.connect(path) as db:
            self.assertEqual(
                "2",
                db.execute(
                    "SELECT value FROM meta WHERE key='schema_version'"
                ).fetchone()[0],
            )
        migrated = ms.migrate(self.root, to_schema=3, apply=True)
        self.assertTrue(migrated["applied"])
        self.assertTrue(Path(migrated["backup"]).is_file())
        self.assertEqual(history, self.history("legacy"))
        self.assertTrue(self.put("legacy", idempotency_key="legacy-key")["replayed"])
        self.assertEqual([1], [item["revision"] for item in self.history("legacy")])

    def test_erasure_cleanup_failure_keeps_tombstone_and_can_resume(self):
        self.put("victim", idempotency_key="old-key")
        self.put("kept")
        with mock.patch.object(
            ms,
            "_backup_without_lock",
            side_effect=sqlite3.DatabaseError("synthetic fixed-backup failure"),
        ):
            with self.assertRaises(ms.StoreError) as pending:
                ms.erase(self.root, "victim", expected_revision=1, apply=True)
        self.assertEqual("MEMORY_ERASE_PENDING", pending.exception.code)
        self.assertTrue(pending.exception.data["cleanup_pending"])
        self.assertEqual([], self.history("victim"))
        for key in ("old-key", "new-key"):
            with self.subTest(key=key):
                with self.assertRaises(ms.StoreError) as erased:
                    self.put("victim", idempotency_key=key)
                self.assertEqual("MEMORY_ERASED", erased.exception.code)
        resumed = ms.erase(self.root, "victim", expected_revision=1, apply=True)
        self.assertFalse(resumed["cleanup_pending"])
        self.assertEqual(
            ["kept"],
            [
                item["memory_id"]
                for item in ms.read(self.root, task_ref=TASK_REF)["memories"]
            ],
        )

    def test_erase_refuses_a_symlinked_store_directory(self):
        self.put("victim")
        store = ms.store_path(self.root).parent
        foreign = self.root.parent / "foreign-store"
        before = ms.store_path(self.root).read_bytes()
        store.rename(foreign)
        store.symlink_to(foreign, target_is_directory=True)
        entries = sorted(path.name for path in foreign.iterdir())
        code = None
        try:
            ms.erase(self.root, "victim", expected_revision=1, apply=True)
        except ms.StoreError as error:
            code = error.code
        finally:
            self.assertEqual(entries, sorted(path.name for path in foreign.iterdir()))
            store.unlink()
            foreign.rename(store)
        self.assertIsNotNone(code)
        self.assertNotEqual("MEMORY_ERASE_PENDING", code)
        self.assertTrue(before == ms.store_path(self.root).read_bytes())
        self.assertEqual(1, len(self.history("victim")))
        self.assertFalse(
            ms.erase(self.root, "victim", expected_revision=1, apply=True)[
                "cleanup_pending"
            ]
        )

    def test_capture_expiry_marker_differs_from_unavailable_null_content(self):
        sc.hook(
            "claude",
            json.dumps(
                {
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "memory-fixture",
                    "turn_id": "one",
                    "prompt": "Reviewed public source fact",
                }
            ).encode(),
            self.root,
        )
        sc.collect(self.root)
        event = sc.show(self.root, "claude", "memory-fixture")["records"][0]
        event_id = event["event_id"]
        snapshot = sc.source_snapshot(self.root, event_id)
        self.assertIsNotNone(snapshot)
        refs = ms.capture_source_refs(self.root, ["source.md"]) + [snapshot]
        self.put("captured", source_refs=refs)
        path = self.root / sc.CAPTURE_DIR / sc.DB_NAME
        with sqlite3.connect(path) as db:
            db.execute("UPDATE event SET text=NULL WHERE event_id=?", (event_id,))
        self.assertIsNone(sc.source_snapshot(self.root, event_id))
        self.assertIn(
            {
                "memory_id": "captured",
                "reason": "source-unavailable",
                "source_status": "unavailable",
            },
            ms.read(self.root, task_ref=TASK_REF)["excluded"],
        )
        with sqlite3.connect(path) as db:
            db.execute(
                "UPDATE event SET detail=? WHERE event_id=?",
                (json.dumps({"content_state": "content_expired"}), event_id),
            )
        self.assertEqual(
            "content_expired", sc.source_snapshot(self.root, event_id)["source_status"]
        )
        self.assertIn(
            {
                "memory_id": "captured",
                "reason": "source-content-expired",
                "source_status": "content_expired",
            },
            ms.read(self.root, task_ref=TASK_REF)["excluded"],
        )
        self.assertEqual(
            "content_expired", self.history("captured")[0]["source_status"]
        )

    def test_frozen_committed_retry_survives_source_change_but_new_write_does_not(self):
        refs = ms.capture_source_refs(self.root, ["source.md"])
        first = self.put("frozen", idempotency_key="frozen-key", source_refs=refs)
        (self.root / "source.md").write_text("changed\n", encoding="utf-8")
        replay = self.put("frozen", idempotency_key="frozen-key", source_refs=refs)
        self.assertTrue(replay["replayed"])
        self.assertEqual(first["revision"], replay["revision"])
        for arguments in (
            {"memory_id": "frozen", "idempotency_key": "frozen-key"},
            {"memory_id": "new", "idempotency_key": "new-key", "source_refs": refs},
        ):
            with self.subTest(arguments=arguments):
                with self.assertRaises(ms.StoreError) as raised:
                    self.put(**arguments)
                self.assertEqual("MEMORY_SCHEMA", raised.exception.code)
        self.assertEqual([1], [item["revision"] for item in self.history("frozen")])
        self.assertEqual([], self.history("new"))

    def test_current_evidence_requires_task_context_but_explicit_history_does_not(self):
        self.put("current")
        self.assertEqual(1, len(ms.read(self.root, task_ref=TASK_REF)["memories"]))
        before = ms.store_path(self.root).read_bytes()
        for task_ref in (None, "", "  ", True, "x" * 5000):
            for operation in (
                lambda: ms.read(self.root, task_ref=task_ref),
                lambda: ms.query(self.root, "retries", task_ref=task_ref),
            ):
                with (
                    self.subTest(task_ref=task_ref, operation=operation),
                    self.assertRaises(ms.StoreError),
                ):
                    operation()
        self.assertEqual(before, ms.store_path(self.root).read_bytes())
        self.assertEqual(1, len(ms.read(self.root, history=True)["memories"]))

    def test_task_context_filters_short_term_evidence_and_keeps_shared_knowledge(self):
        self.put("own", tier="short-term", body={**SHORT, "context": "needle own"})
        self.put(
            "other",
            tier="short-term",
            body={**SHORT, "task_ref": "SPEC-0002-TSK-0001", "context": "needle other"},
        )
        self.put(
            "shared", body={"claim": "needle shared", "reason": "Synthetic shared fact"}
        )
        current = ms.read(self.root, task_ref=TASK_REF)
        self.assertEqual(
            {"own", "shared"}, {item["memory_id"] for item in current["memories"]}
        )
        self.assertIn(
            {"memory_id": "other", "reason": "other-task", "source_status": "current"},
            current["excluded"],
        )
        results = ms.query(self.root, "needle", task_ref=TASK_REF)
        self.assertEqual(
            {"own", "shared"}, {item["memory_id"] for item in results["results"]}
        )
        self.assertIn(
            {"memory_id": "other", "reason": "other-task", "source_status": "current"},
            results["excluded"],
        )
        self.assertEqual(3, len(ms.read(self.root, history=True)["memories"]))

    def test_erase_reconciles_index_fixed_backup_and_old_or_new_retry_keys(self):
        self.put("erased", idempotency_key="old-key")
        self.put("kept")
        with self.assertRaises(ms.StoreError):
            self.put(
                "erased", body={"claim": "conflicting body", "reason": "Synthetic"}
            )
        backup = Path(ms.backup(self.root)["backup"])
        before = ms.store_path(self.root).read_bytes()
        self.assertFalse(ms.erase(self.root, "erased", expected_revision=1)["applied"])
        self.assertEqual(before, ms.store_path(self.root).read_bytes())
        for invalid_apply in ("yes", 1):
            with self.subTest(invalid_apply=invalid_apply):
                with self.assertRaises(ms.StoreError) as invalid:
                    ms.erase(
                        self.root, "erased", expected_revision=1, apply=invalid_apply
                    )
                self.assertEqual("MEMORY_SCHEMA", invalid.exception.code)
                self.assertEqual(before, ms.store_path(self.root).read_bytes())
        with self.assertRaises(ms.StoreError) as stale:
            ms.erase(self.root, "erased", expected_revision=0, apply=True)
        self.assertEqual("MEMORY_CONFLICT", stale.exception.code)
        result = ms.erase(self.root, "erased", expected_revision=1, apply=True)
        self.assertTrue(result["applied"])
        self.assertFalse(result["cleanup_pending"])
        erased = ms.read(self.root, "erased", history=True)
        self.assertEqual([], erased["memories"])
        self.assertEqual([], erased["conflicts"])
        ms.reindex(self.root, apply=True)
        ms.rebaseline(self.root, "temporary-baseline", apply=True)
        ms.rebaseline(self.root, "initial", apply=True)
        self.assertEqual(
            ["kept"],
            [
                item["memory_id"]
                for item in ms.query(self.root, "retries", task_ref=TASK_REF)["results"]
            ],
        )
        for key in ("old-key", "new-key"):
            with self.subTest(key=key):
                with self.assertRaises(ms.StoreError) as raised:
                    self.put("erased", idempotency_key=key)
                self.assertEqual("MEMORY_ERASED", raised.exception.code)
        with sqlite3.connect(backup) as db:
            self.assertEqual(
                0,
                db.execute(
                    "SELECT count(*) FROM revision WHERE memory_id='erased'"
                ).fetchone()[0],
            )
            self.assertEqual(
                0,
                db.execute(
                    "SELECT count(*) FROM conflict WHERE memory_id='erased'"
                ).fetchone()[0],
            )
        shutil.copyfile(backup, ms.store_path(self.root))
        with self.assertRaises(ms.StoreError) as restored:
            self.put("erased", idempotency_key="retry-after-fixed-backup")
        self.assertEqual("MEMORY_ERASED", restored.exception.code)
        self.assertEqual(
            ["kept"],
            [
                item["memory_id"]
                for item in ms.read(self.root, task_ref=TASK_REF)["memories"]
            ],
        )
