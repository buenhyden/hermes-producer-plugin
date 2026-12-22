"""Reviewed analysis decisions and retryable promotion into the shared memory store."""

from __future__ import annotations

import fcntl
import importlib.util
import json
import os
import secrets
import sqlite3
import stat
import subprocess
import sys
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path

import memory_store_support as memory_support
from session_analysis_support import AnalysisError, digest

_MEMORY_PATH = Path(__file__).resolve().parents[1] / "harness" / "memory-store.py"
ANALYSIS_BACKUP_NAME = "analysis.schema1.backup.sqlite3"
ANALYSIS_BACKUP_LIMIT = 256 << 20
OUTBOX_DDL = """CREATE TABLE IF NOT EXISTS promotion_outbox(
  candidate_id TEXT PRIMARY KEY, reviewed_revision INTEGER NOT NULL,
  memory_id TEXT NOT NULL, request_json TEXT, idempotency_key TEXT NOT NULL UNIQUE,
  state TEXT NOT NULL, result_revision INTEGER, error TEXT,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL);"""


def require_analysis_schema(db: sqlite3.Connection, schema: int) -> None:
    try:
        version = db.execute("SELECT value FROM meta WHERE key='schema'").fetchone()
        columns = {row[1] for row in db.execute("PRAGMA table_info(candidate)")}
        outbox = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='promotion_outbox'"
        ).fetchone()
    except sqlite3.Error as error:
        raise AnalysisError(
            "ANALYSIS_MIGRATION_REQUIRED", "analysis schema is unreadable"
        ) from error
    if (
        not version
        or version[0] != str(schema)
        or "revision" not in columns
        or not outbox
    ):
        raise AnalysisError(
            "ANALYSIS_MIGRATION_REQUIRED", "explicit analysis migration is required"
        )


def connect_analysis(
    directory: Path,
    db_name: str,
    schema: int,
    tables: str,
    readonly: bool = False,
    create: bool = True,
) -> sqlite3.Connection:
    directory_fd = database_fd = None
    fresh = False
    try:
        directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            database_fd = os.open(
                db_name,
                (os.O_RDONLY if readonly else os.O_RDWR)
                | os.O_NOFOLLOW
                | os.O_NONBLOCK,
                dir_fd=directory_fd,
            )
        except FileNotFoundError:
            if readonly or not create:
                raise AnalysisError(
                    "ANALYSIS_UNAVAILABLE", "analysis database is missing"
                ) from None
            database_fd = os.open(
                db_name,
                os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600,
                dir_fd=directory_fd,
            )
            fresh = True
        if not stat.S_ISREG(os.fstat(database_fd).st_mode):
            raise AnalysisError(
                "ANALYSIS_UNAVAILABLE", "analysis database is not a regular file"
            )
        db = sqlite3.connect(
            f"file:/proc/self/fd/{database_fd}?mode={'ro' if readonly else 'rw'}",
            uri=True,
            timeout=1 if readonly else 5,
            isolation_level=None,
        )
    except OSError as error:
        raise AnalysisError("ANALYSIS_UNAVAILABLE", str(error)) from error
    finally:
        if database_fd is not None:
            os.close(database_fd)
        if directory_fd is not None:
            os.close(directory_fd)
    try:
        if not fresh:
            require_analysis_schema(db, schema)
        else:
            db.execute("PRAGMA journal_mode=DELETE")
            db.executescript(tables)
            db.execute("INSERT INTO meta VALUES('schema', ?)", (str(schema),))
        return db
    except BaseException:
        db.close()
        raise


def _copy_analysis_backup(
    source: sqlite3.Connection, target: sqlite3.Connection
) -> None:
    source.backup(target)


def _analysis_lock(directory_fd: int, lock_name: str, wait: float) -> int:
    lock_fd = os.open(
        lock_name,
        os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW,
        0o600,
        dir_fd=directory_fd,
    )
    if not stat.S_ISREG(os.fstat(lock_fd).st_mode):
        os.close(lock_fd)
        raise AnalysisError(
            "ANALYSIS_UNAVAILABLE", "analysis lock is not a regular file"
        )
    deadline = time.monotonic() + wait
    try:
        while True:
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return lock_fd
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise AnalysisError(
                        "ANALYSIS_BUSY", "analysis lock is held"
                    ) from None
                time.sleep(0.02)
    except BaseException:
        os.close(lock_fd)
        raise


def _verified_analysis_backup(
    db: sqlite3.Connection,
    directory_fd: int,
    directory: Path,
    candidate_count: int,
) -> str:
    name = f".analysis-migrate-{secrets.token_hex(8)}.sqlite3"
    descriptor = None
    try:
        descriptor = os.open(
            name,
            os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=directory_fd,
        )
        copy = sqlite3.connect(f"file:/proc/self/fd/{descriptor}?mode=rw", uri=True)
        try:
            _copy_analysis_backup(db, copy)
            if copy.execute("PRAGMA quick_check").fetchone() != ("ok",):
                raise AnalysisError(
                    "ANALYSIS_MIGRATION", "backup integrity check failed"
                )
            if copy.execute("SELECT value FROM meta WHERE key='schema'").fetchone() != (
                "1",
            ):
                raise AnalysisError("ANALYSIS_MIGRATION", "backup schema differs")
            if (
                copy.execute("SELECT COUNT(*) FROM candidate").fetchone()[0]
                != candidate_count
            ):
                raise AnalysisError(
                    "ANALYSIS_MIGRATION", "backup candidate count differs"
                )
        finally:
            copy.close()
        os.fsync(descriptor)
        try:
            old = os.stat(
                ANALYSIS_BACKUP_NAME, dir_fd=directory_fd, follow_symlinks=False
            )
        except FileNotFoundError:
            old = None
        if old and (
            not stat.S_ISREG(old.st_mode)
            or old.st_uid != os.geteuid()
            or old.st_nlink != 1
        ):
            raise AnalysisError("ANALYSIS_MIGRATION", "unsafe existing analysis backup")
        os.replace(
            name,
            ANALYSIS_BACKUP_NAME,
            src_dir_fd=directory_fd,
            dst_dir_fd=directory_fd,
        )
        return str(directory / ANALYSIS_BACKUP_NAME)
    finally:
        if descriptor is not None:
            os.close(descriptor)
        try:
            os.unlink(name, dir_fd=directory_fd)
        except FileNotFoundError:
            pass


def _remove_analysis_backup(directory_fd: int) -> None:
    try:
        entry = os.stat(
            ANALYSIS_BACKUP_NAME, dir_fd=directory_fd, follow_symlinks=False
        )
    except FileNotFoundError:
        return
    if (
        not stat.S_ISREG(entry.st_mode)
        or entry.st_uid != os.geteuid()
        or entry.st_nlink != 1
    ):
        raise AnalysisError("ANALYSIS_UNAVAILABLE", "unsafe analysis backup")
    os.unlink(ANALYSIS_BACKUP_NAME, dir_fd=directory_fd)


def _require_no_pending_erasure(memory_dir: Path) -> None:
    directory_fd = database_fd = None
    try:
        directory_fd = os.open(memory_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            database_fd = os.open(
                "memory.sqlite3",
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                dir_fd=directory_fd,
            )
        except FileNotFoundError:
            return
        if not stat.S_ISREG(os.fstat(database_fd).st_mode):
            raise AnalysisError(
                "ANALYSIS_MIGRATION", "shared memory database is unsafe"
            )
        with sqlite3.connect(
            f"file:/proc/self/fd/{database_fd}?mode=ro", uri=True, timeout=5
        ) as memory_db:
            has_tombstones = memory_db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='tombstone'"
            ).fetchone()
            if (
                has_tombstones
                and memory_db.execute(
                    "SELECT 1 FROM tombstone WHERE cleanup_pending=1 LIMIT 1"
                ).fetchone()
            ):
                raise AnalysisError(
                    "ANALYSIS_MIGRATION", "memory erasure cleanup is pending"
                )
    except (OSError, sqlite3.Error) as error:
        raise AnalysisError(
            "ANALYSIS_MIGRATION", "cannot verify memory erasure state"
        ) from error
    finally:
        if database_fd is not None:
            os.close(database_fd)
        if directory_fd is not None:
            os.close(directory_fd)


def migrate_analysis(
    directory: Path,
    *,
    apply: bool,
    lock_name: str,
    db_name: str,
    wait: float,
) -> dict:
    """Upgrade a legacy analysis DB only by explicit request, with verified recovery."""
    directory_fd = database_fd = lock_fd = None
    with ExitStack() as stack:
        memory_dir = directory  # the three stores share one directory
        if apply and (memory_dir.exists() or memory_dir.is_symlink()):
            stack.enter_context(memory_support.mutation_lock(memory_dir, AnalysisError))
            _require_no_pending_erasure(memory_dir)
        try:
            directory_fd = os.open(
                directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            )
            database_fd = os.open(
                db_name,
                (os.O_RDWR if apply else os.O_RDONLY) | os.O_NOFOLLOW | os.O_NONBLOCK,
                dir_fd=directory_fd,
            )
            if not stat.S_ISREG(os.fstat(database_fd).st_mode):
                raise AnalysisError(
                    "ANALYSIS_UNAVAILABLE", "analysis DB is not a regular file"
                )
            if apply:
                lock_fd = _analysis_lock(directory_fd, lock_name, wait)
            db = sqlite3.connect(
                f"file:/proc/self/fd/{database_fd}?mode={'rw' if apply else 'ro'}",
                uri=True,
                timeout=5,
                isolation_level=None,
            )
            try:
                version = db.execute(
                    "SELECT value FROM meta WHERE key='schema'"
                ).fetchone()
                current = version[0] if version else None
                if current == "2":
                    require_analysis_schema(db, 2)
                    return {
                        "from_schema": 2,
                        "to_schema": 2,
                        "applied": False,
                        "backup": None,
                    }
                columns = {row[1] for row in db.execute("PRAGMA table_info(candidate)")}
                outbox = db.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='promotion_outbox'"
                ).fetchone()
                if current != "1" or "revision" in columns or outbox:
                    raise AnalysisError(
                        "ANALYSIS_MIGRATION_REQUIRED", "unsupported analysis schema"
                    )
                result = {
                    "from_schema": 1,
                    "to_schema": 2,
                    "applied": False,
                    "backup": None,
                }
                if not apply:
                    return result
                if os.fstat(database_fd).st_size > ANALYSIS_BACKUP_LIMIT:
                    raise AnalysisError(
                        "ANALYSIS_MIGRATION", "analysis backup size limit exceeded"
                    )
                count = db.execute("SELECT COUNT(*) FROM candidate").fetchone()[0]
                backup = _verified_analysis_backup(db, directory_fd, directory, count)
                db.execute("BEGIN IMMEDIATE")
                try:
                    db.execute(
                        "ALTER TABLE candidate ADD COLUMN revision INTEGER NOT NULL DEFAULT 1"
                    )
                    db.execute(OUTBOX_DDL)
                    db.execute("UPDATE meta SET value='2' WHERE key='schema'")
                    require_analysis_schema(db, 2)
                    db.execute("COMMIT")
                except BaseException:
                    db.execute("ROLLBACK")
                    raise
                return {**result, "applied": True, "backup": backup}
            finally:
                db.close()
        except sqlite3.Error as error:
            raise AnalysisError("ANALYSIS_MIGRATION", str(error)) from error
        except OSError as error:
            raise AnalysisError("ANALYSIS_UNAVAILABLE", str(error)) from error
        finally:
            if lock_fd is not None:
                os.close(lock_fd)
            if database_fd is not None:
                os.close(database_fd)
            if directory_fd is not None:
                os.close(directory_fd)


@contextmanager
def analysis_backup_guard(
    directory: Path, memory_db: sqlite3.Connection, memory_id: str
):
    """Fence the owned migration backup before a memory tombstone can commit."""
    directory_fd = lock_fd = None
    try:
        try:
            directory_fd = os.open(
                directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            )
        except FileNotFoundError:
            yield
            return
        try:
            os.stat(ANALYSIS_BACKUP_NAME, dir_fd=directory_fd, follow_symlinks=False)
        except FileNotFoundError:
            yield
            return
        lock_fd = _analysis_lock(directory_fd, "analysis.lock", 2.0)
        with memory_support.fence_backup(
            directory, ANALYSIS_BACKUP_NAME, memory_db, memory_id, AnalysisError
        ):
            yield
    except OSError as error:
        raise AnalysisError("ANALYSIS_UNAVAILABLE", str(error)) from error
    finally:
        if lock_fd is not None:
            os.close(lock_fd)
        if directory_fd is not None:
            os.close(directory_fd)


def _memory():
    spec = importlib.util.spec_from_file_location("analysis_memory_store", _MEMORY_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _reviewed_sources(
    cwd: Path, source: str, refs: list[str], capture, memory
) -> list[dict]:
    reviewed = memory.capture_source_refs(cwd, [source])
    for ref in refs:
        if not ref.startswith("capture:"):
            raise AnalysisError(
                "ANALYSIS_SOURCE", "memory promotion requires captured events"
            )
        snapshot = capture.source_snapshot(cwd, ref.removeprefix("capture:"))
        if snapshot is None or snapshot.get("source_status") == "content_expired":
            raise AnalysisError(
                "ANALYSIS_SOURCE", "a cited capture event is unavailable"
            )
        reviewed.append(
            {key: value for key, value in snapshot.items() if key != "source_status"}
        )
    return reviewed


def _request(cwd: Path, row: tuple, ref: str, source: str, capture, memory) -> dict:
    _, problem, proposal, raw_refs, revision, *_ = row
    refs = json.loads(raw_refs)
    return {
        "memory_id": ref,
        "tier": "long-term",
        "owner": "session-analysis",
        "body": {"claim": proposal, "reason": f"{problem} Sources: {', '.join(refs)}"},
        "sources": [source],
        "source_refs": _reviewed_sources(cwd, source, refs, capture, memory),
        "expected_revision": 0,
        "eligibility": "current",
        "idempotency_key": digest(
            ["analysis-promotion", str(cwd), row[0], revision, ref]
        ),
    }


def _apply_memory(cwd: Path, request: dict) -> int:
    command = [
        sys.executable,
        str(_MEMORY_PATH),
        "put",
        "--memory-id",
        request["memory_id"],
        "--tier",
        request["tier"],
        "--owner",
        request["owner"],
        "--body-json",
        json.dumps(request["body"]),
        "--source",
        request["sources"][0],
        "--source-refs-json",
        json.dumps(request["source_refs"]),
        "--expected-revision",
        str(request["expected_revision"]),
        "--eligibility",
        request["eligibility"],
        "--idempotency-key",
        request["idempotency_key"],
    ]
    result = subprocess.run(
        command, cwd=cwd, capture_output=True, text=True, timeout=60, check=False
    )
    if result.returncode:
        raise AnalysisError(
            "ANALYSIS_PROMOTION", result.stderr.strip() or result.stdout.strip()
        )
    try:
        return int(json.loads(result.stdout)["revision"])
    except (ValueError, KeyError, TypeError) as error:
        raise AnalysisError(
            "ANALYSIS_PROMOTION", "memory put returned no revision"
        ) from error


def decide(
    db: sqlite3.Connection,
    cwd: Path,
    root: Path,
    directory: Path,
    candidate_id: str,
    to: str,
    ref: str | None,
    source: str | None,
    apply: bool,
    expected_revision: int | None,
    capture,
    lock_name: str,
    stamp: str,
) -> dict:
    if to not in ("memory", "task", "rejected"):
        raise AnalysisError("ANALYSIS_DECISION", "unknown decision")
    row = db.execute(
        "SELECT candidate_id, problem, proposal, source_refs, revision, decision,"
        " decision_ref FROM candidate WHERE candidate_id=?",
        (candidate_id,),
    ).fetchone()
    if not row:
        raise AnalysisError("ANALYSIS_CANDIDATE", "no such candidate")
    revision, decision, previous_ref = row[4], row[5], row[6]
    if apply and (type(expected_revision) is not int or expected_revision != revision):
        raise AnalysisError(
            "ANALYSIS_REVIEW_STALE", "candidate revision differs from reviewed revision"
        )
    if to in ("memory", "task") and not ref:
        raise AnalysisError("ANALYSIS_DECISION", f"--ref is required for {to}")
    if to == "task" and not (root / str(ref)).is_file():
        raise AnalysisError("ANALYSIS_DECISION", "--ref must name a Task file")
    if to == "memory" and not source:
        raise AnalysisError("ANALYSIS_DECISION", "--source must name the review record")
    plan = {
        "candidate_id": candidate_id,
        "revision": revision,
        "decision": to,
        "ref": ref,
        "applied": apply,
    }
    if not apply:
        return plan
    if decision == to and previous_ref == ref:
        if to == "memory":
            saved = db.execute(
                "SELECT request_json FROM promotion_outbox WHERE candidate_id=?",
                (candidate_id,),
            ).fetchone()
            if not saved or not saved[0] or json.loads(saved[0])["sources"] != [source]:
                raise AnalysisError(
                    "ANALYSIS_DECIDED", "promotion source differs or was erased"
                )
        return {**plan, "replayed": True}
    if decision not in ("pending", "promoting"):
        raise AnalysisError(
            "ANALYSIS_DECIDED", f"candidate already decided: {decision}"
        )
    if to != "memory":
        if decision != "pending":
            raise AnalysisError("ANALYSIS_DECIDED", "candidate has a pending promotion")
        with capture.exclusive(directory, lock_name):
            db.execute("BEGIN IMMEDIATE")
            changed = db.execute(
                "UPDATE candidate SET decision=?, decision_ref=?, decided_at=?"
                " WHERE candidate_id=? AND revision=? AND decision='pending'",
                (to, ref, stamp, candidate_id, revision),
            ).rowcount
            db.execute("COMMIT" if changed else "ROLLBACK")
        if not changed:
            raise AnalysisError(
                "ANALYSIS_REVIEW_STALE", "candidate changed during review"
            )
        return plan
    memory = _memory()
    try:
        prepared = (
            _request(cwd, row, str(ref), str(source), capture, memory)
            if decision == "pending"
            else None
        )
    except memory.StoreError as error:
        raise AnalysisError("ANALYSIS_SOURCE", str(error)) from error
    try:
        with memory.promotion_guard(cwd, str(ref)):  # noqa: SIM117 - lock order
            with capture.exclusive(directory, lock_name):
                db.execute("BEGIN IMMEDIATE")
                try:
                    outbox = db.execute(
                        "SELECT reviewed_revision, memory_id, request_json, state,"
                        " result_revision FROM promotion_outbox WHERE candidate_id=?",
                        (candidate_id,),
                    ).fetchone()
                    if outbox:
                        if (
                            outbox[0] != revision
                            or outbox[1] != ref
                            or outbox[3] != "pending"
                        ):
                            raise AnalysisError(
                                "ANALYSIS_DECIDED", "promotion cannot be resumed"
                            )
                        request = json.loads(outbox[2])
                        if request["sources"] != [source]:
                            raise AnalysisError(
                                "ANALYSIS_DECIDED", "promotion source differs"
                            )
                    else:
                        if decision != "pending":
                            raise AnalysisError(
                                "ANALYSIS_DECIDED", "candidate has no pending review"
                            )
                        assert prepared is not None
                        request = prepared
                        changed = db.execute(
                            "UPDATE candidate SET decision='promoting', decision_ref=?"
                            " WHERE candidate_id=? AND revision=? AND decision='pending'",
                            (ref, candidate_id, revision),
                        ).rowcount
                        if not changed:
                            raise AnalysisError(
                                "ANALYSIS_REVIEW_STALE",
                                "candidate changed during review",
                            )
                        db.execute(
                            "INSERT INTO promotion_outbox VALUES(?,?,?,?,?, 'pending', NULL, NULL, ?, ?)",
                            (
                                candidate_id,
                                revision,
                                ref,
                                json.dumps(request, sort_keys=True),
                                request["idempotency_key"],
                                stamp,
                                stamp,
                            ),
                        )
                    db.execute("COMMIT")
                except BaseException:
                    db.execute("ROLLBACK")
                    raise
    except memory.StoreError as error:
        raise AnalysisError("ANALYSIS_PROMOTION", str(error)) from error
    result_revision = _apply_memory(cwd, request)
    try:
        with memory.promotion_guard(cwd, str(ref)):  # noqa: SIM117 - lock order
            with capture.exclusive(directory, lock_name):
                db.execute("BEGIN IMMEDIATE")
                changed = db.execute(
                    "UPDATE promotion_outbox SET state='applied', result_revision=?,"
                    " updated_at=? WHERE candidate_id=? AND reviewed_revision=?"
                    " AND state='pending' AND request_json IS NOT NULL",
                    (result_revision, stamp, candidate_id, revision),
                ).rowcount
                if changed:
                    db.execute(
                        "UPDATE candidate SET decision='memory', decided_at=?"
                        " WHERE candidate_id=? AND revision=? AND decision='promoting'",
                        (stamp, candidate_id, revision),
                    )
                db.execute("COMMIT" if changed else "ROLLBACK")
    except memory.StoreError as error:
        raise AnalysisError("ANALYSIS_PROMOTION", str(error)) from error
    if not changed:
        raise AnalysisError(
            "ANALYSIS_PROMOTION", "promotion was cancelled before acknowledgement"
        )
    return {**plan, "memory_revision": result_revision}


def cancel_promotions(
    directory: Path,
    memory_id: str,
    erased_at: str,
    capture,
    lock_name: str,
    db_name: str,
) -> int:
    directory_fd = database_fd = lock_fd = None
    try:
        try:
            directory_fd = os.open(
                directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            )
        except FileNotFoundError:
            return 0
        try:
            database_fd = os.open(
                db_name,
                os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK,
                dir_fd=directory_fd,
            )
        except FileNotFoundError:
            _remove_analysis_backup(directory_fd)
            return 0
        if not stat.S_ISREG(os.fstat(database_fd).st_mode):
            raise AnalysisError(
                "ANALYSIS_UNAVAILABLE", "analysis database is not a regular file"
            )
        lock_fd = _analysis_lock(directory_fd, lock_name, capture.LOCK_WAIT)
        db = sqlite3.connect(
            f"file:/proc/self/fd/{database_fd}?mode=rw",
            uri=True,
            timeout=5,
            isolation_level=None,
        )
        try:
            has_outbox = bool(
                db.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='promotion_outbox'"
                ).fetchone()
            )
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            ids = {
                row[0]
                for row in db.execute(
                    "SELECT candidate_id FROM candidate WHERE decision_ref=?"
                    " AND decision IN ('memory', 'promoting')",
                    (memory_id,),
                )
            }
            if has_outbox:
                ids.update(
                    row[0]
                    for row in db.execute(
                        "SELECT candidate_id FROM promotion_outbox WHERE memory_id=?",
                        (memory_id,),
                    )
                )
                db.execute(
                    "UPDATE promotion_outbox SET request_json=NULL,"
                    " state=CASE WHEN state='pending' THEN 'cancelled' ELSE state END,"
                    " updated_at=? WHERE memory_id=?",
                    (erased_at, memory_id),
                )
            db.executemany(
                "UPDATE candidate SET problem='[erased]', proposal='[erased]',"
                " conditions='[erased]', risk='[erased]',"
                " acceptance_test='[erased]', source_refs='[]',"
                " decision=CASE WHEN decision='promoting' THEN 'cancelled'"
                " ELSE decision END, decided_at=CASE WHEN decision='promoting'"
                " THEN ? ELSE decided_at END WHERE candidate_id=?",
                [(erased_at, candidate_id) for candidate_id in ids],
            )
            db.execute("COMMIT")
            if ids:
                db.execute("VACUUM")
            _remove_analysis_backup(directory_fd)
            return len(ids)
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()
    except OSError as error:
        raise AnalysisError("ANALYSIS_UNAVAILABLE", str(error)) from error
    finally:
        if lock_fd is not None:
            os.close(lock_fd)
        if database_fd is not None:
            os.close(database_fd)
        if directory_fd is not None:
            os.close(directory_fd)
