"""Closed, reviewed same-Task resolution for retained observations."""

from __future__ import annotations

import os
import re
import subprocess

from pathlib import Path
from typing import Callable

try:
    from . import git_lineage
    from .pending_merge_parent import retained_merge_parent
except ImportError:  # direct scripts/lib import mode
    import git_lineage
    from pending_merge_parent import retained_merge_parent


HistoryRows = tuple[list[tuple[str, ...]], dict[tuple[str, ...], int]]
HistoryReader = Callable[[Path | None, Path | None, str | None], HistoryRows | None]


def historical_regular_blob(root: Path, revision: str, relative: str) -> bool:
    """Only a regular file in the exact retained tree can supply authority."""

    listing = git_lineage.run(
        ["git", "ls-tree", "-z", "--full-tree", revision, "--", relative],
        cwd=root,
        capture_output=True,
        check=False,
    )
    if listing.returncode:
        return False
    rows = [row for row in listing.stdout.split(b"\0") if row]
    if len(rows) != 1:
        return False
    try:
        metadata, actual = rows[0].split(b"\t", 1)
        mode, kind, _object = metadata.split(b" ", 2)
    except ValueError:
        return False
    return (
        actual.decode("utf-8", errors="replace") == relative
        and mode in {b"100644", b"100755"}
        and kind == b"blob"
    )


def _git(root: Path, *args: str) -> bytes | None:
    """Read only the selected worktree without ambient Git redirects or replacements."""

    environment = {
        key: value for key, value in os.environ.items() if not key.startswith("GIT_")
    }
    environment["GIT_NO_REPLACE_OBJECTS"] = "1"
    try:
        result = git_lineage.run(
            ["git", "--no-optional-locks", *args],
            cwd=root,
            env=environment,
            capture_output=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return (
        result.stdout
        if result.returncode == 0 and len(result.stdout) <= 1_000_000
        else None
    )


def _horizon_revision(root: Path, path: Path, revision: str | None) -> str:
    return (
        revision
        if revision is not None
        else retained_merge_parent(root, path) or "HEAD"
    )


def _history_rows(
    root: Path | None,
    path: Path | None,
    revision: str | None,
) -> HistoryRows | None:
    if root is None or path is None or not path.is_relative_to(root):
        return None
    try:
        base = root.resolve(strict=True)
        relative = path.relative_to(root).as_posix()
        if root.absolute() != base or any(
            parent.is_symlink() for parent in (path, *path.parents) if parent != root
        ):
            return None
    except (OSError, ValueError):
        return None
    top = _git(base, "rev-parse", "--show-toplevel")
    shallow = _git(base, "rev-parse", "--is-shallow-repository")
    horizon = _git(
        base,
        "rev-parse",
        "--verify",
        "--end-of-options",
        f"{_horizon_revision(base, path, revision)}^{{commit}}",
    )
    if (
        top is None
        or top.strip() != base.as_posix().encode()
        or shallow is None
        or shallow.strip() != b"false"
        or horizon is None
        or re.fullmatch(rb"[0-9a-f]{40}", horizon.strip()) is None
    ):
        return None
    history = _git(
        base,
        "rev-list",
        "--reverse",
        "--max-count=513",
        horizon.strip().decode(),
        "--",
        relative,
    )
    if history is None:
        return None
    commits = history.splitlines()
    if (
        not commits
        or len(commits) > 512
        or any(re.fullmatch(rb"[0-9a-f]{40}", oid) is None for oid in commits)
    ):
        return None
    try:
        from .frontmatter_parsing import parse_frontmatter
    except ImportError:  # direct scripts/lib import mode
        from frontmatter_parsing import parse_frontmatter
    retained: list[tuple[str, ...]] = []
    first_seen: dict[tuple[str, ...], int] = {}
    for commit_index, oid in enumerate(commits):
        commit = oid.decode()
        tree = _git(base, "ls-tree", "-z", "--full-tree", commit, "--", relative)
        if tree is None:
            return None
        entries = [entry for entry in tree.split(b"\0") if entry]
        if len(entries) != 1:
            return None
        try:
            metadata, actual = entries[0].split(b"\t", 1)
            mode, kind, _ = metadata.split(b" ", 2)
        except ValueError:
            return None
        if (
            mode not in {b"100644", b"100755"}
            or kind != b"blob"
            or actual != relative.encode()
        ):
            return None
        source = _git(base, "show", f"{commit}:{relative}")
        if source is None:
            return None
        try:
            parsed, errors = parse_frontmatter(source.decode("utf-8"), path=relative)
        except UnicodeError:
            return None
        if parsed is None or errors:
            return None
        try:
            from .task_generation7 import evidence_rows_v7
        except ImportError:
            from task_generation7 import evidence_rows_v7
        evidence, valid = evidence_rows_v7(parsed.body)
        if not valid:
            return None
        observations = [tuple(row.as_tuple()) for row in evidence]
        if observations[: len(retained)] != retained:
            return None
        for observation in observations:
            first_seen.setdefault(observation, commit_index)
        retained = observations
    return retained, first_seen


def _safe_history_path(root: Path | None, path: Path | None) -> tuple[Path, str] | None:
    """Return the resolved root and relative path of a symlink-free read."""

    if root is None or path is None or not path.is_relative_to(root):
        return None
    try:
        base = root.resolve(strict=True)
        relative = path.relative_to(root).as_posix()
        if root.absolute() != base or any(
            parent.is_symlink() for parent in (path, *path.parents) if parent != root
        ):
            return None
    except (OSError, ValueError):
        return None
    return base, relative


def _history_state(
    root: Path | None, path: Path | None, revision: str | None
) -> tuple[Path, str, bytes, bytes] | None:
    """Bind one read to a regular path, full history, HEAD, and its horizon."""

    safe = _safe_history_path(root, path)
    if safe is None:
        return None
    base, relative = safe
    context = _git(
        base, "rev-parse", "--show-toplevel", "--is-shallow-repository", "HEAD"
    )
    horizon = _git(
        base,
        "rev-parse",
        "--verify",
        "--end-of-options",
        f"{_horizon_revision(base, path, revision)}^{{commit}}",
    )
    if context is None or horizon is None:
        return None
    lines = context.splitlines()
    if (
        len(lines) != 3
        or lines[0] != base.as_posix().encode()
        or lines[1] != b"false"
        or re.fullmatch(rb"[0-9a-f]{40}", lines[2]) is None
        or re.fullmatch(rb"[0-9a-f]{40}", horizon.strip()) is None
    ):
        return None
    return base, relative, lines[2], horizon.strip()


def invocation_history_reader() -> HistoryReader:
    """Share parsed history only within one Task evaluation.

    The first read proves Git state; a repeat of the same read reuses that
    proof, and the next Task evaluation proves it again. Another root, path or
    ref is proved and rejected.
    """

    first_state: tuple[Path, str, bytes, bytes] | None = None
    first_read: tuple[Path | None, Path | None, str | None] | None = None
    retained: HistoryRows | None = None

    def read(
        root: Path | None, path: Path | None, revision: str | None
    ) -> HistoryRows | None:
        nonlocal first_state, first_read, retained
        if first_state is not None and (root, path, revision) == first_read:
            return retained if _safe_history_path(root, path) is not None else None
        state = _history_state(root, path, revision)
        if state is None or (first_state is not None and state != first_state):
            return None
        if first_state is None:
            history = _history_rows(root, path, revision)
            if history is None or _history_state(root, path, revision) != state:
                return None
            first_state = state
            first_read = (root, path, revision)
            retained = history
        return retained

    return read
