"""Tests for A03-NATIVE task-scoped clarification question budget (schema 2.0.0)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import question_budget  # noqa: E402


class QuestionBudgetTests(unittest.TestCase):
    def test_loads_live_interaction_policy_2_0_0(self) -> None:
        policy = question_budget.load_interaction_policy(ROOT)
        self.assertEqual("2.0.0", policy.schema_version)
        self.assertEqual(5, policy.max_questions_per_task)
        self.assertEqual("task", policy.budget_scope)
        self.assertTrue(policy.count_question_items_not_calls)
        self.assertFalse(policy.plain_text_bypass)

    def test_rejects_legacy_or_invalid_policy_config(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cfg = root / ".agents" / "governance" / "interaction-policy.json"
            cfg.parent.mkdir(parents=True, exist_ok=True)
            cfg.write_text(json.dumps({"schema_version": "1.0.0"}), encoding="utf-8")
            with self.assertRaises(question_budget.PolicyConfigError):
                question_budget.load_interaction_policy(root)

            cfg.write_text(
                json.dumps(
                    {
                        "schema_version": "2.0.0",
                        "clarification": {
                            "max_questions_per_task": -1,
                            "budget_scope": "task",
                            "count_question_items_not_calls": True,
                            "on_exhausted": "block_affected_mutations",
                            "plain_text_bypass": False,
                        },
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(question_budget.PolicyConfigError):
                question_budget.load_interaction_policy(root)

    def test_counts_items_not_calls_and_blocks_sixth_question(self) -> None:
        ledger = question_budget.QuestionLedger("hermes", 1, "SPEC-0049-TSK-0001", 5)
        ledger.reserve_items(
            [("q1", "k1", "s1"), ("q2", "k2", "s1"), ("q3", "k3", "s1")]
        )
        self.assertEqual(3, ledger.used_budget())
        ledger.reserve_items([("q4", "k4", "s2"), ("q5", "k5", "s2")])
        self.assertEqual(5, ledger.used_budget())
        self.assertEqual(0, ledger.remaining_budget())

        with self.assertRaises(question_budget.QuestionBudgetExhausted):
            ledger.reserve_items([("q6", "k6", "s3")])
        self.assertEqual(5, ledger.used_budget())

    def test_semantic_dedup_and_idempotent_retry_do_not_double_charge(self) -> None:
        ledger = question_budget.QuestionLedger("hermes", 1, "SPEC-0049-TSK-0001", 5)
        ledger.reserve_items([("q1", "branch-choice", "git")])
        ledger.transition("q1", "emitted", native_receipt_id="msg-1")
        ledger.transition("q1", "answered", answer_source="user-reply-1")

        # Same question_id retry and same semantic_key re-ask consume 0 extra budget.
        ledger.reserve_items([("q1", "branch-choice", "git")])
        ledger.reserve_items([("q2", "branch-choice", "git")])
        self.assertEqual(1, ledger.used_budget())

    def test_unknown_emission_is_not_auto_refunded_but_confirmed_not_emitted_releases(
        self,
    ) -> None:
        ledger = question_budget.QuestionLedger("hermes", 1, "SPEC-0049-TSK-0001", 5)
        ledger.reserve_items([("q1", "k1", "s1"), ("q2", "k2", "s2")])
        ledger.transition("q1", "unknown")
        self.assertEqual(2, ledger.used_budget())
        with self.assertRaises(ValueError):
            ledger.transition("q1", "confirmed_not_emitted")

        ledger.transition("q2", "confirmed_not_emitted")
        self.assertEqual(1, ledger.used_budget())

    def test_shared_task_ledger_persists_across_resume_and_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "task-ledger.json"
            ledger = question_budget.QuestionLedger(
                "hermes", 1, "SPEC-0049-TSK-0001", 5
            )
            ledger.reserve_items([("q1", "k1", "s1"), ("q2", "k2", "s2")])
            ledger.save(path)

            reloaded = question_budget.QuestionLedger.load(path)
            self.assertEqual(2, reloaded.used_budget())
            self.assertEqual(3, reloaded.remaining_budget())


if __name__ == "__main__":
    unittest.main()
