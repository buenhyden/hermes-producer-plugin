"""Read-only observation report over the existing analysis store and Tasks.

It links each run's state, time, input and CLI-reported cost, and each
candidate's chain from source events through review, Task and the Task's state
to its effect, without a new store. An unknown is null with a reason; a
cancelled, failed, skipped or no-call run is never counted as a model run's
duration, and an effect the records cannot measure stays unobserved.
"""

from __future__ import annotations

import json
import sqlite3
import statistics
from datetime import datetime
from pathlib import Path

SOURCE_TREES = ()
# Decided patterns are left out of later analysis and aggregation spans the
# whole live archive, so no existing record isolates recurrence after a Task.
UNMEASURABLE = "recurrence after the Task is not measurable from existing records"


def _seconds(start: str, end: str) -> float:
    return round(
        datetime.fromisoformat(end).timestamp()
        - datetime.fromisoformat(start).timestamp(),
        3,
    )


def _runs(db: sqlite3.Connection) -> dict:
    rows = db.execute(
        "SELECT state, started_at, finished_at, attempts, input_bytes, cost_usd"
        " FROM run"
    ).fetchall()
    states: dict[str, int] = {}
    unknown_cost: dict[str, int] = {}
    for state, *_, cost in rows:
        states[state] = states.get(state, 0) + 1
        if cost is None:
            unknown_cost[state] = unknown_cost.get(state, 0) + 1
    # A model run's duration: succeeded with at least one model attempt.
    seconds = [
        _seconds(start, end)
        for state, start, end, attempts, _, _ in rows
        if state == "succeeded" and attempts and start and end
    ]
    costs = [row[5] for row in rows if row[5] is not None]
    inputs = [row[4] for row in rows if row[4] is not None]
    none = {"value": None, "reason": "no run recorded it"}
    return {
        "by_state": states,
        "model_run_seconds": {
            "n": len(seconds),
            "min": min(seconds),
            "median": statistics.median(seconds),
            "max": max(seconds),
        }
        if seconds
        else {**none, "reason": "no succeeded run made a model call"},
        "cost": {
            "basis": "CLI-reported total_cost_usd per run, not billing",
            "usd_sum": round(sum(costs), 6) if costs else none,
            "runs_with_cost": len(costs),
            "runs_without_cost_by_state": unknown_cost,
        },
        "max_input_bytes": max(inputs) if inputs else none,
    }


def _task(root: Path, ref: object) -> tuple[str, str]:
    """The referenced Task's effective state and the reason an effect is unobserved."""
    try:
        path = (root / str(ref)).resolve()
        if not isinstance(ref, str):
            return "unavailable", "the Task reference is missing"
        if not path.is_relative_to(root.resolve()):
            return "unavailable", "the Task reference leaves the repository"
        source = path.read_text(encoding="utf-8")
        from task_evidence import effective_task  # only this report needs it

        task = effective_task(source, root=root, path=path)
    except Exception as error:  # noqa: BLE001 - report-only: one bad Task never aborts the rest
        return "unavailable", f"the Task is unreadable: {type(error).__name__}"
    if task.state != "completed" or not task.complete:
        return task.state, "the Task is not completed"
    return task.state, UNMEASURABLE


def report(db: sqlite3.Connection, root: Path) -> dict:
    chains = []
    for row in db.execute(
        "SELECT candidate_id, origin, source_refs, hypothesis, decision,"
        " decision_ref FROM candidate ORDER BY candidate_id"
    ):
        candidate, origin, refs, hypothesis, decision, ref = row
        try:
            sources = len(json.loads(refs))  # an erased candidate cites none
        except (TypeError, ValueError):
            sources = None
        chain = {
            "candidate_id": candidate,
            "origin": origin,
            "source_events": sources,
            "hypothesis": bool(hypothesis),
            "review": decision,
            "task": ref if decision == "task" else None,
        }
        if decision == "task":
            chain["task_state"], reason = _task(root, ref)
        else:
            reason = "awaiting review" if decision == "pending" else "not a Task"
        chain["effect"] = {"state": "unobserved", "reason": reason}
        chains.append(chain)
    reasons: dict[str, int] = {}
    for chain in chains:
        reason = chain["effect"]["reason"]
        reasons[reason] = reasons.get(reason, 0) + 1
    return {
        "runs": _runs(db),
        "funnel": {
            # A decided candidate expires 30 days after its decision, so this
            # is the current window, not a cumulative count.
            "candidates": len(chains),
            "reviewed": sum(c["review"] != "pending" for c in chains),
            "to_task": sum(c["task"] is not None for c in chains),
            "task_completed": reasons.get(UNMEASURABLE, 0),
            "unobserved_effects_by_reason": reasons,
        },
        "candidates": chains,
    }
