"""Contract tests for the shared memory store.

Every case runs on a throwaway Git repository and its own database, never on
the real store. The store must keep every body and revision, keep reuse
eligibility apart from retention, and fail a write without changing what is
already stored.
"""

from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import warnings
from pathlib import Path
from unittest import mock

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
_SPEC = importlib.util.spec_from_file_location(
    "memory_store", ROOT / "scripts/harness/memory-store.py"
)
assert _SPEC is not None and _SPEC.loader is not None
ms = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = ms
_SPEC.loader.exec_module(ms)

SHORT = {"task_ref": "SPEC-0001-TSK-0001", "context": "why the retry was dropped"}


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        env={
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.invalid",
            "HOME": str(cwd),
            "PATH": "/usr/bin:/bin",
        },
    )


class SharedMemoryStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        # Python 3.14 turns the store's binding warnings into errors.
        self.enterContext(warnings.catch_warnings())
        warnings.simplefilter("error", DeprecationWarning)
        self._temp = tempfile.TemporaryDirectory()
        self.root = Path(self._temp.name) / "main"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        (self.root / "source.md").write_text("v1\n", encoding="utf-8")
        git(self.root, "add", "source.md")
        git(self.root, "commit", "-q", "-m", "init")
        ms.init_store(self.root, "ws-test")

    def tearDown(self) -> None:
        self._temp.cleanup()

    def put(self, revision: int = 0, **overrides: object) -> dict:
        fields: dict = {
            "memory_id": "m1",
            "tier": "short-term",
            "owner": "Platform Engineer",
            "body": SHORT,
            "sources": ["source.md"],
            "expected_revision": revision,
        }
        fields.update(overrides)
        return ms.put(self.root, **fields)

    def revisions(self) -> int:
        with sqlite3.connect(ms.store_path(self.root)) as db:
            return db.execute("SELECT count(*) FROM revision").fetchone()[0]

    def test_linked_worktree_reaches_the_same_store(self) -> None:
        self.put(eligibility="current")
        linked = Path(self._temp.name) / "linked"
        git(self.root, "worktree", "add", "-q", str(linked))
        self.assertEqual(ms.store_path(self.root), ms.store_path(linked))
        got = ms.read(linked, memory_id="m1", task_ref=SHORT["task_ref"])
        self.assertEqual("ws-test", got["workspace_id"])
        self.assertEqual(SHORT, got["memories"][0]["body"])
        self.assertFalse((linked / ".workspace-memory").exists())

    def test_revision_keeps_every_body_and_eligibility_is_not_retention(
        self,
    ) -> None:
        self.put(eligibility="current")
        self.put(1, body={**SHORT, "context": "second"}, eligibility="current")
        self.put(2, eligibility="withdrawn")
        self.assertEqual(
            [],
            ms.read(self.root, memory_id="m1", task_ref=SHORT["task_ref"])["memories"],
        )
        history = ms.read(
            self.root, memory_id="m1", history=True, task_ref=SHORT["task_ref"]
        )
        self.assertTrue(history["history"])
        self.assertEqual([1, 2, 3], [m["revision"] for m in history["memories"]])
        self.assertEqual("second", history["memories"][1]["body"]["context"])

    def test_source_change_drops_default_read_and_keeps_history(self) -> None:
        self.put(eligibility="current")
        (self.root / "source.md").write_text("v2\n", encoding="utf-8")
        got = ms.read(self.root, memory_id="m1", task_ref=SHORT["task_ref"])
        self.assertEqual([], got["memories"])
        self.assertEqual("source-changed", got["excluded"][0]["reason"])
        self.assertEqual(
            1,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
            ),
        )

    def test_history_reports_each_revision_source_status(self) -> None:
        self.put(eligibility="current")

        def status() -> list[str]:
            history = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
                "memories"
            ]
            return [m["source_status"] for m in history]

        self.assertEqual(["current"], status())
        (self.root / "source.md").write_text("v2\n", encoding="utf-8")
        self.assertEqual(["changed"], status())
        (self.root / "source.md").unlink()
        self.assertEqual(["unavailable"], status())

    def test_new_provenance_and_legacy_envelope_remain_readable(self) -> None:
        self.put(eligibility="current", idempotency_key="legacy-compatible")
        with sqlite3.connect(ms.store_path(self.root)) as db:
            envelope = json.loads(
                db.execute("SELECT envelope FROM revision").fetchone()[0]
            )
            self.assertEqual(2, envelope["schema_version"])
            self.assertEqual("repo-file", envelope["source_refs"][0]["kind"])
            self.assertEqual("sha256", envelope["source_refs"][0]["hash_algorithm"])
            self.assertEqual(
                envelope["source_refs"][0]["sha256"],
                envelope["source_refs"][0]["version"],
            )
            envelope["schema_version"] = 1
            envelope.pop("task_context")
            envelope.pop("reuse_condition")
            envelope["source_refs"] = [
                {"path": ref["path"], "sha256": ref["sha256"]}
                for ref in envelope["source_refs"]
            ]
            db.execute("UPDATE revision SET envelope = ?", (json.dumps(envelope),))
        self.assertTrue(ms.read(self.root, task_ref=SHORT["task_ref"])["memories"])
        self.assertEqual(
            1,
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"][0][
                "schema_version"
            ],
        )
        self.assertTrue(
            self.put(eligibility="current", idempotency_key="legacy-compatible")[
                "replayed"
            ]
        )

    def test_stale_revision_stores_a_conflict_without_overwriting(self) -> None:
        self.put(eligibility="current")
        self.put(1, body={**SHORT, "context": "winner"}, eligibility="current")
        with self.assertRaises(ms.StoreError) as raised:
            self.put(1, body={**SHORT, "context": "late"})
        self.assertEqual("MEMORY_CONFLICT", raised.exception.code)
        self.assertTrue(raised.exception.data["stored"])
        self.assertEqual(2, raised.exception.data["current_revision"])
        self.assertEqual(
            [],
            ms.read(self.root, memory_id="m1", task_ref=SHORT["task_ref"])["memories"],
        )
        current = ms.read(self.root, memory_id="m1", history=True)["memories"][-1]
        self.assertEqual("winner", current["body"]["context"])
        conflicts = ms.read(
            self.root, memory_id="m1", history=True, task_ref=SHORT["task_ref"]
        )["conflicts"]
        self.assertEqual("current", conflicts[0]["source_status"])
        self.assertEqual("late", conflicts[0]["body"]["context"])

    def test_over_quota_rejects_only_the_new_write(self) -> None:
        self.put(eligibility="current")
        before = self.revisions()
        with mock.patch.dict(ms.TIER_QUOTA, {"short-term": 1}):
            with self.assertRaises(ms.StoreError) as raised:
                self.put(1, body={**SHORT, "context": "more"})
            self.assertEqual("MEMORY_CAPACITY_EXCEEDED", raised.exception.code)
            with self.assertRaises(ms.StoreError) as conflict:
                self.put(0, body={**SHORT, "context": "late"})
            self.assertEqual("MEMORY_CONFLICT", conflict.exception.code)
            self.assertFalse(conflict.exception.data["stored"])
        self.assertEqual(before, self.revisions())
        self.assertEqual(
            SHORT, ms.read(self.root, task_ref=SHORT["task_ref"])["memories"][0]["body"]
        )

    def test_payload_limit_tier_change_and_status_copy_are_rejected(self) -> None:
        cases = {
            "MEMORY_PAYLOAD_TOO_LARGE": {"body": {**SHORT, "context": "x" * 300_000}},
            "MEMORY_SCHEMA": {"body": {**SHORT, "status": "completed"}},
        }
        for code, override in cases.items():
            with self.subTest(code=code), self.assertRaises(ms.StoreError) as raised:
                self.put(**override)
            self.assertEqual(code, raised.exception.code)
        self.put()
        with self.assertRaises(ms.StoreError) as raised:
            self.put(
                1,
                tier="long-term",
                body={"claim": "c", "reason": "r"},
            )
        self.assertEqual("MEMORY_SCHEMA", raised.exception.code)

    def test_idempotent_retry_writes_once(self) -> None:
        first = self.put(idempotency_key="k1")
        again = self.put(idempotency_key="k1")
        self.assertEqual(first["revision"], again["revision"])
        self.assertEqual(1, self.revisions())

    def test_idempotency_key_binds_the_whole_request(self) -> None:
        self.put(idempotency_key="k1")
        for changes in (
            {"memory_id": "other"},
            {"expected_revision": 1},
            {"owner": "other"},
            {"body": {**SHORT, "context": "different"}},
            {"eligibility": "current"},
            {"sensitivity": "public"},
            {"sources": []},
        ):
            with self.subTest(changes=changes):
                with self.assertRaises(ms.StoreError) as raised:
                    self.put(idempotency_key="k1", **changes)
                self.assertEqual("MEMORY_SCHEMA", raised.exception.code)
        self.assertEqual(1, self.revisions())

    def test_idempotent_retry_distinguishes_json_boolean_from_integer(self) -> None:
        self.put(
            body={**SHORT, "details": {"enabled": True}}, idempotency_key="typed-key"
        )
        with self.assertRaises(ms.StoreError) as raised:
            self.put(
                body={**SHORT, "details": {"enabled": 1}}, idempotency_key="typed-key"
            )
        self.assertEqual("MEMORY_SCHEMA", raised.exception.code)
        history = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
            "memories"
        ]
        self.assertEqual(1, len(history))
        self.assertIs(type(history[0]["body"]["details"]["enabled"]), bool)

    def test_nonfinite_nested_json_is_rejected_without_committing(self) -> None:
        for index, value in enumerate((float("nan"), float("inf"), -float("inf"))):
            with self.subTest(value=value):
                with self.assertRaises(ms.StoreError) as raised:
                    self.put(
                        memory_id=f"invalid-{index}",
                        body={**SHORT, "details": {"values": [value]}},
                    )
                self.assertEqual("MEMORY_SCHEMA", raised.exception.code)
        self.assertEqual(0, self.revisions())

    def test_default_source_exclusions_distinguish_changed_and_unavailable(
        self,
    ) -> None:
        self.put(eligibility="current")
        source = self.root / "source.md"
        source.write_text("changed\n", encoding="utf-8")
        self.assertEqual(
            [
                {
                    "memory_id": "m1",
                    "reason": "source-changed",
                    "source_status": "changed",
                }
            ],
            ms.read(self.root, task_ref=SHORT["task_ref"])["excluded"],
        )
        source.unlink()
        self.assertEqual(
            [
                {
                    "memory_id": "m1",
                    "reason": "source-unavailable",
                    "source_status": "unavailable",
                }
            ],
            ms.read(self.root, task_ref=SHORT["task_ref"])["excluded"],
        )
        self.assertEqual(
            "unavailable",
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"][0][
                "source_status"
            ],
        )

    def test_conflict_key_rejects_a_changed_retry(self) -> None:
        self.put()
        with self.assertRaises(ms.StoreError):
            self.put(0, idempotency_key="k2")
        with self.assertRaises(ms.StoreError) as raised:
            self.put(0, idempotency_key="k2", owner="other")
        self.assertEqual("MEMORY_SCHEMA", raised.exception.code)
        self.assertEqual(
            1,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
                    "conflicts"
                ]
            ),
        )

    def test_source_must_be_confined_regular_file_on_put_and_read(self) -> None:
        outside = Path(self._temp.name) / "private.md"
        outside.write_text("private", encoding="utf-8")
        (self.root / "link.md").symlink_to(outside)
        (self.root / "linked-dir").symlink_to(outside.parent, target_is_directory=True)
        for source in (
            str(outside),
            "../private.md",
            "link.md",
            "linked-dir/private.md",
            ".git/config",
            "source.md/..",
            "./source.md",
            ".",
        ):
            with self.subTest(source=source), self.assertRaises(ms.StoreError):
                self.put(sources=[source])
        self.put(eligibility="current")
        with sqlite3.connect(ms.store_path(self.root)) as db:
            envelope = json.loads(
                db.execute("SELECT envelope FROM revision").fetchone()[0]
            )
            envelope["source_refs"] = [
                {"path": "../private.md", "sha256": ms._digest(self.root, "source.md")}
            ]
            db.execute("UPDATE revision SET envelope = ?", (json.dumps(envelope),))
        self.assertEqual(
            "source-unavailable",
            ms.read(self.root, task_ref=SHORT["task_ref"])["excluded"][0]["reason"],
        )
        self.assertEqual(
            "unavailable",
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"][0][
                "source_status"
            ],
        )
        with sqlite3.connect(ms.store_path(self.root)) as db:
            envelope["source_refs"] = [{"path": {"unexpected": "shape"}, "sha256": "x"}]
            db.execute("UPDATE revision SET envelope = ?", (json.dumps(envelope),))
        self.assertEqual(
            "unavailable",
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"][0][
                "source_status"
            ],
        )

    def test_symlinked_store_paths_are_rejected(self) -> None:
        store = ms.store_path(self.root)
        other = Path(self._temp.name) / "other.sqlite3"
        store.rename(other)
        store.symlink_to(other)
        with self.assertRaises(ms.StoreError) as raised:
            ms.read(self.root, task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)

    def test_database_swap_after_path_validation_is_rejected(self) -> None:
        store = ms.store_path(self.root)
        outside = Path(self._temp.name) / "outside.sqlite3"
        outside.write_bytes(store.read_bytes())
        original_connect = ms._connect

        def swap_then_connect(path):
            path.unlink()
            path.symlink_to(outside)
            return original_connect(path)

        with (
            mock.patch.object(ms, "_connect", side_effect=swap_then_connect),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.read(self.root, task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)

    def test_database_permission_denial_fails_closed(self) -> None:
        original_open = os.open

        def deny_database(path, *args, **kwargs):
            if path == ms.DB_NAME:
                raise PermissionError("synthetic ACL denial")
            return original_open(path, *args, **kwargs)

        with (
            mock.patch.object(ms.os, "open", side_effect=deny_database),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.read(self.root, task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)

    def test_missing_secure_platform_primitive_fails_before_store_io(self) -> None:
        with (
            mock.patch.object(ms, "fcntl", None),
            mock.patch.object(
                ms, "store_path", side_effect=AssertionError("store path consulted")
            ),
            mock.patch.object(ms, "_git", side_effect=AssertionError("Git consulted")),
        ):
            for action in (
                lambda: ms.init_store(self.root, "other"),
                lambda: self.put(),
                lambda: ms.read(self.root, task_ref=SHORT["task_ref"]),
                lambda: ms.backup(self.root),
                lambda: ms.usage(self.root),
            ):
                with (
                    self.subTest(action=action),
                    self.assertRaises(ms.StoreError) as raised,
                ):
                    action()
                self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)

    def test_symlinked_store_directory_is_rejected_before_init(self) -> None:
        other = Path(self._temp.name) / "outside"
        other.mkdir()
        store_dir = ms.store_path(self.root).parent
        store_dir.rename(Path(self._temp.name) / "old_store")
        store_dir.symlink_to(other, target_is_directory=True)
        with self.assertRaises(ms.StoreError) as raised:
            ms.init_store(self.root, "another")
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)
        self.assertEqual([], list(other.iterdir()))

    def test_backup_rejects_symlink_target_and_keeps_external_file(self) -> None:
        self.put()
        outside = Path(self._temp.name) / "private.sqlite3"
        outside.write_bytes(b"private")
        target = ms.store_path(self.root).with_name(ms.BACKUP_NAME)
        target.symlink_to(outside)
        with self.assertRaises(ms.StoreError) as raised:
            ms.backup(self.root)
        self.assertEqual("MEMORY_BACKUP_FAILED", raised.exception.code)
        self.assertEqual(b"private", outside.read_bytes())

    def test_backup_rejects_directory_swap_after_store_open(self) -> None:
        self.put()
        outside = Path(self._temp.name) / "outside-backup"
        outside.mkdir()
        store_dir = ms.store_path(self.root).parent
        original_open = ms._open

        def swap_after_open(cwd):
            opened = original_open(cwd)
            store_dir.rename(Path(self._temp.name) / "old-store")
            store_dir.symlink_to(outside, target_is_directory=True)
            return opened

        with (
            mock.patch.object(ms, "_open", side_effect=swap_after_open),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.backup(self.root)
        self.assertEqual("MEMORY_BACKUP_FAILED", raised.exception.code)
        self.assertEqual([], list(outside.iterdir()))

    def test_usage_rejects_directory_swap_after_store_open(self) -> None:
        outside = Path(self._temp.name) / "outside-usage"
        outside.mkdir()
        (outside / "private").write_bytes(b"private")
        store_dir = ms.store_path(self.root).parent
        original_open = ms._open

        def swap_after_open(cwd):
            opened = original_open(cwd)
            store_dir.rename(Path(self._temp.name) / "old-store")
            store_dir.symlink_to(outside, target_is_directory=True)
            return opened

        with (
            mock.patch.object(ms, "_open", side_effect=swap_after_open),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.usage(self.root)
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)

    def test_online_backup_accepts_a_concurrent_write_in_its_snapshot(self) -> None:
        self.put()
        failures = []
        started = threading.Event()
        writer = None

        def copy_after_write(source, target):
            nonlocal writer

            def write():
                started.set()
                try:
                    self.put(1, body={**SHORT, "context": "concurrent"})
                except ms.StoreError as error:
                    failures.append(error)

            writer = threading.Thread(target=write)
            writer.start()
            self.assertTrue(started.wait(timeout=5))
            time.sleep(0.05)
            self.assertTrue(writer.is_alive())
            source.backup(target)

        with mock.patch.object(
            ms, "_copy_backup", side_effect=copy_after_write, create=True
        ):
            result = ms.backup(self.root)
        writer.join(timeout=10)
        self.assertFalse(writer.is_alive())
        self.assertEqual([], failures)
        self.assertEqual(1, result["revisions"])
        with sqlite3.connect(result["backup"]) as db:
            self.assertEqual(
                1, db.execute("SELECT count(*) FROM revision").fetchone()[0]
            )
        self.assertEqual(2, self.revisions())

    def test_backup_rejects_lost_conflict_from_same_source_snapshot(self) -> None:
        self.put()
        with self.assertRaises(ms.StoreError):
            self.put(0, body={**SHORT, "context": "late"})
        previous = ms.backup(self.root)
        prior_bytes = Path(previous["backup"]).read_bytes()

        def drop_conflict(source, target):
            source.backup(target)
            target.execute("DELETE FROM conflict")
            target.commit()

        with (
            mock.patch.object(ms, "_copy_backup", side_effect=drop_conflict),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.backup(self.root)
        self.assertEqual("MEMORY_BACKUP_FAILED", raised.exception.code)
        self.assertEqual(prior_bytes, Path(previous["backup"]).read_bytes())

    def test_backup_temp_symlink_swap_preserves_external_and_prior_copy(self) -> None:
        self.put()
        prior = ms.backup(self.root)
        prior_bytes = Path(prior["backup"]).read_bytes()
        self.put(1, body={**SHORT, "context": "new"})
        outside = Path(self._temp.name) / "outside-backup.sqlite3"
        with sqlite3.connect(outside) as db:
            db.execute("CREATE TABLE marker(value TEXT)")
            db.execute("INSERT INTO marker VALUES ('private')")
        outside_bytes = outside.read_bytes()
        original_mkstemp = ms.tempfile.mkstemp

        def swap_temporary(*args, **kwargs):
            descriptor, name = original_mkstemp(*args, **kwargs)
            Path(name).unlink()
            Path(name).symlink_to(outside)
            return descriptor, name

        with (
            mock.patch.object(ms.tempfile, "mkstemp", side_effect=swap_temporary),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.backup(self.root)
        self.assertEqual("MEMORY_BACKUP_FAILED", raised.exception.code)
        self.assertEqual(outside_bytes, outside.read_bytes())
        self.assertEqual(prior_bytes, Path(prior["backup"]).read_bytes())

    def test_backup_temp_swap_after_verification_cannot_be_promoted(self) -> None:
        self.put()
        prior = ms.backup(self.root)
        prior_bytes = Path(prior["backup"]).read_bytes()
        outside = Path(self._temp.name) / "outside-after-verify.sqlite3"
        outside.write_bytes(b"private")
        original_verify = ms._verify_backup

        def swap_after_verify(
            descriptor, workspace_id, revisions, conflicts, schema_version
        ):
            original_verify(
                descriptor, workspace_id, revisions, conflicts, schema_version
            )
            temporary = Path(os.readlink(f"/proc/self/fd/{descriptor}"))
            temporary.unlink()
            temporary.symlink_to(outside)

        with (
            mock.patch.object(ms, "_verify_backup", side_effect=swap_after_verify),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.backup(self.root)
        self.assertEqual("MEMORY_BACKUP_FAILED", raised.exception.code)
        self.assertEqual(b"private", outside.read_bytes())
        self.assertEqual(prior_bytes, Path(prior["backup"]).read_bytes())

    def test_concurrent_backups_serialize_and_use_distinct_temporary_files(
        self,
    ) -> None:
        self.put()
        entered = threading.Barrier(3)
        observed = []
        errors = []
        lock = threading.Lock()
        active = 0
        peak = 0
        original_verify = ms._verify_backup

        def verify(descriptor, workspace_id, revisions, conflicts, schema_version):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
                observed.append(Path(os.readlink(f"/proc/self/fd/{descriptor}")).name)
            time.sleep(0.05)
            try:
                return original_verify(
                    descriptor, workspace_id, revisions, conflicts, schema_version
                )
            finally:
                with lock:
                    active -= 1

        def run_backup():
            entered.wait()
            try:
                ms.backup(self.root)
            except ms.StoreError as error:
                errors.append(error)

        with mock.patch.object(ms, "_verify_backup", side_effect=verify):
            workers = [threading.Thread(target=run_backup) for _ in range(2)]
            for worker in workers:
                worker.start()
            entered.wait()
            for worker in workers:
                worker.join(timeout=10)
            self.assertTrue(all(not worker.is_alive() for worker in workers))
        self.assertEqual([], errors)
        self.assertEqual(1, peak)
        self.assertEqual(2, len(set(observed)))
        self.assertEqual([], list(ms.store_path(self.root).parent.glob("*.tmp")))

    def test_concurrent_writers_cannot_exceed_tier_quota(self) -> None:
        self.put()
        with sqlite3.connect(ms.store_path(self.root)) as db:
            size = db.execute("SELECT payload_bytes FROM revision").fetchone()[0]
        initial = ms.usage(self.root)["logical"]["short-term"]
        entered = threading.Barrier(3)
        results = []

        def write(memory_id):
            entered.wait()
            try:
                self.put(memory_id=memory_id)
                results.append("written")
            except ms.StoreError as error:
                results.append(error.code)

        with mock.patch.dict(ms.TIER_QUOTA, {"short-term": initial + size + 1}):
            workers = [
                threading.Thread(target=write, args=(name,)) for name in ("m2", "m3")
            ]
            for worker in workers:
                worker.start()
            entered.wait()
            for worker in workers:
                worker.join(timeout=10)
            self.assertTrue(all(not worker.is_alive() for worker in workers))
        self.assertCountEqual(["written", "MEMORY_CAPACITY_EXCEEDED"], results)
        self.assertEqual(2, self.revisions())

    def test_physical_page_limit_rejects_write_without_losing_history(self) -> None:
        self.put()
        path = ms.store_path(self.root)
        with sqlite3.connect(path) as db:
            page_size = db.execute("PRAGMA page_size").fetchone()[0]
        with (
            mock.patch.object(ms, "MAX_DB_BYTES", path.stat().st_size + page_size),
            self.assertRaises(ms.StoreError) as raised,
        ):
            self.put(1, body={**SHORT, "context": "x" * 100_000})
        self.assertEqual("MEMORY_STORAGE_FULL", raised.exception.code)
        self.assertEqual(1, self.revisions())

    def test_sqlite_can_write_through_anchored_file_descriptor(self) -> None:
        descriptor = os.open(ms.store_path(self.root), os.O_RDWR | os.O_NOFOLLOW)
        try:
            with sqlite3.connect(
                f"file:/proc/self/fd/{descriptor}?mode=rw", uri=True
            ) as db:
                db.execute("INSERT INTO meta VALUES ('probe', 'ok')")
            with sqlite3.connect(ms.store_path(self.root)) as db:
                self.assertEqual(
                    "ok",
                    db.execute("SELECT value FROM meta WHERE key='probe'").fetchone()[
                        0
                    ],
                )
        finally:
            os.close(descriptor)

    def test_sqlite_backup_can_copy_from_a_read_transaction(self) -> None:
        self.put()
        target = Path(self._temp.name) / "transaction-backup.sqlite3"
        source, _ = ms._open(self.root)
        try:
            source.execute("BEGIN")
            expected = source.execute("SELECT count(*) FROM revision").fetchone()[0]
            with sqlite3.connect(target) as copy:
                source.backup(copy)
            with sqlite3.connect(target) as copy:
                self.assertEqual(
                    expected,
                    copy.execute("SELECT count(*) FROM revision").fetchone()[0],
                )
        finally:
            source.close()

    def test_retried_conflict_is_stored_and_charged_once(self) -> None:
        self.put()
        self.put(1)
        for _ in range(2):
            with self.assertRaises(ms.StoreError) as raised:
                self.put(1, body={**SHORT, "context": "late"}, idempotency_key="k2")
            self.assertEqual("MEMORY_CONFLICT", raised.exception.code)
        history = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])
        self.assertEqual(1, len(history["conflicts"]))

    def test_corrupt_store_is_unavailable(self) -> None:
        ms.store_path(self.root).write_bytes(b"not a database" * 100)
        with self.assertRaises(ms.StoreError) as raised:
            ms.read(self.root, task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)

    def test_store_uses_rollback_journal_not_wal(self) -> None:
        self.put()
        with sqlite3.connect(ms.store_path(self.root)) as db:
            self.assertEqual("delete", db.execute("PRAGMA journal_mode").fetchone()[0])
        wal = ms.store_path(self.root).with_name("memory.sqlite3-wal")
        self.assertFalse(wal.exists())

    def test_backup_replaces_atomically_and_failure_keeps_previous(self) -> None:
        self.put(eligibility="current")
        with self.assertRaises(ms.StoreError):
            self.put(0, body={**SHORT, "context": "conflict"})
        ms.backup(self.root)
        backup = ms.store_path(self.root).with_name("memory.backup.sqlite3")
        previous = backup.read_bytes()
        self.put(1, body={**SHORT, "context": "after backup"})
        failing = mock.patch.object(
            ms, "_verify_backup", side_effect=sqlite3.DatabaseError("x")
        )
        with failing, self.assertRaises(ms.StoreError) as raised:
            ms.backup(self.root)
        self.assertEqual("MEMORY_BACKUP_FAILED", raised.exception.code)
        self.assertEqual(previous, backup.read_bytes())
        self.assertFalse(backup.with_name("memory.backup.sqlite3.tmp").exists())
        ms.backup(self.root)
        with sqlite3.connect(backup) as db:
            count = db.execute("SELECT count(*) FROM revision").fetchone()[0]
            conflicts = db.execute("SELECT count(*) FROM conflict").fetchone()[0]
        self.assertEqual(2, count)
        self.assertEqual(1, conflicts)

    def test_unreachable_store_creates_no_second_database(self) -> None:
        other = Path(self._temp.name) / "other"
        other.mkdir()
        git(other, "init", "-q")
        with self.assertRaises(ms.StoreError) as raised:
            ms.read(other, task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)
        self.assertFalse((other / ".workspace-memory").exists())

    def test_usage_reports_logical_and_observed_physical_bytes(self) -> None:
        self.put()
        report = ms.usage(self.root)
        self.assertGreater(report["logical"]["short-term"], 0)
        self.assertTrue(report["physical_limit_enforced"])
        self.assertLessEqual(report["runtime_files"], ms.MAX_RUNTIME_FILES)

    def test_usage_skips_sibling_store_files_but_refuses_unknown_entries(self) -> None:
        self.put()
        before = ms.usage(self.root)
        store = ms.store_path(self.root).parent
        for name in ("capture.sqlite3", "analysis.lock", "spool.jsonl", "collect.lock"):
            (store / name).write_bytes(b"x" * 4096)
        (store / "unsafe-spool-1.jsonl").symlink_to(store / "missing")
        after = ms.usage(self.root)
        self.assertEqual(before["physical_bytes"], after["physical_bytes"])
        self.assertEqual(before["runtime_files"], after["runtime_files"])
        (store / "stranger").symlink_to(store / "missing")
        with self.assertRaises(ms.StoreError) as raised:
            ms.usage(self.root)
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)


if __name__ == "__main__":
    unittest.main()
