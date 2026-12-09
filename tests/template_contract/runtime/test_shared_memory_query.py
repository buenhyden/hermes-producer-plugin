"""Behavior boundaries for bounded, retrievable workspace memory."""

from __future__ import annotations

import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.template_contract.runtime.test_shared_memory_store import SHORT, git, ms


class SharedMemoryQueryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        (self.root / "source.md").write_text("v1\n", encoding="utf-8")
        git(self.root, "add", "source.md")
        git(self.root, "commit", "-q", "-m", "init")
        ms.init_store(self.root, "query-fixture")

    def put(self, name: str, context: str, *, eligibility: str = "current") -> None:
        ms.put(
            self.root,
            memory_id=name,
            tier="short-term",
            owner="Platform Engineer",
            body={**SHORT, "context": context},
            sources=["source.md"],
            expected_revision=0,
            eligibility=eligibility,
        )

    def test_query_returns_latest_current_source_with_provenance(self) -> None:
        self.put("apple", "Café retry")
        self.put("hidden", "Café withdrawn", eligibility="withdrawn")
        result = ms.query(self.root, "cafe", task_ref=SHORT["task_ref"])
        self.assertEqual(["apple"], [row["memory_id"] for row in result["results"]])
        self.assertEqual("short-term", result["results"][0]["tier"])
        self.assertEqual(1, result["results"][0]["revision"])
        self.assertEqual("source.md", result["results"][0]["source_refs"][0]["path"])
        self.assertIsNone(result["next_cursor"])
        (self.root / "source.md").write_text("v2\n", encoding="utf-8")
        self.assertEqual(
            [], ms.query(self.root, "cafe", task_ref=SHORT["task_ref"])["results"]
        )
        self.assertEqual(
            2,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
            ),
        )

    def test_query_does_not_reuse_an_older_eligible_revision(self) -> None:
        self.put("revised", "needle once")
        ms.put(
            self.root,
            memory_id="revised",
            tier="short-term",
            owner="Platform Engineer",
            body={**SHORT, "context": "needle withdrawn"},
            sources=["source.md"],
            expected_revision=1,
            eligibility="withdrawn",
        )
        self.assertEqual(
            [], ms.query(self.root, "needle", task_ref=SHORT["task_ref"])["results"]
        )
        self.assertEqual(
            2,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
            ),
        )

    def test_query_requires_all_terms_at_the_32_term_limit(self) -> None:
        words = [f"term{index}" for index in range(32)]
        query = " ".join(words)
        self.put("complete", query)
        self.put("incomplete", " ".join(words[:-1]))

        results = ms.query(self.root, query, task_ref=SHORT["task_ref"])["results"]
        self.assertEqual(["complete"], [row["memory_id"] for row in results])
        self.assertEqual(
            ["complete", "incomplete"],
            [
                row["memory_id"]
                for row in ms.query(self.root, words[0], task_ref=SHORT["task_ref"])[
                    "results"
                ]
            ],
        )

    def test_domain_filter_tracks_latest_revision_domain(self) -> None:
        def body(domain: str) -> dict:
            return {
                "domain_id": domain,
                "symptom": "needle failure",
                "cause": "synthetic cause",
                "resolution": "synthetic fix",
            }

        for revision, domain in ((0, "area-a"), (1, "owner's area")):
            ms.put(
                self.root,
                memory_id="domain-memory",
                tier="domain",
                owner="Platform Engineer",
                body=body(domain),
                sources=["source.md"],
                expected_revision=revision,
                eligibility="current",
            )
        self.assertEqual(
            [],
            ms.query(self.root, "needle", domain="area-a", task_ref=SHORT["task_ref"])[
                "results"
            ],
        )
        current = ms.query(
            self.root, "needle", domain="owner's area", task_ref=SHORT["task_ref"]
        )["results"]
        self.assertEqual(["domain-memory"], [item["memory_id"] for item in current])
        self.assertEqual("owner's area", current[0]["domain_id"])
        self.assertEqual(
            2,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
            ),
        )

    def test_schema_one_migration_repairs_latest_domain_projection(self) -> None:
        def body(domain: str) -> dict:
            return {
                "domain_id": domain,
                "symptom": "needle failure",
                "cause": "synthetic cause",
                "resolution": "synthetic fix",
            }

        for revision, domain in ((0, "area-a"), (1, "area-b")):
            ms.put(
                self.root,
                memory_id="legacy-domain",
                tier="domain",
                owner="Platform Engineer",
                body=body(domain),
                sources=["source.md"],
                expected_revision=revision,
                eligibility="current",
            )
        path = ms.store_path(self.root)
        with sqlite3.connect(path) as db:
            db.execute(
                "UPDATE memory SET domain_id='area-a' WHERE memory_id='legacy-domain'"
            )
            db.execute("UPDATE meta SET value='1' WHERE key='schema_version'")
            db.execute("DELETE FROM meta WHERE key='index_generation'")
            db.execute("DROP TABLE IF EXISTS search_term")
            db.execute("DROP TABLE IF EXISTS search_document")
        prior = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
        self.assertTrue(ms.migrate(self.root, to_schema=2, apply=True)["applied"])
        self.assertEqual(
            [],
            ms.query(self.root, "needle", domain="area-a", task_ref=SHORT["task_ref"])[
                "results"
            ],
        )
        self.assertEqual(
            "legacy-domain",
            ms.query(self.root, "needle", domain="area-b", task_ref=SHORT["task_ref"])[
                "results"
            ][0]["memory_id"],
        )
        self.assertEqual(
            prior,
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"],
        )

    def test_query_bounds_inputs_snippet_and_page_size(self) -> None:
        self.put("long", "needle " + "x" * 600)
        result = ms.query(self.root, "needle", task_ref=SHORT["task_ref"])
        self.assertLessEqual(len(result["results"][0]["snippet"]), 240)
        self.assertLessEqual(
            len(json.dumps(result, ensure_ascii=False).encode()), 65536
        )
        for query in ("x" * 1025, "é" * 513, " ".join(["x"] * 33)):
            with self.subTest(query=query[:30]), self.assertRaises(ms.StoreError):
                ms.query(self.root, query, task_ref=SHORT["task_ref"])
        for limit in (0, 51):
            with self.subTest(limit=limit), self.assertRaises(ms.StoreError):
                ms.query(self.root, "needle", limit=limit, task_ref=SHORT["task_ref"])

    def test_query_rejects_projection_above_64_kib_with_small_cli_error(self) -> None:
        self.put("m" * 70_000, "needle")
        with self.assertRaises(ms.StoreError) as raised:
            ms.query(self.root, "needle", task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_RESPONSE_TOO_LARGE", raised.exception.code)
        with (
            mock.patch.object(ms.Path, "cwd", return_value=self.root),
            mock.patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            self.assertNotEqual(
                0,
                ms._cli(
                    ["query", "--query", "needle", "--task-ref", SHORT["task_ref"]]
                ),
            )
        self.assertLessEqual(len(output.getvalue().encode("utf-8")), 65536)
        self.assertEqual(
            "MEMORY_RESPONSE_TOO_LARGE", json.loads(output.getvalue())["code"]
        )

    def test_stale_cursor_fails_after_new_revision(self) -> None:
        for index in range(3):
            self.put(f"m{index}", "needle")
        first = ms.query(self.root, "needle", limit=1, task_ref=SHORT["task_ref"])
        self.assertEqual(1, len(first["results"]))
        self.assertTrue(first["next_cursor"])
        self.put("new", "needle")
        with self.assertRaises(ms.StoreError) as raised:
            ms.query(
                self.root,
                "needle",
                limit=1,
                cursor=first["next_cursor"],
                task_ref=SHORT["task_ref"],
            )
        self.assertIn(
            raised.exception.code, {"MEMORY_CURSOR_INVALID", "MEMORY_CURSOR_STALE"}
        )

    def test_cursor_cannot_be_reused_for_different_filter_or_limit(self) -> None:
        for index in range(3):
            self.put(f"m{index}", "needle")
        cursor = ms.query(self.root, "needle", limit=1, task_ref=SHORT["task_ref"])[
            "next_cursor"
        ]
        self.assertTrue(cursor)
        for query, limit in (("other", 1), ("needle", 2)):
            with (
                self.subTest(query=query, limit=limit),
                self.assertRaises(ms.StoreError),
            ):
                ms.query(
                    self.root,
                    query,
                    limit=limit,
                    cursor=cursor,
                    task_ref=SHORT["task_ref"],
                )

    def test_default_page_is_ten_and_cursor_retrieves_remaining_items(self) -> None:
        for index in range(12):
            self.put(f"m{index:02}", "needle")
        first = ms.query(self.root, "needle", task_ref=SHORT["task_ref"])
        self.assertEqual(10, len(first["results"]))
        second = ms.query(
            self.root, "needle", cursor=first["next_cursor"], task_ref=SHORT["task_ref"]
        )
        self.assertEqual(2, len(second["results"]))
        self.assertIsNone(second["next_cursor"])
        self.assertEqual(
            12, len({r["memory_id"] for r in first["results"] + second["results"]})
        )

    def test_schema_one_read_survives_and_migration_dry_run_is_byte_exact(self) -> None:
        self.put("legacy", "needle retained")
        path = ms.store_path(self.root)
        with sqlite3.connect(path) as db:
            db.execute("UPDATE meta SET value='1' WHERE key='schema_version'")
            db.execute("DELETE FROM meta WHERE key='index_generation'")
            db.execute("DROP TABLE IF EXISTS search_term")
            db.execute("DROP TABLE IF EXISTS search_document")
        prior = path.read_bytes()
        self.assertEqual(
            1,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
            ),
        )
        with self.assertRaises(ms.StoreError) as raised:
            ms.query(self.root, "needle", task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_MIGRATION_REQUIRED", raised.exception.code)
        self.assertFalse(ms.migrate(self.root, to_schema=2)["applied"])
        self.assertEqual(prior, path.read_bytes())
        self.assertTrue(ms.migrate(self.root, to_schema=2, apply=True)["applied"])
        self.assertEqual(
            "legacy",
            ms.query(self.root, "needle", task_ref=SHORT["task_ref"])["results"][0][
                "memory_id"
            ],
        )
        self.assertEqual(
            1,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
            ),
        )

    def test_failed_migration_leaves_schema_one_bytes_and_readable_history(
        self,
    ) -> None:
        self.put("legacy", "needle retained")
        path = ms.store_path(self.root)
        with sqlite3.connect(path) as db:
            db.execute("UPDATE meta SET value='1' WHERE key='schema_version'")
            db.execute("DELETE FROM meta WHERE key='index_generation'")
            db.execute("DROP TABLE IF EXISTS search_term")
            db.execute("DROP TABLE IF EXISTS search_document")
        before = path.read_bytes()
        history = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
            "memories"
        ]
        with (
            mock.patch.object(
                ms.support,
                "index_envelope",
                side_effect=sqlite3.DatabaseError("synthetic migration failure"),
            ),
            self.assertRaises(ms.StoreError),
        ):
            ms.migrate(self.root, to_schema=2, apply=True)
        self.assertEqual(before, path.read_bytes())
        self.assertEqual(
            history,
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"],
        )
        with self.assertRaises(ms.StoreError) as raised:
            ms.query(self.root, "needle", task_ref=SHORT["task_ref"])
        self.assertEqual("MEMORY_MIGRATION_REQUIRED", raised.exception.code)

    def test_query_cli_emits_bounded_json(self) -> None:
        self.put("m1", "needle")
        with (
            mock.patch.object(ms.Path, "cwd", return_value=self.root),
            mock.patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            self.assertEqual(
                0,
                ms._cli(
                    ["query", "--query", "needle", "--task-ref", SHORT["task_ref"]]
                ),
            )
        payload = output.getvalue()
        self.assertLessEqual(len(payload.encode("utf-8")), 65536)
        self.assertEqual("m1", json.loads(payload)["results"][0]["memory_id"])

    def test_reindex_dry_run_preserves_database_and_apply_keeps_history(self) -> None:
        self.put("m1", "indexed needle")
        before = ms.store_path(self.root).read_bytes()
        report = ms.reindex(self.root)
        self.assertFalse(report["applied"])
        self.assertEqual(before, ms.store_path(self.root).read_bytes())
        self.assertTrue(ms.reindex(self.root, apply=True)["applied"])
        self.assertEqual(
            1,
            len(
                ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"]
            ),
        )
        self.assertEqual(
            "m1",
            ms.query(self.root, "needle", task_ref=SHORT["task_ref"])["results"][0][
                "memory_id"
            ],
        )

    def test_failed_reindex_rolls_back_without_losing_search_or_history(self) -> None:
        self.put("m1", "existing needle")
        before_bytes = ms.store_path(self.root).read_bytes()
        prior_history = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
            "memories"
        ]
        with (
            mock.patch.object(
                ms.support,
                "index_envelope",
                side_effect=sqlite3.DatabaseError("synthetic index failure"),
            ),
            self.assertRaises(ms.StoreError),
        ):
            ms.reindex(self.root, apply=True)
        self.assertEqual(before_bytes, ms.store_path(self.root).read_bytes())
        self.assertEqual(
            prior_history,
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"],
        )
        self.assertEqual(
            "m1",
            ms.query(self.root, "needle", task_ref=SHORT["task_ref"])["results"][0][
                "memory_id"
            ],
        )

    def test_storage_admission_rejects_put_without_erasing_existing_bytes(self) -> None:
        self.put("m1", "existing")
        before = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])
        observed = ms.usage(self.root)["physical_bytes"]
        with (
            mock.patch.object(ms, "STORAGE_TARGET", observed),
            self.assertRaises(ms.StoreError) as raised,
        ):
            self.put("m2", "new" * 1000)
        self.assertEqual("MEMORY_STORAGE_FULL", raised.exception.code)
        self.assertEqual(
            before["memories"],
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"],
        )

    def test_storage_admission_rejects_backup_and_reindex_without_data_loss(
        self,
    ) -> None:
        self.put("m1", "existing needle")
        first_backup = ms.backup(self.root)
        backup = Path(first_backup["backup"])
        prior_backup = backup.read_bytes()
        prior_history = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
            "memories"
        ]
        observed = ms.usage(self.root)["physical_bytes"]
        with mock.patch.object(ms, "STORAGE_TARGET", observed):
            for action in (
                lambda: ms.backup(self.root),
                lambda: ms.reindex(self.root, apply=True),
            ):
                with (
                    self.subTest(action=action),
                    self.assertRaises(ms.StoreError) as raised,
                ):
                    action()
                self.assertEqual("MEMORY_STORAGE_FULL", raised.exception.code)
        self.assertEqual(prior_backup, backup.read_bytes())
        self.assertEqual(
            prior_history,
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"],
        )

    def test_index_growth_cannot_bypass_cooperative_storage_cap(self) -> None:
        before = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
            "memories"
        ]
        # Leave ample journal and index headroom. The older index representation
        # still expanded this bounded payload far past the cap.
        ceiling = ms.usage(self.root)["physical_bytes"] + 72 * 1024 * 1024
        memory_id = "memory-" + "m" * 16_000
        terms = " ".join(f"unique{index:04}" for index in range(5000))
        with mock.patch.object(ms, "STORAGE_TARGET", ceiling):
            try:
                ms.put(
                    self.root,
                    memory_id=memory_id,
                    tier="short-term",
                    owner="Platform Engineer",
                    body={**SHORT, "context": terms},
                    sources=["source.md"],
                    expected_revision=0,
                    eligibility="current",
                )
            except ms.StoreError as error:
                self.assertEqual("MEMORY_STORAGE_FULL", error.code)
                self.assertEqual(
                    before,
                    ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
                        "memories"
                    ],
                )
            else:
                current = ms.read(
                    self.root, memory_id=memory_id, task_ref=SHORT["task_ref"]
                )["memories"]
                self.assertEqual(memory_id, current[0]["memory_id"])
        self.assertLessEqual(ms.usage(self.root)["physical_bytes"], ceiling)

    def test_busy_mutation_lock_rejects_competing_writer_without_data_loss(
        self,
    ) -> None:
        before = ms.read(self.root, history=True, task_ref=SHORT["task_ref"])[
            "memories"
        ]
        with (
            ms.support.mutation_lock(ms.store_path(self.root).parent, ms.StoreError),
            mock.patch.object(ms.support.time, "monotonic", side_effect=[0, 6]),
            self.assertRaises(ms.StoreError) as raised,
        ):
            self.put("blocked", "needle")
        self.assertEqual("MEMORY_BUSY", raised.exception.code)
        self.assertEqual(
            before,
            ms.read(self.root, history=True, task_ref=SHORT["task_ref"])["memories"],
        )

    def test_saturated_init_does_not_create_database(self) -> None:
        other = Path(self.temp.name) / "empty-repo"
        other.mkdir()
        git(other, "init", "-q", "-b", "main")
        with (
            mock.patch.object(ms, "STORAGE_TARGET", 1),
            self.assertRaises(ms.StoreError) as raised,
        ):
            ms.init_store(other, "over-cap")
        self.assertEqual("MEMORY_STORAGE_FULL", raised.exception.code)
        self.assertFalse(ms.store_path(other).exists())


if __name__ == "__main__":
    unittest.main()
