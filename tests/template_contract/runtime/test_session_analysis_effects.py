"""The read-only observation report keeps unknowns unknown.

Each case fills an in-memory store built from the analysis DDL with synthetic
runs and candidates; no live store, Task or model is read or called.
"""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))
_SPEC = importlib.util.spec_from_file_location(
    "session_analysis_effects_host", ROOT / "scripts/harness/session-analysis.py"
)
analysis = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(analysis)

import session_analysis_effects as effects


def store() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript("".join(analysis.TABLES))
    return db


def run(db, run_id, state, started, finished=None, cost=None, attempts=1):
    db.execute(
        "INSERT INTO run(run_id, trigger, state, started_at, finished_at,"
        " attempts, cost_usd) VALUES(?, 'scheduled', ?, ?, ?, ?, ?)",
        (run_id, state, started, finished, attempts, cost),
    )


def candidate(db, cid, last_run, decision="pending", ref=None):
    db.execute(
        "INSERT INTO candidate(candidate_id, origin, run_id, problem, source_refs,"
        " frequency, conditions, proposal, risk, acceptance_test, hypothesis,"
        " decision, decision_ref, created_at, updated_at)"
        " VALUES(?, 'model', ?, 'p', ?, 1, 'c', 'x', 'r', 't', 1, ?, ?, 'a', 'a')",
        (cid, last_run, json.dumps(["capture:e1", "capture:e2"]), decision, ref),
    )


class RunSummaryTests(unittest.TestCase):
    def test_only_model_runs_have_durations_and_unknown_cost_is_split(self) -> None:
        db = store()
        run(db, 1, "failed", "2026-11-18T18:00:00Z", "2026-11-18T18:01:40Z", 0.66)
        run(db, 2, "succeeded", "2026-11-19T18:00:00Z", "2026-11-19T18:01:00Z", 0.27)
        run(db, 3, "succeeded", "2026-11-20T18:00:00Z", "2026-11-20T18:02:00Z")
        # No live text: succeeded without a model call, so not a model duration.
        run(db, 4, "succeeded", "2026-11-21T18:00:00Z", "2026-11-21T18:00:01Z", None, 0)
        run(db, 5, "cancelled", "2026-11-22T18:00:00Z", "2026-11-22T18:00:01Z")
        summary = effects.report(db, ROOT)["runs"]
        self.assertEqual(
            summary["by_state"], {"failed": 1, "succeeded": 3, "cancelled": 1}
        )
        self.assertEqual(
            summary["model_run_seconds"],
            {"n": 2, "min": 60.0, "median": 90.0, "max": 120.0},
        )
        self.assertEqual(summary["cost"]["usd_sum"], 0.93)
        self.assertEqual(
            summary["cost"]["runs_without_cost_by_state"],
            {"succeeded": 2, "cancelled": 1},
        )

    def test_an_empty_store_reports_null_with_reasons_not_zero(self) -> None:
        summary = effects.report(store(), ROOT)["runs"]
        for value in (
            summary["model_run_seconds"],
            summary["cost"]["usd_sum"],
            summary["max_input_bytes"],
        ):
            self.assertIsNone(value["value"])
            self.assertTrue(value["reason"])


class CandidateChainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = store()
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def effect(self, task_state=None):
        if task_state is None:
            result = effects.report(self.db, self.root)
        else:
            fake = mock.Mock(state=task_state, complete=task_state == "completed")
            (self.root / "t.md").write_text("task", encoding="utf-8")
            with mock.patch("task_evidence.effective_task", return_value=fake):
                result = effects.report(self.db, self.root)
        return result, result["candidates"][0]

    def test_an_unreviewed_candidate_stays_unobserved(self) -> None:
        candidate(self.db, "c1", 1)
        result, chain = self.effect()
        self.assertEqual(
            chain["effect"], {"state": "unobserved", "reason": "awaiting review"}
        )
        self.assertEqual(chain["source_events"], 2)
        self.assertEqual(result["funnel"]["reviewed"], 0)
        self.assertEqual(
            result["funnel"]["unobserved_effects_by_reason"], {"awaiting review": 1}
        )

    def test_an_open_task_leaves_the_effect_unobserved(self) -> None:
        candidate(self.db, "c1", 1, "task", "t.md")
        _, chain = self.effect("in-progress")
        self.assertEqual(chain["task_state"], "in-progress")
        self.assertEqual(chain["effect"]["reason"], "the Task is not completed")

    def test_a_completed_task_never_claims_an_unmeasured_effect(self) -> None:
        # Decided patterns leave later analysis, so no record shows recurrence.
        candidate(self.db, "c1", 1, "task", "t.md")
        result, chain = self.effect("completed")
        self.assertEqual(chain["task_state"], "completed")
        self.assertEqual(
            chain["effect"], {"state": "unobserved", "reason": effects.UNMEASURABLE}
        )
        self.assertEqual(result["funnel"]["task_completed"], 1)

    def test_bad_task_references_are_unavailable_not_fatal(self) -> None:
        (self.root / "binary.md").write_bytes(b"\xff\xfe")
        for ref in ("no-such-task.md", "../outside.md", "binary.md", None):
            with self.subTest(ref=ref):
                self.db.execute("DELETE FROM candidate")
                candidate(self.db, "c1", 1, "task", ref)
                _, chain = self.effect()
                self.assertEqual(chain["task_state"], "unavailable")
                self.assertEqual(chain["effect"]["state"], "unobserved")


if __name__ == "__main__":
    unittest.main()
