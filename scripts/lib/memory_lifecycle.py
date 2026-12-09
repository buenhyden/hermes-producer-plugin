"""Canonical requests, atomic results and contentless shared-memory tombstones."""

from __future__ import annotations

from datetime import UTC, datetime
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sqlite3

try:
    from . import memory_store_support as support
    from .detect_secrets_policy import load_strict_json_bytes
except ImportError:
    import memory_store_support as support
    from detect_secrets_policy import load_strict_json_bytes

SOURCE_TREES = ("scripts",)
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
SCHEMA = """
CREATE TABLE IF NOT EXISTS request_log(
  idempotency_key TEXT PRIMARY KEY, memory_id TEXT NOT NULL,
  request_digest TEXT NOT NULL, outcome TEXT NOT NULL) STRICT;
CREATE TABLE IF NOT EXISTS tombstone(
  memory_id TEXT PRIMARY KEY, revision INTEGER NOT NULL,
  erased_at TEXT NOT NULL, cleanup_pending INTEGER NOT NULL) STRICT;
"""


def canonical(value: object) -> str:
    """Keep JSON types distinct and reject values JSON cannot represent."""

    def check(item: object) -> None:
        if isinstance(item, dict):
            if any(type(key) is not str for key in item):
                raise ValueError("JSON object keys must be strings")
            for child in item.values():
                check(child)
        elif isinstance(item, list):
            for child in item:
                check(child)
        elif item is not None and type(item) not in (str, bool, int, float):
            raise ValueError("request must contain only JSON values")

    check(value)
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def request_digest(request: dict) -> str:
    return hashlib.sha256(canonical(request).encode("utf-8")).hexdigest()


def require_schema(db: sqlite3.Connection, error_type) -> None:
    version = db.execute(
        "SELECT value FROM meta WHERE key='schema_version'"
    ).fetchone()[0]
    if version != "3":
        raise error_type(
            "MEMORY_MIGRATION_REQUIRED", "explicit schema 3 migration is required"
        )


def check_tombstone(db: sqlite3.Connection, memory_id: str, error_type) -> None:
    if db.execute("SELECT 1 FROM tombstone WHERE memory_id=?", (memory_id,)).fetchone():
        raise error_type("MEMORY_ERASED", "this memory identifier was erased")


def replay(
    db: sqlite3.Connection, request: dict, digest: str, error_type
) -> dict | None:
    require_schema(db, error_type)
    check_tombstone(db, request["memory_id"], error_type)
    key = request["idempotency_key"]
    if key is None:
        return None
    row = db.execute(
        "SELECT request_digest, outcome FROM request_log WHERE idempotency_key=?",
        (key,),
    ).fetchone()
    if row is None:
        return None
    if row[0] != digest:
        raise error_type("MEMORY_SCHEMA", "idempotency key belongs to another request")
    outcome = json.loads(row[1])
    if outcome.get("code") == "MEMORY_CONFLICT":
        raise error_type(
            "MEMORY_CONFLICT",
            "this write was already stored as a conflict",
            **{k: v for k, v in outcome.items() if k != "code"},
            replayed=True,
        )
    return {**outcome, "replayed": True}


def record_result(
    db: sqlite3.Connection, request: dict, digest: str, outcome: dict
) -> None:
    if request["idempotency_key"] is not None:
        db.execute(
            "INSERT INTO request_log VALUES(?,?,?,?)",
            (
                request["idempotency_key"],
                request["memory_id"],
                digest,
                canonical(outcome),
            ),
        )


def normalize_repo_ref(ref: dict) -> dict:
    digest = ref.get("sha256")
    return {
        "kind": "repo-file",
        "path": ref.get("path"),
        "version": digest,
        "hash_algorithm": "sha256",
        "sha256": digest,
    }


def install(db: sqlite3.Connection) -> None:
    for statement in SCHEMA.split(";"):
        if statement.strip():
            db.execute(statement)


def migrate_requests(db: sqlite3.Connection, error_type) -> None:
    for table in ("revision", "conflict"):
        rows = db.execute(
            f"SELECT envelope, idempotency_key"
            + (",expected_revision,current_revision" if table == "conflict" else "")
            + f" FROM {table} WHERE idempotency_key IS NOT NULL"
        ).fetchall()
        for row in rows:
            envelope, key = json.loads(row[0]), row[1]
            refs = [normalize_repo_ref(ref) for ref in envelope["source_refs"]]
            expected = row[2] if table == "conflict" else envelope["revision"] - 1
            request = {
                field: envelope.get(field)
                for field in (
                    "memory_id",
                    "tier",
                    "owner",
                    "body",
                    "eligibility",
                    "sensitivity",
                    "valid_until",
                )
            }
            request.update(
                sources=[ref["path"] for ref in refs],
                source_refs=refs,
                expected_revision=expected,
                idempotency_key=key,
            )
            outcome = {
                "memory_id": envelope["memory_id"],
                "revision": envelope["revision"],
                "bytes": len(row[0].encode("utf-8")),
            }
            if table == "conflict":
                outcome = {
                    "code": "MEMORY_CONFLICT",
                    "stored": True,
                    "expected_revision": expected,
                    "current_revision": row[3],
                }
            try:
                record_result(db, request, request_digest(request), outcome)
            except (ValueError, TypeError, sqlite3.IntegrityError) as error:
                raise error_type(
                    "MEMORY_SCHEMA", "legacy retry record cannot be migrated"
                ) from error


@lru_cache(maxsize=2)
def owner_module(filename: str):
    path = Path(__file__).resolve().parents[1] / "harness" / filename
    spec = importlib.util.spec_from_file_location(
        "memory_owner_" + filename.replace("-", "_"), path
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_refs(refs: object, sources: list[str], error_type) -> list[dict]:
    if not isinstance(refs, list) or not refs:
        raise error_type("MEMORY_SCHEMA", "at least one source snapshot is required")
    copied = load_strict_json_bytes(canonical(refs).encode("utf-8"))
    repo_paths = []
    for ref in copied:
        if (
            not isinstance(ref, dict)
            or not isinstance(ref.get("sha256"), str)
            or not DIGEST.fullmatch(ref["sha256"])
        ):
            raise error_type("MEMORY_SCHEMA", "source snapshot digest is invalid")
        if ref.get("hash_algorithm") != "sha256" or ref.get("version") != ref["sha256"]:
            raise error_type("MEMORY_SCHEMA", "source snapshot version is invalid")
        if ref.get("kind") == "repo-file":
            if set(ref) != {
                "kind",
                "path",
                "version",
                "hash_algorithm",
                "sha256",
            } or not isinstance(ref.get("path"), str):
                raise error_type(
                    "MEMORY_SCHEMA", "repository source snapshot is invalid"
                )
            repo_paths.append(ref["path"])
        elif ref.get("kind") == "capture-event":
            fields = {
                "kind",
                "event_id",
                "provider",
                "session_id",
                "observed_at",
                "version",
                "hash_algorithm",
                "sha256",
            }
            if set(ref) != fields or any(
                not isinstance(ref[field], str) or not ref[field].strip()
                for field in fields
            ):
                raise error_type("MEMORY_SCHEMA", "capture source snapshot is invalid")
        else:
            raise error_type("MEMORY_SCHEMA", "unsupported source snapshot kind")
    if repo_paths != sources:
        raise error_type("MEMORY_SCHEMA", "source paths differ from frozen snapshots")
    return copied


def source_status(cwd: Path, root: Path, envelope: dict, digest_source) -> str:
    refs = envelope.get("source_refs")
    if not isinstance(refs, list) or not refs:
        return "unavailable"
    states = []
    for ref in refs:
        if not isinstance(ref, dict) or not isinstance(ref.get("sha256"), str):
            states.append("unavailable")
            continue
        if ref.get("kind", "repo-file") == "repo-file":
            actual = digest_source(root, ref.get("path"))
            if actual is None:
                states.append("unavailable")
            elif envelope.get("schema_version") == 2 and ref != normalize_repo_ref(ref):
                states.append("unavailable")
            else:
                states.append("current" if actual == ref["sha256"] else "changed")
        elif ref.get("kind") == "capture-event":
            snapshot = owner_module("session-capture.py").source_snapshot(
                cwd, ref.get("event_id")
            )
            if snapshot is None:
                states.append("unavailable")
            elif snapshot.get("source_status") == "content_expired":
                states.append("content_expired")
            else:
                states.append(
                    "current" if canonical(snapshot) == canonical(ref) else "changed"
                )
        else:
            states.append("unavailable")
    return next(
        (
            state
            for state in ("content_expired", "unavailable", "changed")
            if state in states
        ),
        "current",
    )


def write(
    db: sqlite3.Connection,
    request: dict,
    digest: str,
    workspace_id: str,
    *,
    path: Path,
    tier_quota: dict,
    domain_quota: int,
    max_payload: int,
    storage_target: int,
    max_db_bytes: int,
    error_type,
) -> dict:
    db.execute("BEGIN IMMEDIATE")
    try:
        done = replay(db, request, digest, error_type)
        if done is not None:
            db.execute("ROLLBACK")
            return done
        memory_id, tier = request["memory_id"], request["tier"]
        row = db.execute(
            "SELECT tier,revision FROM memory WHERE memory_id=?", (memory_id,)
        ).fetchone()
        if row and row[0] != tier:
            raise error_type("MEMORY_SCHEMA", "a memory keeps its tier")
        current = row[1] if row else 0
        expected = request["expected_revision"]
        domain = request["body"].get("domain_id") if tier == "domain" else None
        envelope = {
            key: request[key]
            for key in (
                "memory_id",
                "tier",
                "owner",
                "body",
                "eligibility",
                "sensitivity",
                "valid_until",
                "source_refs",
            )
        }
        envelope.update(
            schema_version=2,
            workspace_id=workspace_id,
            baseline_id=support.current_baseline(db),
            revision=current + 1,
            created_at=datetime.now(UTC).isoformat(timespec="seconds"),
            task_context=request["body"].get("task_ref"),
            reuse_condition=request["body"].get("reuse_condition"),
        )
        payload = json.dumps(
            envelope, sort_keys=True, ensure_ascii=False, allow_nan=False
        )
        size = len(payload.encode("utf-8"))
        if size > max_payload:
            raise error_type(
                "MEMORY_PAYLOAD_TOO_LARGE", f"{size} > {max_payload} bytes"
            )
        fits = support.fits(db, tier, domain, size, tier_quota, domain_quota)
        if fits:
            support.configure_growth_limit(
                db, path, storage_target, max_db_bytes, error_type
            )
        if expected != current:
            if fits:
                db.execute(
                    "INSERT INTO conflict(memory_id,expected_revision,current_revision,envelope,payload_bytes,idempotency_key) VALUES(?,?,?,?,?,?)",
                    (
                        memory_id,
                        expected,
                        current,
                        payload,
                        size,
                        request["idempotency_key"],
                    ),
                )
                support.charge(db, tier, domain, size)
                record_result(
                    db,
                    request,
                    digest,
                    {
                        "code": "MEMORY_CONFLICT",
                        "stored": True,
                        "expected_revision": expected,
                        "current_revision": current,
                    },
                )
                db.execute("COMMIT")
            raise error_type(
                "MEMORY_CONFLICT",
                "expected revision is stale",
                stored=fits,
                expected_revision=expected,
                current_revision=current,
            )
        if not fits:
            raise error_type("MEMORY_CAPACITY_EXCEEDED", f"{tier} quota reached")
        db.execute(
            "INSERT INTO revision VALUES(?,?,?,?,?)",
            (memory_id, current + 1, payload, size, request["idempotency_key"]),
        )
        db.execute(
            "INSERT INTO memory VALUES(?,?,?,?) ON CONFLICT(memory_id) DO UPDATE SET revision=excluded.revision,domain_id=excluded.domain_id",
            (memory_id, tier, domain, current + 1),
        )
        support.charge(db, tier, domain, size)
        support.index_envelope(db, envelope)
        outcome = {"memory_id": memory_id, "revision": current + 1, "bytes": size}
        record_result(db, request, digest, outcome)
        db.execute("COMMIT")
        return outcome
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")


def erase_rows(
    db: sqlite3.Connection,
    memory_id: str,
    expected_revision: int,
    *,
    apply: bool,
    error_type,
) -> dict:
    require_schema(db, error_type)
    erased = db.execute(
        "SELECT revision,erased_at,cleanup_pending FROM tombstone WHERE memory_id=?",
        (memory_id,),
    ).fetchone()
    row = db.execute(
        "SELECT revision FROM memory WHERE memory_id=?", (memory_id,)
    ).fetchone()
    revision = erased[0] if erased else row[0] if row else 0
    if expected_revision != revision:
        raise error_type(
            "MEMORY_CONFLICT",
            "erase expected revision is stale",
            current_revision=revision,
        )
    if not erased and not row:
        raise error_type("MEMORY_SCHEMA", "no such memory")
    outcome = {
        "memory_id": memory_id,
        "revision": revision,
        "applied": apply,
        "erased": bool(erased),
        "cleanup_pending": bool(erased and erased[2]),
    }
    if not apply:
        return outcome
    if erased:
        return {**outcome, "erased_at": erased[1]}
    timestamp = datetime.now(UTC).isoformat(timespec="microseconds")
    db.execute("PRAGMA secure_delete=ON")
    db.execute("BEGIN IMMEDIATE")
    try:
        db.execute(
            "INSERT INTO tombstone VALUES(?,?,?,1)", (memory_id, revision, timestamp)
        )
        charges = db.execute(
            "SELECT envelope,payload_bytes FROM revision WHERE memory_id=? UNION ALL SELECT envelope,payload_bytes FROM conflict WHERE memory_id=?",
            (memory_id, memory_id),
        ).fetchall()
        for payload, size in charges:
            envelope = json.loads(payload)
            domain = (
                envelope["body"].get("domain_id")
                if envelope["tier"] == "domain"
                else None
            )
            support.charge(db, envelope["tier"], domain, -size)
        db.execute("DELETE FROM usage WHERE bytes=0")
        db.execute(
            "DELETE FROM search_term WHERE docid IN (SELECT docid FROM search_document WHERE memory_id=?)",
            (memory_id,),
        )
        db.execute("DELETE FROM revision WHERE memory_id=?", (memory_id,))
        db.execute("DELETE FROM conflict WHERE memory_id=?", (memory_id,))
        db.execute("DELETE FROM memory WHERE memory_id=?", (memory_id,))
        db.execute("DELETE FROM search_document WHERE memory_id=?", (memory_id,))
        db.execute(
            "UPDATE meta SET value=CAST(value AS INTEGER)+1 WHERE key='index_generation'"
        )
        db.execute("COMMIT")
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")
    return {**outcome, "erased": True, "cleanup_pending": True, "erased_at": timestamp}
