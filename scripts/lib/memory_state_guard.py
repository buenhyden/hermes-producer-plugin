"""A04-MEMORY-SESSIONS shared memory state fencing, purpose guard, TTL, and Antigravity envelope.

Implements the D04/D16 lowercase store states (`uninitialized`, `maintenance`,
`fenced`, `verify_only`, `active`), generation fencing, read-only foreign DB /
hot-journal rejection without byte mutation, strict candidate/outbox TTL without
pending extension, and Antigravity capture event normalization.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

STORE_STATES = frozenset(
    {"uninitialized", "maintenance", "fenced", "verify_only", "active"}
)
VALID_PURPOSES = frozenset({"workspace-memory", "session-capture", "session-analysis"})
ANTIGRAVITY_EVENTS = frozenset(
    {
        "SessionStart",
        "PreToolUse",
        "PostToolUse",
        "PreInvocation",
        "PostInvocation",
        "Stop",
    }
)
ANTIGRAVITY_SURFACES = frozenset({"app", "ide", "ide_extension", "cli"})
LEGACY_GEMINI_EVENTS = frozenset(
    {"BeforeAgent", "BeforeTool", "AfterAgent", "AfterTool", "PreCompress"}
)


class StoreGuardError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class StoreIdentity:
    workspace_id: str
    generation: int
    state: str
    purpose: str

    def validate(self) -> None:
        if not self.workspace_id or self.generation < 1:
            raise StoreGuardError(
                "STORE_IDENTITY_INVALID", "invalid workspace_id or generation"
            )
        if self.state not in STORE_STATES:
            raise StoreGuardError(
                "STORE_STATE_INVALID", f"invalid state {self.state!r}"
            )
        if self.purpose not in VALID_PURPOSES:
            raise StoreGuardError(
                "STORE_PURPOSE_INVALID", f"invalid purpose {self.purpose!r}"
            )


@dataclass(frozen=True)
class VerifyToken:
    workspace_id: str
    generation: int
    purpose: str
    allowed_ops: frozenset[str]
    expires_at: datetime


def admit_write(
    identity: StoreIdentity,
    *,
    writer_workspace_id: str,
    writer_generation: int,
    operation: str,
    drain_owner: bool = False,
    verify_token: VerifyToken | None = None,
    now: datetime | None = None,
) -> None:
    """Admit or reject a store write based on state, workspace_id, and generation."""
    identity.validate()
    current_time = now or datetime.now(timezone.utc)
    if writer_workspace_id != identity.workspace_id:
        raise StoreGuardError(
            "WORKSPACE_MISMATCH",
            f"writer workspace {writer_workspace_id!r} != store {identity.workspace_id!r}",
        )
    if writer_generation != identity.generation:
        raise StoreGuardError(
            "GENERATION_MISMATCH",
            f"stale or future generation {writer_generation} != {identity.generation}",
        )
    if identity.state == "active":
        return
    if identity.state == "maintenance":
        if drain_owner and operation == "drain":
            return
        raise StoreGuardError(
            "STORE_MAINTENANCE", "new admission blocked while store is in maintenance"
        )
    if identity.state == "verify_only":
        if (
            verify_token is not None
            and verify_token.workspace_id == identity.workspace_id
            and verify_token.generation == identity.generation
            and verify_token.purpose == identity.purpose
            and operation in verify_token.allowed_ops
            and current_time < verify_token.expires_at
        ):
            return
        raise StoreGuardError(
            "STORE_VERIFY_ONLY", "write requires a valid scoped verify_only token"
        )
    raise StoreGuardError(
        f"STORE_{identity.state.upper()}", f"writes blocked in state {identity.state!r}"
    )


def inspect_sqlite_purpose(
    db_path: Path,
    *,
    expected_purpose: str,
    expected_workspace_id: str,
    registered_owner: bool = True,
) -> dict[str, str]:
    """Read-only purpose/workspace inspection that never mutates foreign DBs or hot journals."""
    if expected_purpose not in VALID_PURPOSES:
        raise StoreGuardError(
            "STORE_PURPOSE_INVALID", f"invalid purpose {expected_purpose!r}"
        )
    if not db_path.is_file():
        raise StoreGuardError("STORE_MISSING", f"database does not exist: {db_path}")

    journal = Path(str(db_path) + "-journal")
    wal = Path(str(db_path) + "-wal")
    if not registered_owner and (journal.exists() or wal.exists()):
        raise StoreGuardError(
            "FOREIGN_HOT_JOURNAL",
            "refusing to open unregistered database with active journal/WAL sidecars",
        )

    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    try:
        conn = sqlite3.connect(uri, uri=True, timeout=1.0)
    except sqlite3.Error as exc:
        raise StoreGuardError(
            "STORE_RO_OPEN_FAILED", f"read-only open failed: {exc}"
        ) from exc
    try:
        rows = dict(conn.execute("SELECT key, value FROM store_meta").fetchall())
    except sqlite3.Error as exc:
        raise StoreGuardError(
            "FOREIGN_DATABASE", f"missing or unreadable store_meta table: {exc}"
        ) from exc
    finally:
        conn.close()

    if rows.get("purpose") != expected_purpose:
        raise StoreGuardError(
            "PURPOSE_MISMATCH",
            f"store purpose {rows.get('purpose')!r} != expected {expected_purpose!r}",
        )
    if rows.get("workspace_id") != expected_workspace_id:
        raise StoreGuardError(
            "WORKSPACE_MISMATCH",
            f"store workspace_id {rows.get('workspace_id')!r} != expected {expected_workspace_id!r}",
        )
    return rows


def candidate_expires_at(
    created_at: datetime,
    *,
    decided_at: datetime | None = None,
    source_expires_at: datetime | None = None,
) -> datetime:
    """Compute strict candidate expiration: min(created+90d, decided+30d, source_expires_at).

    Pending outbox state never extends TTL (A04-MEMORY-SESSIONS).
    """
    candidates = [created_at + timedelta(days=90)]
    if decided_at is not None:
        candidates.append(decided_at + timedelta(days=30))
    if source_expires_at is not None:
        candidates.append(source_expires_at)
    return min(candidates)


def is_candidate_expired(
    created_at: datetime,
    *,
    now: datetime,
    decided_at: datetime | None = None,
    source_expires_at: datetime | None = None,
    outbox_state: str | None = None,
) -> bool:
    """Return True once the strict TTL ceiling is reached, regardless of pending outbox."""
    _ = outbox_state  # Explicitly never extends TTL.
    return now >= candidate_expires_at(
        created_at, decided_at=decided_at, source_expires_at=source_expires_at
    )


def normalize_antigravity_event(
    payload: dict[str, object],
    *,
    canonical_workspace_root: Path,
    provider_surface: str | None = None,
) -> dict[str, object]:
    """Normalize an Antigravity hook payload into the shared capture envelope."""
    event_name = payload.get("hookEventName")
    if event_name in LEGACY_GEMINI_EVENTS:
        raise StoreGuardError(
            "LEGACY_GEMINI_EVENT",
            f"Gemini CLI event {event_name!r} is not an Antigravity event",
        )
    if not isinstance(event_name, str) or event_name not in ANTIGRAVITY_EVENTS:
        raise StoreGuardError(
            "UNSUPPORTED_ANTIGRAVITY_EVENT", f"unsupported event {event_name!r}"
        )
    if provider_surface is not None and provider_surface not in ANTIGRAVITY_SURFACES:
        raise StoreGuardError(
            "INVALID_PROVIDER_SURFACE", f"invalid provider_surface {provider_surface!r}"
        )
    conv_id = payload.get("conversationId")
    if not isinstance(conv_id, str) or not conv_id.strip():
        raise StoreGuardError("MISSING_CONVERSATION_ID", "conversationId is required")

    canonical = canonical_workspace_root.resolve()
    workspace_paths = payload.get("workspacePaths") or []
    matched_root: str | None = None
    if isinstance(workspace_paths, list):
        for entry in workspace_paths:
            if isinstance(entry, str) and entry.strip():
                try:
                    if Path(entry).resolve() == canonical:
                        matched_root = str(canonical)
                        break
                except OSError:
                    continue
    if matched_root is None:
        raise StoreGuardError(
            "WORKSPACE_ROOT_UNMATCHED",
            "canonical workspace root is not present in workspacePaths (refusing workspacePaths[0] fallback)",
        )

    tool_call = (
        payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    )
    return {
        "provider": "antigravity",
        "provider_surface": provider_surface,
        "session_id": conv_id,
        "hook_event": event_name,
        "workspace_root": matched_root,
        "cwd": payload.get("cwd") if isinstance(payload.get("cwd"), str) else None,
        "transcript_path": (
            payload.get("transcriptPath")
            if isinstance(payload.get("transcriptPath"), str)
            else None
        ),
        "model_name": (
            payload.get("modelName")
            if isinstance(payload.get("modelName"), str)
            else None
        ),
        "last_user_input": (
            payload.get("lastUserInput")
            if isinstance(payload.get("lastUserInput"), str)
            else None
        ),
        "tool_call_id": tool_call.get("id")
        if isinstance(tool_call.get("id"), str)
        else None,
        "exit_code": None,
        "parent_id": None,
    }
