"""Rebuildable memory search and cooperative local storage admission."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import stat
import time
from contextlib import contextmanager
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

try:
    from .memory_retrieval import (  # noqa: E402,F401
        BASELINE_ID,
        HANGUL,
        INDEX_SCHEMA,
        INITIAL_BASELINE,
        KOREAN_FILTER,
        MAX_QUERY_TERMS,
        PARTICLES,
        SCRIPT_PIECE,
        _COMPACT,
        _HANGUL,
        _cursor_token,
        _read_cursor,
        compact_text,
        create_index,
        current_baseline,
        document_text,
        envelope_baseline,
        exclusion_reason,
        expired,
        index_envelope,
        index_terms,
        normalized,
        parse_valid_until,
        query,
        query_store,
        query_terms,
        unresolved_conflicts,
        read_store,
        validate_scope,
    )
except ImportError:  # direct scripts/lib import mode
    from memory_retrieval import (  # noqa: E402,F401
        BASELINE_ID,
        HANGUL,
        INDEX_SCHEMA,
        INITIAL_BASELINE,
        KOREAN_FILTER,
        MAX_QUERY_TERMS,
        PARTICLES,
        SCRIPT_PIECE,
        _COMPACT,
        _HANGUL,
        _cursor_token,
        _read_cursor,
        compact_text,
        create_index,
        current_baseline,
        document_text,
        envelope_baseline,
        exclusion_reason,
        expired,
        index_envelope,
        index_terms,
        normalized,
        parse_valid_until,
        query,
        query_store,
        query_terms,
        unresolved_conflicts,
        read_store,
        validate_scope,
    )

try:
    import fcntl
except ImportError:  # The harness rejects unsupported hosts before store IO.
    fcntl = None


def rebaseline(
    db: sqlite3.Connection, baseline_id: str, *, apply: bool, error_type
) -> dict:
    """Make a baseline current; records of other baselines stay as history.

    An id used before may be made current again, which returns its records to
    default reads; that is the route back after a mistaken cutover.
    """
    if not isinstance(baseline_id, str) or not BASELINE_ID.fullmatch(baseline_id):
        raise error_type("MEMORY_SCHEMA", "baseline id must be 1-64 safe characters")
    previous = current_baseline(db)
    if baseline_id == previous:
        raise error_type("MEMORY_SCHEMA", "baseline id is already current")
    rows = db.execute(
        "SELECT r.envelope FROM revision r JOIN memory m"
        " ON m.memory_id = r.memory_id AND m.revision = r.revision"
    ).fetchall()
    # Only records default reads return now can leave them; source status is
    # left out because it depends on the caller's worktree.
    leaving = 0
    for (text,) in rows:
        envelope = json.loads(text)
        if (
            envelope.get("eligibility") == "current"
            and envelope_baseline(envelope) == previous
            and not expired(envelope)
        ):
            leaving += 1
    if apply:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "INSERT INTO meta VALUES ('baseline_id', ?) ON CONFLICT(key)"
            " DO UPDATE SET value = excluded.value",
            (baseline_id,),
        )
        # Cursors issued under the earlier baseline must not continue.
        db.execute(
            "UPDATE meta SET value = CAST(value AS INTEGER) + 1"
            " WHERE key = 'index_generation'"
        )
        db.execute("COMMIT")
    return {
        "previous_baseline": previous,
        "baseline_id": baseline_id,
        "memories_leaving_default_reads": leaving,
        "applied": apply,
    }


def repo_digest(root: Path, relative: str) -> str | None:
    """Hash one repository file without traversing links or materializing its body."""
    if not isinstance(relative, str):
        return None
    parts = Path(relative).parts
    if (
        not relative
        or Path(relative).is_absolute()
        or not parts
        or any(
            part in ("", ".", "..", ".git", ".workspace-memory")
            for part in relative.split("/")
        )
        or "\\" in relative
    ):
        return None
    opened = []
    try:
        directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        opened.append(directory)
        for part in parts[:-1]:
            directory = os.open(
                part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
            )
            opened.append(directory)
        file = os.open(
            parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
        )
        opened.append(file)
        if not stat.S_ISREG(os.fstat(file).st_mode):
            return None
        digest = hashlib.sha256()
        while chunk := os.read(file, 1024 * 1024):
            digest.update(chunk)
        return digest.hexdigest()
    except (OSError, ValueError):
        return None
    finally:
        for fd in reversed(opened):
            os.close(fd)


def storage_error(error: sqlite3.DatabaseError, error_type) -> Exception:
    text = str(error)
    code = (
        "MEMORY_STORAGE_FULL"
        if "full" in text
        else "MEMORY_BUSY"
        if "locked" in text
        else "MEMORY_STORAGE"
    )
    return error_type(code, text)


# Maintenance rebuilds through this module's index writer, the patch point
# of the migration and reindex failure tests.
def rebuild_index(db: sqlite3.Connection) -> int:
    db.execute("DELETE FROM search_term")
    db.execute("DELETE FROM search_document")
    rows = db.execute(
        "SELECT r.envelope FROM revision r JOIN memory m"
        " ON r.memory_id = m.memory_id AND r.revision = m.revision"
        " ORDER BY r.memory_id"
    ).fetchall()
    for (payload,) in rows:
        envelope = json.loads(payload)
        domain = (
            envelope["body"].get("domain_id") if envelope["tier"] == "domain" else None
        )
        db.execute(
            "UPDATE memory SET domain_id=? WHERE memory_id=?",
            (domain, envelope["memory_id"]),
        )
        index_envelope(db, envelope)
    if not rows:
        db.execute(
            "UPDATE meta SET value = CAST(value AS INTEGER) + 1"
            " WHERE key = 'index_generation'"
        )
    return len(rows)


# Session capture and analysis keep their own files, quotas and locks in the same
# directory; they come and go under those locks, so they are skipped before stat.
SIBLING_STORE_FILES = (
    "capture.",
    "analysis.",
    ".analysis-migrate-",
    "spool.",
    "spool-",
    "unsafe-spool-",
    "collect.lock",
)


def physical_bytes(path: Path, error_type: type[Exception]) -> tuple[int, int]:
    """Count the memory store's regular files; refuse other entries and symlink swaps.

    An empty directory holds no bytes and is skipped: a provider sandbox such
    as Codex workspace-write mounts empty read-only directories (`.git`,
    `.codex` and similar) into each writable root. One with content is refused.
    """
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        directory = os.open(path, flags)
        try:
            entries = []
            for name in os.listdir(directory):
                if name.startswith(SIBLING_STORE_FILES):
                    continue
                entry = os.stat(name, dir_fd=directory, follow_symlinks=False)
                if stat.S_ISDIR(entry.st_mode) and _empty_directory(directory, name):
                    continue
                if not stat.S_ISREG(entry.st_mode):
                    raise OSError("unexpected non-file in memory store")
                entries.append(entry)
            return sum(entry.st_size for entry in entries), len(entries)
        finally:
            os.close(directory)
    except OSError as error:
        raise error_type(
            "MEMORY_UNAVAILABLE", f"unsafe store directory: {error}"
        ) from error


def _empty_directory(directory: int, name: str) -> bool:
    try:
        child = os.open(
            name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
        )
    except OSError:
        return False
    try:
        return not os.listdir(child)
    finally:
        os.close(child)


def temporary_matches(directory: int, name: str, descriptor: int) -> bool:
    try:
        entry = os.stat(name, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return False
    held = os.fstat(descriptor)
    return stat.S_ISREG(entry.st_mode) and (entry.st_dev, entry.st_ino) == (
        held.st_dev,
        held.st_ino,
    )


@contextmanager
def fence_backup(
    path: Path, name: str, db: sqlite3.Connection, memory_id: str, error_type
):
    """Keep an unsanitized fixed copy unreadable once primary erasure commits."""
    directory = descriptor = None
    try:
        directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            entry = os.stat(name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            yield
            return
        original_mode = stat.S_IMODE(entry.st_mode)
        access = os.O_PATH if original_mode == 0 else os.O_RDONLY
        descriptor = os.open(
            name, access | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
        )
        held = os.fstat(descriptor)
        if (
            not stat.S_ISREG(held.st_mode)
            or held.st_uid != os.geteuid()
            or held.st_nlink != 1
            or stat.S_IMODE(held.st_mode) != original_mode
            or (held.st_dev, held.st_ino) != (entry.st_dev, entry.st_ino)
            or not temporary_matches(directory, name, descriptor)
        ):
            raise OSError("fixed backup is not one owned regular file")
        if original_mode == 0:
            yield
            return
        try:
            os.fchmod(descriptor, 0)
            os.fsync(descriptor)
            if not temporary_matches(directory, name, descriptor):
                raise OSError("fixed backup changed while fencing")
            yield
        except BaseException:
            if (
                db.execute(
                    "SELECT 1 FROM tombstone WHERE memory_id=?", (memory_id,)
                ).fetchone()
                is None
            ):
                if not temporary_matches(directory, name, descriptor):
                    raise OSError("fixed backup changed before rollback")
                os.fchmod(descriptor, original_mode)
                os.fsync(descriptor)
            raise
    except OSError as error:
        raise error_type(
            "MEMORY_BACKUP_FAILED", "fixed backup cannot be safely fenced"
        ) from error
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if directory is not None:
            os.close(directory)


def usage_report(
    db: sqlite3.Connection,
    workspace_id: str,
    path: Path,
    tier_quota: dict[str, int],
    target: int,
    error_type: type[Exception],
) -> dict:
    rows = dict(db.execute("SELECT scope, bytes FROM usage"))
    physical, count = physical_bytes(path, error_type)
    return {
        "workspace_id": workspace_id,
        "logical": {tier: rows.get(f"tier:{tier}", 0) for tier in tier_quota},
        "quota": tier_quota,
        "physical_bytes": physical,
        "physical_target": target,
        "physical_limit_enforced": True,
        "physical_limit_scope": "cooperative-cli",
        "runtime_files": count,
    }


def usage(db: sqlite3.Connection, scope: str) -> int:
    row = db.execute("SELECT bytes FROM usage WHERE scope = ?", (scope,)).fetchone()
    return row[0] if row else 0


def fits(
    db: sqlite3.Connection,
    tier: str,
    domain: str | None,
    size: int,
    tier_quota: dict[str, int],
    domain_quota: int,
) -> bool:
    if usage(db, f"tier:{tier}") + size > tier_quota[tier]:
        return False
    return not domain or usage(db, f"domain:{domain}") + size <= domain_quota


def charge(db: sqlite3.Connection, tier: str, domain: str | None, size: int) -> None:
    for scope in [f"tier:{tier}"] + ([f"domain:{domain}"] if domain else []):
        db.execute(
            "INSERT INTO usage VALUES (?, ?) "
            "ON CONFLICT(scope) DO UPDATE SET bytes = bytes + excluded.bytes",
            (scope, size),
        )


@contextmanager
def mutation_lock(path: Path, error_type: type[Exception]):
    """Serialize cooperative CLI mutations; fail after the existing five seconds."""
    directory = None
    lock = None
    try:
        directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        lock = os.open(
            "memory.lock",
            os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW,
            0o600,
            dir_fd=directory,
        )
        if not stat.S_ISREG(os.fstat(lock).st_mode):
            raise OSError("mutation lock is not a regular file")
        until = time.monotonic() + 5
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError as error:
                if time.monotonic() >= until:
                    raise error_type("MEMORY_BUSY", "mutation lock busy") from error
                time.sleep(0.025)
        yield
    except OSError as error:
        raise error_type(
            "MEMORY_UNAVAILABLE", f"unsafe mutation lock: {error}"
        ) from error
    finally:
        if lock is not None:
            os.close(lock)
        if directory is not None:
            os.close(directory)


def admit(path: Path, target: int, reserve: int, error_type: type[Exception]) -> None:
    used, _ = physical_bytes(path, error_type)
    if used + reserve > target:
        raise error_type("MEMORY_STORAGE_FULL", "cooperative storage cap reached")


def journal_reserve(db: sqlite3.Connection, pages: int) -> int:
    """Upper bound journal bytes with cache spill off and one sector header."""
    page = db.execute("PRAGMA page_size").fetchone()[0]
    current = db.execute("PRAGMA page_count").fetchone()[0]
    return (current + pages + 1) * (page + 8) + 1024 * 1024


def configure_growth_limit(
    db: sqlite3.Connection,
    path: Path,
    target: int,
    max_db_bytes: int,
    error_type: type[Exception],
) -> None:
    """Reserve the old-page journal, then cap DB growth to remaining headroom."""
    used, _ = physical_bytes(path.parent, error_type)
    page = db.execute("PRAGMA page_size").fetchone()[0]
    current = db.execute("PRAGMA page_count").fetchone()[0]
    free = target - used - journal_reserve(db, 0)
    if free < page:
        raise error_type("MEMORY_STORAGE_FULL", "cooperative storage cap reached")
    allowed = min(max_db_bytes // page, current + free // page)
    db.execute(f"PRAGMA max_page_count={allowed}")


def bound_initial_db(db: sqlite3.Connection) -> None:
    page = db.execute("PRAGMA page_size").fetchone()[0]
    db.execute(f"PRAGMA max_page_count={(8 * 1024 * 1024) // page}")


def transition(
    db: sqlite3.Connection, *, to_schema: int, apply: bool, error_type: type[Exception]
) -> dict:
    version = int(
        db.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0]
    )
    if to_schema not in (2, 3) or version not in (1, 2, 3) or version > to_schema:
        raise error_type(
            "MEMORY_SCHEMA", "only forward migration to schema 2 or 3 is supported"
        )
    count = db.execute("SELECT count(*) FROM memory").fetchone()[0]
    if not apply or version == to_schema:
        return {
            "applied": False,
            "from_schema": version,
            "to_schema": to_schema,
            "documents": count,
        }
    db.execute("BEGIN IMMEDIATE")
    try:
        create_index(db)
        indexed = rebuild_index(db)
        if to_schema == 3:
            try:
                from . import memory_lifecycle as lifecycle
            except ImportError:
                import memory_lifecycle as lifecycle
            lifecycle.install(db)
            lifecycle.migrate_requests(db, error_type)
        db.execute(
            "UPDATE meta SET value=? WHERE key='schema_version'", (str(to_schema),)
        )
        db.execute("COMMIT")
    except Exception:
        db.execute("ROLLBACK")
        raise
    return {
        "applied": True,
        "from_schema": version,
        "to_schema": to_schema,
        "documents": indexed,
    }


def reindex(
    db: sqlite3.Connection, *, apply: bool, error_type: type[Exception]
) -> dict:
    version = int(
        db.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0]
    )
    if version not in (2, 3):
        raise error_type("MEMORY_MIGRATION_REQUIRED", "schema 2 is required")
    count = db.execute("SELECT count(*) FROM memory").fetchone()[0]
    if not apply:
        return {"applied": False, "documents": count}
    db.execute("BEGIN IMMEDIATE")
    try:
        indexed = rebuild_index(db)
        db.execute("COMMIT")
    except Exception:
        db.execute("ROLLBACK")
        raise
    return {"applied": True, "documents": indexed}


def validate(
    tier: str,
    body: dict,
    eligibility: str,
    sensitivity: str,
    tier_fields: dict,
    task_fields: tuple,
    allowed_eligibility: tuple,
    allowed_sensitivity: tuple,
    error_type: type[Exception],
) -> None:
    if tier not in tier_fields:
        raise error_type("MEMORY_SCHEMA", f"unknown tier {tier!r}")
    if not isinstance(body, dict):
        raise error_type("MEMORY_SCHEMA", "body must be a JSON object")
    missing = [
        field
        for field in tier_fields[tier]
        if not isinstance(body.get(field), str) or not body[field].strip()
    ]
    if missing:
        raise error_type("MEMORY_SCHEMA", f"{tier} body lacks text fields {missing}")
    copied = sorted(set(body) & set(task_fields))
    if copied:
        raise error_type("MEMORY_SCHEMA", f"Task state belongs to the Task: {copied}")
    if eligibility not in allowed_eligibility or sensitivity not in allowed_sensitivity:
        raise error_type("MEMORY_SCHEMA", "unknown eligibility or sensitivity")
    if "reuse_condition" in body and not isinstance(body["reuse_condition"], str):
        raise error_type("MEMORY_SCHEMA", "reuse_condition must be text")


def verify_backup(
    descriptor: int,
    workspace_id: str,
    revisions: int,
    conflicts: int,
    schema_version: str,
) -> None:
    with sqlite3.connect(f"file:/proc/self/fd/{descriptor}?mode=ro", uri=True) as db:
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise sqlite3.DatabaseError("backup integrity check failed")
        meta = dict(db.execute("SELECT key, value FROM meta"))
        if (
            meta.get("workspace_id") != workspace_id
            or meta.get("schema_version") != schema_version
        ):
            raise sqlite3.DatabaseError("backup identity or schema mismatch")
        for table, expected, sql in (
            (
                "revision",
                revisions,
                (
                    "SELECT count(*), count(CASE WHEN payload_bytes != "
                    "length(CAST(envelope AS BLOB)) THEN 1 END) FROM revision"
                ),
            ),
            (
                "conflict",
                conflicts,
                (
                    "SELECT count(*), count(CASE WHEN payload_bytes != "
                    "length(CAST(envelope AS BLOB)) THEN 1 END) FROM conflict"
                ),
            ),
        ):
            count, mismatches = db.execute(sql).fetchone()
            if count != expected:
                raise sqlite3.DatabaseError(f"backup {table} count mismatch")
            if mismatches:
                raise sqlite3.DatabaseError(f"backup {table} payload mismatch")
        if db.execute(
            "SELECT count(*) FROM memory m WHERE m.revision != "
            "(SELECT max(r.revision) FROM revision r WHERE r.memory_id = m.memory_id)"
        ).fetchone()[0]:
            raise sqlite3.DatabaseError("backup latest revisions mismatch")
