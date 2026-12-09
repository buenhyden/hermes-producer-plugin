#!/usr/bin/env python3
"""Task completion-time forecasts: validate the records and score them.

A Task may hold a `#### Forecast` table, fixed before its work starts, and a
`#### Forecast Outcome` table recorded afterwards (SDLC R28). The reader
checks shape, the commit order of each forecast against its start, and that
committed rows stay as they were. `score` reports descriptive coverage and
pinball loss per task type, time basis and unit; it never calls a result
calibrated, and cancelled, failed or incomplete outcomes stay apart.

Usage: `task_forecast.py check <task.md>...` or `task_forecast.py score`.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

FORECAST = (
    "Revision",
    "Scope",
    "Task Type",
    "Time Basis",
    "Unit",
    "Start",
    "End",
    "P30",
    "P50",
    "P80",
    "Reference Class",
    "Sample Size",
    "Confidence",
    "Assumptions",
    "Input",
    "Forecasted At",
)
OUTCOME = (
    "Revision",
    "Started At",
    "Finished At",
    "Outcome",
    "Actual",
    "User Wait",
    "Runner Wait",
    "Tokens and Cost",
)
QUANTILES = {"p30": 0.3, "p50": 0.5, "p80": 0.8}
OUTCOMES = {"completed", "cancelled", "failed", "incomplete"}
CONFIDENCE = {"uncalibrated", "empirically-evaluated"}
TASK_GLOB = "docs/03.specs/*/01.tasks/*.md"


def _table(text: str, heading: str) -> list[tuple[str, list[str]]] | None:
    """Rows after an exact H4 heading as (raw line, cells); None if absent."""
    try:
        from .common_document import role_view
    except ImportError:
        from common_document import role_view
    text = role_view(text)
    match = re.search(rf"(?m)^#### {re.escape(heading)}[ \t]*\n", text)
    if match is None:
        return None
    rows = []
    for line in text[match.end() :].splitlines():
        if not line.strip():
            if rows:
                break
            continue
        if not line.startswith("|"):
            break
        rows.append(
            (line.strip(), [c.strip() for c in line.strip().strip("|").split("|")])
        )
    return rows


def _records(text: str, heading: str, columns: tuple[str, ...], issues: list[str]):
    rows = _table(text, heading)
    if rows is None:
        return {}
    if len(rows) < 2 or tuple(rows[0][1]) != columns:
        issues.append(f"{heading} table needs the columns {', '.join(columns)}")
        return {}
    records = {}
    for line, cells in rows[2:]:
        if len(cells) != len(columns):
            issues.append(f"{heading} row has {len(cells)} cells: {line}")
            continue
        record = dict(zip(columns, cells), _line=line)
        if record["Revision"] in records:
            issues.append(f"{record['Revision']} appears twice in {heading}")
        records[record["Revision"]] = record
    return records


def _time(value: str) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.utcoffset() is not None else None


def _number(value: str) -> float | None:
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) is None:
        return None
    number = float(value)
    return number if math.isfinite(number) else None


def _whole(value: str) -> bool:
    return re.fullmatch(r"[0-9]+", value) is not None


def parse(text: str) -> tuple[dict, dict, list[str]]:
    """Return (forecasts, outcomes, issues) keyed by revision."""
    issues: list[str] = []
    forecasts = _records(text, "Forecast", FORECAST, issues)
    outcomes = _records(text, "Forecast Outcome", OUTCOME, issues)
    return forecasts, outcomes, issues


def _git(root: Path, *args: str) -> str | None:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def _first_commit_time(root: Path, relative: str, line: str) -> datetime | None:
    # A Task first committed before the Q07 cutover sat under `tasks/`.
    former = relative.replace("/01.tasks/", "/tasks/", 1)
    paths = (relative, former) if former != relative else (relative,)
    out = _git(root, "log", "--reverse", "--format=%aI", "-S", line, "--", *paths)
    first = (out or "").split("\n", 1)[0].strip()
    return _time(first) if first else None


def _forecast_shape(rev: str, row: dict, add) -> None:
    if row["Time Basis"] not in {"active", "elapsed"}:
        add(f"{rev} time basis must be active or elapsed")
    if row["Unit"] != "seconds":
        add(f"{rev} unit must be seconds")
    values = [_number(row[q.upper()]) for q in QUANTILES]
    if None in values:
        add(f"{rev} quantiles must be finite non-negative numbers")
    elif not values[0] <= values[1] <= values[2]:
        add(f"{rev} quantiles must satisfy P30 <= P50 <= P80")
    if not _whole(row["Sample Size"]):
        add(f"{rev} sample size must be a non-negative integer")
    if row["Confidence"] not in CONFIDENCE:
        add(f"{rev} confidence must be uncalibrated or empirically-evaluated")
    if _time(row["Forecasted At"]) is None:
        add(f"{rev} forecast time is not an ISO time with a zone")
    for column in ("Scope", "Task Type", "Start", "End", "Reference Class", "Input"):
        if not row[column] or row[column].casefold() in {"none", "todo", "tbd"}:
            add(f"{rev} {column} must be stated")


def _outcome(
    root: Path, relative: str, rev: str, row: dict, forecast: dict, add, new: bool
) -> None:
    if row["Outcome"] not in OUTCOMES:
        add(f"{rev} outcome must be one of {', '.join(sorted(OUTCOMES))}")
        return
    start, finish = _time(row["Started At"]), _time(row["Finished At"])
    if start is None or finish is None or finish < start:
        add(f"{rev} outcome needs ISO start and finish times in order")
        return
    forecasted = _time(forecast["Forecasted At"])
    if forecasted is not None and forecasted > start:
        add(f"{rev} outcome must not start before its forecast")
    if forecasted is not None and finish <= forecasted:
        add(f"{rev} outcome must finish after its forecast")
    # The proof is made when the outcome is first recorded; a later squash,
    # rebase or amend rewrites the row's first commit, not that record.
    if new:
        committed = _first_commit_time(root, relative, forecast["_line"])
        if committed is None or committed > start:
            add(f"{rev} forecast was not committed before its start")
    waits = 0
    for column in ("User Wait", "Runner Wait"):
        if _whole(row[column]):
            waits += int(row[column])
        elif row[column] != "unknown":
            add(f"{rev} {column} must be whole seconds or unknown")
    if row["Outcome"] != "completed":
        if row["Actual"] != "none":
            add(f"{rev} {row['Outcome']} outcome must have Actual none")
        return
    actual = _number(row["Actual"])
    if actual is None:
        add(f"{rev} completed outcome needs a non-negative Actual")
        return
    elapsed = (finish - start).total_seconds()
    if forecast["Time Basis"] == "elapsed" and abs(actual - elapsed) > 1:
        add(f"{rev} elapsed actual disagrees with its start and finish")
    if forecast["Time Basis"] == "active" and actual > elapsed - waits + 1:
        add(f"{rev} active actual exceeds its elapsed time")


def _earlier_samples(root: Path, row: dict) -> int:
    before = _time(row["Forecasted At"])
    count = 0
    for record in collect(root):
        finished = _time(record.get("finished_at") or "")
        if (
            record["outcome"] == "completed"
            and (record["task_type"], record["time_basis"], record["unit"])
            == (row["Task Type"], row["Time Basis"], row["Unit"])
            and before is not None
            and finished is not None
            and finished < before
        ):
            count += 1
    return count


def forecast_findings(root: Path, task: Path) -> list[str]:
    """Findings for one Task's forecast records; empty when it has none."""
    relative = task.resolve().relative_to(root.resolve()).as_posix()
    text = task.read_text(encoding="utf-8")
    forecasts, outcomes, issues = parse(text)
    add = issues.append
    head = _git(root, "show", f"HEAD:{relative}")
    old_forecasts, old_outcomes = parse(head)[:2] if head else ({}, {})
    if head:
        for name, old, new in (
            ("Forecast", old_forecasts, forecasts),
            ("Forecast Outcome", old_outcomes, outcomes),
        ):
            for rev, row in old.items():
                if rev not in new or new[rev]["_line"] != row["_line"]:
                    add(f"committed {name} row {rev} changed")
    for rev, row in forecasts.items():
        _forecast_shape(rev, row, add)
        if (
            row["Confidence"] == "empirically-evaluated"
            and _whole(row["Sample Size"])
            and rev not in old_forecasts
        ):
            need, found = int(row["Sample Size"]), _earlier_samples(root, row)
            if need < 1 or found < need:
                add(
                    f"{rev} empirically-evaluated needs {need} earlier completed samples; found {found}"
                )
    for rev, row in outcomes.items():
        if rev not in forecasts:
            add(f"{rev} outcome has no forecast revision")
        else:
            new = rev not in old_outcomes
            _outcome(root, relative, rev, row, forecasts[rev], add, new)
    return [f"{relative}: {issue}" for issue in issues]


def collect(root: Path) -> list[dict]:
    """Every forecast revision of every Task, joined to its outcome if any."""
    records = []
    for task in sorted(root.glob(TASK_GLOB)):
        forecasts, outcomes, _ = parse(task.read_text(encoding="utf-8"))
        for rev, row in forecasts.items():
            values = {q: _number(row[q.upper()]) for q in QUANTILES}
            outcome = outcomes.get(rev)
            records.append(
                {
                    "task": task.relative_to(root).as_posix(),
                    "revision": rev,
                    "task_type": row["Task Type"],
                    "time_basis": row["Time Basis"],
                    "unit": row["Unit"],
                    **values,
                    "outcome": outcome["Outcome"] if outcome else None,
                    "actual": _number(outcome["Actual"]) if outcome else None,
                    "finished_at": outcome["Finished At"] if outcome else None,
                }
            )
    return records


def score(records: list[dict]) -> dict:
    """Descriptive coverage and pinball loss per task type, time basis and unit."""
    groups: dict[tuple, dict] = defaultdict(
        lambda: {"done": [], "censored": Counter(), "open": 0}
    )
    for record in records:
        group = groups[(record["task_type"], record["time_basis"], record["unit"])]
        if record["outcome"] is None:
            group["open"] += 1
        elif record["outcome"] == "completed" and record["actual"] is not None:
            group["done"].append(record)
        else:
            group["censored"][record["outcome"]] += 1
    out = []
    for (task_type, basis, unit), group in sorted(groups.items()):
        done = group["done"]
        coverage = pinball = None
        if done:
            coverage = {
                q: sum(r["actual"] <= r[q] for r in done) / len(done) for q in QUANTILES
            }
            pinball = {
                q: sum((p - (r["actual"] < r[q])) * (r["actual"] - r[q]) for r in done)
                / len(done)
                for q, p in QUANTILES.items()
            }
        out.append(
            {
                "task_type": task_type,
                "time_basis": basis,
                "unit": unit,
                "n": len(done),
                "coverage": coverage,
                "pinball": pinball,
                "censored": dict(group["censored"]),
                "open": group["open"],
            }
        )
    return {
        "assessment": "DESCRIPTIVE_ONLY",
        "pinball_multiplier": 1,
        "groups": out,
        "limits": [
            "Statistics use completed outcomes only; cancelled, failed and incomplete counts show the selection bias.",
            "A small N matching a nominal quantile is not evidence of calibration.",
            "P30 to P80 is not a central 80% interval, and per-task P80 values do not sum to a parallel P80.",
            "Records are read as written; their timing claims are checked by the readiness reader, not here.",
        ],
    }


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parents[2]
    if argv[:1] == ["score"] and len(argv) == 1:
        print(json.dumps(score(collect(root)), indent=2))
        return 0
    if argv[:1] == ["check"] and len(argv) > 1:
        findings = [f for name in argv[1:] for f in forecast_findings(root, Path(name))]
        print("\n".join(findings) or "forecast records: no findings")
        return 1 if findings else 0
    print(__doc__.strip().splitlines()[-1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
