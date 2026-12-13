"""Task-scoped clarification question budget ledger (A03-NATIVE / D03 §4).

Enforces `max_questions_per_task` from `.agents/config/interaction-policy.json`
(schema 2.0.0) across parent/child subagents, resume, provider changes, and
same-request worktree handoffs without allowing plain-text bypasses or silent
refunds on unknown emission outcomes.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

try:
    from .workspace_platform import advisory_file_lock, atomic_write_text_utf8_lf
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from workspace_platform import advisory_file_lock, atomic_write_text_utf8_lf

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

POLICY_PATH = ".agents/governance/interaction-policy.json"
REQUIRED_SCHEMA_VERSION = "2.0.0"
VALID_STATES = frozenset(
    {"reserved", "emitted", "answered", "unknown", "confirmed_not_emitted"}
)
BUDGET_OCCUPYING_STATES = frozenset({"reserved", "emitted", "answered", "unknown"})


class PolicyConfigError(ValueError):
    """Raised when interaction-policy.json is missing, malformed, or legacy."""


class QuestionBudgetExhausted(RuntimeError):
    """Raised when reserving new question items would exceed the task budget."""


@dataclass(frozen=True)
class InteractionPolicy:
    schema_version: str
    max_questions_per_task: int
    budget_scope: str
    count_question_items_not_calls: bool
    on_exhausted: str
    plain_text_bypass: bool


def load_interaction_policy(root: Path) -> InteractionPolicy:
    """Load and strictly validate `.agents/config/interaction-policy.json` (2.0.0)."""
    target = root / POLICY_PATH
    if not target.is_file():
        raise PolicyConfigError(f"missing interaction policy: {POLICY_PATH}")
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PolicyConfigError(f"invalid JSON in {POLICY_PATH}: {exc}") from exc
    if (
        not isinstance(data, dict)
        or data.get("schema_version") != REQUIRED_SCHEMA_VERSION
    ):
        raise PolicyConfigError(
            f"{POLICY_PATH}: schema_version must be {REQUIRED_SCHEMA_VERSION!r}"
        )
    clar = data.get("clarification")
    if not isinstance(clar, dict):
        raise PolicyConfigError(f"{POLICY_PATH}: missing clarification section")
    limit = clar.get("max_questions_per_task")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise PolicyConfigError(
            f"{POLICY_PATH}: max_questions_per_task must be a non-negative integer"
        )
    if clar.get("budget_scope") != "task":
        raise PolicyConfigError(f"{POLICY_PATH}: budget_scope must be 'task'")
    if clar.get("count_question_items_not_calls") is not True:
        raise PolicyConfigError(
            f"{POLICY_PATH}: count_question_items_not_calls must be true"
        )
    if clar.get("on_exhausted") != "block_affected_mutations":
        raise PolicyConfigError(
            f"{POLICY_PATH}: on_exhausted must be 'block_affected_mutations'"
        )
    if clar.get("plain_text_bypass") is not False:
        raise PolicyConfigError(f"{POLICY_PATH}: plain_text_bypass must be false")
    return InteractionPolicy(
        schema_version=REQUIRED_SCHEMA_VERSION,
        max_questions_per_task=limit,
        budget_scope="task",
        count_question_items_not_calls=True,
        on_exhausted="block_affected_mutations",
        plain_text_bypass=False,
    )


@dataclass
class QuestionRecord:
    question_id: str
    semantic_key: str
    state: str
    affected_scope: str = ""
    answer_source: str | None = None
    native_receipt_id: str | None = None


@dataclass
class QuestionLedger:
    workspace_id: str
    generation: int
    task_id: str
    max_questions: int
    records: dict[str, QuestionRecord] = field(default_factory=dict)

    def used_budget(self) -> int:
        return sum(
            1 for rec in self.records.values() if rec.state in BUDGET_OCCUPYING_STATES
        )

    def remaining_budget(self) -> int:
        return max(0, self.max_questions - self.used_budget())

    def _find_by_semantic_key(self, semantic_key: str) -> QuestionRecord | None:
        for rec in self.records.values():
            if rec.semantic_key == semantic_key and rec.state in {
                "answered",
                "emitted",
                "reserved",
            }:
                return rec
        return None

    def reserve_items(self, items: list[tuple[str, str, str]]) -> list[QuestionRecord]:
        """Atomically reserve one or more `(question_id, semantic_key, affected_scope)` items.

        Already-answered or idempotent same-`question_id` items consume 0 additional
        budget. If all new items would exceed `max_questions`, raises
        `QuestionBudgetExhausted` without mutating the ledger.
        """
        new_items: list[tuple[str, str, str]] = []
        result: list[QuestionRecord] = []
        seen_new_keys: set[str] = set()
        for qid, semantic_key, scope in items:
            if not qid or not semantic_key:
                raise ValueError("question_id and semantic_key must be non-empty")
            if qid in self.records:
                result.append(self.records[qid])
                continue
            existing = self._find_by_semantic_key(semantic_key)
            if existing is not None:
                result.append(existing)
                continue
            if semantic_key in seen_new_keys:
                continue
            seen_new_keys.add(semantic_key)
            new_items.append((qid, semantic_key, scope))

        if self.used_budget() + len(new_items) > self.max_questions:
            raise QuestionBudgetExhausted(
                f"task {self.task_id}: budget exhausted "
                f"({self.used_budget()} used + {len(new_items)} requested > {self.max_questions})"
            )

        for qid, semantic_key, scope in new_items:
            rec = QuestionRecord(
                question_id=qid,
                semantic_key=semantic_key,
                state="reserved",
                affected_scope=scope,
            )
            self.records[qid] = rec
            result.append(rec)
        return result

    def transition(
        self,
        question_id: str,
        new_state: str,
        *,
        answer_source: str | None = None,
        native_receipt_id: str | None = None,
    ) -> QuestionRecord:
        if new_state not in VALID_STATES:
            raise ValueError(f"invalid state: {new_state!r}")
        if question_id not in self.records:
            raise KeyError(f"unknown question_id: {question_id!r}")
        rec = self.records[question_id]
        if rec.state == "unknown" and new_state == "confirmed_not_emitted":
            raise ValueError(
                "unknown emission state cannot be auto-refunded without prior non-emission proof"
            )
        rec.state = new_state
        if answer_source is not None:
            rec.answer_source = answer_source
        if native_receipt_id is not None:
            rec.native_receipt_id = native_receipt_id
        return rec

    def to_dict(self) -> dict[str, object]:
        return {
            "workspace_id": self.workspace_id,
            "generation": self.generation,
            "task_id": self.task_id,
            "max_questions": self.max_questions,
            "records": {
                qid: {
                    "question_id": r.question_id,
                    "semantic_key": r.semantic_key,
                    "state": r.state,
                    "affected_scope": r.affected_scope,
                    "answer_source": r.answer_source,
                    "native_receipt_id": r.native_receipt_id,
                }
                for qid, r in self.records.items()
            },
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> QuestionLedger:
        records = {
            qid: QuestionRecord(**rec)
            for qid, rec in dict(data.get("records", {})).items()
        }
        return cls(
            workspace_id=str(data["workspace_id"]),
            generation=int(data["generation"]),
            task_id=str(data["task_id"]),
            max_questions=int(data["max_questions"]),
            records=records,
        )

    def save(self, path: Path) -> None:
        lock_path = path.with_suffix(path.suffix + ".lock")
        with advisory_file_lock(lock_path, exclusive=True, blocking=True):
            atomic_write_text_utf8_lf(
                path, json.dumps(self.to_dict(), indent=2, ensure_ascii=False) + "\n"
            )

    @classmethod
    def load(cls, path: Path) -> QuestionLedger:
        lock_path = path.with_suffix(path.suffix + ".lock")
        with advisory_file_lock(lock_path, exclusive=False, blocking=True):
            data = json.loads(path.read_text(encoding="utf-8"))
        return cls.from_dict(data)
