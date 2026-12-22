"""Release a fixture repository that a cached `git cat-file` still has as cwd."""

import sys
from pathlib import Path


def close_revision_checkers(root: Path) -> None:
    """Windows cannot delete a directory that a live process runs in."""
    # scripts/lib is imported both as a package and from its own directory.
    for name in ("scripts.lib.archive_invocation", "archive_invocation"):
        module = sys.modules.get(name)
        if module is not None:
            module.close_revision_checkers(root)
