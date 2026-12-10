"""Read an unchanged document from the actual pending merge parent only."""

from __future__ import annotations

import os
import re
import stat
import subprocess

try:
    from . import git_lineage
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
from contextlib import ExitStack
from pathlib import Path

if os.name == "nt":
    if __package__:
        from .windows_regular_file import read_regular_file
    else:
        from windows_regular_file import read_regular_file


def _git(root: Path, *args: str) -> bytes | None:
    try:
        result = git_lineage.run(
            ("git", "--no-optional-locks", *args),
            cwd=root,
            env={
                **{
                    key: value
                    for key, value in os.environ.items()
                    if not key.startswith("GIT_")
                },
                "GIT_NO_REPLACE_OBJECTS": "1",
            },
            capture_output=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 else None


def merge_marker(root: Path) -> tuple[Path, bytes | None] | None:
    """Return the exact live marker path and bytes; reject unsafe markers."""
    location = _git(
        root, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD"
    )
    if location is None:
        return None
    path = Path(os.fsdecode(location.strip()))
    if not path.is_absolute():
        return None
    if os.name == "nt":
        try:
            return path, read_regular_file(path, max_bytes=128)
        except FileNotFoundError:
            return path, None
        except OSError:
            return None
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return path, None
    except OSError:
        return None
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            return None
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            data = stream.read(256)
        if len(data) > 128 or os.fstat(descriptor).st_size != len(data):
            return None
        return path, data
    finally:
        os.close(descriptor)


def merge_parent(root: Path) -> str | None:
    marker = merge_marker(root)
    if marker is None or marker[1] is None:
        return None
    lines = marker[1].splitlines()
    if (
        len(lines) != 1
        or marker[1] != lines[0] + b"\n"
        or re.fullmatch(rb"[0-9a-f]{40}|[0-9a-f]{64}", lines[0]) is None
    ):
        return None
    oid = lines[0].decode("ascii")
    resolved = _git(
        root, "rev-parse", "--verify", "--end-of-options", f"{oid}^{{commit}}"
    )
    return oid if resolved is not None and resolved.strip() == lines[0] else None


def _confined_regular_blob(root: Path, path: Path) -> tuple[bytes, bytes] | None:
    """Read a regular file through anchored, non-symlink directory descriptors."""
    try:
        if root.resolve(strict=True) != root.absolute():
            return None
        with ExitStack() as opened:
            directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            opened.callback(os.close, directory)
            device = os.fstat(directory).st_dev
            for part in path.relative_to(root).parts[:-1]:
                directory = os.open(
                    part,
                    os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                    dir_fd=directory,
                )
                opened.callback(os.close, directory)
                if os.fstat(directory).st_dev != device:
                    return None
            descriptor = os.open(
                path.name,
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                dir_fd=directory,
            )
            opened.callback(os.close, descriptor)
            before = os.fstat(descriptor)
            if (
                not stat.S_ISREG(before.st_mode)
                or before.st_nlink != 1
                or before.st_dev != device
            ):
                return None
            with os.fdopen(descriptor, "rb", closefd=False) as stream:
                content = stream.read()
            after = os.fstat(descriptor)
    except OSError:
        return None
    if (
        before.st_dev,
        before.st_ino,
        before.st_size,
        before.st_mtime_ns,
        before.st_ctime_ns,
    ) != (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
        after.st_ctime_ns,
    ):
        return None
    return content, b"100755" if before.st_mode & 0o111 else b"100644"


def retained_merge_parent(root: Path, path: Path) -> str | None:
    """Admit only an exact regular incoming blob at a path absent in HEAD."""
    parent = merge_parent(root)
    if parent is None or not path.is_relative_to(root):
        return None
    relative = path.relative_to(root).as_posix()
    if not relative or any(
        part in {".", "..", ".git"} for part in path.relative_to(root).parts
    ):
        return None
    head = _git(root, "ls-tree", "-z", "--full-tree", "HEAD", "--", relative)
    incoming = _git(root, "ls-tree", "-z", "--full-tree", parent, "--", relative)
    if head != b"" or incoming is None:
        return None
    entries = [entry for entry in incoming.split(b"\0") if entry]
    if len(entries) != 1:
        return None
    try:
        metadata, actual = entries[0].split(b"\t", 1)
        mode, kind, oid = metadata.split(b" ", 2)
    except ValueError:
        return None
    if (
        actual != relative.encode()
        or mode not in {b"100644", b"100755"}
        or kind != b"blob"
    ):
        return None
    if os.name == "nt":
        # NTFS does not expose Git's executable bit. Require the exact blob
        # and mode in a unique stage-0 index entry as well as the on-disk bytes.
        index = _git(
            root, "--literal-pathspecs", "ls-files", "--stage", "-z", "--", relative
        )
        if index != mode + b" " + oid + b" 0\t" + actual + b"\0":
            return None
        try:
            content = read_regular_file(path)
        except OSError:
            return None
    else:
        current = _confined_regular_blob(root, path)
        if current is None or current[1] != mode:
            return None
        content = current[0]
    committed = _git(root, "show", f"{parent}:{relative}")
    return parent if committed == content else None
