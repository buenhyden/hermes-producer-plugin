"""Bounded preview and explicit write of Task-derived Spec/Plan status fields."""

from __future__ import annotations

import argparse
import os
import re
import stat
import sys
from pathlib import Path, PurePosixPath

try:
    from .document_contracts import load_registry
except ImportError:  # direct documents.py entry point
    from document_contracts import load_registry


class _UsageError(ValueError):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise _UsageError(message)


def _regular(root: Path, relative: str) -> Path | None:
    parts = PurePosixPath(relative).parts
    if (
        not parts
        or any(part in {"", ".", ".."} for part in parts)
        or relative.startswith("/")
    ):
        return None
    current = root
    for part in parts:
        current = current / part
        if current.is_symlink():
            return None
    try:
        metadata = current.stat()
    except OSError:
        return None
    return (
        current if stat.S_ISREG(metadata.st_mode) and metadata.st_nlink == 1 else None
    )


def run_sync_status(
    arguments: list[str], *, script_root: Path, registry_path: str
) -> int:
    """Show the bounded projection; change only two status fields with --write."""

    parser = _Parser(prog="documents.py sync-status")
    parser.add_argument("--task", required=True)
    parser.add_argument("--write", action="store_true")
    try:
        options = parser.parse_args(arguments)
    except _UsageError as error:
        print(f"sync-status: {error}", file=sys.stderr)
        return 2
    root = Path(os.environ.get("PROJECT_TEMPLATE_ROOT", script_root)).resolve()
    registry, diagnostics = load_registry(root / registry_path, repo_root=root)
    if registry is None or diagnostics:
        print("sync-status: current Registry is unavailable", file=sys.stderr)
        return 1
    try:
        from .spec_plan_authority import (
            select_contract_generation,
            package_execution_view,
        )
    except ImportError:  # direct scripts/lib import mode
        from spec_plan_authority import (
            select_contract_generation,
            package_execution_view,
        )
    if (
        not re.fullmatch(
            r"docs/03\.specs/[0-9]{4}-[^/]+/(?:01\.)?tasks/tsk-[0-9]{4}-[^/]+\.md",
            options.task,
        )
        or _regular(root, options.task) is None
    ):
        print("sync-status: Task selector is unsafe or unavailable", file=sys.stderr)
        return 1
    try:
        select_contract_generation(root, root / options.task)
    except ValueError as error:
        print(f"sync-status: {error}", file=sys.stderr)
        return 1
    if options.write:
        print(
            "sync-status: authority-only Spec and Plan cannot be written from Task state",
            file=sys.stderr,
        )
        return 1
    view = package_execution_view(root, (root / options.task).parent.parent)
    print(f"execution={view.execution_state or 'unavailable'} complete={view.complete}")
    for issue in view.diagnostics:
        print(f"sync-status: {issue}", file=sys.stderr)
    return 1 if view.execution_state is None else 0
