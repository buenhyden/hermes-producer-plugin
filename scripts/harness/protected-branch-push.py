#!/usr/bin/env python3
"""Refuse a push whose remote ref is main or dev, a deletion of either included.

Run as a pre-push hook. The pre-push lines
`<local ref> <local sha> <remote ref> <remote sha>` on stdin are authoritative;
PRE_COMMIT_REMOTE_BRANCH, which pre-commit sets for its own hooks (and any
caller can export), only adds a ref and never replaces those lines.
"""

from __future__ import annotations

import os
import re
import sys

PROTECTED = frozenset({"refs/heads/main", "refs/heads/dev"})


def protected_refs(lines: list[str]) -> list[str]:
    refs = []
    for number, line in enumerate(lines, start=1):
        parts = line.split()
        if len(parts) != 4 or not all(
            re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", parts[index]) for index in (1, 3)
        ):
            raise ValueError(f"malformed ref update at line {number}")
        if parts[2] in PROTECTED:  # a push to, or a deletion of, main or dev
            refs.append(parts[2])
    return refs


def main() -> int:
    # Installed as pre-commit's pre-push.legacy (install-push-guard.sh), this
    # reads Git's full stdin, so a ref-only push such as `dev:main` and a
    # deletion are seen; pre-commit's own pre-push hooks would see neither.
    # A client that skips hooks needs server-side protection (W06).
    lines = [] if sys.stdin is None or sys.stdin.isatty() else sys.stdin.read()
    try:
        refs = protected_refs(lines.splitlines() if lines else [])
    except ValueError as exc:
        print(f"ERROR: push guard: {exc}; refusing the push.", file=sys.stderr)
        return 2
    remote = os.environ.get("PRE_COMMIT_REMOTE_BRANCH")
    if remote in PROTECTED and remote not in refs:
        refs.append(remote)
    for ref in refs:
        print(
            f"refused: push to or deletion of {ref}; main and dev change only "
            "through a merged pull request "
            "(Git Workflow).",
            file=sys.stderr,
        )
    return 1 if refs else 0


if __name__ == "__main__":
    raise SystemExit(main())
