"""Read regular files and members from exact Git revisions."""

from __future__ import annotations

from pathlib import Path

try:
    from . import git_lineage
    from .archive_invocation import revision_regular_text
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
    from archive_invocation import revision_regular_text


def revision_regular_members(
    root: Path, revision: str, prefix: str
) -> list[str] | None:
    """List only safe regular descendants under a revision's source prefix."""

    listing = git_lineage.run(
        ["git", "ls-tree", "-r", "-z", "--full-tree", revision, "--", prefix],
        cwd=root,
        capture_output=True,
        check=False,
    )
    if listing.returncode:
        return None
    members = []
    for row in filter(None, listing.stdout.split(b"\0")):
        try:
            metadata, path = row.split(b"\t", 1)
            mode, kind, _object = metadata.split(b" ", 2)
            relative = path.decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            return None
        if (
            mode not in {b"100644", b"100755"}
            or kind != b"blob"
            or not relative.startswith(prefix.rstrip("/") + "/")
        ):
            return None
        members.append(relative)
    return members


__all__ = tuple(
    name
    for name, value in globals().items()
    if callable(value) and getattr(value, "__module__", None) == __name__
)
