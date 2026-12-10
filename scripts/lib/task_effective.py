"""One fail-closed reader for current Task state and acceptance evidence."""

from __future__ import annotations

import re
from pathlib import Path

try:
    from . import git_lineage
    from .archive_history import revision_regular_text
    from .document_path_binding import _package_structure
    from .document_projection import _visible_markdown
    from .form_generations import CURRENT_GENERATION
    from .frontmatter_parsing import parse_frontmatter
    from .prospective_authority import authority_changed_since_task
    from .task_cancellation import approved_cancelled_scope
    from .task_evidence import (
        STATES,
        _passed,
        _rows,
        _section,
        effective_task,
        had_retained_execution_start,
        historical_regular_blob,
    )
    from .task_proof import _approval_input_changed, _generation_for_task
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
    from archive_history import revision_regular_text
    from document_path_binding import _package_structure
    from document_projection import _visible_markdown
    from form_generations import CURRENT_GENERATION
    from frontmatter_parsing import parse_frontmatter
    from prospective_authority import authority_changed_since_task
    from task_cancellation import approved_cancelled_scope
    from task_evidence import (
        STATES,
        _passed,
        _rows,
        _section,
        effective_task,
        had_retained_execution_start,
        historical_regular_blob,  # noqa: F401
    )
    from task_proof import _approval_input_changed, _generation_for_task


def _task_input_changed_since_proof(
    root: Path,
    task: Path,
    current_text: str,
    revision: str | None = None,
    generation: str | None = None,
) -> bool:
    generation = generation or _generation_for_task(root, task, revision)
    shallow = git_lineage.run(
        ["git", "rev-parse", "--is-shallow-repository"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    if shallow.returncode or shallow.stdout.strip() != "false":
        return True
    proof_revision = _task_evidence_revision(root, task, revision)
    if proof_revision is None:
        return not _fresh_task_completion(root, task, revision, generation)
    previous = git_lineage.run(
        ["git", "show", f"{proof_revision}:{task.relative_to(root).as_posix()}"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    if previous.returncode:
        return True
    prior, prior_errors = parse_frontmatter(previous.stdout, path=task.as_posix())
    current, current_errors = parse_frontmatter(current_text, path=task.as_posix())
    if prior is None or current is None or prior_errors or current_errors:
        return True
    try:
        from .task_generation7 import input_changed_since_proof_v7
    except ImportError:
        from task_generation7 import input_changed_since_proof_v7
    return input_changed_since_proof_v7(prior.body, current.body)


def _task_evidence_revision(
    root: Path, task: Path, horizon: str | None = None
) -> str | None:
    proof = _first_task_evidence_revision(root, task, horizon)
    if proof is None:
        return proof
    try:
        from .task_rebase_v7 import rebased_proof
    except ImportError:  # direct scripts/lib import mode
        from task_rebase_v7 import rebased_proof
    return rebased_proof(root, task, proof, horizon) or proof


def _first_task_evidence_revision(
    root: Path, task: Path, horizon: str | None = None
) -> str | None:
    relative = task.relative_to(root).as_posix()
    history = git_lineage.run(
        ["git", "rev-list", horizon or "HEAD", "--", relative],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    if history.returncode:
        return None
    revisions = history.stdout.splitlines()
    for revision in reversed(revisions):
        version = git_lineage.run(
            ["git", "show", f"{revision}:{relative}"],
            cwd=root,
            text=True,
            capture_output=True,
            check=False,
        )
        if version.returncode:
            continue
        parsed, errors = parse_frontmatter(version.stdout, path=relative)
        if parsed is None or errors:
            continue
        if effective_task(
            version.stdout,
            # One reader serves both generations (ADR-0022); naming the
            # current one skips re-selecting a historical revision's contract.
            generation=CURRENT_GENERATION,
            root=root,
            path=task,
            revision=revision,
        ).complete:
            return revision
    return None


def _fresh_task_completion(
    root: Path, task: Path, horizon: str | None = None, generation: str | None = None
) -> bool:
    """Allow first completion only with complete nonterminal prior history."""

    shallow = git_lineage.run(
        ["git", "rev-parse", "--is-shallow-repository"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    if shallow.returncode or shallow.stdout.strip() != "false":
        return False
    relative = task.relative_to(root).as_posix()
    history = git_lineage.run(
        ["git", "rev-list", horizon or "HEAD", "--", relative],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    if history.returncode:
        return False
    revisions = history.stdout.splitlines()
    if not revisions:
        existing = git_lineage.run(
            ["git", "cat-file", "-e", f"{horizon or 'HEAD'}:{relative}"],
            cwd=root,
            capture_output=True,
            check=False,
        )
        return existing.returncode != 0 and task.is_file() and not task.is_symlink()
    for revision in revisions:
        source = git_lineage.run(
            ["git", "show", f"{revision}:{relative}"],
            cwd=root,
            text=True,
            capture_output=True,
            check=False,
        )
        if source.returncode:
            return False
        parsed, errors = parse_frontmatter(source.stdout, path=relative)
        if parsed is None or errors:
            return False
        status = parsed.fields.get("status")
        state = (
            status.value
            if status is not None
            else effective_task(
                source.stdout,
                generation=generation,
                root=root,
                path=task,
                revision=revision,
                shape_only=True,
            ).state
        )
        if state not in STATES or state in {"completed", "cancelled"}:
            return False
    return True


def _authority_changed_since_task(
    root: Path, authority: Path, task: Path, revision: str | None = None
) -> bool:
    task_revision = _task_evidence_revision(root, task, revision)
    if task_revision is None:
        return False
    return authority_changed_since_task(root, authority, task, task_revision, revision)


REVIEW_RISKS = ("low", "medium", "high")
_OWNERSHIP = ("Scope", "Inputs and Authority", "Ownership")
_RESULTS = ("Verification Evidence", "Results")


def _generation9_table(body: str, path: tuple[str, ...]) -> list[dict[str, str]] | None:
    try:
        from .task_generation9 import _table
    except ImportError:
        from task_generation9 import _table
    return _table(body, path)


def review_risk(bodies: list[str]) -> str:
    """The package's Review risk: its most sensitive Task's class.

    Quality Standards section 4: a Task whose Ownership table lacks exactly one
    `low`, `medium` or `high` Review risk row counts as `high`.
    """

    worst = 0
    for body in bodies:
        rows = _generation9_table(body, _OWNERSHIP) or []
        declared = [
            row.get("Required state", "").strip().strip("`").casefold()
            for row in rows
            if row.get("Input", "").strip().casefold() == "review risk"
        ]
        if len(declared) != 1 or declared[0] not in REVIEW_RISKS:
            return "high"
        worst = max(worst, REVIEW_RISKS.index(declared[0]))
    return REVIEW_RISKS[worst]


def _review_boundary_available(text: str) -> bool:
    """Validate explicit native markers under Quality Standards section 4.

    Unannotated historical rows retain their presence-only reading. Marker
    strings never authenticate identity or actual OS/tool enforcement.
    """

    markers = re.findall(
        r"\b(read_only_status|source_write|execution_surface)\s*[:=]\s*([^;]*)",
        text,
    )
    if not markers:
        return True
    if len(markers) != 3 or {key for key, _ in markers} != {
        "read_only_status",
        "source_write",
        "execution_surface",
    }:
        return False
    fields = {key: value.strip().strip("`\"'") for key, value in markers}
    return (
        fields["read_only_status"] == "enforced"
        and fields["source_write"] == "denied"
        and fields["execution_surface"]
        not in {
            "",
            "null",
            "none",
            "missing",
            "unknown",
            "unobserved",
            "unsupported",
            "failed",
            "not-applicable",
            "unavailable",
            "n/a",
        }
    )


def _affirmative_review(text: str, *, independent: bool) -> bool:
    """Read bounded review declarations, not authenticated reviewer identity."""

    qualifier = (
        "independent"
        if independent
        else r"(?:independent|non[- ](?:author|writer|implementer)|separate)"
    )
    for clause in re.split(r"[;.\n]", text):
        if re.search(
            r"\bnon[- ]independent\b|\b(?:not|no)\s+(?:an?\s+)?"
            r"(?:independent|non[- ](?:author|writer|implementer)|separate)\b|"
            r"\breview(?:er)?\s+(?:(?:was|is)\s+)?(?:not\s+performed|unavailable)\b",
            clause,
        ):
            continue
        if re.search(
            rf"\b{qualifier}\b[^;.\n]*\breview(?:er)?\b|"
            rf"\breview(?:er)?\b[^;.\n]*\b{qualifier}\b",
            clause,
        ):
            return True
    return False


def package_review_issue(bodies: list[str]) -> str | None:
    """Quality Standards 4: the review required for the declared package risk.

    Medium and high also accept a recorded solo owner review. A declaration is
    not proof of the person's identity, conduct, or approval.
    """

    try:
        from .task_generation7 import evidence_rows_v7
    except ImportError:
        from task_generation7 import evidence_rows_v7
    reviews: list[str] = []
    for body in bodies:
        rows = _generation9_table(body, _RESULTS)
        if rows is not None and rows and "Method" in rows[0]:
            reviews.extend(
                row.get("Tool and Config", "").casefold()
                for row in rows
                if row.get("Method") == "review"
                and row.get("Result") == "PASS"
                and row.get("Required") == "true"
            )
        else:
            reviews.extend(
                row.check.casefold()
                for row in evidence_rows_v7(body)[0]
                if row.result == "PASS" and "review" in row.check.casefold()
            )
    reviews = [text for text in reviews if _review_boundary_available(text)]
    risk = review_risk(bodies)
    if any(
        re.findall(r"(?:^|;)\s*solo_owner_review\s*=\s*([^;]*)", text) == ["performed"]
        for text in reviews
    ):
        return None
    if risk == "high":
        if not any(_affirmative_review(text, independent=True) for text in reviews):
            return "independent package review is unavailable"
        return None
    if risk == "medium" and not any(
        _affirmative_review(text, independent=False) for text in reviews
    ):
        return "separate package review is unavailable"
    if not reviews:
        return "package review is unavailable"
    return None


def effective_package(
    root: Path,
    package: Path,
    *,
    promotion_valid: bool,
    revision: str | None = None,
    require_materialized: bool = False,
    generation: str | None = None,
) -> tuple[bool, tuple[str, ...]]:
    """Derive package completion from issued Tasks and existing promotion evidence."""

    if generation is None:
        try:
            from .spec_plan_authority import select_contract_generation
        except ImportError:  # direct scripts/lib import mode
            from spec_plan_authority import select_contract_generation
        try:
            generation = select_contract_generation(root, package, revision)
        except ValueError as error:
            return False, (str(error),)
    task_paths, structure_issues = _package_structure(root, package, revision)
    if structure_issues:
        return False, structure_issues
    if revision:
        shallow = git_lineage.run(
            ["git", "rev-parse", "--is-shallow-repository"],
            cwd=root,
            text=True,
            capture_output=True,
            check=False,
        )
        if shallow.returncode or shallow.stdout.strip() != "false":
            return False, ("historical source history is shallow or unavailable",)

    def read(path: Path) -> str | None:
        return (
            revision_regular_text(root, revision, path.relative_to(root).as_posix())
            if revision
            else (
                path.read_text(encoding="utf-8")
                if path.is_file() and not path.is_symlink()
                else None
            )
        )

    issues: list[str] = []
    task_bodies: list[str] = []
    for name in ("spec.md", "plan.md"):
        path = package / name
        text = read(path)
        if text is None:
            return False, (f"missing {name}",)
        parsed, errors = parse_frontmatter(text, path=path.as_posix())
        if (
            parsed is None
            or errors
            or parsed.fields.get("status") is None
            or parsed.fields["status"].value not in {"approved"}
        ):
            issues.append(f"{name} has no current execution authority")
        elif require_materialized and parsed.fields["status"].value != "completed":
            issues.append(f"{name} has no completed source summary")
        if revision is None and _approval_input_changed(root, path, text):
            issues.append(f"{name} acceptance changed after Task evidence")
    tasks = []
    for path in task_paths:
        text = read(path)
        if text is None:
            issues.append(f"{path.name} is not a regular Task")
            continue
        parsed_task, parse_errors = parse_frontmatter(text, path=path.as_posix())
        if parsed_task is None or parse_errors:
            issues.append(f"{path.name} frontmatter is unavailable")
            continue
        task_bodies.append(_visible_markdown(parsed_task.body))
        task = effective_task(
            text, generation=generation, root=root, path=path, revision=revision
        )
        tasks.append(task)
        if (
            not task.valid
            or task.state not in {"completed", "cancelled"}
            or (task.state == "completed" and not task.complete)
        ):
            issues.append(f"{path.name} is unfinished or its acceptance is unavailable")
        if (
            task.state == "completed"
            and revision is None
            and _approval_input_changed(root, path, text)
        ):
            issues.append(f"{path.name} acceptance changed after its evidence")
        if task.state == "completed" and _task_input_changed_since_proof(
            root, path, text, revision, generation
        ):
            issues.append(
                f"{path.name} completion inputs changed after their first retained proof"
            )
        if task.state == "completed" and any(
            _authority_changed_since_task(root, package / name, path, revision)
            for name in ("spec.md", "plan.md")
        ):
            issues.append(f"{path.name} precedes changed Spec or Plan acceptance")
        kind_rows, _ = _rows(
            _section(_visible_markdown(text), "Inputs and Authorization"),
            ("Input", "Required state", "Source"),
            allow_other_tables=True,
        )
        if any(
            len(row) == 3
            and row[0].casefold() == "change kind"
            and row[1].casefold() == "behavior"
            for row in kind_rows
        ):
            try:
                from .task_generation7 import criterion_rows_v7, evidence_rows_v7
                from .task_generation7_contributions import qualified_tdd_pair
            except ImportError:
                from task_generation7 import criterion_rows_v7, evidence_rows_v7
                from task_generation7_contributions import qualified_tdd_pair
            try:
                from .task_generation9 import missing_tdd_phases
            except ImportError:
                from task_generation9 import missing_tdd_phases
            missing = missing_tdd_phases(text.split("---", 2)[-1])
            if missing is not None:
                issues.extend(
                    f"{path.name} lacks {phase} evidence" for phase in missing
                )
                continue
            observed, _ = evidence_rows_v7(text)
            checks = [
                [row.check, row.input, row.result, row.location] for row in observed
            ]
            decisions, _ = criterion_rows_v7(text)
            for decision in decisions:
                if decision.acceptance != "accepted":
                    continue
                for ref in decision.evidence.split(";"):
                    ref = ref.strip()
                    if "::" not in ref:
                        continue
                    pair = qualified_tdd_pair(
                        ref, decision.criterion, root, path, revision
                    )
                    if pair:
                        checks.extend(
                            [row.check, row.input, row.result, row.location]
                            for row in pair
                        )
            for phase in ("red", "green"):
                if not any(
                    len(row) == 4
                    and re.search(rf"\b{phase}\b", row[0].casefold())
                    and (row[2] == "FAIL" if phase == "red" else _passed(row[2]))
                    for row in checks
                ):
                    issues.append(f"{path.name} lacks {phase.upper()} evidence")
            if not re.search(
                r"\bREFACTOR\b",
                _section(
                    _visible_markdown(text),
                    "Review and Completion",
                    include_subsections=True,
                )
                or "",
                re.IGNORECASE,
            ):
                issues.append(f"{path.name} lacks REFACTOR review")
    try:
        from .task_generation7 import package_criterion_issues_v7
    except ImportError:
        from task_generation7 import package_criterion_issues_v7
    issues.extend(package_criterion_issues_v7(read(package / "spec.md") or "", tasks))
    if tasks and all(task.state == "cancelled" for task in tasks):
        issues.append("all issued Tasks are cancelled")
    cancelled_paths = [
        path
        for path, task in zip(task_paths, tasks)
        if task.state == "cancelled"
        or any(state == "cancelled" for _, state in task.item_states)
    ]
    if cancelled_paths and not approved_cancelled_scope(
        root, package, cancelled_paths, revision
    ):
        issues.append("cancelled Task scope disposition is unavailable")
    review_issue = package_review_issue(task_bodies)
    if review_issue:
        issues.append(review_issue)
    if not promotion_valid:
        issues.append("Promotion receipt is unavailable")
    return not issues, tuple(issues)


def parent_summary(
    root: Path,
    package: Path,
    *,
    current: tuple[str, str],
    promotion_valid: bool,
    cancellation_valid: bool = True,
) -> tuple[str | None, tuple[str, ...]]:
    """One Task-derived Spec/Plan summary for preview and read-only checks."""

    parent_states = {
        "draft",
        "in-review",
        "approved",
        "in-progress",
        "blocked",
        "completed",
        "cancelled",
        "superseded",
    }
    if any(status not in parent_states for status in current):
        return None, ("current parent status is unavailable",)
    paths, structure_issues = _package_structure(root, package)
    if structure_issues:
        return None, structure_issues
    tasks = [
        effective_task(path.read_text(encoding="utf-8"), root=root, path=path)
        for path in paths
    ]
    if any(not task.valid for task in tasks):
        return None, tuple(
            issue for task in tasks if not task.valid for issue in task.issues
        ) or ("issued Task state is unavailable",)
    states = [task.state for task in tasks]
    if any(
        status in {"completed", "cancelled", "superseded"} for status in current
    ) and not all(state in {"completed", "cancelled"} for state in states):
        return None, ("terminal parent cannot resume Task execution",)
    if "superseded" in current:
        return (
            ("superseded", ())
            if current == ("superseded", "superseded")
            else (None, ("parent supersession statuses disagree",))
        )
    if "cancelled" in current:
        if (
            current == ("cancelled", "cancelled")
            and all(state == "cancelled" for state in states)
            and cancellation_valid
            and approved_cancelled_scope(root, package, paths, require_completion=False)
        ):
            return "cancelled", ()
        return None, (
            "cancelled parent requires approved withdrawal of every issued Task",
        )
    if any(status in {"draft", "in-review"} for status in current):
        if current[0] == current[1] and all(
            state in {"draft", "ready", "cancelled"} for state in states
        ):
            return current[0], ()
        return None, ("authority phase requires its own approval transition",)
    if "blocked" in states:
        return "blocked", ()
    if "in-progress" in states or (
        "completed" in states and any(state in {"draft", "ready"} for state in states)
    ):
        return "in-progress", ()
    if "completed" in states and all(
        state in {"completed", "cancelled"} for state in states
    ):
        complete, issues = effective_package(
            root, package, promotion_valid=promotion_valid
        )
        return ("completed", ()) if complete else (None, issues)
    if all(state == "cancelled" for state in states):
        proven = cancellation_valid and approved_cancelled_scope(
            root, package, paths, require_completion=False
        )
        return (
            ("cancelled", ())
            if proven
            else (None, ("all-cancelled scope disposition is unavailable",))
        )
    if any(had_retained_execution_start(root, path) for path in paths):
        return "in-progress", ()
    if current[0] == current[1] and current[0] == "approved":
        return "approved", ()
    return None, ("Task history does not justify a parent summary",)
