"""Generation-7 reviewed rebase of a completed sibling Task's proof revision."""

from __future__ import annotations

import re
from pathlib import Path

try:
    from . import git_lineage
    from .frontmatter_parsing import parse_frontmatter
    from .task_generation7_rows import evidence_rows_v7, section_h3, table_rows_v7
except ImportError:  # direct scripts/lib import mode
    import git_lineage
    from frontmatter_parsing import parse_frontmatter
    from task_generation7_rows import evidence_rows_v7, section_h3, table_rows_v7

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


REBASE_COLUMNS = ("Task", "Proof", "Rebased", "Review")
_TASK_NAME = re.compile(r"tsk-([0-9]{4})-[^/]*\.md\Z")


def _git(root: Path, *args: str) -> str | None:
    result = git_lineage.run(
        ["git", *args], cwd=root, text=True, capture_output=True, check=False
    )
    return result.stdout if result.returncode == 0 else None


def _commit(root: Path, value: str) -> str | None:
    value = value.strip("`")
    if re.fullmatch(r"[0-9a-f]{7,40}", value) is None:
        return None
    resolved = _git(root, "rev-parse", "--verify", "--quiet", f"{value}^{{commit}}")
    return resolved.strip() if resolved else None


def _ancestor(root: Path, older: str, newer: str) -> bool:
    return _git(root, "merge-base", "--is-ancestor", older, newer) is not None


def _task_id(package: Path, name: str) -> str | None:
    match = _TASK_NAME.fullmatch(name)
    return f"SPEC-{package.name[:4]}-TSK-{match.group(1)}" if match else None


def _sibling_sources(
    root: Path, package: Path, horizon: str | None
) -> list[tuple[str, str]]:
    tasks = package / "01.tasks"
    relative = tasks.relative_to(root).as_posix()
    if horizon is None:
        sources = []
        for path in sorted(tasks.glob("tsk-*.md")):
            try:
                sources.append((path.name, path.read_text(encoding="utf-8")))
            except (OSError, UnicodeError):
                continue
        return sources
    listing = _git(root, "ls-tree", "--name-only", horizon, "--", f"{relative}/")
    if not listing:
        # A horizon before the Q07 cutover keeps its Tasks under `tasks/`.
        relative = (package / "tasks").relative_to(root).as_posix()
        listing = _git(root, "ls-tree", "--name-only", horizon, "--", f"{relative}/")
    sources = []
    for name in sorted(Path(line).name for line in (listing or "").splitlines()):
        text = _git(root, "show", f"{horizon}:{relative}/{name}")
        if text is not None:
            sources.append((name, text))
    return sources


def rebased_proof(
    root: Path, task: Path, proof: str, horizon: str | None = None
) -> str | None:
    """Return the owner-reviewed later revision that replaces a first proof.

    A sibling Task's Work Log may hold one `Authority Rebase` row naming the
    completed Task, its first proof commit, a later reachable commit at which
    that Task is still completed, and a passing review Evidence row of the
    sibling. Self, duplicate and nested rebases are rejected, so a later
    change to the Task, Spec or Plan is again checked against the new revision.
    """
    package = task.parent.parent
    target = _task_id(package, task.name)
    rows = []
    for name, text in _sibling_sources(root, package, horizon):
        owner = _task_id(package, name)
        parsed, errors = parse_frontmatter(text, path=name)
        if owner is None or parsed is None or errors:
            continue
        found, valid = table_rows_v7(
            section_h3(parsed.body, "Work Log", "Authority Rebase"), REBASE_COLUMNS
        )
        if valid:
            rows.extend((owner, parsed.body, row) for row in found)
    matches = [item for item in rows if item[2][0] == target]
    if target is None or len(matches) != 1:
        return None
    owner, body, (_, proof_ref, rebased_ref, review) = matches[0]
    if owner == target or owner in {row[0] for _, _, row in rows}:
        return None
    rebased = _commit(root, rebased_ref)
    if (
        _commit(root, proof_ref) != proof
        or rebased is None
        or rebased == proof
        or not _ancestor(root, proof, rebased)
        or not _ancestor(root, rebased, horizon or "HEAD")
    ):
        return None
    evidence, valid = evidence_rows_v7(body)
    if not valid or not any(
        row.evidence == review and row.result == "PASS" for row in evidence
    ):
        return None
    held = _git(root, "show", f"{rebased}:{task.relative_to(root).as_posix()}")
    parsed, errors = parse_frontmatter(held or "", path=task.name)
    if (
        parsed is None
        or errors
        or parsed.fields.get("status") is None
        or parsed.fields["status"].value != "completed"
    ):
        return None
    return rebased
