#!/usr/bin/env python3
"""Deliver private current-request identity and the common briefing route."""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import secrets
import stat
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from request_brief import _current_request, native_request

SOURCE_TREES = ()
MAX_INPUT = 1 << 20
PRIVATE = Path("_workspace/repo-support/dispatch/native-brief")
PROCEDURE = ".agents/prompts/agent-handoff.md"


def _json_record(data: bytes) -> object:
    def unique(pairs: list[tuple[str, object]]) -> dict:
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON fields")
        return result

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def _private_file(directory: int, name: str, flags: int) -> int:
    descriptor = os.open(
        name,
        flags | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK,
        0o600,
        dir_fd=directory,
    )
    info = os.fstat(descriptor)
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_uid != os.geteuid()
        or info.st_mode & 0o077
        or info.st_nlink != 1
    ):
        os.close(descriptor)
        raise ValueError("request state must be a private owned regular file")
    return descriptor


def _state_directory(root: Path, binding: str) -> int:
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for index, name in enumerate((*PRIVATE.parts, binding)):
            with contextlib.suppress(FileExistsError):
                os.mkdir(name, mode=0o700, dir_fd=directory)
            child = os.open(
                name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
            )
            os.close(directory)
            directory = child
            info = os.fstat(directory)
            private = index >= len(PRIVATE.parts) - 1
            if info.st_uid != os.geteuid() or info.st_mode & (
                0o077 if private else 0o022
            ):
                raise ValueError("request state directory is not private and owned")
        return directory
    except BaseException:
        os.close(directory)
        raise


def _replace_request(directory: int, request: dict) -> None:
    temporary = f".request-{secrets.token_hex(16)}.tmp"
    descriptor = _private_file(
        directory, temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL
    )
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write((json.dumps(request, sort_keys=True) + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(
            temporary,
            "current-request.json",
            src_dir_fd=directory,
            dst_dir_fd=directory,
        )
        os.fsync(directory)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary, dir_fd=directory)


def _store_request(root: Path, request: dict) -> Path:
    binding = request["request_ref"].split(":")[2]
    directory = _state_directory(root, binding)
    try:
        lock = _private_file(directory, "request.lock", os.O_RDWR | os.O_CREAT)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            existing = None
            try:
                descriptor = _private_file(
                    directory, "current-request.json", os.O_RDONLY
                )
            except FileNotFoundError:
                pass
            else:
                with os.fdopen(descriptor, "rb") as stream:
                    data = stream.read(4097)
                if len(data) > 4096:
                    raise ValueError("current request state exceeds its bound")
                existing = _json_record(data)
                _current_request(
                    {**existing, "state": "active"}
                    if isinstance(existing, dict)
                    and existing.get("state") == "withdrawn"
                    else existing
                )
            if (
                existing is not None
                and existing["request_ref"] == request["request_ref"]
            ):
                if existing != request:
                    raise ValueError(
                        "native request identity conflicts with current state"
                    )
            else:
                # shortcut: opaque keys cannot reject late replay, upgrade when native ordering is authenticated.
                _replace_request(directory, request)
        finally:
            os.close(lock)
    finally:
        os.close(directory)
    return PRIVATE / binding / "current-request.json"


def _context(text: str) -> dict:
    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": text,
        }
    }


def hook(provider: str, data: bytes, cwd: Path) -> dict:
    if len(data) > MAX_INPUT:
        raise ValueError("native request input exceeds its bound")
    payload = _json_record(data)
    result = subprocess.run(
        ["git", "-C", str(cwd), "rev-parse", "--show-toplevel"],
        env={
            **{
                key: value
                for key, value in os.environ.items()
                if not key.startswith("GIT_")
            },
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
        },
        capture_output=True,
        text=True,
        check=True,
        timeout=5,
    )
    root = Path(result.stdout.strip()).resolve(strict=True)
    if not cwd.resolve().is_relative_to(root):
        raise ValueError("hook working directory differs from its Git root")
    if isinstance(payload, dict) and "cwd" in payload:
        reported = payload["cwd"]
        if (
            not isinstance(reported, str)
            or not reported.strip()
            or len(reported) > 4096
        ):
            raise ValueError("native working directory is invalid")
        reported_path = Path(reported)
        if not reported_path.is_absolute():
            reported_path = cwd / reported_path
        if not reported_path.resolve().is_relative_to(root):
            raise ValueError("native working directory escapes its Git root")
    request = native_request(payload, provider=provider, workspace_id=str(root))
    path = _store_request(root, request)
    message = (
        "assistant text message"
        if provider == "codex"
        else "user-visible message (use SendUserMessage in CLI --brief mode; otherwise assistant text)"
    )
    return _context(
        f"Current native request intake is discovered. Read {PROCEDURE}. "
        f"Current request file: {path.as_posix()}; request_ref: {request['request_ref']}; "
        f"request_digest: {request['request_digest']}. Perform read-only discovery, then show "
        "the user the understood goal, scope, preserved/changed behavior, material assumptions, "
        f"questions, selected checks and the current request_ref in a separate {message} before calling "
        "the first write or edit tool. Internal reasoning and tool arguments are not a "
        "user-visible briefing; a final response after writing is too late. Reuse the same "
        "strict Task-backed preparation and freshness checks on start, resume and delegation. "
        "This context is neither readiness, display evidence nor approval; retain valid prior "
        "authority and continue independent authorized scope when another scope needs an answer."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("hook")
    command.add_argument("--provider", choices=("codex", "claude"), required=True)
    args = parser.parse_args(argv)
    try:
        response = hook(args.provider, sys.stdin.buffer.read(MAX_INPUT + 1), Path.cwd())
    except (
        OSError,
        ValueError,
        UnicodeError,
        RecursionError,
        subprocess.SubprocessError,
    ):
        print(
            "native request brief unavailable; use explicit current intake",
            file=sys.stderr,
        )
        response = _context(
            f"Native request intake is unavailable. Follow explicit current-request intake in "
            f"{PROCEDURE}; obtain the actual current request independently and do not reuse an "
            "old request record. Read-only discovery remains available. Show the user your "
            "understanding before an affected mutation; this fallback grants no approval."
        )
    print(json.dumps(response, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
