"""Baseline and validity contracts for the shared memory store.

Every case runs on a throwaway Git repository and its own database. A new
baseline removes earlier records from default reads without deleting them,
and an expired record leaves default reads while its history stays readable.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
_SPEC = importlib.util.spec_from_file_location(
    "memory_store_baseline", ROOT / "scripts/harness/memory-store.py"
)
assert _SPEC is not None and _SPEC.loader is not None
ms = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = ms
_SPEC.loader.exec_module(ms)

LONG = {"claim": "retries hide flaky inputs", "reason": "observed twice"}
TASK_REF = "SPEC-0001-TSK-0001"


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


class StoreCase(unittest.TestCase):
    def setUp(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.root = Path(self._temp.name) / "main"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        (self.root / "source.md").write_text("v1\n", encoding="utf-8")
        git(self.root, "add", "source.md")
        git(self.root, "commit", "-q", "-m", "init")
        ms.init_store(self.root, "ws-baseline")

    def tearDown(self) -> None:
        self._temp.cleanup()

    def put(self, memory_id: str, revision: int = 0, **overrides: object) -> dict:
        fields: dict = {
            "memory_id": memory_id,
            "tier": "long-term",
            "owner": "Platform Engineer",
            "body": LONG,
            "sources": ["source.md"],
            "expected_revision": revision,
            "eligibility": "current",
        }
        fields.update(overrides)
        return ms.put(self.root, **fields)

    def history(self, memory_id: str) -> list[dict]:
        return ms.read(self.root, memory_id, history=True, task_ref=TASK_REF)[
            "memories"
        ]


class MemoryBaselineTests(StoreCase):
    def test_a_new_record_carries_the_current_baseline(self) -> None:
        self.put("m1")
        self.assertEqual("initial", self.history("m1")[0]["baseline_id"])
        self.assertEqual(
            "initial", ms.read(self.root, task_ref=TASK_REF)["baseline_id"]
        )

    def test_rebaseline_leaves_earlier_records_out_of_default_reads(self) -> None:
        self.put("old")
        plan = ms.rebaseline(self.root, "b2")
        self.assertEqual(1, plan["memories_leaving_default_reads"])
        self.assertFalse(plan["applied"])
        self.assertEqual(
            ["old"],
            [m["memory_id"] for m in ms.read(self.root, task_ref=TASK_REF)["memories"]],
        )
        applied = ms.rebaseline(self.root, "b2", apply=True)
        self.assertTrue(applied["applied"])
        self.put("new")
        current = ms.read(self.root, task_ref=TASK_REF)
        self.assertEqual("b2", current["baseline_id"])
        self.assertEqual(["new"], [m["memory_id"] for m in current["memories"]])
        self.assertIn(
            {
                "memory_id": "old",
                "reason": "other-baseline",
                "source_status": "current",
            },
            current["excluded"],
        )
        # Nothing was deleted: the earlier record stays in explicit history.
        self.assertEqual("initial", self.history("old")[0]["baseline_id"])
        hits = ms.query(self.root, "retries flaky", task_ref=TASK_REF)["results"]
        self.assertEqual(["new"], [hit["memory_id"] for hit in hits])

    def test_a_record_rewritten_in_the_new_baseline_returns(self) -> None:
        self.put("m1")
        ms.rebaseline(self.root, "b2", apply=True)
        self.put("m1", revision=1)
        self.assertEqual(
            ["m1"],
            [m["memory_id"] for m in ms.read(self.root, task_ref=TASK_REF)["memories"]],
        )
        self.assertEqual(
            ["initial", "b2"], [m["baseline_id"] for m in self.history("m1")]
        )

    def test_rebaseline_invalidates_earlier_query_cursors(self) -> None:
        for name in ("m1", "m2"):
            self.put(name)
        first = ms.query(self.root, "retries", limit=1, task_ref=TASK_REF)
        self.assertIsNotNone(first["next_cursor"])
        ms.rebaseline(self.root, "b2", apply=True)
        with self.assertRaises(ms.StoreError) as raised:
            ms.query(
                self.root,
                "retries",
                limit=1,
                cursor=first["next_cursor"],
                task_ref=TASK_REF,
            )
        self.assertEqual("MEMORY_CURSOR_STALE", raised.exception.code)

    def test_rebaseline_rejects_unsafe_or_unchanged_ids(self) -> None:
        for value in ("", "../x", "a" * 65, "initial"):
            with self.subTest(value=value), self.assertRaises(ms.StoreError) as raised:
                ms.rebaseline(self.root, value, apply=True)
            self.assertEqual("MEMORY_SCHEMA", raised.exception.code)

    def test_a_store_without_a_recorded_baseline_reads_as_initial(self) -> None:
        self.put("m1")
        db, _ = ms._open(self.root)
        with db:
            db.execute("DELETE FROM meta WHERE key = 'baseline_id'")
        db.close()
        self.assertEqual(
            ["m1"],
            [m["memory_id"] for m in ms.read(self.root, task_ref=TASK_REF)["memories"]],
        )
        self.assertEqual(
            "initial", ms.read(self.root, task_ref=TASK_REF)["baseline_id"]
        )

    def test_the_dry_run_counts_only_records_default_reads_return(self) -> None:
        self.put("current")
        self.put("candidate", eligibility="candidate")
        past = (datetime.now(UTC) - timedelta(seconds=1)).isoformat()
        self.put("expired", valid_until=past)
        before = ms.read(self.root, history=True, task_ref=TASK_REF)
        self.assertEqual(
            1, ms.rebaseline(self.root, "b2")["memories_leaving_default_reads"]
        )
        self.assertEqual(before, ms.read(self.root, history=True, task_ref=TASK_REF))
        ms.rebaseline(self.root, "b2", apply=True)
        self.assertEqual(
            0, ms.rebaseline(self.root, "b3")["memories_leaving_default_reads"]
        )

    def test_an_earlier_baseline_can_be_made_current_again(self) -> None:
        self.put("old")
        ms.rebaseline(self.root, "b2", apply=True)
        ms.rebaseline(self.root, "initial", apply=True)
        self.assertEqual(
            ["old"],
            [m["memory_id"] for m in ms.read(self.root, task_ref=TASK_REF)["memories"]],
        )

    def test_an_envelope_without_the_new_fields_reads_as_initial(self) -> None:
        self.put("m1", idempotency_key="k-old")
        db, _ = ms._open(self.root)
        with db:
            (text,) = db.execute("SELECT envelope FROM revision").fetchone()
            envelope = json.loads(text)
            del envelope["baseline_id"], envelope["valid_until"]
            db.execute(
                "UPDATE revision SET envelope = ?",
                (json.dumps(envelope, sort_keys=True, ensure_ascii=False),),
            )
        db.close()
        self.assertEqual(
            ["m1"],
            [m["memory_id"] for m in ms.read(self.root, task_ref=TASK_REF)["memories"]],
        )
        self.assertTrue(self.put("m1", idempotency_key="k-old")["replayed"])
        ms.rebaseline(self.root, "b2", apply=True)
        self.assertIn(
            {"memory_id": "m1", "reason": "other-baseline", "source_status": "current"},
            ms.read(self.root, task_ref=TASK_REF)["excluded"],
        )

    def test_the_cli_reports_and_applies_a_rebaseline(self) -> None:
        self.put("m1")
        previous = Path.cwd()
        os.chdir(self.root)
        try:
            with redirect_stdout(io.StringIO()) as dry:
                self.assertEqual(0, ms._cli(["rebaseline", "--baseline-id", "b2"]))
            with redirect_stdout(io.StringIO()) as applied:
                self.assertEqual(
                    0, ms._cli(["rebaseline", "--baseline-id", "b2", "--apply"])
                )
        finally:
            os.chdir(previous)
        self.assertFalse(json.loads(dry.getvalue())["applied"])
        self.assertTrue(json.loads(applied.getvalue())["applied"])
        self.assertEqual("b2", ms.read(self.root, task_ref=TASK_REF)["baseline_id"])


class MemoryValidityTests(StoreCase):
    def test_valid_until_is_normalized_to_utc(self) -> None:
        self.put("m1", valid_until="2999-01-01T09:00:00+09:00")
        self.assertEqual(
            "2999-01-01T00:00:00+00:00", self.history("m1")[0]["valid_until"]
        )

    def test_a_naive_or_malformed_expiry_is_refused(self) -> None:
        for value in ("2999-01-01T00:00:00", "tomorrow", ""):
            with self.subTest(value=value), self.assertRaises(ms.StoreError) as raised:
                self.put("m1", valid_until=value)
            self.assertEqual("MEMORY_SCHEMA", raised.exception.code)
        self.assertEqual([], self.history("m1"))

    def test_an_expired_record_leaves_default_reads_and_search(self) -> None:
        past = (datetime.now(UTC) - timedelta(seconds=1)).isoformat()
        self.put("gone", valid_until=past)
        self.put("kept")
        current = ms.read(self.root, task_ref=TASK_REF)
        self.assertEqual(["kept"], [m["memory_id"] for m in current["memories"]])
        self.assertIn(
            {"memory_id": "gone", "reason": "expired", "source_status": "current"},
            current["excluded"],
        )
        hits = ms.query(self.root, "retries flaky", task_ref=TASK_REF)["results"]
        self.assertEqual(["kept"], [hit["memory_id"] for hit in hits])
        self.assertEqual(1, len(self.history("gone")))

    def test_the_expiry_is_part_of_the_idempotent_request(self) -> None:
        self.put("m1", idempotency_key="k1", valid_until="2999-01-01T00:00:00Z")
        replay = self.put(
            "m1", idempotency_key="k1", valid_until="2999-01-01T00:00:00Z"
        )
        self.assertTrue(replay["replayed"])
        with self.assertRaises(ms.StoreError) as raised:
            self.put("m1", idempotency_key="k1", valid_until="2998-01-01T00:00:00Z")
        self.assertIn("another request", str(raised.exception))
        self.assertEqual(1, len(self.history("m1")))

    def test_read_by_id_excludes_an_expired_record(self) -> None:
        past = (datetime.now(UTC) - timedelta(seconds=1)).isoformat()
        self.put("gone", valid_until=past)
        result = ms.read(self.root, "gone", task_ref=TASK_REF)
        self.assertEqual([], result["memories"])
        self.assertEqual(
            [{"memory_id": "gone", "reason": "expired", "source_status": "current"}],
            result["excluded"],
        )

    def test_an_unreadable_stored_expiry_counts_as_passed(self) -> None:
        self.put("m1")
        db, _ = ms._open(self.root)
        with db:
            (text,) = db.execute("SELECT envelope FROM revision").fetchone()
            envelope = json.loads(text)
            for broken in ("not a time", "2999-01-01T00:00:00", 7):
                envelope["valid_until"] = broken
                db.execute("UPDATE revision SET envelope = ?", (json.dumps(envelope),))
                with self.subTest(broken=broken):
                    self.assertEqual(
                        [
                            {
                                "memory_id": "m1",
                                "reason": "expired",
                                "source_status": "current",
                            }
                        ],
                        ms.read(self.root, task_ref=TASK_REF)["excluded"],
                    )
        db.close()

    def test_a_missing_eligibility_is_not_reusable(self) -> None:
        self.put("m1")
        db, _ = ms._open(self.root)
        with db:
            (text,) = db.execute("SELECT envelope FROM revision").fetchone()
            envelope = json.loads(text)
            del envelope["eligibility"]
            db.execute("UPDATE revision SET envelope = ?", (json.dumps(envelope),))
        db.close()
        self.assertEqual(
            [{"memory_id": "m1", "reason": "ineligible", "source_status": "current"}],
            ms.read(self.root, task_ref=TASK_REF)["excluded"],
        )

    def test_the_cli_refuses_an_out_of_range_expiry(self) -> None:
        previous = Path.cwd()
        os.chdir(self.root)
        try:
            for value in ("0001-01-01T00:00:00+09:00", "9999-12-31T23:59:59-01:00"):
                with self.subTest(value=value), redirect_stdout(io.StringIO()) as out:
                    status = ms._cli(
                        [
                            "put",
                            "--memory-id",
                            "m1",
                            "--tier",
                            "long-term",
                            "--owner",
                            "Platform Engineer",
                            "--body-json",
                            json.dumps(LONG),
                            "--source",
                            "source.md",
                            "--expected-revision",
                            "0",
                            "--valid-until",
                            value,
                        ]
                    )
                self.assertEqual(1, status)
                self.assertEqual("MEMORY_SCHEMA", json.loads(out.getvalue())["code"])
        finally:
            os.chdir(previous)
        self.assertEqual([], self.history("m1"))


class SandboxMountTests(StoreCase):
    """A provider sandbox mounts empty read-only directories into writable roots."""

    def store_dir(self) -> Path:
        return self.root / ".workspace-memory"

    def test_empty_directories_do_not_block_a_write(self) -> None:
        for name in (".agents", ".aws", ".codex", ".git"):
            (self.store_dir() / name).mkdir()
        self.assertEqual(1, self.put("m1")["revision"])
        self.assertEqual(
            ["m1"],
            [m["memory_id"] for m in ms.read(self.root, task_ref=TASK_REF)["memories"]],
        )

    def test_a_directory_with_content_is_still_refused(self) -> None:
        hidden = self.store_dir() / ".codex"
        hidden.mkdir()
        (hidden / "payload").write_text("x", encoding="utf-8")
        with self.assertRaises(ms.StoreError) as raised:
            self.put("m1")
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)

    def test_a_symlink_is_still_refused(self) -> None:
        (self.store_dir() / "link").symlink_to(self.root / "source.md")
        with self.assertRaises(ms.StoreError) as raised:
            self.put("m1")
        self.assertEqual("MEMORY_UNAVAILABLE", raised.exception.code)


if __name__ == "__main__":
    unittest.main()
