"""Task completion-time forecasts: records are fixed before work and scored apart.

Synthetic Tasks in a temporary Git repository; no live Spec Package is read.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import task_forecast  # noqa: E402

TASK = "docs/03.specs/0001-x/01.tasks/tsk-0001-x.md"
FORECAST_HEADER = (
    "| Revision | Scope | Task Type | Time Basis | Unit | Start | End | P30 | P50 "
    "| P80 | Reference Class | Sample Size | Confidence | Assumptions | Input "
    "| Forecasted At |\n| " + " | ".join(["---"] * 16) + " |\n"
)
OUTCOME_HEADER = (
    "| Revision | Started At | Finished At | Outcome | Actual | User Wait "
    "| Runner Wait | Tokens and Cost |\n| " + " | ".join(["---"] * 8) + " |\n"
)


def forecast_row(
    revision="r1",
    p=(60, 100, 150),
    basis="elapsed",
    unit="seconds",
    confidence="uncalibrated",
    sample=0,
    at="2026-01-01T00:00:00Z",
    task_type="docs",
):
    return (
        f"| {revision} | scope | {task_type} | {basis} | {unit} | first commit | final commit "
        f"| {p[0]} | {p[1]} | {p[2]} | class | {sample} | {confidence} | none | abc "
        f"| {at} |\n"
    )


def outcome_row(
    revision="r1",
    start="2026-01-01T01:00:00Z",
    finish="2026-01-01T01:01:40Z",
    outcome="completed",
    actual="100",
):
    return f"| {revision} | {start} | {finish} | {outcome} | {actual} | 0 | unknown | unknown |\n"


def body(forecasts: str, outcomes: str = "") -> str:
    text = (
        "## Scope\n\n### Inputs and Authority\n\n#### Forecast\n\n"
        + FORECAST_HEADER
        + forecasts
    )
    text += "\n## Execution Log\n\n### Work Performed\n\nWork.\n"
    if outcomes:
        text += "\n#### Forecast Outcome\n\n" + OUTCOME_HEADER + outcomes
    return text + "\n### Blockers and Decisions\n\nNone.\n"


class ForecastTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")
        self.git("config", "commit.gpgsign", "false")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str, date: str | None = None) -> None:
        env = dict(os.environ)
        if date:
            env["GIT_COMMITTER_DATE"] = env["GIT_AUTHOR_DATE"] = date
        subprocess.run(
            ["git", *args], cwd=self.root, check=True, env=env, capture_output=True
        )

    def write(self, text: str, commit_at: str | None = None) -> Path:
        path = self.root / TASK
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        if commit_at:
            self.git("add", "-A")
            self.git("commit", "-qm", "c", date=commit_at)
        return path

    def findings(self, path: Path) -> list[str]:
        return task_forecast.forecast_findings(self.root, path)

    def test_a_forecast_committed_before_its_start_passes(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        path = self.write(body(forecast_row(), outcome_row()))
        self.assertEqual(self.findings(path), [])

    def test_a_large_forecast_error_is_never_a_gate(self) -> None:
        # D11: error feeds later analysis (P13), never a commit block.
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        late = outcome_row(finish="2026-01-01T03:46:40Z", actual="10000")
        path = self.write(body(forecast_row(), late))
        self.assertEqual(self.findings(path), [])

    def test_a_forecast_recorded_by_its_start_commit_passes(self) -> None:
        # The row's start is the commit that records it, in the same second.
        at = "2026-01-01T01:00:00Z"
        self.write(body(forecast_row(at=at)), commit_at=at)
        path = self.write(body(forecast_row(at=at), outcome_row(start=at)))
        self.assertEqual(self.findings(path), [])

    def test_an_outcome_finishing_at_its_forecast_is_rejected(self) -> None:
        at = "2026-01-01T01:00:00Z"
        self.write(body(forecast_row(at=at)), commit_at=at)
        path = self.write(
            body(forecast_row(at=at), outcome_row(start=at, finish=at, actual="0"))
        )
        self.assertIn(
            "r1 outcome must finish after its forecast", "\n".join(self.findings(path))
        )

    def test_a_forecast_committed_after_its_start_is_rejected(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T02:00:00Z")
        path = self.write(body(forecast_row(), outcome_row()))
        self.assertIn(
            "r1 forecast was not committed before its start",
            "\n".join(self.findings(path)),
        )

    def test_an_uncommitted_forecast_with_an_outcome_is_rejected(self) -> None:
        path = self.write(body(forecast_row(), outcome_row()))
        self.assertIn(
            "r1 forecast was not committed before its start",
            "\n".join(self.findings(path)),
        )

    def test_shape_errors_are_rejected(self) -> None:
        cases = {
            "r1 quantiles must satisfy P30 <= P50 <= P80": forecast_row(
                p=(60, 200, 150)
            ),
            "r1 unit must be seconds": forecast_row(unit="minutes"),
            "r1 time basis must be active or elapsed": forecast_row(basis="wall"),
            "r1 forecast time is not an ISO time with a zone": forecast_row(
                at="yesterday"
            ),
        }
        for expected, row in cases.items():
            with self.subTest(expected):
                path = self.write(body(row))
                self.assertIn(expected, "\n".join(self.findings(path)))

    def test_an_edited_committed_row_is_rejected(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        path = self.write(body(forecast_row(p=(60, 100, 900))))
        self.assertIn(
            "committed Forecast row r1 changed", "\n".join(self.findings(path))
        )

    def test_outcome_errors_are_rejected(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        cases = {
            "r2 outcome has no forecast revision": outcome_row(revision="r2"),
            "r1 elapsed actual disagrees with its start and finish": outcome_row(
                actual="50"
            ),
            "r1 cancelled outcome must have Actual none": outcome_row(
                outcome="cancelled"
            ),
            "r1 outcome must not start before its forecast": outcome_row(
                start="2025-12-31T00:00:00Z", finish="2025-12-31T00:01:40Z"
            ),
        }
        for expected, row in cases.items():
            with self.subTest(expected):
                path = self.write(body(forecast_row(), row))
                self.assertIn(expected, "\n".join(self.findings(path)))

    def test_an_active_actual_cannot_exceed_its_elapsed_time(self) -> None:
        self.write(body(forecast_row(basis="active")), commit_at="2026-01-01T00:30:00Z")
        path = self.write(body(forecast_row(basis="active"), outcome_row(actual="500")))
        self.assertIn(
            "r1 active actual exceeds its elapsed time", "\n".join(self.findings(path))
        )

    def test_an_empirical_label_needs_earlier_scored_samples(self) -> None:
        row = forecast_row(confidence="empirically-evaluated", sample=3)
        path = self.write(body(row))
        self.assertIn(
            "r1 empirically-evaluated needs 3 earlier completed samples; found 0",
            "\n".join(self.findings(path)),
        )

    def test_a_rewritten_history_keeps_a_recorded_outcome_valid(self) -> None:
        # A squash or rebase dates the row's first commit after the start;
        # the proof was made when the outcome was recorded, so it still holds.
        path = self.write(
            body(forecast_row(), outcome_row()), commit_at="2026-01-02T00:00:00Z"
        )
        self.assertEqual(self.findings(path), [])

    def test_an_active_actual_within_its_elapsed_time_passes(self) -> None:
        self.write(body(forecast_row(basis="active")), commit_at="2026-01-01T00:30:00Z")
        path = self.write(body(forecast_row(basis="active"), outcome_row(actual="90")))
        self.assertEqual(self.findings(path), [])

    def test_more_shape_errors_are_rejected(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        cases = {
            "r1 appears twice in Forecast": (forecast_row() + forecast_row(), ""),
            "r1 completed outcome needs a non-negative Actual": (
                forecast_row(),
                outcome_row(actual="none"),
            ),
            "r1 quantiles must be finite non-negative numbers": (
                forecast_row(p=("1_0", 100, 150)),
                "",
            ),
            "r1 User Wait must be whole seconds or unknown": (
                forecast_row(),
                outcome_row().replace("| 0 |", "| soon |"),
            ),
        }
        for expected, (forecasts, outcomes) in cases.items():
            with self.subTest(expected):
                path = self.write(body(forecasts, outcomes))
                self.assertIn(expected, "\n".join(self.findings(path)))

    def test_an_edited_or_removed_committed_outcome_is_rejected(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        self.write(
            body(forecast_row(), outcome_row()), commit_at="2026-01-01T01:02:00Z"
        )
        for edited in (outcome_row(actual="90", finish="2026-01-01T01:01:30Z"), ""):
            with self.subTest(edited=edited):
                path = self.write(body(forecast_row(), edited))
                self.assertIn(
                    "committed Forecast Outcome row r1 changed",
                    "\n".join(self.findings(path)),
                )

    def test_an_empirical_label_counts_earlier_completed_samples(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        self.write(
            body(forecast_row(), outcome_row()), commit_at="2026-01-01T02:00:00Z"
        )
        later = forecast_row(
            revision="r2",
            confidence="empirically-evaluated",
            sample=1,
            at="2026-01-02T00:00:00Z",
        )
        path = self.write(body(forecast_row() + later, outcome_row()))
        self.assertEqual(self.findings(path), [])
        records = task_forecast.collect(self.root)
        self.assertEqual(
            [(r["revision"], r["outcome"]) for r in records],
            [("r1", "completed"), ("r2", None)],
        )

    def test_removing_both_committed_tables_is_rejected(self) -> None:
        self.write(
            body(forecast_row(), outcome_row()), commit_at="2026-01-01T02:00:00Z"
        )
        path = self.write("## Scope\n\nNo forecast.\n")
        joined = "\n".join(self.findings(path))
        self.assertIn("committed Forecast row r1 changed", joined)
        self.assertIn("committed Forecast Outcome row r1 changed", joined)

    def test_a_recorded_wait_tightens_the_active_bound(self) -> None:
        self.write(body(forecast_row(basis="active")), commit_at="2026-01-01T00:30:00Z")
        waited = outcome_row(actual="90").replace("| 0 | unknown |", "| 30 | unknown |")
        path = self.write(body(forecast_row(basis="active"), waited))
        self.assertIn(
            "r1 active actual exceeds its elapsed time", "\n".join(self.findings(path))
        )

    def test_only_matching_earlier_samples_count(self) -> None:
        self.write(body(forecast_row()), commit_at="2026-01-01T00:30:00Z")
        self.write(
            body(forecast_row(), outcome_row()), commit_at="2026-01-01T02:00:00Z"
        )
        cases = {
            "other type": forecast_row(
                revision="r2",
                confidence="empirically-evaluated",
                sample=1,
                at="2026-01-02T00:00:00Z",
                task_type="code",
            ),
            "other basis": forecast_row(
                revision="r2",
                confidence="empirically-evaluated",
                sample=1,
                at="2026-01-02T00:00:00Z",
                basis="active",
            ),
            "before finish": forecast_row(
                revision="r2",
                confidence="empirically-evaluated",
                sample=1,
                at="2026-01-01T01:00:30Z",
            ),
        }
        for name, later in cases.items():
            with self.subTest(name):
                path = self.write(body(forecast_row() + later, outcome_row()))
                self.assertIn(
                    "r2 empirically-evaluated needs 1 earlier completed samples; found 0",
                    "\n".join(self.findings(path)),
                )


class ScoreTests(unittest.TestCase):
    def record(self, actual, outcome="completed", basis="elapsed", task_type="docs"):
        return {
            "task": "t",
            "revision": "r1",
            "task_type": task_type,
            "time_basis": basis,
            "unit": "seconds",
            "p30": 60.0,
            "p50": 100.0,
            "p80": 150.0,
            "outcome": outcome,
            "actual": actual,
        }

    def test_groups_coverage_pinball_and_censored_counts(self) -> None:
        result = task_forecast.score(
            [
                self.record(80.0),
                self.record(200.0),
                self.record(None, "cancelled"),
                self.record(90.0, basis="active"),
            ]
        )
        self.assertEqual(result["assessment"], "DESCRIPTIVE_ONLY")
        self.assertNotIn("calibrated", str(result).replace("uncalibrated", ""))
        groups = {(g["task_type"], g["time_basis"]): g for g in result["groups"]}
        elapsed = groups[("docs", "elapsed")]
        self.assertEqual(elapsed["n"], 2)
        self.assertEqual(elapsed["censored"], {"cancelled": 1})
        self.assertEqual(elapsed["coverage"], {"p30": 0.0, "p50": 0.5, "p80": 0.5})
        # L_p(y, q) = (p - 1[y < q]) * (y - q); y=80 and y=200 against q50=100.
        self.assertAlmostEqual(elapsed["pinball"]["p50"], (0.5 * 20 + 0.5 * 100) / 2)
        self.assertEqual(groups[("docs", "active")]["n"], 1)

    def test_no_completed_sample_reports_n_zero_without_statistics(self) -> None:
        result = task_forecast.score([self.record(None, "failed")])
        group = result["groups"][0]
        self.assertEqual(
            (group["n"], group["coverage"], group["pinball"]), (0, None, None)
        )
        self.assertEqual(group["censored"], {"failed": 1})


if __name__ == "__main__":
    unittest.main()
