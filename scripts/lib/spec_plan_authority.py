"""Check the current Spec/Plan contract and project Task-owned execution state."""

from __future__ import annotations

import json
import subprocess

try:
    from . import git_lineage
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

try:
    from .form_generations import READABLE_GENERATIONS
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import READABLE_GENERATIONS

try:
    from .archive_history import revision_regular_text
    from .document_path_binding import _package_structure
    from .form_generation_nine import generation_of_body
    from .frontmatter_parsing import parse_frontmatter
    from .task_cancellation import approved_cancelled_scope
    from .task_evidence import effective_task
except ImportError:  # direct scripts/lib import mode
    from archive_history import revision_regular_text
    from document_path_binding import _package_structure
    from form_generation_nine import generation_of_body
    from frontmatter_parsing import parse_frontmatter
    from task_cancellation import approved_cancelled_scope
    from task_evidence import effective_task


REGISTRY = "docs/99.templates/registry.json"
SUPPORTED = READABLE_GENERATIONS


class ContractSelectionError(ValueError):
    """A typed, fail-closed selector finding for CLI and validators."""

    def __init__(self, code: str, path: str, message: str):
        self.code, self.path, self.message = code, path, message
        super().__init__(f"{code}: {path}: {message}")


@dataclass(frozen=True)
class PackageExecutionView:
    contract_generation: str | None
    parent_authority_statuses: tuple[str | None, str | None]
    task_paths: tuple[Path, ...]
    execution_state: str | None
    complete: bool
    diagnostics: tuple[str, ...]
    form_generation: str | None = None


def _git(root: Path, *args: str) -> str | None:
    try:
        result = git_lineage.run(
            ["git", *args],
            cwd=root,
            text=True,
            capture_output=True,
            check=False,
            timeout=30.0,
        )
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return None
    return result.stdout if result.returncode == 0 else None


def _regular_revision_text(root: Path, revision: str, relative: str) -> str | None:
    return revision_regular_text(root, revision, relative)


def _registry(root: Path, revision: str | None) -> dict[str, object]:
    relative = REGISTRY
    if revision is not None:
        resolved = _git(root, "rev-parse", "--verify", revision)
        if resolved is None:
            raise ContractSelectionError(
                "AUTH_HISTORY_UNAVAILABLE", relative, "Registry revision unavailable"
            )
        return _registry_at_revision(root, resolved.strip())
    try:
        source = (
            (root / relative).read_text(encoding="utf-8")
            if (root / relative).is_file() and not (root / relative).is_symlink()
            else None
        )
    except (OSError, UnicodeError) as error:
        raise ContractSelectionError(
            "AUTH_REGISTRY_UNAVAILABLE", relative, "Registry source unreadable"
        ) from error
    if source is None:
        raise ContractSelectionError(
            "AUTH_REGISTRY_UNAVAILABLE", relative, "regular Registry source unavailable"
        )
    return _checked_registry_json(source, historical=False)


@lru_cache(maxsize=16)
def _checked_registry_json(source: str, *, historical: bool) -> dict[str, object]:
    try:
        from .registry_parsing import _parse_registry_text
    except ImportError:
        from registry_parsing import _parse_registry_text
    parsed, diagnostics = _parse_registry_text(
        source, source_path=REGISTRY, historical=historical
    )
    if parsed is None or diagnostics:
        code = diagnostics[0].code if diagnostics else "AUTH_REGISTRY_INVALID"
        raise ContractSelectionError(
            code, REGISTRY, "Registry closed structure invalid"
        )
    data = json.loads(source)
    if parsed.schema_version not in SUPPORTED:
        raise ContractSelectionError(
            "AUTH_GENERATION_UNSUPPORTED", REGISTRY, "Registry generation unsupported"
        )
    return data


def _registry_at_revision(root: Path, revision: str) -> dict[str, object]:
    source = _regular_revision_text(root, revision, REGISTRY)
    if source is None:
        raise ContractSelectionError(
            "AUTH_REGISTRY_UNAVAILABLE",
            REGISTRY,
            "regular historical Registry unavailable",
        )
    return _checked_registry_json(source, historical=True)


def _package(path: Path) -> Path:
    if path.name in {"spec.md", "plan.md"}:
        return path.parent
    if path.parent.name in {"01.tasks", "tasks"}:
        return path.parent.parent
    return path


def _safe_package(root: Path, path: Path, revision: str | None = None) -> Path:
    candidate = _package(path if path.is_absolute() else root / path)
    try:
        relative = candidate.relative_to(root)
    except ValueError as error:
        raise ContractSelectionError(
            "AUTH_PATH_INVALID", str(path), "path outside root"
        ) from error
    if any(part in {"", ".", ".."} for part in relative.parts):
        raise ContractSelectionError(
            "AUTH_PATH_INVALID", str(path), "unsafe path segments"
        )
    cursor = root
    for part in relative.parts:
        cursor /= part
        if revision is None and cursor.is_symlink():
            raise ContractSelectionError(
                "AUTH_PATH_INVALID", str(path), "symlink package source"
            )
    return candidate


def _identity(
    root: Path, package: Path, revision: str | None, *, required: bool = False
) -> str | None:
    spec_path = package / "spec.md"
    relative = spec_path.relative_to(root).as_posix()
    source = (
        _regular_revision_text(root, revision, relative)
        if revision is not None
        else spec_path.read_text(encoding="utf-8")
        if spec_path.is_file() and not spec_path.is_symlink()
        else None
    )
    if source is None:
        if required:
            raise ContractSelectionError(
                "AUTH_HISTORY_UNAVAILABLE", relative, "Spec unavailable"
            )
        return None
    parsed, errors = parse_frontmatter(source, path=relative)
    if (
        parsed is None
        or errors
        or parsed.fields.get("type") is None
        or parsed.fields["type"].value != "sdlc/spec"
    ):
        return None
    return (
        parsed.fields.get("artifact_id").value
        if parsed.fields.get("artifact_id")
        else None
    )


def select_contract_generation(
    root: Path, path: Path, revision: str | None = None
) -> str:
    """Return the one supported contract generation after checking the path."""
    root = root.resolve()
    _safe_package(root, path, revision)
    return str(_registry(root, revision)["schema_version"])


def selected_package_registry(root: Path, path: Path, revision: str | None = None):
    """Return the parsed current Registry for a package source."""
    select_contract_generation(root, path, revision)
    source = (
        _regular_revision_text(root, revision, REGISTRY)
        if revision
        else (root / REGISTRY).read_text(encoding="utf-8")
    )
    if source is None:
        raise ContractSelectionError(
            "AUTH_REGISTRY_UNAVAILABLE", REGISTRY, "selected Registry unavailable"
        )
    selected, diagnostics = _selected_registry_source(source)
    if selected is None or diagnostics:
        raise ContractSelectionError(
            "AUTH_REGISTRY_INVALID", REGISTRY, "selected Registry could not be parsed"
        )
    return selected


@lru_cache(maxsize=16)
def _selected_registry_source(source: str):
    try:
        from .registry_parsing import _parse_registry_text
    except ImportError:
        from registry_parsing import _parse_registry_text
    return _parse_registry_text(source, source_path=REGISTRY, historical=True)


def _source(root: Path, path: Path, revision: str | None) -> str | None:
    if revision is not None:
        return _regular_revision_text(root, revision, path.relative_to(root).as_posix())
    return (
        path.read_text(encoding="utf-8")
        if path.is_file() and not path.is_symlink()
        else None
    )


def package_execution_view(
    root: Path, package: Path, revision: str | None = None
) -> PackageExecutionView:
    """Project authority and Task evidence without writing parent status."""
    root = root.resolve()
    diagnostics: list[str] = []
    try:
        package = _safe_package(root, package, revision)
        generation = select_contract_generation(root, package, revision)
        registry = selected_package_registry(root, package, revision)
    except (ContractSelectionError, OSError) as error:
        return PackageExecutionView(None, (None, None), (), None, False, (str(error),))
    statuses: list[str | None] = []
    plan_form = None
    for name, profile_id in (("spec.md", "sdlc:spec"), ("plan.md", "sdlc:plan")):
        source = _source(root, package / name, revision)
        parsed, errors = parse_frontmatter(source, path=name) if source else (None, ())
        status = (
            parsed.fields.get("status").value
            if parsed and not errors and parsed.fields.get("status")
            else None
        )
        statuses.append(status)
        profile = next(
            (item for item in registry.profiles if item.id == profile_id), None
        )
        if status is None:
            diagnostics.append(f"{name} authority unavailable")
        elif profile is None or status not in profile.allowed_statuses:
            diagnostics.append(f"{name} authority status invalid")
        if parsed and not errors:
            expected_id = f"SPEC-{package.name[:4]}"
            fields = parsed.fields
            if name == "plan.md":
                expected_id += "-PLAN-0001"
                plan_form = generation_of_body(profile_id, parsed.body)
            try:
                parents = (
                    json.loads(fields["parent_ids"].value) if name == "plan.md" else []
                )
            except (KeyError, ValueError):
                parents = None
            if (
                fields.get("type") is None
                or fields["type"].value != profile_id.replace(":", "/")
                or fields.get("artifact_id") is None
                or fields["artifact_id"].value != expected_id
                or parents
                != ([f"SPEC-{package.name[:4]}"] if name == "plan.md" else [])
            ):
                diagnostics.append(f"{name} authority identity invalid")
    paths, structure = _package_structure(root, package, revision)
    if structure != ("package has no issued Tasks",):
        diagnostics.extend(structure)
    tasks = []
    for path in paths:
        source = _source(root, path, revision)
        task = (
            effective_task(
                source, generation=generation, root=root, path=path, revision=revision
            )
            if source
            else None
        )
        if task is None or not task.valid:
            diagnostics.extend(task.issues if task else (f"{path.name} unavailable",))
        # Unfinished acceptance is a valid incomplete query. Structural
        # invalidity alone makes the view unavailable.
        tasks.append(task)
    states = [task.state for task in tasks if task is not None]
    if (
        any(status is None for status in statuses)
        or diagnostics
        or (structure and structure != ("package has no issued Tasks",))
    ):
        state = None
    elif not paths:
        state = "not-started"
    elif any(task is None or not task.valid for task in tasks):
        state = None
    elif any(value == "blocked" for value in states):
        state = "blocked"
    elif any(value == "in-progress" for value in states):
        state = "in-progress"
    elif all(value == "cancelled" for value in states):
        if approved_cancelled_scope(
            root, package, list(paths), revision, require_completion=False
        ):
            state = "cancelled"
        else:
            diagnostics.append("cancelled Task scope disposition is unavailable")
            state = None
    elif all(value in {"completed", "cancelled"} for value in states):
        state = "completed"
    elif any(value == "completed" for value in states):
        state = "in-progress"
    else:
        try:
            from .task_history import retained_execution_start
        except ImportError:
            from task_history import retained_execution_start
        starts = [retained_execution_start(root, path, revision) for path in paths]
        if any(value is None for value in starts):
            diagnostics.append("retained Task execution history unavailable")
            state = None
        else:
            state = "in-progress" if any(starts) else "not-started"
    if (
        states
        and (
            any(value in {"in-progress", "completed"} for value in states)
            or state in {"in-progress", "completed"}
        )
        and statuses != ["approved", "approved"]
    ):
        diagnostics.append("approved Spec and Plan required for Task execution")
        state = None
    complete = False
    if (
        state == "completed"
        and paths
        and any(value == "completed" for value in states)
        and not diagnostics
    ):
        try:
            from .task_effective import effective_package
            from .task_promotion import promotion_findings, revision_promotion_valid
        except ImportError:  # direct scripts/lib import mode
            from task_effective import effective_package
            from task_promotion import promotion_findings, revision_promotion_valid
        promotion_valid = (
            not promotion_findings(root, package)
            if revision is None
            else revision_promotion_valid(
                root, revision, (package / "plan.md").relative_to(root).as_posix()
            )
        )
        complete, completion_issues = effective_package(
            root,
            package,
            revision=revision,
            promotion_valid=promotion_valid,
            generation=generation,
        )
        diagnostics.extend(completion_issues)
        if completion_issues:
            state = None
    return PackageExecutionView(
        generation,
        tuple(statuses),
        tuple(paths),
        state,
        complete,
        tuple(diagnostics),
        form_generation=plan_form,
    )
