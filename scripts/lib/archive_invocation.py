"""Read regular blobs from exact Git revisions, cached per process."""

from __future__ import annotations

import atexit
import os
import re
import subprocess

try:
    from . import git_lineage
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
from pathlib import Path, PurePosixPath


_EXACT_COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")


def revision_regular_text(root: Path, revision: str, relative: str) -> str | None:
    """Read one regular blob from an exact retained revision."""

    if not _EXACT_COMMIT.fullmatch(revision):
        return _read_revision_text(root, revision, relative)
    # A full commit ID names immutable content, so its text is read once per
    # process; each reuse still resolves the commit, tree and blob, so a
    # history object lost during the run is reported. A moving name is read
    # every time.
    key = (os.fspath(root), revision, relative)
    text = _EXACT_READS.get(key)
    if text is None:
        text = _read_revision_text(root, revision, relative)
        if text is not None:
            _EXACT_READS[key] = text
        return text
    return text if _blob_present(root, f"{revision}:{relative}") else None


_EXACT_READS: dict[tuple[str, str, str], str] = {}
_CHECKERS: dict[str, subprocess.Popen[bytes]] = {}


def close_revision_checkers(root: Path) -> None:
    """Close the Git checker and cached reads owned by one repository root."""
    key = os.fspath(root)
    checker = _CHECKERS.pop(key, None)
    if checker is not None:
        with checker:
            pass
    for read_key in tuple(_EXACT_READS):
        if read_key[0] == key:
            del _EXACT_READS[read_key]


@atexit.register
def _close_checkers() -> None:
    for root in tuple(_CHECKERS):
        close_revision_checkers(Path(root))


def _blob_present(root: Path, name: str) -> bool:
    """Resolve `<commit>:<path>` to a present blob through one Git process."""

    # ponytail: the long-lived checker keeps pack files it has mapped, so a
    # packed object lost mid-run is still served until the process restarts;
    # a lost loose commit, tree or blob is reported. Use one `git cat-file -e`
    # per call if packed history loss must be caught.
    if "\n" in name:
        return False
    name = git_lineage.revision_spec(root, name)
    key = os.fspath(root)
    checker = _CHECKERS.get(key)
    if checker is None or checker.poll() is not None:
        if checker is not None:
            with checker:  # close the dead checker's pipes before replacing it
                pass
        checker = subprocess.Popen(
            ["git", "cat-file", "--batch-check"],
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        _CHECKERS[key] = checker
    assert checker.stdin is not None and checker.stdout is not None
    try:
        checker.stdin.write(name.encode("utf-8") + b"\n")
        checker.stdin.flush()
        parts = checker.stdout.readline().split()
    except OSError:
        return False
    # A present reply is exactly `<oid> blob <size>`; any other echoes the name.
    return (
        len(parts) == 3
        and _EXACT_COMMIT.fullmatch(parts[0].decode("ascii", "replace")) is not None
        and parts[1] == b"blob"
        and parts[2].isdigit()
    )


def _read_revision_text(root: Path, revision: str, relative: str) -> str | None:
    if PurePosixPath(relative).is_absolute() or ".." in PurePosixPath(relative).parts:
        return None
    listing = git_lineage.run(
        ["git", "ls-tree", "-z", "--full-tree", revision, "--", relative],
        cwd=root,
        capture_output=True,
        check=False,
    )
    rows = [row for row in listing.stdout.split(b"\0") if row]
    if listing.returncode or len(rows) != 1:
        return None
    try:
        metadata, path = rows[0].split(b"\t", 1)
        mode, kind, _object = metadata.split(b" ", 2)
    except ValueError:
        return None
    if (
        path.decode("utf-8", errors="replace") != relative
        or mode not in {b"100644", b"100755"}
        or kind != b"blob"
    ):
        return None
    source = git_lineage.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    return source.stdout if source.returncode == 0 else None
