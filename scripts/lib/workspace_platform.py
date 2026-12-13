"""OS-neutral capability probes, file locking, path confinement, and text I/O.

Avoids unconditional POSIX imports (`fcntl`, `/proc`, `SIGKILL`) so common
workspace runtime helpers work on Windows, Linux, and macOS while keeping
unsupported boundaries explicit rather than silently succeeding.
"""

from __future__ import annotations

import contextlib
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None

try:
    import msvcrt
except ImportError:  # pragma: no cover - POSIX
    msvcrt = None

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

DEFAULT_KILL_SIGNAL = getattr(signal, "SIGKILL", signal.SIGTERM)
_RELATIVE_RE = re.compile(
    r"^(?!/)(?![\s\S]*(?:^|/)\.\.(?:/|(?![\s\S])))[^\\:\x00-\x1f\x7f]+(?![\s\S])"
)


def scheduler_backend(system_name: str | None = None) -> str:
    """Return the canonical OS scheduler backend name without probing host services."""
    name = (system_name or platform.system()).lower()
    if name == "linux":
        return "systemd-user"
    if name == "darwin":
        return "launchd-agent"
    if name == "windows":
        return "windows-task-scheduler"
    return "unsupported"


def capabilities() -> dict[str, object]:
    """Report observed platform capabilities on the current host."""
    return {
        "os": platform.system(),
        "release": platform.release(),
        "python": sys.executable,
        "python_version": platform.python_version(),
        "has_fcntl": fcntl is not None,
        "has_msvcrt": msvcrt is not None,
        "has_proc_fd": Path("/proc/self/fd").is_dir(),
        "has_sigkill": hasattr(signal, "SIGKILL"),
        "scheduler_backend": scheduler_backend(),
    }


def python_executable() -> str:
    """Return the active Python interpreter path."""
    return sys.executable


def resolve_node_entrypoint(
    tool_name: str, search_roots: list[Path] | None = None
) -> list[str] | None:
    """Resolve a Node CLI to `[node, script.js]` where possible, avoiding `.cmd` shell parsing."""
    node = shutil.which("node")
    for root in search_roots or []:
        for candidate in (
            root / "node_modules" / tool_name / "bin" / f"{tool_name}.cjs",
            root / "node_modules" / tool_name / "bin" / f"{tool_name}.js",
            root / "node_modules" / tool_name / f"{tool_name}.js",
        ):
            if candidate.is_file() and node:
                return [node, str(candidate.resolve())]
    direct = shutil.which(tool_name)
    if direct is None:
        return None
    if os.name == "nt" and direct.lower().endswith((".cmd", ".bat")):
        return ["cmd.exe", "/d", "/c", direct]
    return [direct]


def acquire_file_lock(
    fd: int, *, exclusive: bool = True, blocking: bool = False
) -> None:
    """Acquire an advisory lock on `fd` or raise BlockingIOError / OSError."""
    if fcntl is not None:
        flags = fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH
        if not blocking:
            flags |= fcntl.LOCK_NB
        fcntl.flock(fd, flags)
        return
    if msvcrt is not None:
        if os.fstat(fd).st_size == 0:
            os.lseek(fd, 0, os.SEEK_SET)
            os.write(fd, b"\x00")
        os.lseek(fd, 0, os.SEEK_SET)
        mode = msvcrt.LK_LOCK if blocking else msvcrt.LK_NBLCK
        try:
            msvcrt.locking(fd, mode, 1)
        except OSError as exc:
            raise BlockingIOError(str(exc)) from exc
        return
    raise NotImplementedError("No supported file-locking primitive on this platform")


def release_file_lock(fd: int) -> None:
    """Release an advisory lock previously taken by `acquire_file_lock`."""
    if fcntl is not None:
        fcntl.flock(fd, fcntl.LOCK_UN)
        return
    if msvcrt is not None:
        os.lseek(fd, 0, os.SEEK_SET)
        with contextlib.suppress(OSError):
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        return
    raise NotImplementedError("No supported file-locking primitive on this platform")


@contextlib.contextmanager
def advisory_file_lock(path: Path, *, exclusive: bool = True, blocking: bool = False):
    """Context manager locking `path` with OS-appropriate primitives."""
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_RDWR | os.O_CREAT
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, 0o600)
    try:
        acquire_file_lock(fd, exclusive=exclusive, blocking=blocking)
        try:
            yield fd
        finally:
            release_file_lock(fd)
    finally:
        os.close(fd)


def read_text_utf8_lf(path: Path) -> str:
    """Read UTF-8 text normalizing CRLF/CR line endings to LF."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")


def atomic_write_text_utf8_lf(path: Path, text: str, *, retries: int = 5) -> None:
    """Atomically write UTF-8 LF text via same-directory temp file and os.replace."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(normalized)
            handle.flush()
            os.fsync(handle.fileno())
        last_error: OSError | None = None
        for attempt in range(max(1, retries)):
            try:
                os.replace(tmp_path, path)
                return
            except PermissionError as exc:  # Windows transient handle sharing violation
                last_error = exc
                time.sleep(0.02 * (attempt + 1))
        if last_error is not None:
            raise last_error
    except BaseException:
        with contextlib.suppress(OSError):
            tmp_path.unlink()
        raise


def resolve_confined_path(
    root: Path, relative_path: str, *, must_exist: bool = False
) -> Path:
    """Resolve `relative_path` inside canonical `root`, rejecting escapes and invalid syntax."""
    if not isinstance(relative_path, str) or not _RELATIVE_RE.match(relative_path):
        raise ValueError(f"invalid workspace-relative path: {relative_path!r}")
    canonical_root = root.resolve(strict=True)
    candidate = root.joinpath(*relative_path.split("/"))
    if must_exist:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(canonical_root)
        return resolved
    probe = candidate
    while not probe.exists():
        if probe.parent == probe:
            raise ValueError(
                f"path has no existing parent inside root: {relative_path!r}"
            )
        probe = probe.parent
    probe.resolve(strict=True).relative_to(canonical_root)
    return candidate


def terminate_process(pid: int) -> bool:
    """Terminate a process by PID without assuming POSIX-only SIGKILL."""
    if pid <= 0:
        return False
    try:
        os.kill(pid, DEFAULT_KILL_SIGNAL)
        return True
    except ProcessLookupError:
        return True
    except OSError:
        if os.name == "nt":
            result = subprocess.run(
                ["taskkill", "/PID", str(pid), "/T", "/F"],
                capture_output=True,
                check=False,
            )
            return result.returncode == 0
        return False
