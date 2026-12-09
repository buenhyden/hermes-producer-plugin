#!/usr/bin/env python3
"""One shared, revisioned SQLite memory store for linked worktrees.

Only init creates the store. Missing or foreign stores fail closed. Memory is
never Task status or approval. Source digests use the caller's worktree. A moved
main worktree requires approved reconnection; SQLite uses a rollback journal.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import os
import sqlite3
import stat
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import memory_store_support as support
import memory_lifecycle as lifecycle

try:
    import fcntl
except ImportError:  # Windows has no POSIX file locks.
    fcntl = None

SCHEMA_VERSION = 3
ENVELOPE_VERSION = 2
MiB = 1024 * 1024
# Proposed initial values (SPEC-0012); the owner may change a value, never the
# accounting: every revision and conflict counts toward its tier.
TIER_QUOTA = {"short-term": 64 * MiB, "long-term": 128 * MiB, "domain": 256 * MiB}
DOMAIN_QUOTA = 64 * MiB
MAX_PAYLOAD = 256 * 1024
MAX_DB_BYTES = 1024 * MiB
STORAGE_TARGET = 4096 * MiB  # cooperative CLI aggregate cap
MAX_RUNTIME_FILES = 8
TIER_FIELDS = {
    "short-term": ("task_ref", "context"),
    "long-term": ("claim", "reason"),
    "domain": ("domain_id", "symptom", "cause", "resolution"),
}
ELIGIBILITY = ("candidate", "current", "needs-review", "superseded", "withdrawn")
SENSITIVITY = ("public", "internal")
# Task state and verdicts have one owner, the Task; memory must not copy them.
TASK_STATE_FIELDS = ("status", "result", "acceptance", "approval", "verdict")
STORE_DIR = ".workspace-memory"
DB_NAME = "memory.sqlite3"
BACKUP_NAME = "memory.backup.sqlite3"

SCHEMA = """
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT NOT NULL) STRICT;
CREATE TABLE memory(
  memory_id TEXT PRIMARY KEY, tier TEXT NOT NULL, domain_id TEXT,
  revision INTEGER NOT NULL) STRICT;
CREATE TABLE revision(
  memory_id TEXT NOT NULL, revision INTEGER NOT NULL, envelope TEXT NOT NULL,
  payload_bytes INTEGER NOT NULL, idempotency_key TEXT UNIQUE,
  PRIMARY KEY(memory_id, revision)) STRICT;
CREATE TABLE conflict(
  id INTEGER PRIMARY KEY, memory_id TEXT NOT NULL,
  expected_revision INTEGER NOT NULL, current_revision INTEGER NOT NULL,
  envelope TEXT NOT NULL, payload_bytes INTEGER NOT NULL,
  idempotency_key TEXT UNIQUE) STRICT;
CREATE TABLE usage(scope TEXT PRIMARY KEY, bytes INTEGER NOT NULL) STRICT;
"""


class StoreError(Exception):
    def __init__(self, code: str, detail: str, **data: object) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.data = data


def _secure_available() -> bool:
    return (
        fcntl is not None
        and hasattr(os, "O_DIRECTORY")
        and hasattr(os, "O_NOFOLLOW")
        and Path("/proc/self/fd").is_dir()
    )


def _require_secure() -> None:
    if not _secure_available():
        raise StoreError(
            "MEMORY_UNAVAILABLE", "secure local store primitives are unavailable"
        )


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False
    )
    if result.returncode:
        raise StoreError("MEMORY_UNAVAILABLE", f"not a Git worktree: {cwd}")
    return result.stdout.strip()


def main_root(cwd: Path) -> Path:
    common = Path(_git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    if common.name != ".git":
        raise StoreError("MEMORY_UNAVAILABLE", f"no main worktree for {common}")
    return common.parent


def store_path(cwd: Path) -> Path:
    return main_root(cwd) / STORE_DIR / DB_NAME


def _safe_store_path(cwd: Path, *, create: bool = False) -> Path:
    path = store_path(cwd)
    if create and not path.parent.exists():
        path.parent.mkdir()
    try:
        parent = path.parent.lstat()
        if not stat.S_ISDIR(parent.st_mode):
            raise OSError("store directory is not a regular directory")
        if path.is_symlink() or (
            path.exists() and not stat.S_ISREG(path.lstat().st_mode)
        ):
            raise OSError("store database is not a regular file")
    except OSError as error:
        raise StoreError("MEMORY_UNAVAILABLE", f"unsafe store path: {error}") from error
    return path


def _connect(path: Path, *, create: bool = False) -> sqlite3.Connection:
    _require_secure()
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        flags = os.O_RDWR | os.O_NOFOLLOW | (os.O_CREAT | os.O_EXCL if create else 0)
        descriptor = os.open(path.name, flags, 0o600, dir_fd=directory)
        try:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise OSError("store database is not a regular file")
            db = sqlite3.connect(
                f"file:/proc/self/fd/{descriptor}?mode=rw",
                uri=True,
                timeout=5,
                isolation_level=None,
            )
        finally:
            os.close(descriptor)
    finally:
        os.close(directory)
    db.execute("PRAGMA journal_mode=DELETE")
    db.execute("PRAGMA cache_spill=OFF")
    db.execute("PRAGMA temp_store=MEMORY")
    page_size = db.execute("PRAGMA page_size").fetchone()[0]
    db.execute(f"PRAGMA max_page_count={MAX_DB_BYTES // page_size}")
    return db


def _open(cwd: Path) -> tuple[sqlite3.Connection, str]:
    _require_secure()
    path = _safe_store_path(cwd)
    if not path.is_file():
        raise StoreError("MEMORY_UNAVAILABLE", f"no shared store at {path}")
    db = None
    try:
        db = _connect(path)
        meta = dict(db.execute("SELECT key, value FROM meta"))
        workspace_id = meta["workspace_id"]
        if meta.get("schema_version") not in ("1", "2", "3"):
            raise KeyError("schema_version")
    except (sqlite3.Error, OSError, KeyError) as error:
        if db is not None:
            db.close()
        raise StoreError("MEMORY_UNAVAILABLE", f"unreadable store: {error}") from error
    if meta.get("root") != str(path.parents[1]):
        db.close()
        raise StoreError("MEMORY_UNAVAILABLE", f"store at {path} belongs elsewhere")
    return db, workspace_id


def init_store(cwd: Path, workspace_id: str) -> dict:
    _require_secure()
    path = _safe_store_path(cwd, create=True)
    if path.exists() or path.is_symlink():
        raise StoreError("MEMORY_EXISTS", f"store already exists at {path}")
    try:
        db = _connect(path, create=True)
    except (OSError, sqlite3.Error) as error:
        raise StoreError(
            "MEMORY_UNAVAILABLE", f"cannot create shared store: {error}"
        ) from error
    with db:
        support.bound_initial_db(db)
        db.executescript(SCHEMA)
        db.executemany(
            "INSERT INTO meta VALUES (?, ?)",
            [
                ("workspace_id", workspace_id),
                ("root", str(path.parents[1])),
                ("schema_version", str(SCHEMA_VERSION)),
                ("baseline_id", support.INITIAL_BASELINE),
            ],
        )
        support.create_index(db)
        lifecycle.install(db)
    db.close()
    return {"workspace_id": workspace_id, "path": str(path)}


def _digest(root: Path, relative: str) -> str | None:
    """Hash one repository file without traversing links or materializing its body."""
    return support.repo_digest(root, relative) if _secure_available() else None


def _source_status(root: Path, envelope: dict) -> str:
    return lifecycle.source_status(root, root, envelope, _digest)


def _validate(tier: str, body: dict, eligibility: str, sensitivity: str) -> None:
    support.validate(
        tier,
        body,
        eligibility,
        sensitivity,
        TIER_FIELDS,
        TASK_STATE_FIELDS,
        ELIGIBILITY,
        SENSITIVITY,
        StoreError,
    )


def capture_source_refs(cwd: Path, sources: list[str]) -> list[dict]:
    """Freeze repository provenance before acquiring a store write transaction."""
    if not isinstance(sources, list) or any(
        not isinstance(source, str) for source in sources
    ):
        raise StoreError("MEMORY_SCHEMA", "sources must be repository path strings")
    root = Path(_git(cwd, "rev-parse", "--show-toplevel"))
    refs = [
        lifecycle.normalize_repo_ref({"path": source, "sha256": _digest(root, source)})
        for source in sources
    ]
    if any(ref["sha256"] is None for ref in refs):
        raise StoreError("MEMORY_SCHEMA", "every source must be a readable file")
    return refs


def put(
    cwd: Path,
    *,
    memory_id: str,
    tier: str,
    owner: str,
    body: dict,
    sources: list[str],
    expected_revision: int,
    eligibility: str = "candidate",
    sensitivity: str = "internal",
    idempotency_key: str | None = None,
    valid_until: str | None = None,
    source_refs: list[dict] | None = None,
) -> dict:
    """Bind typed request meaning and record CAS, quota and result atomically."""
    _require_secure()
    _validate(tier, body, eligibility, sensitivity)
    valid_until = support.parse_valid_until(valid_until, StoreError)
    if (
        not isinstance(memory_id, str)
        or not memory_id.strip()
        or not isinstance(owner, str)
        or not owner.strip()
        or type(expected_revision) is not int
        or expected_revision < 0
        or (
            idempotency_key is not None
            and (not isinstance(idempotency_key, str) or not idempotency_key.strip())
        )
    ):
        raise StoreError(
            "MEMORY_SCHEMA", "memory identity, revision or retry key is invalid"
        )
    try:
        body = lifecycle.load_strict_json_bytes(
            lifecycle.canonical(body).encode("utf-8")
        )
        explicit = source_refs is not None
        refs = (
            lifecycle.validate_refs(source_refs, sources, StoreError)
            if explicit
            else capture_source_refs(cwd, sources)
        )
        if not refs:
            raise StoreError(
                "MEMORY_SCHEMA", "at least one source snapshot is required"
            )
        request = dict(
            memory_id=memory_id,
            tier=tier,
            owner=owner,
            body=body,
            sources=sources,
            source_refs=refs,
            expected_revision=expected_revision,
            eligibility=eligibility,
            sensitivity=sensitivity,
            idempotency_key=idempotency_key,
            valid_until=valid_until,
        )
        request = lifecycle.load_strict_json_bytes(
            lifecycle.canonical(request).encode("utf-8")
        )
        digest = lifecycle.request_digest(request)
    except (ValueError, TypeError, RecursionError) as error:
        raise StoreError("MEMORY_SCHEMA", "request must contain strict JSON") from error
    path = store_path(cwd)
    try:
        if explicit:
            with support.mutation_lock(path.parent, StoreError):
                db, _ = _open(cwd)
                try:
                    done = lifecycle.replay(db, request, digest, StoreError)
                finally:
                    db.close()
                if done is not None:
                    return done
            root = Path(_git(cwd, "rev-parse", "--show-toplevel"))
            if (
                _source_status(
                    root, {"schema_version": ENVELOPE_VERSION, "source_refs": refs}
                )
                != "current"
            ):
                raise StoreError(
                    "MEMORY_SCHEMA", "frozen source snapshot is no longer current"
                )
        with support.mutation_lock(path.parent, StoreError):
            db, workspace_id = _open(cwd)
            try:
                return lifecycle.write(
                    db,
                    request,
                    digest,
                    workspace_id,
                    path=path,
                    tier_quota=TIER_QUOTA,
                    domain_quota=DOMAIN_QUOTA,
                    max_payload=MAX_PAYLOAD,
                    storage_target=STORAGE_TARGET,
                    max_db_bytes=MAX_DB_BYTES,
                    error_type=StoreError,
                )
            finally:
                db.close()
    except sqlite3.DatabaseError as error:
        raise support.storage_error(error, StoreError) from error


def read(
    cwd: Path,
    memory_id: str | None = None,
    history: bool = False,
    *,
    task_ref: str | None = None,
    domain: str | None = None,
) -> dict:
    return support.read_store(
        cwd,
        memory_id,
        history,
        task_ref=task_ref,
        domain=domain,
        open_store=_open,
        git=_git,
        source_status=_source_status,
        error_type=StoreError,
    )


_verify_backup = support.verify_backup


def _copy_backup(source: sqlite3.Connection, target: sqlite3.Connection) -> None:
    source.backup(target)


_temporary_matches = support.temporary_matches


def backup(cwd: Path) -> dict:
    """Refresh the one fixed backup; on any failure keep the previous one."""
    db, workspace_id = _open(cwd)
    target = store_path(cwd).with_name(BACKUP_NAME)
    directory = None
    temporary = None
    descriptor = None
    try:
        _require_secure()
        directory = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            existing = os.stat(BACKUP_NAME, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            existing = None
        if existing and not stat.S_ISREG(existing.st_mode):
            raise OSError("backup target is not a regular file")
        db.execute("BEGIN")
        schema_version = db.execute(
            "SELECT value FROM meta WHERE key='schema_version'"
        ).fetchone()[0]
        revisions = db.execute("SELECT count(*) FROM revision").fetchone()[0]
        conflicts = db.execute("SELECT count(*) FROM conflict").fetchone()[0]
        support.admit(
            target.parent,
            STORAGE_TARGET,
            2 * store_path(cwd).stat().st_size + MiB,
            StoreError,
        )
        descriptor, name = tempfile.mkstemp(
            prefix=BACKUP_NAME + ".", suffix=".tmp", dir=f"/proc/self/fd/{directory}"
        )
        temporary = Path(name)
        copy = sqlite3.connect(f"file:/proc/self/fd/{descriptor}?mode=rw", uri=True)
        try:
            _copy_backup(db, copy)
        finally:
            copy.close()
        _verify_backup(descriptor, workspace_id, revisions, conflicts, schema_version)
        if not _temporary_matches(directory, temporary.name, descriptor):
            raise OSError("backup temporary file changed before promotion")
        db.execute("ROLLBACK")
        os.replace(
            temporary.name, BACKUP_NAME, src_dir_fd=directory, dst_dir_fd=directory
        )
    except (OSError, sqlite3.Error) as error:
        raise StoreError("MEMORY_BACKUP_FAILED", str(error)) from error
    finally:
        if (
            temporary is not None
            and descriptor is not None
            and directory is not None
            and _temporary_matches(directory, temporary.name, descriptor)
        ):
            os.unlink(temporary.name, dir_fd=directory)
        if descriptor is not None:
            os.close(descriptor)
        if directory is not None:
            os.close(directory)
        db.close()
    return {
        "workspace_id": workspace_id,
        "backup": str(target),
        "revisions": revisions,
        "conflicts": conflicts,
    }


def usage(cwd: Path) -> dict:
    db, workspace_id = _open(cwd)
    try:
        return support.usage_report(
            db,
            workspace_id,
            store_path(cwd).parent,
            TIER_QUOTA,
            STORAGE_TARGET,
            StoreError,
        )
    finally:
        db.close()


@contextmanager
def promotion_guard(cwd: Path, memory_id: str):
    """Order cooperative promotion and erase mutations memory before analysis."""
    _require_secure()
    if not isinstance(memory_id, str) or not memory_id.strip():
        raise StoreError("MEMORY_SCHEMA", "memory identifier is required")
    with support.mutation_lock(store_path(cwd).parent, StoreError):
        db, _ = _open(cwd)
        try:
            lifecycle.require_schema(db, StoreError)
            lifecycle.check_tombstone(db, memory_id, StoreError)
        finally:
            db.close()
        yield


def erase(
    cwd: Path, memory_id: str, *, expected_revision: int, apply: bool = False
) -> dict:
    """Erase one identifier; a pending tombstone resumes interrupted cleanup."""
    _require_secure()
    if (
        not isinstance(memory_id, str)
        or not memory_id.strip()
        or type(expected_revision) is not int
        or expected_revision < 0
        or type(apply) is not bool
    ):
        raise StoreError("MEMORY_SCHEMA", "memory identifier and revision are required")
    path = store_path(cwd)
    with support.mutation_lock(path.parent, StoreError):
        db, workspace_id = _open(cwd)
        try:
            outcome = lifecycle.erase_rows(
                db, memory_id, expected_revision, apply=False, error_type=StoreError
            )
            if not apply or (outcome["erased"] and not outcome["cleanup_pending"]):
                return {"workspace_id": workspace_id, **outcome, "applied": apply}
            analysis = lifecycle.owner_module("session-analysis.py")
            analysis_directory = main_root(cwd) / ".workspace-capture"
            try:
                with (
                    support.fence_backup(
                        path.parent, BACKUP_NAME, db, memory_id, StoreError
                    ),
                    analysis.analysis_backup_guard(analysis_directory, db, memory_id),
                ):
                    outcome = lifecycle.erase_rows(
                        db,
                        memory_id,
                        expected_revision,
                        apply=True,
                        error_type=StoreError,
                    )
            except (analysis.AnalysisError, OSError) as error:
                raise StoreError(
                    "MEMORY_BACKUP_FAILED", "analysis backup cannot be safely fenced"
                ) from error
            try:
                analysis.cancel_memory_promotions(
                    analysis_directory,
                    memory_id,
                    outcome["erased_at"],
                )
                db.execute("VACUUM")
                # The existing fixed backup must carry the deletion tombstone too.
                _backup_without_lock(cwd)
                db.execute(
                    "UPDATE tombstone SET cleanup_pending=0 WHERE memory_id=?",
                    (memory_id,),
                )
            except Exception as error:
                raise StoreError(
                    "MEMORY_ERASE_PENDING",
                    "memory is erased; cleanup must be retried",
                    memory_id=memory_id,
                    cleanup_pending=True,
                ) from error
            return {"workspace_id": workspace_id, **outcome, "cleanup_pending": False}
        except sqlite3.DatabaseError as error:
            raise support.storage_error(error, StoreError) from error
        finally:
            db.close()


_init_without_lock = init_store
_backup_without_lock = backup


def init_store(cwd: Path, workspace_id: str) -> dict:
    _require_secure()
    path = _safe_store_path(cwd, create=True)
    with support.mutation_lock(path.parent, StoreError):
        support.admit(path.parent, STORAGE_TARGET, 20 * MiB, StoreError)
        return _init_without_lock(cwd, workspace_id)


def backup(cwd: Path) -> dict:
    _require_secure()
    with support.mutation_lock(store_path(cwd).parent, StoreError):
        return _backup_without_lock(cwd)


def query(
    cwd: Path,
    query_text: str,
    *,
    tier: str | None = None,
    domain: str | None = None,
    limit: int = 10,
    cursor: str | None = None,
    task_ref: str | None = None,
) -> dict:
    return support.query_store(
        cwd,
        query_text,
        tier=tier,
        domain=domain,
        limit=limit,
        cursor=cursor,
        task_ref=task_ref,
        open_store=_open,
        git=_git,
        source_status=_source_status,
        error_type=StoreError,
    )


def _maintain(cwd: Path, apply: bool, action) -> dict:
    """Run one locked store maintenance action and map storage errors."""
    _require_secure()
    with support.mutation_lock(store_path(cwd).parent, StoreError):
        db, workspace_id = _open(cwd)
        try:
            if apply:
                support.configure_growth_limit(
                    db, store_path(cwd), STORAGE_TARGET, MAX_DB_BYTES, StoreError
                )
            return {"workspace_id": workspace_id, **action(db)}
        except sqlite3.DatabaseError as error:
            raise support.storage_error(error, StoreError) from error
        finally:
            db.close()


def migrate(cwd: Path, *, to_schema: int = 3, apply: bool = False) -> dict:
    def transition(db):
        version = int(
            db.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[
                0
            ]
        )
        saved = (
            _backup_without_lock(cwd)
            if apply and to_schema in (2, 3) and version < to_schema
            else None
        )
        result = support.transition(
            db, to_schema=to_schema, apply=apply, error_type=StoreError
        )
        return {**result, **({"backup": saved["backup"]} if saved else {})}

    return _maintain(cwd, apply, transition)


def reindex(cwd: Path, *, apply: bool = False) -> dict:
    return _maintain(
        cwd, apply, lambda db: support.reindex(db, apply=apply, error_type=StoreError)
    )


def rebaseline(cwd: Path, baseline_id: str, *, apply: bool = False) -> dict:
    """Make a new baseline current; earlier records leave default reads only."""
    return _maintain(
        cwd,
        apply,
        lambda db: support.rebaseline(
            db, baseline_id, apply=apply, error_type=StoreError
        ),
    )


def _cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init").add_argument("--workspace-id", required=True)
    write = commands.add_parser("put")
    write.add_argument("--memory-id", required=True)
    write.add_argument("--tier", required=True, choices=TIER_FIELDS)
    write.add_argument("--owner", required=True)
    write.add_argument("--body-json", required=True)
    write.add_argument("--source", action="append", default=[])
    write.add_argument("--expected-revision", type=int, required=True)
    write.add_argument("--eligibility", default="candidate", choices=ELIGIBILITY)
    write.add_argument("--sensitivity", default="internal", choices=SENSITIVITY)
    write.add_argument("--idempotency-key")
    write.add_argument("--valid-until")
    write.add_argument("--source-refs-json")
    reader = commands.add_parser("read")
    reader.add_argument("--memory-id")
    reader.add_argument("--history", action="store_true")
    reader.add_argument("--task-ref")
    reader.add_argument("--domain")
    commands.add_parser("backup")
    commands.add_parser("usage")
    search = commands.add_parser("query")
    search.add_argument("--query", required=True)
    search.add_argument("--tier", choices=TIER_FIELDS)
    search.add_argument("--domain")
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--cursor")
    search.add_argument("--task-ref", required=True)
    deletion = commands.add_parser("erase")
    deletion.add_argument("--memory-id", required=True)
    deletion.add_argument("--expected-revision", required=True, type=int)
    deletion.add_argument("--apply", action="store_true")
    migration = commands.add_parser("migrate")
    migration.add_argument("--to-schema", type=int, required=True)
    migration.add_argument("--apply", action="store_true")
    commands.add_parser("reindex").add_argument("--apply", action="store_true")
    rebase = commands.add_parser("rebaseline")
    rebase.add_argument("--baseline-id", required=True)
    rebase.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    cwd = Path.cwd()
    try:
        if args.command == "init":
            result = init_store(cwd, args.workspace_id)
        elif args.command == "put":
            result = put(
                cwd,
                memory_id=args.memory_id,
                tier=args.tier,
                owner=args.owner,
                body=lifecycle.load_strict_json_bytes(args.body_json.encode("utf-8")),
                sources=args.source,
                expected_revision=args.expected_revision,
                eligibility=args.eligibility,
                sensitivity=args.sensitivity,
                idempotency_key=args.idempotency_key,
                valid_until=args.valid_until,
                source_refs=(
                    lifecycle.load_strict_json_bytes(
                        args.source_refs_json.encode("utf-8")
                    )
                    if args.source_refs_json
                    else None
                ),
            )
        elif args.command == "read":
            result = read(
                cwd,
                args.memory_id,
                args.history,
                task_ref=args.task_ref,
                domain=args.domain,
            )
        elif args.command == "query":
            result = query(
                cwd,
                args.query,
                tier=args.tier,
                domain=args.domain,
                limit=args.limit,
                cursor=args.cursor,
                task_ref=args.task_ref,
            )
        elif args.command == "erase":
            result = erase(
                cwd,
                args.memory_id,
                expected_revision=args.expected_revision,
                apply=args.apply,
            )
        elif args.command == "migrate":
            result = migrate(cwd, to_schema=args.to_schema, apply=args.apply)
        elif args.command == "reindex":
            result = reindex(cwd, apply=args.apply)
        elif args.command == "rebaseline":
            result = rebaseline(cwd, args.baseline_id, apply=args.apply)
        else:
            result = backup(cwd) if args.command == "backup" else usage(cwd)
    except StoreError as error:
        print(json.dumps({"code": error.code, "error": str(error), **error.data}))
        return 1
    except (ValueError, AttributeError, TypeError) as error:
        print(json.dumps({"code": "MEMORY_SCHEMA", "error": str(error)}))
        return 1
    print(
        json.dumps(
            result,
            ensure_ascii=False,
            separators=(",", ":") if args.command == "query" else None,
            indent=None if args.command == "query" else 2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(_cli(sys.argv[1:]))
