"""Proof fingerprints for Task and parent acceptance."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

try:
    from . import git_lineage
    from .document_projection import _visible_markdown, without_acceptance_labels
    from .frontmatter_parsing import parse_frontmatter
    from .task_evidence import _section
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
    from document_projection import _visible_markdown, without_acceptance_labels
    from frontmatter_parsing import parse_frontmatter
    from task_evidence import _section


_GITHUB_COMPONENT = re.compile(r"[A-Za-z0-9_.-]+\Z")
_SCP_ORIGIN = re.compile(r"git@github\.com:([^/]+)/([^/]+)\Z")


def _git_read(root: Path, *arguments: str) -> subprocess.CompletedProcess[bytes] | None:
    """Make a bounded, read-only Git query without exposing remote settings."""

    try:
        return git_lineage.run(
            ["git", "--no-optional-locks", *arguments],
            cwd=root,
            capture_output=True,
            check=False,
            env={
                key: value
                for key, value in os.environ.items()
                if not key.startswith("GIT_")
            },
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def _origin_github_repository(root: Path) -> tuple[str, str] | None:
    result = _git_read(root, "config", "--local", "--get", "remote.origin.url")
    if result is None or result.returncode:
        return None
    try:
        origin = result.stdout.decode("utf-8").strip()
    except UnicodeError:
        return None
    scp = _SCP_ORIGIN.fullmatch(origin)
    if scp is not None:
        owner, repository = scp.groups()
    else:
        try:
            parsed = urlsplit(origin)
        except ValueError:
            return None
        if parsed.scheme == "https":
            if parsed.netloc != "github.com" or parsed.query or parsed.fragment:
                return None
        elif parsed.scheme == "ssh":
            if parsed.netloc != "git@github.com" or parsed.query or parsed.fragment:
                return None
        else:
            return None
        components = parsed.path.removeprefix("/").split("/")
        if len(components) != 2:
            return None
        owner, repository = components
    repository = repository.removesuffix(".git")
    if not re.fullmatch(r"[A-Za-z0-9-]+", owner):
        return None
    if not _GITHUB_COMPONENT.fullmatch(repository) or repository in {".", ".."}:
        return None
    return owner, repository


def _generation_for_task(
    root: Path, path: Path, revision: str | None = None
) -> str | None:
    try:
        from .spec_plan_authority import select_contract_generation
    except ImportError:
        from spec_plan_authority import select_contract_generation
    try:
        return select_contract_generation(root, path, revision)
    except ValueError:
        return None


def _approval_input_changed(root: Path, path: Path, text: str) -> bool:
    """Completed evidence predating an edited AC cannot authorize the new input."""

    relative = path.relative_to(root).as_posix()
    previous = git_lineage.run(
        ["git", "show", f"HEAD:{relative}"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    if previous.returncode:
        return False  # A new package has no prior acceptance to reuse.
    old, errors = parse_frontmatter(previous.stdout, path=relative)
    current, current_errors = parse_frontmatter(text, path=relative)
    if old is None or current is None or errors or current_errors:
        return True
    if path.parent.name in {"01.tasks", "tasks"}:
        try:
            from .task_generation7 import acceptance_identity_v7
        except ImportError:
            from task_generation7 import acceptance_identity_v7
        old_identity = acceptance_identity_v7(old.body)
        new_identity = acceptance_identity_v7(current.body)
        return (
            old_identity is None or new_identity is None or old_identity != new_identity
        )
    if path.name == "plan.md":
        try:
            from .task_generation7 import section_h3, table_rows_v7, PLAN_COLUMNS
        except ImportError:
            from task_generation7 import section_h3, table_rows_v7, PLAN_COLUMNS
        prior, prior_valid = table_rows_v7(
            section_h3(old.body, "Work Breakdown", "Work Units"), PLAN_COLUMNS
        )
        now, now_valid = table_rows_v7(
            section_h3(current.body, "Work Breakdown", "Work Units"), PLAN_COLUMNS
        )
        return not (prior_valid and now_valid and prior == now)
    heading = "Acceptance Criteria" if path.name != "plan.md" else "Work Units"
    normalize = lambda body: without_acceptance_labels(
        _section(_visible_markdown(body), heading) or ""
    ).strip()
    return normalize(old.body) != normalize(current.body)
