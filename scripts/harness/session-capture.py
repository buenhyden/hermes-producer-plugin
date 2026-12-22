#!/usr/bin/env python3
"""Workspace session capture: a bounded hook spool, a collector and status.

Commands:
  hook --provider P   append one redacted line from a stdin payload to the spool;
                      never writes stdout, always exits 0, fails to stderr
  collect             move the spool aside, store each event once, record
                      broken lines, and recheck transcript files by stat only
  status              per-session completeness: complete, partial, unavailable
  show                one session's stored events and their capture references
  withdraw            delete one session's stored text and refuse it afterwards

The archive keeps redacted visible prompts, final assistant messages and failed
tool errors from the provider hook input for 30 days (metadata 90). It never
reads a transcript's content and is not memory, Task evidence or approval.
"""

from __future__ import annotations

import argparse
import contextlib
import errno
import fcntl
import hashlib
import json
import os
import re
import sqlite3
import stat
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from diagnostic_secrets import redact_credential_assignments

CAPTURE_DIR = ".workspace-memory"  # shared-memory-contract.json canonical_root
SPOOL = "spool.jsonl"
LOCK = "spool.lock"
COLLECT_LOCK = "collect.lock"
LOCK_WAIT = 2.0
DB_NAME = "capture.sqlite3"
SCHEMA = 1
MAX_INPUT = 1 << 20
MAX_TEXT_BYTES = 16 << 10  # D10 retention policy 1.1.0: UTF-8 bytes per event
CONTENT_DAYS, METADATA_DAYS = 30, 90
BODY_QUOTA = 256 << 20
SPOOL_LIMIT = 64 << 20
MARKER_LIMIT = 1 << 20
PROVIDERS = ("claude", "codex")
TEXT_FIELDS = {
    "UserPromptSubmit": "prompt",
    "Stop": "last_assistant_message",
    "StopFailure": "last_assistant_message",
    "SubagentStop": "last_assistant_message",
    "PostToolUseFailure": "error",  # Q-02: failed tool calls only; no tool input
}
PROMPT, ANSWERS = "UserPromptSubmit", ("Stop", "StopFailure")
DETAIL_FIELDS = ("reason", "trigger", "source", "tool_name")
# Bare credentials the assignment matcher cannot see in free text.
BARE_SECRETS = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"
    r"|\b(?:gh[opusr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})"
    r"|\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bxox[abpr]-[A-Za-z0-9-]{10,}"
    r"|(?i:\bbearer\s+)[A-Za-z0-9._~+/=-]{20,}",
    re.DOTALL,
)


class CaptureError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


def digest(value: object) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def git_common_dir(cwd: Path) -> Path:
    result = subprocess.run(
        [
            "git",
            "-C",
            str(cwd),
            "rev-parse",
            "--path-format=absolute",
            "--git-common-dir",
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=5,
    )
    if result.returncode:
        raise CaptureError("CAPTURE_UNAVAILABLE", f"not a Git worktree: {cwd}")
    common = Path(result.stdout.strip())
    if common.name != ".git":
        raise CaptureError("CAPTURE_UNAVAILABLE", f"no main worktree for {common}")
    return common


def source_snapshot(cwd: Path, event_id: str) -> dict | None:
    """Return immutable provenance for a redacted event, never its body."""
    if not isinstance(event_id, str) or not re.fullmatch(r"[0-9a-f]{64}", event_id):
        return None
    directory_fd = file_fd = None
    try:
        directory_fd = os.open(
            git_common_dir(cwd).parent / CAPTURE_DIR,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
        )
        file_fd = os.open(
            DB_NAME,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            dir_fd=directory_fd,
        )
        if not stat.S_ISREG(os.fstat(file_fd).st_mode):
            return None
        with sqlite3.connect(
            f"file:/proc/self/fd/{file_fd}?mode=ro", uri=True, timeout=5
        ) as db:
            row = db.execute(
                "SELECT e.event_id, e.provider, e.session_id, e.kind, e.turn,"
                " e.agent_id, e.text, e.redactions, e.truncated, e.detail,"
                " e.observed_at, s.withdrawn_at FROM event e JOIN session s"
                " USING(provider, session_id) WHERE e.event_id=?",
                (event_id,),
            ).fetchone()
    except (OSError, sqlite3.Error):
        return None
    finally:
        if file_fd is not None:
            os.close(file_fd)
        if directory_fd is not None:
            os.close(directory_fd)
    if not row or row[-1]:
        return None
    detail = row[9]
    try:
        marker = json.loads(detail)
    except (TypeError, ValueError):
        marker = None
    expired = (
        isinstance(marker, dict) and marker.get("content_state") == "content_expired"
    )
    if row[6] is None and not expired:
        return None
    version = digest(row[:-1])
    snapshot = {
        "kind": "capture-event",
        "event_id": row[0],
        "provider": row[1],
        "session_id": row[2],
        "observed_at": row[10],
        "version": version,
        "hash_algorithm": "sha256",
        "sha256": version,
    }
    if expired:
        snapshot["source_status"] = "content_expired"
    return snapshot


def capture_dir(common: Path, *, create: bool = False) -> Path:
    path = common.parent / CAPTURE_DIR
    if create and not os.path.lexists(path):
        with contextlib.suppress(FileExistsError):
            path.mkdir(mode=0o700)
    try:
        info = path.lstat()
    except FileNotFoundError:
        raise CaptureError("CAPTURE_UNAVAILABLE", "no capture directory") from None
    if not stat.S_ISDIR(info.st_mode):
        raise CaptureError("CAPTURE_UNAVAILABLE", "capture path is not a directory")
    if info.st_mode & 0o077:
        os.chmod(path, 0o700)
    return path


def redact(text: str) -> tuple[str, int]:
    out, count = BARE_SECRETS.subn("[REDACTED]", text)
    assigned = redact_credential_assignments(out)
    return assigned, count + assigned.count("[REDACTED]") - out.count("[REDACTED]")


def cap_utf8(text: str, limit: int) -> tuple[str, bool]:
    """Cut text to at most `limit` UTF-8 bytes without splitting a character."""
    data = text.encode("utf-8")
    if len(data) <= limit:
        return text, False
    return data[:limit].decode("utf-8", "ignore"), True


def _open_file(directory: Path, name: str, flags: int) -> int:
    fd = os.open(directory / name, flags | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise CaptureError("CAPTURE_UNAVAILABLE", f"{name} is not a regular file")
    return fd


@contextlib.contextmanager
def exclusive(directory: Path, name: str, wait: float = LOCK_WAIT):
    """Hold an exclusive lock file, or fail with CAPTURE_BUSY after `wait` seconds."""
    fd = _open_file(directory, name, os.O_RDWR | os.O_CREAT)
    try:
        deadline = time.monotonic() + wait
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise CaptureError("CAPTURE_BUSY", f"{name} is held") from None
                time.sleep(0.02)
        yield
    finally:
        os.close(fd)


def _text_or_none(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def event_record(provider: str, payload: dict, workspace: str) -> dict:
    kind = payload.get("hook_event_name")
    session = payload.get("session_id")
    if not isinstance(kind, str) or not isinstance(session, str) or not session:
        raise CaptureError("CAPTURE_INPUT", "hook input lacks an event or session")
    raw = payload.get(TEXT_FIELDS.get(kind, ""))
    text, redactions, truncated = None, 0, False
    if isinstance(raw, str):
        # Redact the whole text first so a cut cannot split a secret's pattern.
        text, redactions = redact(raw)
        text, truncated = cap_utf8(text, MAX_TEXT_BYTES)
    turn = payload.get("turn_id") or payload.get("prompt_id")
    transcript = payload.get("transcript_path") or None
    record = {
        "v": SCHEMA,
        "provider": provider,
        "workspace": workspace,
        "session_id": session,
        "event": kind,
        "turn": turn if isinstance(turn, str) else None,
        "agent_id": _text_or_none(payload.get("agent_id")),
        "agent_type": _text_or_none(payload.get("agent_type")),
        "text": text,
        "redactions": redactions,
        "truncated": truncated,
        "transcript_path": transcript if isinstance(transcript, str) else None,
        "agent_transcript_path": _text_or_none(payload.get("agent_transcript_path")),
        "detail": next(
            (redact(str(payload[k]))[0][:64] for k in DETAIL_FIELDS if payload.get(k)),
            None,
        ),
        "observed_at": now(),
    }
    # A redelivery keeps its turn or tool call id; otherwise transcript size
    # separates identical turns, and a textless marker is keyed by its detail.
    separator = _text_or_none(payload.get("tool_use_id")) or record["turn"]
    if separator is None:
        try:
            separator = f"size:{os.stat(record['transcript_path']).st_size}"
        except (OSError, TypeError):
            separator = None if text is None else record["observed_at"]
    record["event_id"] = digest(
        [
            provider,
            workspace,
            session,
            kind,
            separator,
            record["agent_id"],
            text,
            record["detail"],
        ]
    )
    return record


def append_line(directory: Path, line: bytes, *, marker: bool = False) -> None:
    with exclusive(directory, LOCK):
        fd = _open_file(directory, SPOOL, os.O_RDWR | os.O_APPEND | os.O_CREAT)
        try:
            size = os.fstat(fd).st_size
            # A writer killed mid-line leaves a stub; end it so this line stays whole.
            if size and os.pread(fd, 1, size - 1) != b"\n":
                line = b"\n" + line
            limit = SPOOL_LIMIT + (MARKER_LIMIT if marker else 0)
            if size + len(line) > limit:
                raise CaptureError("CAPTURE_SPOOL_FULL", "spool is full")
            view = memoryview(line)
            while view:
                view = view[os.write(fd, view) :]
            os.fsync(fd)
        finally:
            os.close(fd)


def hook(provider: str, data: bytes, cwd: Path) -> None:
    common = git_common_dir(cwd)
    directory = capture_dir(common, create=True)
    workspace = str(common)
    if len(data) > MAX_INPUT:
        payload = {"hook_event_name": "CaptureDegraded", "session_id": "unknown"}
        record = event_record(provider, payload, workspace)
        record["detail"] = "oversize_input"
        # Each oversized input is a separate lost event, so its marker is unique.
        record["event_id"] = digest([record["event_id"], record["observed_at"]])
        append_line(directory, (json.dumps(record) + "\n").encode(), marker=True)
        return
    payload = json.loads(data.decode("utf-8"))
    if not isinstance(payload, dict):
        raise CaptureError("CAPTURE_INPUT", "hook input is not an object")
    record = event_record(provider, payload, workspace)
    line = (json.dumps(record, ensure_ascii=False) + "\n").encode()
    try:
        append_line(directory, line)
    except CaptureError as error:
        if error.code != "CAPTURE_SPOOL_FULL":
            raise
        marker = dict(record, event="CaptureDegraded", text=None, detail="spool_full")
        marker["event_id"] = digest([record["event_id"], "spool_full"])
        append_line(directory, (json.dumps(marker) + "\n").encode(), marker=True)
        raise
    if record["event"] == "SessionStart":
        # Reconcile earlier sessions outside the hook's time budget.
        subprocess.Popen(  # nosec B603: fixed interpreter and script path
            [sys.executable, str(Path(__file__).resolve()), "collect", "--quiet"],
            cwd=str(cwd),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )


TABLES = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS event(
  event_id TEXT PRIMARY KEY, provider TEXT NOT NULL, session_id TEXT NOT NULL,
  kind TEXT NOT NULL, turn TEXT, agent_id TEXT, text TEXT, redactions INTEGER,
  truncated INTEGER, detail TEXT, observed_at TEXT NOT NULL,
  batch TEXT NOT NULL, line_offset INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS event_session ON event(provider, session_id);
CREATE TABLE IF NOT EXISTS session(
  provider TEXT NOT NULL, session_id TEXT NOT NULL, first_seen TEXT, last_seen TEXT,
  transcript_path TEXT, transcript_cursor TEXT, transcript_state TEXT,
  ended INTEGER NOT NULL DEFAULT 0, withdrawn_at TEXT,
  PRIMARY KEY(provider, session_id));
CREATE TABLE IF NOT EXISTS fragment(
  batch TEXT NOT NULL, line_offset INTEGER NOT NULL, length INTEGER NOT NULL,
  reason TEXT NOT NULL, observed_at TEXT NOT NULL, PRIMARY KEY(batch, line_offset));
CREATE TABLE IF NOT EXISTS batch(
  name TEXT PRIMARY KEY, bytes INTEGER NOT NULL, sha256 TEXT NOT NULL,
  stored INTEGER NOT NULL, duplicates INTEGER NOT NULL, refused INTEGER NOT NULL,
  collected_at TEXT NOT NULL);
"""


def connect(directory: Path) -> sqlite3.Connection:
    path = directory / DB_NAME
    if path.is_symlink():
        raise CaptureError("CAPTURE_UNAVAILABLE", "capture database is a symlink")
    old = os.umask(0o077)
    try:
        db = sqlite3.connect(path, timeout=5, isolation_level=None)
    finally:
        os.umask(old)
    db.execute("PRAGMA journal_mode=DELETE")
    db.execute("PRAGMA secure_delete=ON")  # expired or withdrawn text is overwritten
    db.executescript(TABLES)
    db.execute("INSERT OR IGNORE INTO meta VALUES('schema', ?)", (str(SCHEMA),))
    return db


def _transcript_state(path: str | None, cursor: str | None) -> tuple[str, str | None]:
    """Compare a transcript's identity and size with the last cursor, by stat only."""
    if not path:
        return "none", None
    try:
        info = os.stat(path)
    except OSError:
        return "missing", cursor
    current = f"{info.st_dev}:{info.st_ino}:{info.st_size}"
    if cursor is None:
        return "present", current
    dev, ino, size = cursor.split(":")
    if f"{info.st_dev}:{info.st_ino}" != f"{dev}:{ino}":
        return "replaced", current
    if info.st_size < int(size):
        return "shrunk", current
    return ("grew" if info.st_size > int(size) else "unchanged"), current


def _store_line(db, batch: str, offset: int, raw: bytes, workspace: str) -> str:
    try:
        record = json.loads(raw.decode("utf-8"))
        provider, session = record["provider"], record["session_id"]
        if record.get("v") != SCHEMA or provider not in PROVIDERS:
            raise ValueError("unknown record version or provider")
        for key in ("session_id", "event_id", "event", "observed_at"):
            if not isinstance(record[key], str) or not record[key]:
                raise TypeError(f"record lacks {key}")
        for key in ("turn", "agent_id", "text", "detail", "transcript_path"):
            if not isinstance(record.get(key), (str, type(None))):
                raise TypeError(f"record {key} is not text")
        if type(record.get("redactions", 0)) is not int:
            raise TypeError("record redactions is not an integer")
    except (ValueError, KeyError, TypeError, RecursionError, UnicodeDecodeError):
        _fragment(db, batch, offset, len(raw), "unreadable_line")
        return "fragment"
    if record.get("workspace") != workspace:
        _fragment(db, batch, offset, len(raw), "other_workspace")
        return "refused"
    row = db.execute(
        "SELECT withdrawn_at FROM session WHERE provider=? AND session_id=?",
        (provider, session),
    ).fetchone()
    if row and row[0]:
        return "refused"
    try:
        cursor = db.execute(
            "INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                record["event_id"],
                provider,
                session,
                record["event"],
                record.get("turn"),
                record.get("agent_id"),
                record.get("text"),
                record.get("redactions", 0),
                int(bool(record.get("truncated"))),
                record.get("detail"),
                record["observed_at"],
                batch,
                offset,
            ),
        )
    except (sqlite3.Error, OverflowError, UnicodeEncodeError):
        _fragment(db, batch, offset, len(raw), "unreadable_line")
        return "fragment"
    if not cursor.rowcount:
        return "duplicate"
    db.execute(
        "INSERT INTO session(provider, session_id, first_seen, last_seen,"
        " transcript_path, ended) VALUES(?,?,?,?,?,?) ON CONFLICT DO UPDATE SET"
        " first_seen=min(first_seen, excluded.first_seen),"
        " last_seen=max(last_seen, excluded.last_seen),"
        " transcript_path=coalesce(excluded.transcript_path, transcript_path),"
        " ended=max(ended, excluded.ended)",
        (
            provider,
            session,
            record["observed_at"],
            record["observed_at"],
            record.get("transcript_path"),
            int(record["event"] == "SessionEnd"),
        ),
    )
    return "stored"


def _fragment(db, batch: str, offset: int, length: int, reason: str) -> None:
    db.execute(
        "INSERT OR IGNORE INTO fragment VALUES(?,?,?,?,?)",
        (batch, offset, length, reason, now()),
    )


def collect(cwd: Path) -> dict:
    common = git_common_dir(cwd)
    directory = capture_dir(common, create=True)
    try:
        with exclusive(directory, COLLECT_LOCK, wait=0):
            return _collect(directory, str(common))
    except CaptureError as error:
        if error.code != "CAPTURE_BUSY":
            raise
        return {"busy": True}


def _read_batch(directory: Path, name: str) -> bytes | None:
    """Read a batch without following a link; None means it is not a safe file."""
    try:
        fd = _open_file(directory, name, os.O_RDONLY)
    except CaptureError:
        return None
    except OSError as error:
        if error.errno == errno.ELOOP:
            return None
        raise  # A transient failure keeps the batch for the next collection.
    with os.fdopen(fd, "rb") as handle:
        return handle.read()


def _collect(directory: Path, workspace: str) -> dict:
    db = connect(directory)
    with exclusive(directory, LOCK):
        spool = directory / SPOOL
        if spool.exists() and spool.stat().st_size:
            os.rename(spool, directory / f"spool-{time.time_ns():020d}.jsonl")
    totals = {"stored": 0, "duplicate": 0, "refused": 0, "fragment": 0, "batches": 0}
    # Batches left by an interrupted run are replayed first; ids make it idempotent.
    for path in sorted(directory.glob("spool-*.jsonl")):
        data = _read_batch(directory, path.name)
        counts = dict.fromkeys(("stored", "duplicate", "refused", "fragment"), 0)
        db.execute("BEGIN IMMEDIATE")
        if data is None:
            # A symlink or non-file batch is never followed; it is set aside.
            _fragment(db, path.name, 0, 0, "unsafe_batch")
            db.execute("COMMIT")
            os.rename(path, path.with_name(f"unsafe-{path.name}"))
            totals["fragment"] += 1
            continue
        offset = 0
        for raw in data.split(b"\n"):
            end = offset + len(raw)
            if raw and end == len(data):
                # No newline after the last line: a writer stopped mid-line.
                _fragment(db, path.name, offset, len(raw), "partial_line")
                counts["fragment"] += 1
            elif raw:
                counts[_store_line(db, path.name, offset, raw, workspace)] += 1
            offset = end + 1
        db.execute(
            "INSERT OR REPLACE INTO batch VALUES(?,?,?,?,?,?,?)",
            (
                path.name,
                len(data),
                hashlib.sha256(data).hexdigest(),
                counts["stored"],
                counts["duplicate"],
                counts["refused"],
                now(),
            ),
        )
        db.execute("COMMIT")
        path.unlink()
        totals["batches"] += 1
        for key, value in counts.items():
            totals[key] += value
    sessions = db.execute(
        "SELECT provider, session_id, transcript_path, transcript_cursor FROM session"
    ).fetchall()
    db.execute("BEGIN IMMEDIATE")
    for provider, session, path, cursor in sessions:
        state, current = _transcript_state(path, cursor)
        db.execute(
            "UPDATE session SET transcript_state=?, transcript_cursor=?"
            " WHERE provider=? AND session_id=?",
            (state, current, provider, session),
        )
    db.execute("COMMIT")
    totals.update(expire(db, datetime.now(UTC)))
    db.close()
    return totals


def expire(db: sqlite3.Connection, moment: datetime) -> dict:
    """D10 retention from first observation; an expired body keeps a marker."""
    content_cut, metadata_cut = (
        (moment - timedelta(days=d)).isoformat() for d in (CONTENT_DAYS, METADATA_DAYS)
    )
    marker = "json_object('content_state', 'content_expired', 'detail', detail)"
    db.execute("BEGIN IMMEDIATE")
    try:
        bodies = db.execute(
            f"UPDATE event SET text=NULL, detail={marker}"  # nosec B608
            " WHERE text IS NOT NULL AND observed_at < ?",
            (content_cut,),
        ).rowcount
        total = db.execute(
            "SELECT COALESCE(SUM(length(CAST(text AS BLOB))), 0) FROM event"
        ).fetchone()[0]
        if total > BODY_QUOTA:
            for event_id, size in db.execute(  # capacity: oldest bodies first
                "SELECT event_id, length(CAST(text AS BLOB)) FROM event"
                " WHERE text IS NOT NULL ORDER BY observed_at, event_id"
            ).fetchall():
                if total <= BODY_QUOTA:
                    break
                db.execute(
                    f"UPDATE event SET text=NULL, detail={marker} WHERE event_id=?",  # nosec B608
                    (event_id,),
                )
                total -= size
                bodies += 1
        sql = "DELETE FROM event WHERE observed_at < ?"
        events = db.execute(sql, (metadata_cut,)).rowcount
        for sql in ("fragment WHERE observed_at", "batch WHERE collected_at"):
            db.execute(f"DELETE FROM {sql} < ?", (metadata_cut,))  # nosec B608
        db.execute(
            "DELETE FROM session WHERE withdrawn_at IS NULL AND last_seen < ?"
            " AND NOT EXISTS (SELECT 1 FROM event e WHERE e.provider=session.provider"
            " AND e.session_id=session.session_id)",
            (metadata_cut,),
        )
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise
    return {"expired_bodies": bodies, "expired_events": events}


def session_status(db, provider: str, session: str) -> dict:
    row = db.execute(
        "SELECT transcript_state, ended, withdrawn_at, last_seen FROM session"
        " WHERE provider=? AND session_id=?",
        (provider, session),
    ).fetchone()
    events = db.execute(
        "SELECT kind, turn, text IS NOT NULL OR detail LIKE"
        ' \'{"content_state":"content_expired"%\', detail FROM event'
        " WHERE provider=? AND session_id=? ORDER BY observed_at, event_id",
        (provider, session),
    ).fetchall()
    gaps: list[str] = []
    open_turns: list[str | None] = []
    for kind, turn, has_text, detail in events:
        if kind == "CaptureDegraded":
            gaps.append(f"capture_degraded:{detail}")
        elif kind == PROMPT:
            if turn is None and open_turns:
                gaps.append("turn_without_stop")
                open_turns.clear()
            open_turns.append(turn)
        elif kind in ANSWERS:
            key = turn if turn in open_turns else (open_turns[0] if open_turns else "")
            if key == "" or (turn is not None and turn not in open_turns):
                gaps.append("stop_without_prompt")
            else:
                open_turns.remove(key)
                if not has_text:
                    gaps.append("stop_without_answer")
    # Only the session's last prompt may still be running; any other open turn
    # lost its stop.
    last_prompt = next((e[1] for e in reversed(events) if e[0] == PROMPT), None)
    pending = bool(open_turns) and open_turns[-1] == last_prompt
    gaps.extend("turn_without_stop" for _ in open_turns[: -1 if pending else None])
    if pending and row and row[1]:
        gaps.append("turn_without_stop")
        pending = False
    texts = sum(1 for e in events if e[2])
    if row and row[2]:
        # The user removed this text; what is missing is no capture gap.
        gaps, pending = [], False
        completeness = "withdrawn"
    elif not texts:
        completeness = "unavailable"
    else:
        # A turn still running is not complete yet, though it is no gap.
        completeness = "partial" if gaps or pending else "complete"
    return {
        "provider": provider,
        "session_id": session,
        "completeness": completeness,
        "in_progress": pending,
        "gaps": gaps,
        "events": len(events),
        "ended": bool(row and row[1]),
        "transcript": row[0] if row else None,
        "last_seen": row[3] if row else None,
    }


def status(cwd: Path) -> dict:
    directory = capture_dir(git_common_dir(cwd))
    db = connect(directory)
    sessions = [
        session_status(db, provider, session)
        for provider, session in db.execute(
            "SELECT provider, session_id FROM session ORDER BY last_seen"
        ).fetchall()
    ]
    fragments = db.execute(
        "SELECT reason, count(*) FROM fragment GROUP BY reason"
    ).fetchall()
    pending = sorted(p.name for p in directory.glob("spool-*.jsonl"))
    spool = directory / SPOOL
    db.close()
    return {
        "sessions": sessions,
        "fragments": dict(fragments),
        "uncollected_bytes": spool.stat().st_size if spool.exists() else 0,
        "pending_batches": pending,
        "legacy_archive": os.path.lexists(directory.with_name(".workspace-capture")),
        # A session end hook is advisory: completeness comes from paired turns.
        "capture_degraded": bool(fragments) or any(s["gaps"] for s in sessions),
    }


def show(cwd: Path, provider: str, session: str) -> dict:
    db = connect(capture_dir(git_common_dir(cwd)))
    rows = db.execute(
        "SELECT event_id, kind, turn, agent_id, text, redactions, truncated, detail,"
        " observed_at FROM event WHERE provider=? AND session_id=?"
        " ORDER BY observed_at, event_id",
        (provider, session),
    ).fetchall()
    result = session_status(db, provider, session)
    db.close()
    keys = (
        "event_id",
        "event",
        "turn",
        "agent_id",
        "text",
        "redactions",
        "truncated",
        "detail",
        "observed_at",
    )
    result["records"] = [
        dict(zip(keys, row), reference=f"capture:{row[0]}") for row in rows
    ]
    return result


def withdraw(cwd: Path, provider: str, session: str, apply: bool) -> dict:
    if collect(cwd).get("busy"):
        raise CaptureError("CAPTURE_BUSY", "a collection is running; retry")
    db = connect(capture_dir(git_common_dir(cwd)))
    count = db.execute(
        "SELECT count(*) FROM event WHERE provider=? AND session_id=? AND text IS NOT NULL",
        (provider, session),
    ).fetchone()[0]
    if apply:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "UPDATE event SET text=NULL WHERE provider=? AND session_id=?",
            (provider, session),
        )
        db.execute(
            "INSERT INTO session(provider, session_id, withdrawn_at) VALUES(?,?,?)"
            " ON CONFLICT DO UPDATE SET withdrawn_at=excluded.withdrawn_at",
            (provider, session, now()),
        )
        db.execute("COMMIT")
        db.execute("VACUUM")
    db.close()
    return {
        "provider": provider,
        "session_id": session,
        "texts": count,
        "applied": apply,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    hook_parser = sub.add_parser("hook")
    hook_parser.add_argument("--provider", choices=PROVIDERS, required=True)
    sub.add_parser("collect").add_argument("--quiet", action="store_true")
    sub.add_parser("status")
    for name in ("show", "withdraw"):
        command = sub.add_parser(name)
        command.add_argument("--provider", choices=PROVIDERS, required=True)
        command.add_argument("--session", required=True)
    sub.choices["withdraw"].add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    cwd = Path.cwd()
    if args.command == "hook":
        try:
            hook(args.provider, sys.stdin.buffer.read(MAX_INPUT + 1), cwd)
        except Exception as error:  # noqa: BLE001 - a hook must never fail its session
            code = getattr(error, "code", "CAPTURE_FAILED")
            print(f"session capture degraded: {code}: {error}", file=sys.stderr)
        return 0
    try:
        if args.command == "collect":
            result = collect(cwd)
            if args.quiet:
                return 0
        elif args.command == "status":
            result = status(cwd)
        elif args.command == "show":
            result = show(cwd, args.provider, args.session)
        else:
            result = withdraw(cwd, args.provider, args.session, args.apply)
    except (CaptureError, sqlite3.Error, OSError) as error:
        code = getattr(error, "code", "CAPTURE_UNAVAILABLE")
        print(json.dumps({"error": code, "message": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
