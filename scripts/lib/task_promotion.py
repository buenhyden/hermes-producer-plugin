"""Validate the sole generation 7 integration Task Promotion receipt."""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath

try:
    from . import git_lineage
    from .archive_history import revision_regular_members, revision_regular_text
    from .document_path_binding import _normalized_repo_path
    from .document_identity import declared_requirement_ids
    from .form_generations import generation7_view
    from .plan_promotion import receipt_findings
    from .policy_paths import WORKSPACE_POLICY_ROOT, current_path
    from .task_generation7 import effective_task_v7, promotion_rows_v7
except ImportError:  # direct scripts/lib import mode
    import git_lineage
    from archive_history import revision_regular_members, revision_regular_text
    from document_path_binding import _normalized_repo_path
    from document_identity import declared_requirement_ids
    from form_generations import generation7_view
    from plan_promotion import receipt_findings
    from policy_paths import WORKSPACE_POLICY_ROOT, current_path
    from task_generation7 import effective_task_v7, promotion_rows_v7

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


_TASK_ID = re.compile(r'^artifact_id:\s*"?(SPEC-\d{4}-TSK-\d{4})"?\s*$', re.MULTILINE)
_PARENT = re.compile(r"^parent_ids:\s*(\[[^\n]*\])\s*$", re.MULTILINE)
_STATUS = re.compile(r'^status:\s*"?([a-z-]+)"?\s*$', re.MULTILINE)
_AUTHORITY = re.compile(r"\b(?:REQ-\d{4}-(?:FR|IF|NFR)-\d{4}|ADR-\d{4}|AD-\d{4})\b")
_DECLARED = re.compile(
    r"^\s*[-*]\s+\*\*(REQ-\d{4}-(?:FR|IF|NFR)-\d{4})\b", re.MULTILINE
)
_ARTIFACT = re.compile(r'^artifact_id:\s*"?([^"\s]+)"?\s*$', re.MULTILINE)
_TARGET_STAGES = (
    ".agents/",
    WORKSPACE_POLICY_ROOT,
    "docs/01.requirements/",
    "docs/02.architecture/",
    "docs/05.operations/",
)


def _header(source: str) -> str:
    parts = source.split("---", 2)
    return parts[1] if len(parts) == 3 and parts[0].strip() == "" else ""


def _receipt(
    package: str,
    tasks: dict[str, str],
    target_source,
    stage12_sources: dict[str, str],
    *,
    root: Path | None = None,
) -> list[str]:
    findings: list[str] = []
    plan_source = target_source(f"{package}/plan.md")
    plan_id = _ARTIFACT.search(_header(plan_source or ""))
    if plan_id is None:
        return [f"{package}: owning Plan identity unavailable"]
    owners: list[tuple[str, list[tuple[str, str, str]]]] = []
    seen_ids: set[str] = set()
    for path, source in sorted(tasks.items()):
        header = _header(source)
        identity = _TASK_ID.search(header)
        parent = _PARENT.search(header)
        try:
            parent_ids = json.loads(parent.group(1)) if parent else None
        except ValueError:
            parent_ids = None
        if (
            identity is None
            or identity.group(1) in seen_ids
            or parent_ids != [plan_id.group(1)]
        ):
            findings.append(
                f"{path}: Promotion Task identity or direct Plan parent is invalid"
            )
            continue
        seen_ids.add(identity.group(1))
        if "### Promotion" not in generation7_view(source) and (
            "## Promotion" not in generation7_view(source)
        ):
            continue
        rows, valid = promotion_rows_v7(source)
        if not valid:
            findings.append(
                f"{path}: Review and Completion > Promotion table is malformed"
            )
            continue
        task = effective_task_v7(source, shape_only=True)
        if not task.valid or task.state == "cancelled":
            findings.append(f"{path}: malformed or cancelled Task cannot own Promotion")
        owners.append((path, rows))
    if len(owners) != 1:
        findings.append(f"{package}: exactly one integration Task must own Promotion")
        return findings
    owner, rows = owners[0]
    completed = effective_task_v7(tasks[owner], shape_only=True).state == "completed"
    findings.extend(
        f"{owner}: {item}"
        for item in receipt_findings(
            plan_source or "",
            tasks[owner],
            completed=completed,
            root=root,
            plan_path=f"{package}/plan.md",
        )
    )
    if not rows:
        return findings + [f"{owner}: Promotion declaration has no row"]
    if any(row[0].casefold() == "none" for row in rows) and len(rows) != 1:
        findings.append(f"{owner}: Promotion states none beside promoted contracts")
    declared = set()
    for source in stage12_sources.values():
        declared.update(declared_requirement_ids(source))
        declared.update(_ARTIFACT.findall(_header(source)))
    for contract, target_cell, where in rows:
        if contract.casefold() == "none":
            continue
        target = re.fullmatch(r"\s*`([^`]+)`\s*", target_cell)
        written = target.group(1) if target else ""
        # A record before ADR-0028 names a moved policy's former path: read it
        # where it was written (a historical revision) or where it is now.
        candidate = current_path(written, root)
        relative = _normalized_repo_path(candidate)
        if relative is None or not candidate.startswith(_TARGET_STAGES):
            findings.append(
                f"{owner}: Promotion target `{candidate}` is outside current authority"
            )
            continue
        if root is not None and any(
            (root / PurePosixPath(*relative.parts[:index])).is_symlink()
            for index in range(1, len(relative.parts) + 1)
        ):
            findings.append(f"{owner}: Promotion target `{candidate}` is symlinked")
            continue
        source = target_source(written)
        if source is None and candidate != written:
            source = target_source(candidate)
        if source is None:
            findings.append(f"{owner}: Promotion target `{candidate}` is unavailable")
            continue
        status = _STATUS.search(_header(source))
        if status is None or status.group(1) not in {"approved", "active", "accepted"}:
            findings.append(f"{owner}: Promotion target `{candidate}` is not current")
        for identifier in sorted(set(_AUTHORITY.findall(where))):
            # A frozen receipt keeps a renumbered owner's former ID.
            current = (
                git_lineage.written_id(
                    root,
                    identifier,
                    (owner, owner.replace("/01.tasks/", "/tasks/", 1)),
                )
                if root is not None
                else identifier
            )
            if current not in declared:
                findings.append(
                    f"{owner}: Promotion authority {identifier} is undeclared"
                )
    return findings


def promotion_findings(root: Path, package: Path) -> list[str]:
    """Validate a working-tree generation 7 package's Task-owned receipt."""

    relative = package.relative_to(root).as_posix()
    tasks: dict[str, str] = {}
    for task in sorted((package / "01.tasks").glob("*.md")):
        if task.is_symlink() or not task.is_file():
            return [f"{task}: Promotion Task must be a regular file"]
        tasks[task.relative_to(root).as_posix()] = task.read_text(encoding="utf-8")
    stage12: dict[str, str] = {}
    for stage in ("docs/01.requirements", "docs/02.architecture"):
        for path in (root / stage).rglob("*.md"):
            if path.is_file() and not path.is_symlink():
                stage12[path.relative_to(root).as_posix()] = path.read_text(
                    encoding="utf-8"
                )

    def source(path: str) -> str | None:
        target = root / path
        return (
            target.read_text(encoding="utf-8")
            if target.is_file() and not target.is_symlink()
            else None
        )

    return _receipt(relative, tasks, source, stage12, root=root)


def revision_promotion_valid(root: Path, revision: str, plan_path: str) -> bool:
    """Validate exact regular source blobs at a generation 7 source revision."""

    package = str(PurePosixPath(plan_path).parent)
    members = revision_regular_members(
        root, revision, f"{package}/01.tasks"
    ) or revision_regular_members(root, revision, f"{package}/tasks")
    if members is None:
        return False
    tasks = {
        name: revision_regular_text(root, revision, name)
        for name in members
        if name.endswith(".md")
    }
    if any(source is None for source in tasks.values()):
        return False
    stage12: dict[str, str] = {}
    for stage in ("docs/01.requirements", "docs/02.architecture"):
        names = revision_regular_members(root, revision, stage)
        if names is None:
            return False
        for name in names:
            if name.endswith(".md"):
                source = revision_regular_text(root, revision, name)
                if source is None:
                    return False
                stage12[name] = source
    return not _receipt(
        package,
        tasks,
        lambda path: revision_regular_text(root, revision, path),
        stage12,
    )
