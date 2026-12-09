"""What a default memory read or query returns, and the search projection.

The search index is derived from retained revisions and is never a second
source of bodies. Baseline, expiry, eligibility and source status decide what
a default read returns; Hangul and mixed-script terms decide what a query
matches. The CLI reaches these through `memory_store_support`.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import re
import sqlite3
import time
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


INDEX_SCHEMA = """
CREATE TABLE IF NOT EXISTS search_document(
  docid INTEGER PRIMARY KEY, memory_id TEXT NOT NULL UNIQUE,
  revision INTEGER NOT NULL,
  normalized TEXT NOT NULL) STRICT;
CREATE TABLE IF NOT EXISTS search_term(
  term TEXT NOT NULL, docid INTEGER NOT NULL,
  PRIMARY KEY(term, docid)) STRICT;
CREATE INDEX IF NOT EXISTS search_term_docid ON search_term(docid);
"""

MAX_QUERY_TERMS = 32
MAX_SCAN_ROWS = 500
MAX_QUERY_SECONDS = 2.0
MAX_EXCLUSIONS = 50

# A store without a recorded baseline, and an envelope written before the
# field existed, belong to this baseline.
INITIAL_BASELINE = "initial"

BASELINE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")


def current_baseline(db: sqlite3.Connection) -> str:
    row = db.execute("SELECT value FROM meta WHERE key = 'baseline_id'").fetchone()
    return row[0] if row else INITIAL_BASELINE


def envelope_baseline(envelope: dict) -> str:
    return envelope.get("baseline_id") or INITIAL_BASELINE


def parse_valid_until(value: str | None, error_type) -> str | None:
    """Normalize an optional expiry to UTC seconds; a naive time is refused."""
    if value is None:
        return None
    try:
        moment = datetime.fromisoformat(value) if isinstance(value, str) else None
        if moment is not None and moment.tzinfo is not None:
            return moment.astimezone(UTC).isoformat(timespec="seconds")
    except (ValueError, OverflowError):
        pass
    raise error_type("MEMORY_SCHEMA", "valid_until needs an ISO time with offset")


def expired(envelope: dict, now: datetime | None = None) -> bool:
    """A stored expiry that cannot be read counts as passed, never as open."""
    until = envelope.get("valid_until")
    if until is None:
        return False
    try:
        moment = datetime.fromisoformat(until)
        if moment.tzinfo is None:
            return True
        return moment <= (now or datetime.now(UTC))
    except (TypeError, ValueError):
        return True


def validate_scope(task_ref: str | None, error_type) -> str:
    if (
        not isinstance(task_ref, str)
        or not task_ref.strip()
        or len(task_ref.encode("utf-8")) > 256
    ):
        raise error_type("MEMORY_SCOPE_INVALID", "task_ref needs a Task artifact ID")
    return task_ref


def exclusion_reason(
    envelope: dict,
    baseline: str,
    root: Path,
    source_status,
    *,
    task_ref: str,
    domain: str | None,
    workspace_id: str,
    conflict_count: int = 0,
    source_state: str | None = None,
):
    """Why a current revision is not reusable now, or None when it is."""
    if envelope.get("workspace_id") != workspace_id:
        return "other-workspace"
    if conflict_count:
        return "conflict"
    if envelope.get("eligibility") != "current":
        return envelope.get("eligibility") or "ineligible"
    tier = envelope.get("tier")
    body = envelope.get("body") or {}
    if tier == "short-term" and body.get("task_ref") != task_ref:
        return "other-task"
    if tier == "domain":
        if domain is None:
            return "domain-not-selected"
        if body.get("domain_id") != domain:
            return "other-domain"
    if envelope_baseline(envelope) != baseline:
        return "other-baseline"
    if expired(envelope):
        return "expired"
    state = source_state if source_state is not None else source_status(root, envelope)
    if state != "current":
        return "source-" + state.replace("_", "-")
    return None


def normalized(text: str) -> str:
    canonical = unicodedata.normalize("NFKC", text).casefold()
    return "".join(
        char
        for char in unicodedata.normalize("NFKD", canonical)
        if not unicodedata.combining(char)
    )


# Hangul syllables and Jamo; `normalized` decomposes syllables into Jamo.
_HANGUL = "\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3"

HANGUL = re.compile(f"[{_HANGUL}]")

SCRIPT_PIECE = re.compile(f"[{_HANGUL}]+|[^{_HANGUL}]+")

# Common Korean particles, longest first; a query term drops one trailing
# particle only when at least two syllables remain.
PARTICLES = (
    "에서는",
    "에게서",
    "으로는",
    "으로",
    "에서",
    "에게",
    "까지",
    "부터",
    "처럼",
    "보다",
    "은",
    "는",
    "이",
    "가",
    "을",
    "를",
    "에",
    "의",
    "로",
    "와",
    "과",
    "도",
    "만",
)


def index_terms(text: str) -> tuple[str, ...]:
    """Words, plus the script pieces of a word that mixes Hangul and others."""
    found = []
    for word in re.findall(r"\w+", normalized(text), re.UNICODE):
        found.append(word)
        pieces = SCRIPT_PIECE.findall(word)
        if len(pieces) > 1:
            found.extend(pieces)
    return tuple(dict.fromkeys(found))


def query_terms(text: str, error_type) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Split a query the way `index_terms` splits a record.

    Non-Hangul pieces are exact indexed terms. Hangul text has no reliable word
    boundaries, so a Hangul piece drops one trailing particle and then matches
    as a substring of the record with whitespace removed, syllable by syllable.
    A pure particle is ignored; a one-syllable piece is ignored inside a word
    that also has other characters (`2026년`) and refused on its own, instead
    of matching nearly every record.
    """
    exact, korean = [], []
    for word in re.findall(r"\w+", normalized(text), re.UNICODE):
        pieces = SCRIPT_PIECE.findall(word)
        for piece in pieces:
            if not HANGUL.search(piece):
                exact.append(piece)
                continue
            syllables = unicodedata.normalize("NFC", piece)
            if syllables in PARTICLES:
                continue
            for particle in PARTICLES:
                if syllables.endswith(particle) and len(syllables) - len(particle) >= 2:
                    syllables = syllables[: -len(particle)]
                    break
            if len(syllables) < 2:
                if len(pieces) > 1:
                    continue
                raise error_type(
                    "MEMORY_QUERY_INVALID", "a Korean term needs at least two syllables"
                )
            korean.append(normalized(syllables))
    exact_terms, korean_terms = (
        tuple(dict.fromkeys(exact)),
        tuple(dict.fromkeys(korean)),
    )
    if len(exact_terms) > MAX_QUERY_TERMS or len(korean_terms) > MAX_QUERY_TERMS:
        raise error_type("MEMORY_QUERY_INVALID", "query needs 1 to 32 terms")
    return exact_terms, korean_terms


# Whitespace removed before a Hangul match, the same set in SQL and Python.
WHITESPACE = " \t\n\r\x0b\x0c"
_COMPACT = "d.normalized"
for _code in (32, 9, 10, 13, 11, 12):
    _COMPACT = f"replace({_COMPACT},char({_code}),'')"
# SQL prefilters on Jamo; a NULL padding term always passes, so the SQL is
# fixed. The Python check then compares syllables, so a term ending in an open
# syllable does not match a longer syllable (`모드` against `모든`).
KOREAN_FILTER = " AND ".join(
    f"(? IS NULL OR instr({_COMPACT}, ?) > 0)" for _ in range(MAX_QUERY_TERMS)
)


def compact_text(envelope: dict) -> str:
    text = normalized(document_text(envelope)).translate(
        {ord(char): None for char in WHITESPACE}
    )
    return unicodedata.normalize("NFC", text)


def korean_matches(envelope: dict, korean: tuple[str, ...]) -> bool:
    compact = compact_text(envelope)
    return all(unicodedata.normalize("NFC", term) in compact for term in korean)


def unresolved_conflicts(db: sqlite3.Connection) -> dict[str, int]:
    """Conflicts lost against each memory's current revision and not yet answered."""
    return dict(
        db.execute(
            "SELECT c.memory_id, count(*) FROM conflict c JOIN memory m"
            " ON m.memory_id = c.memory_id AND c.current_revision = m.revision"
            " GROUP BY c.memory_id"
        )
    )


def document_text(envelope: dict) -> str:
    body = envelope.get("body", {})
    pieces = [envelope.get("memory_id", ""), envelope.get("owner", "")]
    if isinstance(body, dict):
        # Sorted, as the stored payload is, so write and rebuild index the same.
        pieces.extend(body[key] for key in sorted(body) if isinstance(body[key], str))
    return " ".join(pieces)


def create_index(db: sqlite3.Connection) -> None:
    for statement in INDEX_SCHEMA.split(";"):
        if statement.strip():
            db.execute(statement)
    db.execute("INSERT OR IGNORE INTO meta VALUES ('index_generation', '0')")


def index_envelope(db: sqlite3.Connection, envelope: dict) -> None:
    memory_id = envelope["memory_id"]
    prior = db.execute(
        "SELECT docid FROM search_document WHERE memory_id = ?", (memory_id,)
    ).fetchone()
    if prior:
        db.execute("DELETE FROM search_term WHERE docid = ?", (prior[0],))
    db.execute("DELETE FROM search_document WHERE memory_id = ?", (memory_id,))
    text = document_text(envelope)
    inserted = db.execute(
        "INSERT INTO search_document(memory_id, revision, normalized) VALUES (?, ?, ?)",
        (memory_id, envelope["revision"], normalized(text)),
    )
    db.executemany(
        "INSERT INTO search_term VALUES (?, ?)",
        [(term, inserted.lastrowid) for term in index_terms(text)],
    )
    db.execute(
        "UPDATE meta SET value = CAST(value AS INTEGER) + 1"
        " WHERE key = 'index_generation'"
    )


def _cursor_token(generation: int, fingerprint: str, last: str) -> str:
    payload = json.dumps([generation, fingerprint, last], separators=(",", ":"))
    return base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")


def _read_cursor(token: str, error_type: type[Exception]) -> list:
    try:
        if not isinstance(token, str) or len(token) > 2048:
            raise ValueError("cursor too large")
        raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4))
        value = json.loads(raw)
        if not isinstance(value, list) or len(value) != 3:
            raise ValueError("invalid cursor")
        return value
    except (ValueError, UnicodeError, binascii.Error) as error:
        raise error_type("MEMORY_CURSOR_INVALID", "invalid cursor") from error


def read_store(
    cwd: Path,
    memory_id: str | None = None,
    history: bool = False,
    *,
    task_ref: str | None = None,
    domain: str | None = None,
    open_store,
    git,
    source_status,
    error_type,
) -> dict:
    if not history:
        task_ref = validate_scope(task_ref, error_type)
    if domain is not None and (
        not isinstance(domain, str)
        or not domain.strip()
        or len(domain.encode("utf-8")) > 256
    ):
        raise error_type("MEMORY_SCOPE_INVALID", "invalid domain")
    db, workspace_id = open_store(cwd)
    root = Path(git(cwd, "rev-parse", "--show-toplevel"))
    try:
        db.execute("BEGIN")
        if history:
            rows = db.execute(
                "SELECT envelope FROM revision WHERE ? IS NULL OR memory_id = ?"
                " ORDER BY memory_id, revision",
                (memory_id, memory_id),
            ).fetchall()
            lost = db.execute(
                "SELECT envelope FROM conflict WHERE ? IS NULL OR memory_id = ?"
                " ORDER BY id",
                (memory_id, memory_id),
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT r.envelope FROM revision r JOIN memory m"
                " ON m.memory_id = r.memory_id AND m.revision = r.revision"
                " WHERE ? IS NULL OR m.memory_id = ? ORDER BY r.memory_id",
                (memory_id, memory_id),
            ).fetchall()
            baseline = current_baseline(db)
            conflicts = unresolved_conflicts(db)
            version = db.execute(
                "SELECT value FROM meta WHERE key = 'schema_version'"
            ).fetchone()[0]
            erased = (
                db.execute(
                    "SELECT memory_id FROM tombstone"
                    " WHERE ? IS NULL OR memory_id = ? ORDER BY memory_id",
                    (memory_id, memory_id),
                ).fetchall()
                if version == "3"
                else []
            )
    finally:
        db.close()
    if history:
        return {
            "workspace_id": workspace_id,
            "history": True,
            "memories": [
                {
                    **(envelope := json.loads(row[0])),
                    "source_status": source_status(root, envelope),
                }
                for row in rows
            ],
            "conflicts": [
                {
                    **(envelope := json.loads(row[0])),
                    "source_status": source_status(root, envelope),
                }
                for row in lost
            ],
        }
    current, excluded = [], []
    for (payload,) in rows:
        envelope = json.loads(payload)
        state = source_status(root, envelope)
        count = conflicts.get(envelope["memory_id"], 0)
        reason = exclusion_reason(
            envelope,
            baseline,
            root,
            source_status,
            task_ref=task_ref,
            domain=domain,
            workspace_id=workspace_id,
            conflict_count=count,
            source_state=state,
        )
        if reason:
            excluded.append(
                {
                    "memory_id": envelope["memory_id"],
                    "reason": reason,
                    "source_status": state,
                }
            )
        else:
            current.append(
                {**envelope, "source_status": state, "unresolved_conflicts": count}
            )
    excluded.extend(
        {"memory_id": row[0], "reason": "erased", "source_status": "unavailable"}
        for row in erased
    )
    return {
        "workspace_id": workspace_id,
        "baseline_id": baseline,
        "memories": current,
        "excluded": excluded,
    }


def query(
    db: sqlite3.Connection,
    *,
    workspace_id: str,
    root: Path,
    query_text: str,
    tier: str | None,
    domain: str | None,
    task_ref: str,
    limit: int,
    cursor: str | None,
    source_status,
    error_type,
):
    """Search a bounded candidate page; the time limit is cooperative between hits."""
    task_ref = validate_scope(task_ref, error_type)
    start_time = time.monotonic()
    deadline = start_time + MAX_QUERY_SECONDS
    if not isinstance(query_text, str) or len(query_text.encode("utf-8")) > 1024:
        raise error_type("MEMORY_QUERY_INVALID", "query exceeds 1024 UTF-8 bytes")
    if len(re.findall(r"\w+", normalized(query_text))) > MAX_QUERY_TERMS:
        raise error_type("MEMORY_QUERY_INVALID", "query needs 1 to 32 terms")
    words, korean = query_terms(query_text, error_type)
    if not words and not korean:
        raise error_type("MEMORY_QUERY_INVALID", "query needs 1 to 32 terms")
    if type(limit) is not int or not 1 <= limit <= 50:
        raise error_type("MEMORY_QUERY_INVALID", "limit must be 1 to 50")
    if tier is not None and tier not in ("short-term", "long-term", "domain"):
        raise error_type("MEMORY_QUERY_INVALID", "unknown tier")
    if domain is not None and (
        not isinstance(domain, str)
        or not domain.strip()
        or len(domain.encode("utf-8")) > 256
    ):
        raise error_type("MEMORY_SCOPE_INVALID", "invalid domain")
    gen = int(
        db.execute("SELECT value FROM meta WHERE key = 'index_generation'").fetchone()[
            0
        ]
    )
    baseline = current_baseline(db)
    fingerprint = hashlib.sha256(
        json.dumps(
            [workspace_id, baseline, task_ref, words, korean, tier, domain, limit],
            ensure_ascii=False,
        ).encode()
    ).hexdigest()
    last = ""
    if cursor:
        cgen, cfp, last = _read_cursor(cursor, error_type)
        if cgen != gen:
            raise error_type("MEMORY_CURSOR_STALE", "index changed")
        if cfp != fingerprint or not isinstance(last, str):
            raise error_type("MEMORY_CURSOR_INVALID", "cursor filters changed")
    # NULL padding cannot match a search term and keeps the SQL text fixed.
    padding = (None,) * (MAX_QUERY_TERMS - len(words))
    korean_padded = (*korean, *(None,) * (MAX_QUERY_TERMS - len(korean)))
    db.set_progress_handler(lambda: time.monotonic() >= deadline, 1000)
    try:
        rows = (
            db.execute(
                "SELECT r.envelope FROM search_term t JOIN search_document d"
                " ON d.docid=t.docid JOIN memory m ON m.memory_id=d.memory_id"
                " AND m.revision=d.revision JOIN revision r ON r.memory_id=m.memory_id"
                " AND r.revision=m.revision WHERE t.term IN ("
                " ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,"
                " ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
                " AND m.memory_id > ? AND (? IS NULL OR m.tier=?)"
                " GROUP BY m.memory_id"
                " HAVING count(DISTINCT t.term)=? ORDER BY m.memory_id LIMIT ?",
                (*words, *padding, last, tier, tier, len(words), MAX_SCAN_ROWS + 1),
            )
            if words
            # Hangul-only queries filter the stored text in memory-id order.
            # KOREAN_FILTER is a fixed constant and every value is bound.
            else db.execute(
                "SELECT r.envelope FROM search_document d JOIN memory m"  # nosec B608
                " ON m.memory_id=d.memory_id AND m.revision=d.revision"
                " JOIN revision r ON r.memory_id=m.memory_id AND r.revision=m.revision"
                # d.memory_id equals m.memory_id; bounding and ordering on the
                # scanned index streams rows instead of sorting every match.
                " WHERE d.memory_id > ? AND (? IS NULL OR m.tier=?) AND "
                + KOREAN_FILTER
                + " ORDER BY d.memory_id LIMIT ?",
                (
                    last,
                    tier,
                    tier,
                    *(value for term in korean_padded for value in (term, term)),
                    MAX_SCAN_ROWS + 1,
                ),
            )
        ).fetchall()
        conflicts = unresolved_conflicts(db)
    except sqlite3.OperationalError as error:
        if "interrupted" in str(error):
            raise error_type(
                "MEMORY_QUERY_TIMEOUT", "query exceeded scan time budget"
            ) from error
        raise
    finally:
        db.set_progress_handler(None, 0)
    # Release the snapshot before source hashing or result formatting.
    if db.in_transaction:
        db.execute("ROLLBACK")
    results = []
    excluded = []
    next_cursor = None
    truncated = False
    truncation_reason = None
    last_scanned = last
    scanned = 0
    excluded_skipped = 0
    for (payload,) in rows[:MAX_SCAN_ROWS]:
        if time.monotonic() >= deadline:
            truncated, truncation_reason = True, "time-limit"
            next_cursor = _cursor_token(gen, fingerprint, last_scanned)
            break
        scanned += 1
        envelope = json.loads(payload)
        if korean and not korean_matches(envelope, korean):
            last_scanned = envelope["memory_id"]
            continue
        state = source_status(root, envelope)
        reason = exclusion_reason(
            envelope,
            baseline,
            root,
            source_status,
            task_ref=task_ref,
            domain=domain,
            workspace_id=workspace_id,
            conflict_count=conflicts.get(envelope["memory_id"], 0),
            source_state=state,
        )
        if reason:
            if len(excluded) < MAX_EXCLUSIONS:
                excluded.append(
                    {
                        "memory_id": envelope["memory_id"],
                        "reason": reason,
                        "source_status": state,
                    }
                )
            else:
                truncated, truncation_reason = True, "exclusion-limit"
                excluded_skipped += 1
            last_scanned = envelope["memory_id"]
            continue
        if len(results) >= limit:
            next_cursor = _cursor_token(gen, fingerprint, results[-1]["memory_id"])
            break
        # Locate the first term in the composed text it is sliced from,
        # allowing whitespace between characters as the match does.
        source_text = unicodedata.normalize("NFC", document_text(envelope))
        first = unicodedata.normalize("NFC", (words or korean)[0])
        pattern = r"\s*".join(map(re.escape, first))
        found = re.search(pattern, source_text, re.IGNORECASE)
        start = max(0, found.start() - 40) if found else 0
        snippet = source_text[start : start + 240]
        results.append(
            {
                "memory_id": envelope["memory_id"],
                "tier": envelope["tier"],
                "domain_id": envelope["body"].get("domain_id"),
                "revision": envelope["revision"],
                "snippet": snippet,
                "source_refs": envelope["source_refs"],
                "source_status": state,
                "unresolved_conflicts": conflicts.get(envelope["memory_id"], 0),
            }
        )
        last_scanned = envelope["memory_id"]
    else:
        if len(rows) > MAX_SCAN_ROWS:
            truncated, truncation_reason = True, "scan-limit"
            next_cursor = _cursor_token(gen, fingerprint, last_scanned)
    response = {
        "workspace_id": workspace_id,
        "baseline_id": baseline,
        "results": results,
        "excluded": excluded,
        "next_cursor": next_cursor,
        "truncated": truncated,
        "truncation_reason": truncation_reason,
        "budget": {
            "scanned": scanned,
            "scan_limit": MAX_SCAN_ROWS,
            "elapsed_ms": round((time.monotonic() - start_time) * 1000),
            "time_limit_ms": round(MAX_QUERY_SECONDS * 1000),
            "time_limit_kind": "cooperative",
            "excluded_limit": MAX_EXCLUSIONS,
            "excluded_skipped": excluded_skipped,
        },
    }
    while len(json.dumps(response, ensure_ascii=False).encode()) > 65536:
        if excluded:
            excluded.pop()
            response["budget"]["excluded_skipped"] += 1
        elif len(results) > 1:
            results.pop()
            next_cursor = _cursor_token(gen, fingerprint, results[-1]["memory_id"])
            response["next_cursor"] = next_cursor
        else:
            raise error_type("MEMORY_RESPONSE_TOO_LARGE", "one hit exceeds 64 KiB")
        response["truncated"] = True
        response["truncation_reason"] = "response-limit"
    return response


def query_store(
    cwd: Path,
    query_text: str,
    *,
    tier: str | None,
    domain: str | None,
    task_ref: str,
    limit: int,
    cursor: str | None,
    open_store,
    git,
    source_status,
    error_type,
) -> dict:
    db, workspace_id = open_store(cwd)
    try:
        db.execute("BEGIN")
        version = db.execute(
            "SELECT value FROM meta WHERE key='schema_version'"
        ).fetchone()[0]
        if version not in ("2", "3"):
            raise error_type("MEMORY_MIGRATION_REQUIRED", "schema 2 or 3 is required")
        root = Path(git(cwd, "rev-parse", "--show-toplevel"))
        return query(
            db,
            workspace_id=workspace_id,
            root=root,
            query_text=query_text,
            tier=tier,
            domain=domain,
            task_ref=task_ref,
            limit=limit,
            cursor=cursor,
            source_status=source_status,
            error_type=error_type,
        )
    finally:
        db.close()
