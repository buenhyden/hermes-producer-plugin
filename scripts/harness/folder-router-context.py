#!/usr/bin/env python3
"""Deliver folder AGENTS.md routers to provider PreToolUse and PostCompact hooks.

Codex (`.codex/hooks.json`) calls this script; Claude reads routers through
folder `CLAUDE.md` imports instead (ADR-0018). It reads the hook's JSON event
on stdin, finds the paths the tool is about to touch, and returns each touched
folder's AGENTS.md as
`additionalContext`. It is advisory: it never blocks a tool, never edits a
tracked file, and exits 0 on any input it does not understand. With a
`session_id` it delivers each router on first use and again when its content
changes. The cache is under the ignored
`_workspace/diagnostics/hooks/folder-routers/`. Only routers Git tracks and
that resolve inside the repository are delivered, so a dependency or ignored
folder cannot inject text. A `PostCompact` event clears that session's cache
because compaction summarizes earlier hook context.
"""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[2]
STATE_DIR = ROOT / "_workspace/diagnostics/hooks/folder-routers"
PATCH_HEADER = re.compile(
    r"^\*\*\* (?:Add|Update|Delete) File: (.+)$|^\*\*\* Move to: (.+)$", re.M
)
PATH_KEYS = ("file_path", "notebook_path", "path")
# ponytail: one hook call injects at most this much; raise it if routers grow.
MAX_CONTEXT = 12000


def touched_paths(tool_input: dict) -> list[str]:
    paths = [
        tool_input[key] for key in PATH_KEYS if isinstance(tool_input.get(key), str)
    ]
    command = tool_input.get("command")
    if isinstance(command, str):
        headers = [a or b for a, b in PATCH_HEADER.findall(command)]
        if headers:
            paths += [header.strip() for header in headers]
        else:
            # shortcut: inspect up to three literal nested shells, extend only for observed wrappers.
            for _ in range(4):
                try:
                    words = shlex.split(command)
                except ValueError:
                    break
                paths += words
                if (
                    len(words) < 3
                    or Path(words[0]).name not in {"bash", "sh"}
                    or words[1] not in {"-c", "-lc", "-ic"}
                ):
                    break
                command = words[2]
    return paths


def tracked_routers() -> set[str]:
    try:
        listed = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z", "--", "*AGENTS.md"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    return {
        rel
        for rel in listed.split("\0")
        if "/" in rel and (ROOT / rel).resolve().is_relative_to(ROOT)
    }


def router_for(raw: str, cwd: Path, tracked: set[str]) -> str | None:
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = cwd / candidate
    try:
        resolved = candidate.resolve()
        resolved.relative_to(ROOT)
    except (OSError, ValueError):
        return None
    folder = resolved if resolved.is_dir() else resolved.parent
    while folder != ROOT and ROOT in folder.parents:
        rel = (folder / "AGENTS.md").relative_to(ROOT).as_posix()
        if rel in tracked:
            return rel
        folder = folder.parent
    return None


def delivered(session: str) -> tuple[Path, dict[str, str]]:
    state = STATE_DIR / f"{hashlib.sha256(session.encode()).hexdigest()[:32]}.json"
    try:
        cached = json.loads(state.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return state, {}
    if not isinstance(cached, dict) or any(
        not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
        for digest in cached.values()
    ):
        return state, {}
    return state, cached


def main() -> int:
    try:
        event = json.loads(sys.stdin.read())
    except ValueError:
        return 0
    if not isinstance(event, dict):
        return 0
    session = event.get("session_id")
    if event.get("hook_event_name") == "PostCompact":
        if isinstance(session, str) and session:
            try:
                delivered(session)[0].unlink(missing_ok=True)
            except OSError:
                pass
        return 0
    if not isinstance(event.get("tool_input"), dict):
        return 0
    cwd = Path(event["cwd"]) if isinstance(event.get("cwd"), str) else Path.cwd()

    tracked = tracked_routers()
    routers: list[str] = []
    for raw in touched_paths(event["tool_input"]):
        rel = router_for(raw, cwd, tracked)
        if rel and rel not in routers:
            routers.append(rel)

    state, seen = (
        delivered(session) if isinstance(session, str) and session else (None, {})
    )

    parts: list[str] = []
    size = 0
    for rel in routers:
        try:
            source = (ROOT / rel).read_bytes()
            digest = hashlib.sha256(source).hexdigest()
            if seen.get(rel) == digest:
                continue
            body = source.decode("utf-8")
        except (OSError, UnicodeError):
            continue
        part = (
            f"Folder router `{rel}` applies to this work. It routes to the owning "
            f"role, procedure and checks and grants no authority.\n\n{body}"
        )
        if parts and size + len(part) > MAX_CONTEXT:
            break
        parts.append(part)
        seen[rel] = digest
        size += len(part)
    if not parts:
        return 0
    context = "\n\n".join(parts)
    if state is not None:
        try:
            state.parent.mkdir(parents=True, exist_ok=True)
            state.write_text(json.dumps(seen, sort_keys=True), encoding="utf-8")
        except OSError:
            pass
    name = (
        event.get("hook_event_name")
        if isinstance(event.get("hook_event_name"), str)
        else "PreToolUse"
    )
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": name,
                    "additionalContext": context,
                }
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
