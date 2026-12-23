"""Ownership, locking and recovery helpers for workspace execution resources."""

from __future__ import annotations

import contextlib

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None
import json
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

from workspace_platform import (
    acquire_file_lock,
    release_file_lock,
    windows_path_is_private,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

MARKER = "owner.json"
LOCK_FILE = "lock"


class EnvError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def git_env() -> dict:
    """The caller's environment without `GIT_*`, so an ambient repository never leaks in."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
        env=git_env(),
    )
    if result.returncode:
        raise EnvError("ENV_GIT", result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.strip()


def private_dir(path: Path) -> Path:
    """Create or accept only a real directory that no other user owns or can open.

    POSIX reads the owner and mode 0700; Windows reads the owner and access list.
    """
    with contextlib.suppress(FileExistsError):
        path.mkdir(mode=0o700, parents=True)
    info = path.lstat()
    private = stat.S_ISDIR(info.st_mode)
    if private and os.name == "nt":
        # A junction passes S_ISDIR, so reject every reparse point.
        private = not (
            info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ) and windows_path_is_private(path)
    elif private:
        private = info.st_uid == os.getuid() and not info.st_mode & 0o077
    if not private:
        raise EnvError(
            "ENV_UNSAFE", f"{path} is not a private directory owned by this user"
        )
    return path


def hold_lock(directory: Path, exclusive: bool = True) -> int | None:
    """Take a non-blocking lock in `directory`; return its descriptor or None when held."""
    flags = os.O_RDWR | os.O_CREAT
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(directory / LOCK_FILE, flags, 0o600)
    try:
        acquire_file_lock(fd, exclusive=exclusive, blocking=False)
    except BlockingIOError:
        os.close(fd)
        return None
    except OSError:
        os.close(fd)
        raise
    return fd


def lock_free(directory: Path) -> bool:
    """Whether no process holds the run's lock; never creates the lock file."""
    flags = os.O_RDWR if os.name == "nt" else os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(directory / LOCK_FILE, flags)
    except FileNotFoundError:
        return True
    try:
        acquire_file_lock(fd, exclusive=True, blocking=False)
    except BlockingIOError:
        return False
    else:
        release_file_lock(fd)
    finally:
        os.close(fd)
    return True


def read_marker(directory: Path) -> dict | None:
    path = directory / MARKER
    if directory.is_symlink() or path.is_symlink() or not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def atomic_json(path: Path, data: dict) -> None:
    """Publish complete ownership state, preserving the previous state on failure."""
    fd, name = tempfile.mkstemp(prefix=f".{path.name}-", dir=path.parent)
    os.close(fd)
    temporary = Path(name)
    try:
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        # Windows syncs only a writable handle, and it cannot open a directory to sync.
        with temporary.open("r+b") as handle:
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        if os.name != "nt":
            directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
    finally:
        temporary.unlink(missing_ok=True)


def write_marker(directory: Path, data: dict) -> None:
    atomic_json(directory / MARKER, data)


def _unlock_tree(top: Path) -> None:
    """Make every real directory under `top` traversable, never following a link."""
    with contextlib.suppress(OSError):
        os.chmod(top, 0o700)
    for current, dirs, _files in os.walk(top, onerror=lambda _e: None):
        for name in dirs:
            path = os.path.join(current, name)
            with contextlib.suppress(OSError):
                if stat.S_ISDIR(os.lstat(path).st_mode):
                    os.chmod(path, 0o700)


def _clear(path: Path) -> bool:
    """Remove a run's child; a sandbox may leave read-only or unreadable directories."""
    for attempt in range(2):
        try:
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink(missing_ok=True)
            return True
        except OSError:
            if attempt == 0 and path.is_dir() and not path.is_symlink():
                _unlock_tree(path)
    return False


def remove_owned(directory: Path, workspace: str) -> bool:
    """Remove a directory whose marker names `workspace`, contents first and marker last."""
    marker = read_marker(directory)
    if not marker or marker.get("workspace") != workspace:
        return False
    # The lock goes just before the marker, so an observer never sees a marked
    # run without its lock while its contents are still being removed.
    children = [c for c in directory.iterdir() if c.name not in (MARKER, LOCK_FILE)]
    if not all(_clear(child) for child in children):
        return False
    (directory / LOCK_FILE).unlink(missing_ok=True)
    (directory / MARKER).unlink(missing_ok=True)
    with contextlib.suppress(OSError):
        directory.rmdir()
    return not directory.exists()
