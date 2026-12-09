#!/usr/bin/env python3
"""Analyze the session capture archive on a schedule and keep improvement candidates.

`run` collects the capture spool, aggregates repeated prompts, capture gaps,
failed turns and broken lines deterministically, sends a bounded redacted
input to the one approved model path (headless Claude Code with no tools and a
per-attempt budget) and stores the resulting candidates with their
`capture:<event_id>` sources. One run holds the lease at a time; a fencing
token guards its commit; a scheduled slot is analyzed once; a run killed
midway is marked abandoned by the next one; retries are bounded; a cancel
stops the model call. A candidate is never policy, memory or acceptance until
`decide --apply` records the user's review. The analyzer writes only its own
database under `.workspace-capture/` and never edits rules, Skills, checks or
settings. `install-timer` writes the systemd user timer the user approved.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import os
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.parse
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

_SPEC = importlib.util.spec_from_file_location(
    "session_capture", Path(__file__).with_name("session-capture.py")
)
assert _SPEC is not None and _SPEC.loader is not None
capture = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(capture)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from session_analysis_promotion import (
    OUTBOX_DDL,
    cancel_promotions,
    connect_analysis,
    migrate_analysis,
)
from session_analysis_promotion import analysis_backup_guard as _analysis_backup_guard
from session_analysis_promotion import (
    decide as decide_reviewed,
)
from session_analysis_effects import report as effects_report
from session_analysis_support import (
    COST_CAP_USD,
    LIVE,
    MAX_PATTERNS,
    SYSTEM,
    AnalysisError,
    aggregate,
    build_input,
    candidates_from,
    expire_candidates,
    model_candidates,
    model_command,
    parse_reply,
    pattern_id,
    purge_withdrawn,
    require_claude,
    store_candidates,
    units,
)

analysis_backup_guard = _analysis_backup_guard

DB_NAME = "analysis.sqlite3"
LOCK = "analysis.lock"
# D10: a persisted summary field is re-redacted and capped in UTF-8 bytes.
SUMMARY_MAX_BYTES = 4 << 10
SCHEMA = 2
# Edition 2: 64 KiB per call; failures of the 200 KiB edition no longer count.
EDITION = "2"
# The user's decisions of 2026-11-18: one daily slot and a per-attempt cap.
TIMEZONE = "Asia/Seoul"
SLOT_HOUR = 3
ON_CALENDAR = f"*-*-* {SLOT_HOUR:02d}:00:00 {TIMEZONE}"
ATTEMPTS = 3
BACKOFF = (30.0, 120.0)
ATTEMPT_TIMEOUT = 600.0
COLLECT_TIMEOUT = 120.0
OVERDUE = timedelta(hours=36)
STUCK = timedelta(hours=2)
NO_RETRY = ("error_max_budget_usd", "ANALYSIS_OUTPUT", "ANALYSIS_MISSING")
DONE = ("succeeded", "skipped")
# A slot is analyzed once even when its input was given up on.
SLOT_DONE = (*DONE, "gave_up")
ALERT = ("failed", "abandoned", "stopped", "gave_up")
# Runs whose model answered this input unusably before its call is skipped.
# A missing binary, login, network, timeout or internal error never counts.
GIVE_UP = 3
POISON = ("ANALYSIS_OUTPUT", "error_max_budget_usd")
DECISIONS = ("memory", "task", "rejected")

TABLES = (
    """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS run(
  run_id INTEGER PRIMARY KEY AUTOINCREMENT, analysis_key TEXT, trigger TEXT NOT NULL,
  slot TEXT, missed_slots INTEGER, state TEXT NOT NULL, fence INTEGER,
  started_at TEXT NOT NULL, finished_at TEXT, batches INTEGER, events INTEGER,
  input_bytes INTEGER, truncated INTEGER, attempts INTEGER, cost_usd REAL,
  candidates INTEGER, dropped INTEGER, error TEXT, pid INTEGER);
CREATE TABLE IF NOT EXISTS analyzed_batch(name TEXT PRIMARY KEY, run_id INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS partial_batch(name TEXT PRIMARY KEY, sent INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS candidate(
  candidate_id TEXT PRIMARY KEY, origin TEXT NOT NULL, run_id INTEGER NOT NULL,
  problem TEXT NOT NULL, source_refs TEXT NOT NULL, frequency INTEGER NOT NULL,
  conditions TEXT NOT NULL, proposal TEXT NOT NULL, risk TEXT NOT NULL,
  acceptance_test TEXT NOT NULL, hypothesis INTEGER NOT NULL,
  decision TEXT NOT NULL DEFAULT 'pending', decision_ref TEXT, decided_at TEXT,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1);
"""
    + OUTBOX_DDL
)
RUN_COLUMNS = ("run_id", "trigger", "slot", "missed_slots", "state", "started_at", "finished_at", "batches", "events", "input_bytes", "truncated", "attempts", "cost_usd", "candidates", "dropped", "error")  # fmt: skip
CANDIDATE_COLUMNS = ("candidate_id", "origin", "run_id", "problem", "source_refs", "frequency", "conditions", "proposal", "risk", "acceptance_test", "hypothesis", "decision", "decision_ref", "decided_at", "revision")  # fmt: skip


class Cancelled(Exception):
    """`state` is `cancelled` for the user's cancel and `stopped` for SIGTERM."""

    def __init__(self, state: str) -> None:
        super().__init__(state)
        self.state = state


def _die_with_parent() -> None:
    """Have the kernel kill the model call if this run is killed (Linux)."""
    with contextlib.suppress(Exception):
        import ctypes

        ctypes.CDLL(None, use_errno=True).prctl(1, signal.SIGKILL)  # PR_SET_PDEATHSIG


def _now() -> datetime:
    return datetime.now(UTC)


def _iso(moment: datetime) -> str:
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def clean_summary(text: str) -> str:
    """Re-redact a summary field, then cap it in UTF-8 bytes (D10 order)."""
    return capture.cap_utf8(capture.redact(text)[0], SUMMARY_MAX_BYTES)[0]


def _parse(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def _total(costs: list[float | None]) -> float | None:
    """Sum the measured costs; an unmeasured cost stays null, never zero."""
    known = [c for c in costs if c is not None]
    return round(sum(known), 6) if known else None


def slot_for(moment: datetime) -> datetime:
    """Return the latest scheduled slot at or before `moment`, in the approved zone."""
    local = moment.astimezone(ZoneInfo(TIMEZONE))
    slot = local.replace(hour=SLOT_HOUR, minute=0, second=0, microsecond=0)
    if local < slot:
        slot -= timedelta(days=1)
    return slot


def workspace(cwd: Path, create: bool = False) -> tuple[Path, Path]:
    common = capture.git_common_dir(cwd)
    directory = (
        capture.capture_dir(common, create=True)
        if create
        else common.parent / capture.CAPTURE_DIR
    )
    return common.parent, directory


def connect(
    directory: Path, readonly: bool = False, create: bool = True
) -> sqlite3.Connection:
    return connect_analysis(directory, DB_NAME, SCHEMA, TABLES, readonly, create)


def _meta(db: sqlite3.Connection, key: str) -> str | None:
    row = db.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
    return row[0] if row else None


def _set_meta(db: sqlite3.Connection, key: str, value: str) -> None:
    db.execute("INSERT OR REPLACE INTO meta VALUES(?, ?)", (key, value))


def _capture_db(directory: Path) -> sqlite3.Connection | None:
    path = directory / capture.DB_NAME
    if not path.is_file() or path.is_symlink():
        return None
    return sqlite3.connect(_ro_uri(path), uri=True, timeout=5)


def _ro_uri(path: Path) -> str:
    return f"file:{urllib.parse.quote(str(path))}?mode=ro"


class Run:
    """One leased analysis run; `check` raises Cancelled when it must stop."""

    def __init__(self, db: sqlite3.Connection, run_id: int, fence: int) -> None:
        self.db, self.run_id, self.fence = db, run_id, fence
        self.stop = False
        self.costs: list[float | None] = []

    def check(self) -> None:
        if self.stop:
            raise Cancelled("stopped")
        if _meta(self.db, "cancel") == str(self.fence):
            raise Cancelled("cancelled")

    def sleep(self, seconds: float) -> None:
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            self.check()
            time.sleep(min(0.2, max(0.0, deadline - time.monotonic())))
        self.check()

    def attempt(self, text: str) -> tuple[dict, float | None]:
        command = model_command()
        with (
            tempfile.TemporaryDirectory(prefix="session-analysis-") as scratch,
            tempfile.TemporaryFile() as stdin,
        ):
            stdin.write(text.encode())
            stdin.seek(0)
            # The working directory stays empty, so nothing project-scoped loads.
            proc = subprocess.Popen(
                command,
                cwd=scratch,
                stdin=stdin,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
                preexec_fn=_die_with_parent,  # noqa: PLW1509 - no threads here
            )
            try:
                deadline = time.monotonic() + ATTEMPT_TIMEOUT
                while True:
                    try:
                        out, _ = proc.communicate(timeout=0.2)
                        break
                    except subprocess.TimeoutExpired:
                        self.check()
                        if time.monotonic() > deadline:
                            raise AnalysisError(
                                "ANALYSIS_TIMEOUT", "the model call timed out"
                            ) from None
            finally:
                if proc.poll() is None:
                    with contextlib.suppress(ProcessLookupError):
                        os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
        return parse_reply(out)

    def analyze(self, text: str) -> tuple[dict, int]:
        costs = self.costs
        for attempt in range(ATTEMPTS):
            self.check()
            try:
                parsed, cost = self.attempt(text)
            except AnalysisError as error:
                costs.append(error.cost)
                # The provider checks its budget after a turn, so one call can
                # overshoot it; no further attempt starts once the run reached it.
                spent = _total(costs) or 0.0
                if (
                    error.code in NO_RETRY
                    or attempt + 1 == ATTEMPTS
                    or spent >= COST_CAP_USD
                ):
                    raise
                delay = os.environ.get("SESSION_ANALYSIS_BACKOFF")
                self.sleep(float(delay) if delay is not None else BACKOFF[attempt])
                continue
            costs.append(cost)
            return parsed, attempt + 1
        raise AssertionError("unreachable")


def _finish(db: sqlite3.Connection, run_id: int, state: str, **fields) -> None:
    fields["finished_at"] = _iso(_now())
    sets = ", ".join(f"{k}=?" for k in fields)
    db.execute(
        f"UPDATE run SET state=?, {sets} WHERE run_id=?",  # nosec B608
        (state, *fields.values(), run_id),
    )


def _collect(root: Path) -> None:
    script = Path(__file__).with_name("session-capture.py")
    with contextlib.suppress(subprocess.TimeoutExpired, OSError):
        subprocess.run(
            [sys.executable, str(script), "collect", "--quiet"],
            cwd=root,
            capture_output=True,
            timeout=COLLECT_TIMEOUT,
            check=False,
        )


def run(cwd: Path, trigger: str, moment: datetime | None = None) -> tuple[int, dict]:
    root, directory = workspace(cwd, create=True)
    moment = moment or _now()
    db = connect(directory)
    try:
        lease = capture.exclusive(directory, LOCK, wait=0)
        try:
            lease.__enter__()
        except capture.CaptureError:
            db.execute(
                "INSERT INTO run(trigger, state, started_at, finished_at, pid)"
                " VALUES(?, 'busy', ?, ?, ?)",
                (trigger, _iso(moment), _iso(moment), os.getpid()),
            )
            return 0, {"state": "busy"}
        try:
            return _leased(db, root, directory, trigger, moment)
        finally:
            lease.__exit__(None, None, None)
    finally:
        db.close()


def _leased(db, root: Path, directory: Path, trigger: str, moment: datetime):
    db.execute("BEGIN IMMEDIATE")
    fence = int(_meta(db, "fence") or 0) + 1
    _set_meta(db, "fence", str(fence))
    # Holding the lease proves every older running row lost its process.
    db.execute(
        "UPDATE run SET state='abandoned', finished_at=?,"
        " error='process ended without finishing' WHERE state='running'",
        (_iso(moment),),
    )
    slot = missed = None
    if trigger == "scheduled":
        slot_at = slot_for(moment)
        slot = _iso(slot_at)
        marks = ",".join("?" * len(SLOT_DONE))
        done = db.execute(
            f"SELECT 1 FROM run WHERE trigger='scheduled' AND slot=? AND state IN ({marks})",  # nosec B608
            (slot, *SLOT_DONE),
        ).fetchone()
        if done:
            db.execute(
                "INSERT INTO run(trigger, slot, state, fence, started_at, finished_at, pid)"
                " VALUES('scheduled', ?, 'duplicate', ?, ?, ?, ?)",
                (slot, fence, _iso(moment), _iso(moment), os.getpid()),
            )
            db.execute("COMMIT")
            return 0, {"state": "duplicate", "slot": slot}
        last = db.execute(
            f"SELECT MAX(slot) FROM run WHERE trigger='scheduled' AND state IN ({marks})",  # nosec B608
            SLOT_DONE,
        ).fetchone()[0]
        if last:
            missed = max(0, round((slot_at - _parse(last)) / timedelta(days=1)) - 1)
    run_id = db.execute(
        "INSERT INTO run(trigger, slot, missed_slots, state, fence, started_at, pid)"
        " VALUES(?, ?, ?, 'running', ?, ?, ?)",
        (trigger, slot, missed, fence, _iso(moment), os.getpid()),
    ).lastrowid
    db.execute("COMMIT")
    job = Run(db, int(run_id or 0), fence)
    previous = signal.signal(signal.SIGTERM, lambda *_: setattr(job, "stop", True))
    summary: dict = {"run_id": run_id, "slot": slot, "missed_slots": missed}
    try:
        _collect(root)
        job.check()
        return _analyze(db, job, root, directory, slot, summary)
    except Cancelled as stop:
        reason = (
            "cancelled by the user"
            if stop.state == "cancelled"
            else "stopped by SIGTERM"
        )
        _end(db, job, stop.state, reason)
        return 1, {**summary, "state": stop.state}
    except AnalysisError as error:
        _end(db, job, "failed", f"{error.code}: {error}")
        return 1, {**summary, "state": "failed", "error": error.code}
    except Exception as error:  # noqa: BLE001 - record any failure, never leave it running
        _end(db, job, "failed", f"ANALYSIS_INTERNAL: {type(error).__name__}: {error}")
        return 1, {**summary, "state": "failed", "error": "ANALYSIS_INTERNAL"}
    finally:
        signal.signal(signal.SIGTERM, previous)


def _end(db, job: Run, state: str, error: str) -> None:
    if db.in_transaction:
        db.execute("ROLLBACK")
    attempts = len(job.costs) or None
    _finish(
        db,
        job.run_id,
        state,
        attempts=attempts,
        cost_usd=_total(job.costs),
        error=error,
    )


def _analyze(db, job: Run, root: Path, directory: Path, slot, summary: dict):
    summary["expired_candidates"] = expire_candidates(db, _now())
    cdb = _capture_db(directory)
    if cdb is None:
        _finish(
            db, job.run_id, "skipped", batches=0, events=0, error="no capture archive"
        )
        return 0, {**summary, "state": "skipped"}
    try:
        purge_withdrawn(db, cdb)
        seen = {r[0] for r in db.execute("SELECT name FROM analyzed_batch")}
        batches = [
            r[0]
            for r in cdb.execute("SELECT name FROM batch ORDER BY collected_at, name")
            if r[0] not in seen
        ]
        summary["backlog_batches"] = len(batches)  # one call a day; D10 gaps below
        if not batches:
            _finish(
                db, job.run_id, "skipped", batches=0, events=0, error="no new input"
            )
            return 0, {**summary, "state": "skipped"}
        decided = {
            r[0]
            for r in db.execute(
                "SELECT candidate_id FROM candidate WHERE decision!='pending'"
            )
        }
        patterns = [
            p
            for p in aggregate(cdb, capture.PROMPT, capture.session_status)
            if pattern_id(p) not in decided
        ][:MAX_PATTERNS]
        sent = dict(db.execute("SELECT name, sent FROM partial_batch").fetchall())
        text, allowed, covered, cursor, truncated = build_input(
            cdb, batches, patterns, sent
        )
        gaps = [b for b in covered if cdb.execute("SELECT MAX(s.withdrawn_at IS NOT NULL OR e.detail LIKE '{\"content_state\":\"content_expired\"%'), MAX(s.withdrawn_at IS NULL AND e.text IS NOT NULL) FROM event e JOIN session s USING(provider, session_id) WHERE e.batch=?", (b,)).fetchone() == (1, 0)]  # fmt: skip
    finally:
        cdb.close()
    # The key names where the input starts, not the slot, so repeated unusable
    # answers on it are countable even while later batches keep arriving.
    key = capture.digest(
        [str(root), batches[0], sent.get(batches[0], -1), EDITION, SYSTEM]
    )
    marks = " OR ".join("error LIKE ?" for _ in POISON)
    failures = db.execute(
        f"SELECT COUNT(*) FROM run WHERE analysis_key=? AND state='failed' AND ({marks})",  # nosec B608
        (key, *(f"{code}:%" for code in POISON)),
    ).fetchone()[0]
    batches = covered + ([cursor[0]] if cursor else [])
    db.execute(
        "UPDATE run SET analysis_key=?, batches=?, events=?, input_bytes=?, truncated=?"
        " WHERE run_id=?",
        (
            key,
            len(batches),
            len(allowed),
            len(text.encode()),
            int(truncated),
            job.run_id,
        ),
    )
    state, note, attempts, found, dropped = "succeeded", None, 0, [], 0
    if gaps:
        note = f"{len(gaps)} batches had no live text (expired or withdrawn)"
    if failures >= GIVE_UP:
        state = "gave_up"
        note = f"model analysis skipped after {failures} failed runs on this input"
        # Give up only the batch the failed runs started from; the rest stays pending.
        covered = covered[:1]
        batches = covered + ([cursor[0]] if cursor else [])
    elif json.loads(text)["events"]:
        parsed, attempts = job.analyze(text)
        job.check()
        found, dropped = model_candidates(parsed, allowed, clean_summary)
    items = candidates_from(patterns) + found
    db.execute("BEGIN IMMEDIATE")
    try:
        if _meta(db, "fence") != str(job.fence):
            raise AnalysisError("ANALYSIS_FENCED", "a newer run holds the lease")
        store_candidates(db, job.run_id, items, _iso(_now()))
        db.executemany(
            "INSERT OR IGNORE INTO analyzed_batch VALUES(?, ?)",
            [(b, job.run_id) for b in covered],
        )
        db.executemany(
            "DELETE FROM partial_batch WHERE name=?", [(b,) for b in covered]
        )
        if cursor:
            db.execute("INSERT OR REPLACE INTO partial_batch VALUES(?, ?)", cursor)
        _finish(
            db,
            job.run_id,
            state,
            attempts=attempts,
            cost_usd=_total(job.costs),
            candidates=len(items),
            dropped=dropped,
            error=note,
            batches=len(batches),
        )
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise
    return 0, {
        **summary,
        "state": state,
        "candidates": len(items),
        "dropped": dropped,
        "backlog_remaining": summary["backlog_batches"] - len(covered),
        "cost_usd": _total(job.costs),
    }


def cancel(cwd: Path) -> dict:
    _, directory = workspace(cwd, create=False)
    db = connect(directory, create=False)
    try:
        row = db.execute(
            "SELECT run_id, fence FROM run WHERE state='running' ORDER BY run_id DESC"
        ).fetchone()
        if not row:
            return {"cancelled": False}
        _set_meta(db, "cancel", str(row[1]))
        return {"cancelled": True, "run_id": row[0]}
    finally:
        db.close()


def status(
    cwd: Path, moment: datetime | None = None, readonly: bool = False, effects=False
) -> dict:
    root, directory = workspace(cwd, create=False)
    moment = moment or _now()
    db = connect(directory, readonly)
    try:
        runs = [
            dict(zip(RUN_COLUMNS, r, strict=True))
            for r in db.execute(
                f"SELECT {', '.join(RUN_COLUMNS)} FROM run ORDER BY run_id DESC LIMIT 10"  # nosec B608
            )
        ]
        success = db.execute(
            "SELECT MAX(finished_at) FROM run WHERE state IN ('succeeded', 'skipped')"
        ).fetchone()[0]
        failures = 0
        for (state,) in db.execute(
            "SELECT state FROM run WHERE state NOT IN ('busy', 'duplicate', 'running')"
            " ORDER BY run_id DESC"
        ):
            if state in DONE:
                break
            failures += state in ALERT
        timer = _meta(db, "timer_installed_at")
        since = max(filter(None, (success, timer)), default=None)
        stuck = db.execute(
            "SELECT 1 FROM run WHERE state='running' AND started_at < ?",
            (_iso(moment - STUCK),),
        ).fetchone()
        pending = db.execute(
            "SELECT COUNT(*) FROM candidate WHERE decision='pending'"
        ).fetchone()[0]
        return {
            "timer": _meta(db, "timer_unit"),
            "last_success": success,
            "consecutive_failures": failures,
            "overdue": bool(timer and since and moment - _parse(since) > OVERDUE),
            "stuck": bool(stuck),
            "pending_candidates": pending,
            "runs": runs,
        } | ({"effects": effects_report(db, root)} if effects else {})
    finally:
        db.close()


def notice(cwd: Path) -> str:
    """One line for a session start when the last run failed, stalled or is overdue."""
    try:
        common = capture.git_common_dir(cwd)
        if not (common.parent / capture.CAPTURE_DIR / DB_NAME).is_file():
            return ""
        report = status(cwd, readonly=True)
    except Exception:  # noqa: BLE001 - a session start must never fail on this
        return ""
    problems = []
    last = next(
        (r for r in report["runs"] if r["state"] not in ("busy", "duplicate")), None
    )
    if last and last["state"] in ALERT:
        detail = " ".join(str(last["error"] or "no detail").split())[:160]
        problems.append(f"last run {last['state']} ({detail})")
    if report["stuck"]:
        problems.append("a run has been running for over 2 hours")
    if report["overdue"]:
        problems.append(
            f"no successful run since {report['last_success'] or 'install'}"
        )
    if not problems:
        return ""
    return (
        "Session analysis: "
        + "; ".join(problems)
        + ". See python3 scripts/harness/session-analysis.py status"
    )


def candidates(cwd: Path, include_all: bool) -> list[dict]:
    _, directory = workspace(cwd, create=False)
    db = connect(directory, create=False)
    try:
        _purge(db, directory)
        where = "" if include_all else " WHERE decision='pending'"
        out = []
        for row in db.execute(
            f"SELECT {', '.join(CANDIDATE_COLUMNS)} FROM candidate{where}"  # nosec B608
            " ORDER BY frequency DESC, candidate_id"
        ):
            item = dict(zip(CANDIDATE_COLUMNS, row, strict=True))
            item["source_refs"] = json.loads(item["source_refs"])
            item["hypothesis"] = bool(item["hypothesis"])
            out.append(item)
        return out
    finally:
        db.close()


def _purge(db: sqlite3.Connection, directory: Path) -> None:
    cdb = _capture_db(directory)
    if cdb is not None:
        try:
            purge_withdrawn(db, cdb)
        finally:
            cdb.close()


def decide(
    cwd: Path,
    candidate_id: str,
    to: str,
    ref: str | None,
    source: str | None,
    apply: bool,
    expected_revision: int | None = None,
) -> dict:
    """Record a reviewed revision and resume a frozen memory promotion if needed."""
    root, directory = workspace(cwd, create=False)
    db = connect(directory, create=False)
    try:
        _purge(db, directory)
        return decide_reviewed(
            db, cwd, root, directory, candidate_id, to, ref, source, apply,
            expected_revision, capture, LOCK, _iso(_now()),
        )  # fmt: skip
    finally:
        db.close()


def cancel_memory_promotions(directory: Path, memory_id: str, erased_at: str) -> int:
    """Scrub frozen requests during erase; never create an analysis database."""
    return cancel_promotions(directory, memory_id, erased_at, capture, LOCK, DB_NAME)  # fmt: skip


def migrate(cwd: Path, *, apply: bool = False) -> dict:
    directory = capture.git_common_dir(cwd).parent / capture.CAPTURE_DIR
    return migrate_analysis(directory, apply=apply, lock_name=LOCK, db_name=DB_NAME, wait=capture.LOCK_WAIT)  # fmt: skip


def _systemctl(*args: str) -> None:
    result = subprocess.run(
        ["systemctl", "--user", *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    if result.returncode:
        raise AnalysisError(
            "ANALYSIS_TIMER", result.stderr.strip() or "systemctl failed"
        )


def install_timer(cwd: Path, on_calendar: str, remove: bool, apply: bool) -> dict:
    root = capture.git_common_dir(cwd).parent
    name, files = units(root, on_calendar, Path(__file__).resolve())
    base = (
        Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        / "systemd/user"
    )
    plan = {"unit": name, "directory": str(base), "remove": remove, "applied": apply}
    if not apply:
        return {**plan, "files": files}
    directory = capture.capture_dir(root / ".git", create=True)
    if not remove:
        require_claude()
    db = connect(directory)
    try:
        if remove:
            with contextlib.suppress(AnalysisError):
                _systemctl("disable", "--now", f"{name}.timer")
            for file in files:
                with contextlib.suppress(FileNotFoundError):
                    (base / file).unlink()
            db.execute(
                "DELETE FROM meta WHERE key IN ('timer_unit', 'timer_installed_at')"
            )
            _systemctl("daemon-reload")
            return plan
        base.mkdir(parents=True, exist_ok=True)
        for file, text in files.items():
            (base / file).write_text(text, encoding="utf-8")
        _systemctl("daemon-reload")
        _systemctl("enable", "--now", f"{name}.timer")
        _set_meta(db, "timer_unit", name)
        _set_meta(db, "timer_installed_at", _iso(_now()))
        return plan
    finally:
        db.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    runner = commands.add_parser("run")
    runner.add_argument("--trigger", choices=("scheduled", "manual"), default="manual")
    for name in ("status", "notice", "cancel"):
        commands.add_parser(name)
    commands.choices["status"].add_argument("--effects", action="store_true")
    listing = commands.add_parser("candidates")
    listing.add_argument("--all", action="store_true")
    deciding = commands.add_parser("decide")
    deciding.add_argument("--candidate", required=True)
    deciding.add_argument("--to", required=True, choices=DECISIONS)
    deciding.add_argument("--ref")
    deciding.add_argument("--source")
    deciding.add_argument("--expected-revision", type=int)
    deciding.add_argument("--apply", action="store_true")
    migration = commands.add_parser("migrate")
    migration.add_argument("--apply", action="store_true")
    timer = commands.add_parser("install-timer")
    timer.add_argument("--on-calendar", default=ON_CALENDAR)
    timer.add_argument("--remove", action="store_true")
    timer.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    cwd = Path.cwd()
    if args.command == "notice":
        line = notice(cwd)
        if line:
            print(line)
        return 0
    try:
        code, result = 0, None
        if args.command == "run":
            code, result = run(cwd, args.trigger)
        elif args.command == "status":
            result = status(cwd, readonly=args.effects, effects=args.effects)
        elif args.command == "cancel":
            result = cancel(cwd)
        elif args.command == "candidates":
            result = candidates(cwd, args.all)
        elif args.command == "decide":
            result = decide(cwd, args.candidate, args.to, args.ref, args.source,
                            args.apply, args.expected_revision)  # fmt: skip
        elif args.command == "migrate":
            result = migrate(cwd, apply=args.apply)
        else:
            result = install_timer(cwd, args.on_calendar, args.remove, args.apply)
    except (AnalysisError, capture.CaptureError) as error:
        print(json.dumps({"error": error.code, "message": str(error)}), file=sys.stderr)
        return 2
    except (sqlite3.Error, OSError, subprocess.TimeoutExpired) as error:
        message = json.dumps({"error": "ANALYSIS_UNAVAILABLE", "message": str(error)})
        print(message, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
