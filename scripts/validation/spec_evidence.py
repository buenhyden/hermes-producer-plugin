#!/usr/bin/env python3
"""Validate Stage 03 package completeness, traceability, and TDD evidence."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from pathlib import PurePosixPath
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import docs_relations  # noqa: E402
from document_identity import check_identity as check_identity  # noqa: E402
from document_contracts import (  # noqa: E402
    _profile_path_binding,
    load_registry,
    parse_frontmatter,
    resolve_profile,
)
from docs_scan import (  # noqa: E402
    DOCUMENT_CONTRACT_REGISTRY,
    ROOT,
)
from lifecycle_types import ACCEPTANCE_ID  # noqa: E402
from document_identity import declared_requirement_ids, scoped_acceptance_findings  # noqa: E402
from document_projection import _markdown_section, _normalized_task_cell  # noqa: E402
from spec_plan_authority import select_contract_generation  # noqa: E402
from form_generations import generation7_view  # noqa: E402
from task_forecast import forecast_findings  # noqa: E402
from task_effective import effective_task, effective_package  # noqa: E402
from document_path_binding import (  # noqa: E402
    _package_structure,
    bound_work_unit_task,
    current_completion_candidate,
    current_execution_spec,
)
from spec_evidence_rows import (  # noqa: E402
    meaningful_task_cell,
    meaningful_evidence_cell,
    _successful_completion_result,
    task_section_rows,
    qualified_peer_tdd_rows,
    work_unit_coverage,
    work_unit_dependency_findings,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

VALID_CHANGE_KINDS = frozenset({"behavior", "documentation", "mechanical"})


PENDING_TASK_STATUSES = frozenset({"draft", "ready", "in-progress", "blocked"})


@dataclass(frozen=True)
class TddEvidenceResult:
    """One current Task's shared readiness and summary result."""

    task_id: str
    has_evidence: bool
    issues: tuple[str, ...]
    disposition: str
    change_kind: str | None = None


def _task_identity(rel_path: str, text: str) -> str:
    match = re.search(r'^artifact_id:\s*"?([^"\s]+)"?\s*$', text, re.MULTILINE)
    return match.group(1) if match is not None else PurePosixPath(rel_path).name


def _change_kind(rel_path: str, text: str) -> tuple[str | None, list[str]]:
    text = generation7_view(text)
    matches: list[tuple[dict[str, int], list[str]]] = []
    heading = (
        "Inputs and Authorization"
        if "## Inputs and Authorization" in text
        else "Authorization and Inputs"
    )
    for headers, cells in task_section_rows(text, heading):
        input_index = headers.get("input")
        state_index = headers.get("required state")
        source_index = headers.get("source")
        if input_index is None or state_index is None or source_index is None:
            continue
        if _normalized_task_cell(cells[input_index]) == "change kind":
            matches.append((headers, cells))

    if len(matches) != 1:
        return None, [f"{rel_path}: expected exactly one Change kind row in {heading}"]
    headers, cells = matches[0]
    kind = _normalized_task_cell(cells[headers["required state"]])
    source = cells[headers["source"]]
    issues: list[str] = []
    if kind not in VALID_CHANGE_KINDS:
        issues.append(
            f"{rel_path}: unknown Change kind `{kind or 'missing'}`; expected one of "
            f"{sorted(VALID_CHANGE_KINDS)}"
        )
    if not meaningful_task_cell(source):
        issues.append(f"{rel_path}: Change kind must name a meaningful source")
    return (kind if kind in VALID_CHANGE_KINDS else None), issues


def _meaningful_evidence_rows(
    text: str,
) -> list[tuple[dict[str, int], list[str]]]:
    rows: list[tuple[dict[str, int], list[str]]] = []
    for headers, cells in task_section_rows(text, "Evidence"):
        check_index = headers.get("check")
        command_index = headers.get("input")
        result_index = headers.get("result")
        if check_index is None or command_index is None or result_index is None:
            continue
        if all(
            meaningful_evidence_cell(cells[index])
            for index in (check_index, command_index, result_index)
        ):
            rows.append((headers, cells))
    return rows


REFACTOR_NONCOMPLETION = re.compile(
    r"\brefactor\b(?:\s+review)?\s*"
    r"(?:(?:was|is)\s+|[:—-]\s*)?"
    r"(?:not run|pending|skipped|unavailable|not applicable|fail(?:ed)?|error)\b"
)


def _has_completed_refactor_review(review: str) -> bool:
    """Find one completed REFACTOR statement without reading unrelated claims."""

    paragraphs = re.split(r"(?:\r?\n)[ \t]*(?:\r?\n)+", review)
    clauses = [
        clause
        for paragraph in paragraphs
        for clause in re.split(
            r"(?<=[.!?;])\s+",
            " ".join(line.strip() for line in paragraph.splitlines()),
        )
    ]
    for clause in clauses:
        normalized = _normalized_task_cell(clause)
        if re.search(r"\brefactor\b", normalized) is None:
            continue
        if REFACTOR_NONCOMPLETION.search(normalized) is not None:
            continue
        if meaningful_task_cell(
            re.sub(r"\brefactor\b", "", clause, flags=re.IGNORECASE)
        ):
            return True
    return False


def evaluate_task_tdd_evidence(
    rel_path: str,
    text: str,
    *,
    path: Path | None = None,
    approved_scope: bool = True,
) -> list[TddEvidenceResult]:
    """Evaluate one registered current Task for both readiness consumers."""

    task_id = _task_identity(rel_path, text)
    task = effective_task(text, root=ROOT if path is not None else None, path=path)
    status = task.state
    kind, issues = _change_kind(rel_path, text)
    if not task.valid:
        issues.extend(f"{rel_path}: {issue}" for issue in task.issues)
    if status == "completed" and not task.complete:
        issues.extend(f"{rel_path}: {issue}" for issue in task.issues)
    if status == "completed" and not approved_scope:
        issues.append(
            f"{rel_path}: completion requires a current approved Spec and Plan"
        )
    if issues:
        return [TddEvidenceResult(task_id, False, tuple(issues), "unavailable", kind)]
    if status in PENDING_TASK_STATUSES:
        return [TddEvidenceResult(task_id, False, (), "pending", kind)]
    if status == "cancelled":
        return [TddEvidenceResult(task_id, False, (), "cancelled", kind)]

    from task_generation9 import has_deterministic_completion_check, missing_tdd_phases

    body = text.split("---", 2)[-1]
    missing = missing_tdd_phases(body) if kind == "behavior" else None
    if kind == "behavior" and missing is not None:
        # Generation 9: the same structured rows completion reads.
        issues.extend(
            f"{rel_path}: completed behavior Task missing explicit REFACTOR review"
            if phase == "REFACTOR"
            else f"{rel_path}: completed behavior Task missing meaningful {phase} evidence"
            for phase in missing
        )
    elif kind == "behavior":
        phase_rows = [
            (cells[headers["check"]], cells[headers["result"]])
            for headers, cells in _meaningful_evidence_rows(text)
        ]
        phase_rows.extend(qualified_peer_tdd_rows(task_id, text, path))
        for phase in ("red", "green"):
            if not any(
                re.search(
                    rf"(?<![a-z]){phase}(?![a-z])",
                    _normalized_task_cell(check),
                )
                and (
                    _normalized_task_cell(result)
                    == ("fail" if phase == "red" else "pass")
                )
                for check, result in phase_rows
            ):
                issues.append(
                    f"{rel_path}: completed behavior Task missing meaningful {phase.upper()} evidence"
                )
        review = _markdown_section(text, "Review and Completion")
        if not _has_completed_refactor_review(review):
            issues.append(
                f"{rel_path}: completed behavior Task missing explicit REFACTOR review"
            )
    else:
        observed = has_deterministic_completion_check(body)
        if observed is None:
            observed = any(
                _successful_completion_result(cells[headers["result"]])
                for headers, cells in _meaningful_evidence_rows(text)
            )
        if not observed:
            issues.append(
                f"{rel_path}: completed {kind} Task missing deterministic completion evidence"
            )

    return [
        TddEvidenceResult(
            task_id,
            not issues,
            tuple(issues),
            "complete" if not issues else "unavailable",
            kind,
        )
    ]


def task_tdd_evidence_issues(rel_path: str, text: str) -> list[str]:
    return [
        issue
        for result in evaluate_task_tdd_evidence(
            rel_path,
            text,
            path=(ROOT / rel_path) if (ROOT / rel_path).is_file() else None,
        )
        for issue in result.issues
    ]


def iter_tdd_task_files(tasks_dir: Path) -> list[Path]:
    """Enumerate Task candidates before applying the consumer's authority rule."""

    if tasks_dir.name in {"01.tasks", "tasks"}:
        candidates = tasks_dir.glob("*.md")
    else:
        candidates = tasks_dir.glob("[0-9][0-9][0-9][0-9]-*/01.tasks/*.md")
    return sorted(path for path in candidates if path.name != "README.md")


def _current_approved_plan(spec: Path) -> bool:
    """Verify the approved Plan paired with an already-bound current Spec."""

    plan = spec.with_name("plan.md")
    if plan.is_symlink() or not plan.is_file():
        return False
    parsed, errors = parse_frontmatter(plan.read_text(encoding="utf-8"), path=str(plan))
    if parsed is None or errors:
        return False
    fields = {key: value.value for key, value in parsed.fields.items()}
    spec_id = f"SPEC-{spec.parent.name[:4]}"
    return (
        fields.get("type") == "sdlc/plan"
        and fields.get("status") == "approved"
        and fields.get("artifact_id") == f"{spec_id}-PLAN-0001"
        and json.loads(fields.get("parent_ids", "null")) == [spec_id]
    )


def validate_task_tdd_evidence() -> list[str]:
    """Retain implementation-task TDD semantics after registry convergence."""

    errors: list[str] = []
    for path in iter_tdd_task_files(ROOT / "docs/03.specs"):
        if not current_execution_spec(ROOT, path.parent.parent / "spec.md")[0]:
            continue
        rel = path.relative_to(ROOT).as_posix()
        errors.extend(task_tdd_evidence_issues(rel, path.read_text(encoding="utf-8")))
    return errors


REQUIREMENT_ID = re.compile(r"\bREQ-\d{4}-(?:FR|IF|NFR)-\d{4}\b")


AUTHORITY_ID = re.compile(r"\b(?:REQ-\d{4}-(?:FR|IF|NFR)-\d{4}|ADR-\d{4}|AD-\d{4})\b")


DECLARED_REQUIREMENT = re.compile(
    r"^\s*[-*]\s+\*\*(REQ-\d{4}-(?:FR|IF|NFR)-\d{4})\b", re.MULTILINE
)


DECLARED_ARTIFACT = re.compile(r'^artifact_id:\s*"?([^"\s]+)"?\s*$', re.MULTILINE)


def _first_table(text: str, heading: str) -> list[list[str]] | None:
    """Return the body rows of the first table under an exact heading line."""

    parsed = docs_relations.table(text, heading)
    return None if parsed is None else parsed[1]


def traceability_table_findings(
    rel: str,
    text: str,
    criteria: dict[str, str],
    declared: set[str],
    owners: dict[str, set[str]] | None = None,
) -> list[str]:
    """DOC-09: each Traceability row restates a declared authority, one of the
    Spec's own criteria with its Requirement, and one of its planned checks."""

    text = generation7_view(text)
    rows = _first_table(text, "### Traceability")
    if not rows:
        return [f"{rel}: Traceability table is missing"]
    # A short row (an older Spec's cell slip) names no criterion to pair with.
    evidence = {
        row[0]: row[1] if len(row) >= 5 else None
        for row in _first_table(text, "### Planned Evidence") or []
    }
    # Older Specs' Planned Evidence has no Acceptance ID column to pair with.
    paired = bool(
        re.search(r"^\| Verification ID \| Acceptance ID \|", text, re.MULTILINE)
    )
    findings: list[str] = []
    for row in rows:
        if len(row) < 4:
            findings.append(f"{rel}: Traceability row needs four cells: {row}")
            continue
        requirement, architecture, acceptance, verification = row[:4]
        if not re.fullmatch(r"ADR-\d{4}|AD-\d{4}", architecture) or (
            architecture not in declared
        ):
            findings.append(
                f"{rel}: Traceability {architecture} is not declared by Stage 02"
            )
        for requirement_id in sorted(set(REQUIREMENT_ID.findall(requirement))):
            if (
                owners is not None
                and requirement_id in owners
                and architecture in declared
                and architecture not in owners[requirement_id]
            ):
                findings.append(
                    f"{rel}: Traceability {architecture} is not a Disposition "
                    f"owner of {requirement_id}"
                )
        if acceptance not in criteria:
            findings.append(
                f"{rel}: Traceability {acceptance} is not a criterion of this Spec"
            )
        elif not REQUIREMENT_ID.findall(requirement) or set(
            REQUIREMENT_ID.findall(requirement)
        ) != set(REQUIREMENT_ID.findall(criteria[acceptance])):
            findings.append(
                f"{rel}: Traceability {requirement} is not the Requirement of {acceptance}"
            )
        owner = evidence.get(verification, "")
        if verification not in evidence or (
            paired and owner is not None and owner != acceptance
        ):
            findings.append(
                f"{rel}: Traceability {verification} is not planned evidence "
                f"for {acceptance}"
            )
    linked = {row[2] for row in rows if len(row) >= 4}
    for criterion in sorted(set(criteria) - linked):
        findings.append(f"{rel}: Traceability has no row for {criterion}")
    return findings


def stage12_declared_identifiers(root: Path | None = None) -> set[str]:
    """Return every Requirement and Architecture ID declared by Stage 01 and 02."""

    base = ROOT if root is None else root
    declared: set[str] = set()
    for stage in ("docs/01.requirements", "docs/02.architecture"):
        stage_root = base / stage
        if not stage_root.is_dir():
            continue
        for path in sorted(stage_root.rglob("*.md")):
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue
            declared.update(declared_requirement_ids(text))
            declared.update(DECLARED_ARTIFACT.findall(text))
    return declared


def spec_traceability_findings(
    spec_path: Path,
    declared: set[str],
    *,
    root: Path | None = None,
) -> list[str]:
    """Report acceptance and authority identifiers a Spec leaves incoherent."""

    base = ROOT if root is None else root
    try:
        text = spec_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return []
    try:
        rel = spec_path.relative_to(base).as_posix()
    except ValueError:
        rel = spec_path.as_posix()

    try:
        select_contract_generation(base, spec_path)
    except ValueError as error:
        return [f"{rel}: {error}"]
    from task_generation7 import spec_criteria_rows_v7

    rows, valid = spec_criteria_rows_v7(_markdown_section(text, "Acceptance Criteria"))
    if not valid or not rows:
        return [f"{rel}: generation 7 Acceptance Criteria table is malformed"]
    findings = [
        f"{rel}: {issue}"
        for issue in scoped_acceptance_findings(text, [row[0] for row in rows])
    ]
    observed: set[str] = set()
    for identifier, _result, requirement in rows:
        if not ACCEPTANCE_ID.fullmatch(identifier) or identifier in observed:
            findings.append(f"{rel}: duplicate or invalid criterion `{identifier}`")
        observed.add(identifier)
        for reference in set(AUTHORITY_ID.findall(requirement)):
            if reference not in declared:
                findings.append(f"{rel}: {reference} is not declared by Stage 01 or 02")
        if not AUTHORITY_ID.search(requirement):
            findings.append(f"{rel}: {identifier} has no Requirement ID")
    criteria = {identifier: requirement for identifier, _result, requirement in rows}
    findings.extend(
        traceability_table_findings(
            rel, text, criteria, declared, docs_relations.disposition_owners(base)
        )
    )
    return findings


def validate_spec_traceability_coherence(packages: set[str] | None = None) -> list[str]:
    """Require each named Spec Package (None: all) to trace to current authority."""

    declared = stage12_declared_identifiers()
    findings: list[str] = []
    for spec_path in sorted((ROOT / "docs/03.specs").glob("*/spec.md")):
        if packages is not None and spec_path.parent.name not in packages:
            continue
        findings.extend(spec_traceability_findings(spec_path, declared))
        findings.extend(package_work_unit_findings(spec_path))
    return findings


def package_work_unit_findings(spec_path: Path) -> list[str]:
    """Resolve acceptance coverage through typed Plan work units to Task evidence."""
    root = spec_path.parent.parent.parent.parent
    status, spec_issues = current_execution_spec(root, spec_path)
    if spec_issues:
        return [f"{spec_path}: {issue}" for issue in spec_issues]
    if not status:
        return []
    criteria = set(
        ACCEPTANCE_ID.findall(
            _markdown_section(
                spec_path.read_text(encoding="utf-8"), "Acceptance Criteria"
            )
        )
    )
    task_paths, structure_issues = _package_structure(root, spec_path.parent)
    if structure_issues:
        return [f"{spec_path.parent}: {issue}" for issue in structure_issues]
    issued_states = {
        path: effective_task(path.read_text(encoding="utf-8"), root=root, path=path)
        for path in task_paths
    }
    errors = [
        f"{path}: {issue}"
        for path, state in issued_states.items()
        if not state.valid
        for issue in state.issues
    ]
    errors.extend(f for path in task_paths for f in forecast_findings(root, path))
    plan = spec_path.parent / "plan.md"
    try:
        select_contract_generation(root, plan)
    except ValueError as error:
        return [f"{plan}: {error}"]
    plan_text = plan.read_text(encoding="utf-8")
    from task_generation7 import PLAN_COLUMNS, section_h3, table_rows_v7

    work_section = section_h3(plan_text, "Work Breakdown", "Work Units") or ""
    work_units, valid_units = table_rows_v7(work_section, PLAN_COLUMNS)
    if not valid_units:
        return [f"{plan}: six-column Work Units table is malformed"]
    errors.extend(work_unit_dependency_findings(plan, work_units))
    covered: set[str] = set()
    bound: set[Path] = set()
    completion_candidate = current_completion_candidate(root, spec_path.parent)
    for cells in work_units:
        accepted = set(ACCEPTANCE_ID.findall(cells[1]))
        if not accepted:
            errors.append(f"{plan}: Work Unit has no exact acceptance ID")
            continue
        if not accepted.issubset(criteria):
            errors.append(
                f"{plan}: Work Unit Criteria are not exact owning Spec acceptance IDs"
            )
            continue
        task = bound_work_unit_task(root, plan, cells[4])
        if task is None:
            errors.append(
                f"{plan}: Work Unit Task cell does not bind a regular direct-parent Task"
            )
            continue
        bound.add(task.resolve())
        task_state = issued_states.get(task) or effective_task(
            task.read_text(encoding="utf-8"), root=root, path=task
        )
        if not task_state.valid:
            if task not in issued_states:
                errors.extend(f"{task}: {issue}" for issue in task_state.issues)
        elif not task_state.complete and (
            task_state.state == "completed" or completion_candidate
        ):
            errors.append(
                f"{plan}: Work Unit Task completion or required acceptance evidence is unavailable"
            )
        elif task_state.state == "cancelled" or not work_unit_coverage(
            accepted, cells, task_state, task
        ):
            errors.append(
                f"{plan}: Work Unit acceptance lacks a non-cancelled owning Task local acceptance binding"
            )
        else:
            covered.update(accepted)
    errors.extend(
        f"{path}: Task is named by no Work Unit"
        for path in task_paths
        if path.resolve() not in bound and issued_states[path].state != "cancelled"
    )
    errors.extend(
        f"{plan}: {identifier} has no executable work-unit coverage"
        for identifier in sorted(criteria - covered)
    )
    errors.extend(
        f"{plan}: {identifier} is not declared by its Spec"
        for identifier in sorted(covered - criteria)
    )
    if completion_candidate:
        errors.extend(
            f"{path}: {issue}"
            for path, state in issued_states.items()
            if state.valid
            for issue in state.issues
        )
        valid_promotion = not promotion_findings(
            plan, stage12_declared_identifiers(root=root), root=root
        )
        _, completion_issues = effective_package(
            root, spec_path.parent, promotion_valid=valid_promotion
        )
        errors.extend(f"{spec_path.parent}: {issue}" for issue in completion_issues)
    return errors


def promotion_findings(
    plan_path: Path,
    declared: set[str],
    *,
    root: Path | None = None,
) -> list[str]:
    """Report a Promotion declaration that is empty or does not resolve.

    This is the forward-looking sibling of `spec_traceability_findings`. That
    one asks whether the authority a Spec was built on exists; this one asks
    whether the authority a package left behind exists. Both resolve named
    identifiers through `stage12_declared_identifiers`, so what counts as
    current authority has one definition rather than two.
    """

    base = ROOT if root is None else root
    if (base / "docs/99.templates/registry.json").is_file():
        try:
            select_contract_generation(base, plan_path)
        except ValueError as error:
            return [f"{plan_path}: {error}"]
    from task_promotion import promotion_findings as task_promotion_findings

    return task_promotion_findings(base, plan_path.parent)


def completed_package_plans(root: Path | None = None) -> list[Path]:
    """Return completed Plans that have not yet left current Stage 03."""

    base = ROOT if root is None else root
    plans = sorted(base.glob("docs/03.specs/*/plan.md"))
    return [plan for plan in plans if current_completion_candidate(base, plan.parent)]


def validate_spec_package_promotion(packages: set[str] | None = None) -> list[str]:
    """Require each current completed package to declare a valid promotion.

    A removed package leaves the tree for Git history, so only Stage 03
    Plans are read.
    """

    plans = completed_package_plans()
    declared = stage12_declared_identifiers()
    findings: list[str] = []
    for plan in plans:
        if packages is not None and plan.parent.name not in packages:
            continue
        findings.extend(promotion_findings(plan, declared))
    return findings


def validate_stage03_package_completeness() -> list[str]:
    """Require one registered `spec.md` authority in every Spec Package."""

    registry, diagnostics = load_registry(
        DOCUMENT_CONTRACT_REGISTRY,
        repo_root=DOCUMENT_CONTRACT_REGISTRY.parents[2],
    )
    if registry is None or diagnostics:
        return [
            "Stage 03 package completeness requires a valid document contract registry"
        ]
    package_profiles = {
        profile.id: profile
        for profile in registry.profiles
        if profile.id == "sdlc:spec"
    }
    package_patterns = {
        PurePosixPath(target).parent.as_posix()
        for profile in package_profiles.values()
        for target in profile.targets
    }
    package_dirs = {
        path
        for pattern in package_patterns
        for path in ROOT.glob(pattern)
        if path.is_dir()
    }
    errors: list[str] = []
    for package_dir in sorted(package_dirs):
        package_path = package_dir.relative_to(ROOT).as_posix()
        if package_dir.is_symlink():
            errors.append(
                f"{package_path}: package must be a regular directory, not a symlink"
            )
            continue
        paths = sorted(package_dir.rglob("*"))
        if not any(path.is_file() or path.is_symlink() for path in paths):
            continue
        present: set[str] = set()
        for path in paths:
            relative_path = path.relative_to(ROOT).as_posix()
            if path.is_symlink():
                errors.append(f"{relative_path}: package members must not be symlinks")
                continue
            if not path.is_file() or path.suffix != ".md":
                continue
            parsed, document_diagnostics = parse_frontmatter(
                path.read_text(encoding="utf-8"), path=relative_path
            )
            if parsed is None or document_diagnostics:
                errors.append(
                    f"{relative_path}: package member has invalid Frontmatter"
                )
                continue
            profile, profile_diagnostics = resolve_profile(
                registry, path=relative_path, fields=parsed.fields
            )
            identity_diagnostics = check_identity(
                registry,
                {
                    "path": relative_path,
                    "fields": {
                        key: value.value for key, value in parsed.fields.items()
                    },
                },
            )
            if profile is None or profile_diagnostics or identity_diagnostics:
                errors.append(
                    f"{relative_path}: package member has invalid registered identity"
                )
                continue
            _number, owner = _profile_path_binding(profile, relative_path)
            if owner == package_path:
                present.add(profile.id)
        roots = present & package_profiles.keys()
        if roots != {"sdlc:spec"}:
            errors.append(
                f"{package_path}: Spec Package requires exactly one registered spec.md authority"
            )
    return errors


def tdd_coverage(tasks_dir: Path, *, fail_on_missing: bool) -> int:
    """Render the deterministic current Task evidence summary."""

    tasks_dir = tasks_dir.absolute()
    if (
        not tasks_dir.is_relative_to(ROOT / "docs/03.specs")
        or tasks_dir.is_symlink()
        or not tasks_dir.is_dir()
    ):
        print(f"Tasks directory is not a current Stage 03 source: {tasks_dir}")
        return 1

    print("=== Task Evidence Summary ===")
    if fail_on_missing:
        print("Mode: fail on unavailable required completion evidence")
    print()

    total = 0
    with_evidence = 0
    pending = 0
    cancelled = 0
    unavailable = 0
    for task_file in iter_tdd_task_files(tasks_dir):
        try:
            spec = task_file.parent.parent / "spec.md"
            parent_state, parent_issues = current_execution_spec(ROOT, spec)
            if parent_issues or task_file.is_symlink() or task_file.parent.is_symlink():
                raise ValueError("no regular Task source with bound Spec")
            text = task_file.read_text(encoding="utf-8")
            approved_scope = bool(parent_state) and _current_approved_plan(spec)
        except (OSError, UnicodeError, ValueError):
            results = [
                TddEvidenceResult(
                    task_file.name,
                    False,
                    (
                        f"{task_file.name}: evidence requires a regular Task source and a current approved Spec and Plan",
                    ),
                    "unavailable",
                )
            ]
        else:
            results = evaluate_task_tdd_evidence(
                task_file.name, text, path=task_file, approved_scope=approved_scope
            )
        for result in results:
            total += 1
            if result.has_evidence:
                with_evidence += 1
            elif result.disposition == "pending":
                pending += 1
            elif result.disposition == "cancelled":
                cancelled += 1
            else:
                unavailable += 1
            marker = {
                "complete": "✅",
                "pending": "⏳",
                "cancelled": "⊘",
                "unavailable": "❌",
            }[result.disposition]
            print(f"{marker} {task_file.name} {result.task_id} [{result.disposition}]")
            for issue in result.issues:
                print(issue, file=sys.stderr)

    print()
    print(f"Total in-scope Tasks: {total}")
    print(f"Completed Tasks with evidence: {with_evidence}")
    print(f"Pending Tasks: {pending}")
    print(f"Cancelled Tasks: {cancelled}")
    print(f"Unavailable Tasks: {unavailable}")
    if not total:
        print("Task Evidence: N/A (no in-scope Tasks found)")

    if fail_on_missing and unavailable:
        print(
            "ERROR: Tasks are missing required completion evidence.",
            file=sys.stderr,
        )
        return 1
    return 0
