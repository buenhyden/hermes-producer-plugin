#!/usr/bin/env python3
"""Antigravity native hook JSON adapter (A06-HOOKS / D03 §3 / D06).

Emits strictly valid native JSON on stdout (no stray prose), never uses
`auto_approve` or `permissionOverrides`, denies dangerous Git/PR mutations and
stale-generation or malformed PreToolUse inputs, returns `{}` on PostToolUse,
and returns `{"decision": "stop"}` on Stop.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from memory_state_guard import (  # noqa: E402
    StoreGuardError,
    StoreIdentity,
    admit_write,
    normalize_antigravity_event,
)

# The Claude hook owns the reading of a push or merge; both providers share it.
GUARD = Path(__file__).resolve().parents[2] / ".claude/hooks/git-delivery-guard.py"
GUARD_SECONDS = 4  # per reading; two stay below the registry's 10-second timeout

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

MAX_INPUT_BYTES = 1 << 20
_FORBIDDEN_COMMANDS = (
    re.compile(
        r"\bgit(?:\.exe)?\s+push\b[^\n]*\s--force\b(?!-with-lease)", re.IGNORECASE
    ),
    re.compile(r"\bgit(?:\.exe)?\s+push\b[^\n]*\s-f\b", re.IGNORECASE),
    re.compile(r"\bgh\s+pr\s+merge\b[^\n]*\s--admin\b", re.IGNORECASE),
)


def _parse_strict_json(raw: bytes) -> dict[str, object]:
    if len(raw) > MAX_INPUT_BYTES:
        raise ValueError("hook payload exceeds 1 MiB limit")

    def unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate JSON keys in hook payload")
        return obj

    parsed = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs)
    if not isinstance(parsed, dict):
        raise ValueError("hook payload must be a JSON object")
    return parsed


def _delivery_decision(command: str, cwd: str) -> tuple[str, str] | None:
    risky = re.search(r"\b(push|send-pack|merge)\b", command, re.IGNORECASE)
    spec = importlib.util.spec_from_file_location("git_delivery_guard", GUARD)
    guard = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(guard)
    except OSError:
        return ("ask", "the delivery guard file is missing") if risky else None
    if risky and not Path(cwd).is_dir():
        return "ask", "the command directory cannot be read"
    # The payload does not name the shell, so the stricter of both readings wins.
    found = [
        guard.decide_in_time(command, cwd, powershell, GUARD_SECONDS)
        for powershell in (False, True)
    ]
    return next((x for x in found if x and x[0] == "deny"), found[0] or found[1])


def _check_command_guard(
    tool_call: dict[str, object], cwd: str
) -> tuple[str, str] | None:
    args = tool_call.get("args")
    if not isinstance(args, dict):
        return None
    command = args.get("CommandLine") or args.get("command") or ""
    if not isinstance(command, str):
        return None
    for pattern in _FORBIDDEN_COMMANDS:
        if pattern.search(command):
            return (
                "deny",
                f"blocked forbidden delivery command matching {pattern.pattern}",
            )
    where = args.get("Cwd", args.get("cwd", ""))
    # An unreadable directory becomes one that does not exist, which asks.
    where = str(Path(cwd, where)) if isinstance(where, str) else "\0"
    return _delivery_decision(command, where)


def handle_hook_bytes(
    raw: bytes,
    *,
    canonical_workspace_root: Path,
    store_identity: StoreIdentity | None = None,
    writer_generation: int | None = None,
) -> dict[str, object]:
    """Evaluate a raw Antigravity hook stdin payload and return native JSON output."""
    try:
        payload = _parse_strict_json(raw)
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        return {"decision": "deny", "reason": f"malformed hook payload: {exc}"}

    event_name = payload.get("hookEventName")
    try:
        normalize_antigravity_event(
            payload, canonical_workspace_root=canonical_workspace_root
        )
    except StoreGuardError as exc:
        if event_name == "PostToolUse":
            return {}
        if event_name == "Stop":
            return {"decision": "stop"}
        return {"decision": "deny", "reason": f"{exc.code}: {exc}"}

    if store_identity is not None and writer_generation is not None:
        try:
            admit_write(
                store_identity,
                writer_workspace_id=store_identity.workspace_id,
                writer_generation=writer_generation,
                operation=str(event_name),
            )
        except StoreGuardError as exc:
            if event_name == "PostToolUse":
                return {}
            if event_name == "Stop":
                return {"decision": "stop"}
            return {"decision": "deny", "reason": f"{exc.code}: {exc}"}

    if event_name == "PreToolUse":
        tool_call = payload.get("toolCall")
        if not isinstance(tool_call, dict):
            return {"decision": "deny", "reason": "PreToolUse missing toolCall object"}
        cwd = payload.get("cwd")
        found = _check_command_guard(
            tool_call, cwd if isinstance(cwd, str) else str(canonical_workspace_root)
        )
        if found is not None:
            return {"decision": found[0], "reason": found[1]}
        return {"decision": "allow"}
    if event_name == "PostToolUse":
        return {}
    if event_name == "Stop":
        return {"decision": "stop"}
    return {}


def main() -> int:
    raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
    result = handle_hook_bytes(raw, canonical_workspace_root=Path.cwd())
    sys.stdout.write(json.dumps(result, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
