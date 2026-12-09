"""Generation-seven Task evidence reader; older Task readers remain unchanged."""

from __future__ import annotations

import json
import re
from pathlib import Path

try:
    from . import git_lineage
    from .task_evidence import (
        EffectiveTask,
        ITEM_ID,
        STATES,
        _section,
        generation8_view,
    )
    from .frontmatter_parsing import parse_frontmatter
    from .document_projection import _visible_markdown
    from .form_generations import FROZEN, frozen_changed, generation7_view, leaf_map
except ImportError:  # direct scripts/lib import mode
    import git_lineage
    from task_evidence import EffectiveTask, ITEM_ID, STATES, _section, generation8_view
    from frontmatter_parsing import parse_frontmatter
    from document_projection import _visible_markdown
    from form_generations import FROZEN, frozen_changed, generation7_view, leaf_map


try:
    from .task_generation7_rows import (
        CRITERION_ID,
        EVIDENCE_ID,
        QUALIFIED_EVIDENCE,
        WORK_UNIT,
        RESULTS,
        ITEM_COLUMNS,
        PLAN_COLUMNS,
        EvidenceRow,
        CriterionRow,
        section_h3,
        table_rows_v7,
        spec_criteria_rows_v7,
        evidence_rows_v7,
        criterion_rows_v7,
        promotion_rows_v7 as _promotion_rows_v7,
    )
    from .task_generation7_applicability import (
        scoped_criterion_nonapplicability,
        scoped_check_nonapplicability,
    )
    from .task_generation7_items import completed_item_issues_v7
    from .task_generation7_locations import location_links_valid_v7
except ImportError:
    from task_generation7_rows import (
        CRITERION_ID,
        EVIDENCE_ID,
        QUALIFIED_EVIDENCE,
        WORK_UNIT,
        RESULTS,
        ITEM_COLUMNS,
        PLAN_COLUMNS,
        EvidenceRow,
        CriterionRow,
        section_h3,
        table_rows_v7,
        spec_criteria_rows_v7,
        evidence_rows_v7,
        criterion_rows_v7,
        promotion_rows_v7 as _promotion_rows_v7,
    )
    from task_generation7_applicability import (
        scoped_criterion_nonapplicability,
        scoped_check_nonapplicability,
    )
    from task_generation7_items import completed_item_issues_v7
    from task_generation7_locations import location_links_valid_v7


def promotion_rows_v7(task_source: str) -> tuple[list[tuple[str, str, str]], bool]:
    return _promotion_rows_v7(task_source)


def acceptance_identity_v7(body: str) -> tuple[tuple[str, str], ...] | None:
    rows, valid = criterion_rows_v7(body)
    section = _section(_visible_markdown(body), "Criterion Acceptance")
    if (
        not valid
        and section is not None
        and any(line.strip().startswith("|") for line in section.splitlines())
    ):
        return None
    return tuple((row.criterion, row.current_owner) for row in rows)


def accepted_criterion_v7(text: str, criterion: str) -> bool:
    parsed, errors = parse_frontmatter(text, path="<Task>")
    if parsed is None or errors:
        return False
    rows, valid = criterion_rows_v7(parsed.body)
    return valid and any(
        row.criterion == criterion and row.acceptance == "accepted" for row in rows
    )


def package_criterion_issues_v7(
    spec_source: str, tasks: list[EffectiveTask]
) -> tuple[str, ...]:
    spec, errors = parse_frontmatter(spec_source, path="spec.md")
    if spec is None or errors:
        return ("Spec Acceptance Criteria are unavailable",)
    rows, valid = spec_criteria_rows_v7(
        _section(_visible_markdown(spec.body), "Acceptance Criteria")
    )
    if (
        not valid
        or not rows
        or any(CRITERION_ID.fullmatch(row[0]) is None for row in rows)
    ):
        return ("Spec Acceptance Criteria are malformed",)
    required = {row[0] for row in rows}
    if len(required) != len(rows):
        return ("Spec Acceptance Criteria contain duplicate IDs",)
    decisions: dict[str, list[tuple[EffectiveTask, str]]] = {}
    for task in tasks:
        cancelled_items = {
            item for item, state in task.item_states if state == "cancelled"
        }
        withdrawn = {
            criterion
            for item, criteria in task.item_acceptance
            if item in cancelled_items
            for criterion in criteria
        }
        for (
            criterion,
            acceptance,
            _evidence,
            _decision,
            _owner,
        ) in task.criterion_decisions:
            # effective_package separately validates the cancellation receipt
            # against the approved parent before accepting reassignment.
            if (
                task.state == "cancelled"
                or criterion in withdrawn
                or criterion in task.reassigned
            ):
                continue
            decisions.setdefault(criterion, []).append((task, acceptance))
    issues = [
        f"{criterion} needs exactly one current decision owner"
        for criterion in required
        if len(decisions.get(criterion, ())) != 1
    ]
    issues.extend(
        f"{criterion} is outside the Spec" for criterion in decisions.keys() - required
    )
    issues.extend(
        f"{criterion} is not-required without a reassigned owner"
        for task in tasks
        for criterion in task.unowned_not_required
    )
    issues.extend(
        f"{criterion} decision owner is cancelled or incomplete"
        for criterion, owners in decisions.items()
        if len(owners) == 1
        for task, acceptance in owners
        if task.state != "completed"
        or not task.complete
        or acceptance not in {"accepted", "not-required"}
    )
    return tuple(issues)


def input_changed_since_proof_v7(old_body: str, new_body: str) -> bool:
    """A completed Task's authority, decisions and observed rows cannot change."""
    moved = frozen_changed(old_body, new_body, "sdlc:task", FROZEN["task"])
    if moved:
        return True
    try:
        from .task_generation9 import generation9_cells
    except ImportError:
        from task_generation9 import generation9_cells
    if generation9_cells(old_body) != generation9_cells(new_body):
        return True
    old_visible = _visible_markdown(generation7_view(generation8_view(old_body)))
    new_visible = _visible_markdown(generation7_view(generation8_view(new_body)))
    # Compare each heading's own text, so a form migration that only moves
    # sections between generations is not a change (FORM_MIGRATION).
    frozen = ("Overview", "Inputs and Authorization", "Work Log")
    old_leaves, new_leaves = (
        [(k, v) for k, v in leaf_map(body) if k[0] in frozen]
        for body in (old_visible, new_visible)
    )
    if moved is None and old_leaves != new_leaves:
        return True
    old_decisions, old_valid = criterion_rows_v7(old_visible)
    new_decisions, new_valid = criterion_rows_v7(new_visible)
    if old_valid != new_valid or old_decisions != new_decisions:
        return True
    old_evidence, old_valid = evidence_rows_v7(old_visible)
    new_evidence, new_valid = evidence_rows_v7(new_visible)
    if not old_valid or not new_valid:
        return True
    return old_evidence != new_evidence


def _refs(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(";") if part.strip())


def _history_preserved(
    root: Path | None,
    path: Path | None,
    revision: str | None,
    rows: list[EvidenceRow],
) -> bool:
    """Existing committed G7 observations remain exact ordered rows."""
    if root is None or path is None or not path.is_relative_to(root):
        return False
    try:
        from .task_resolution import _git, invocation_history_reader
    except ImportError:
        from task_resolution import _git, invocation_history_reader
    relative = path.relative_to(root).as_posix()
    horizon = revision or "HEAD"
    entry = _git(root, "ls-tree", "-z", horizon, "--", relative)
    if entry is None:
        return False
    if not entry:
        return revision is None  # A new Task can record RED and GREEN in one execution.
    history = invocation_history_reader()(root, path, revision)
    if history is None:
        return False
    retained, _first_seen = history
    if [row.as_tuple() for row in rows[: len(retained)]] != retained:
        return False
    try:
        from .task_generation9 import generation9_history_preserved
    except ImportError:
        from task_generation9 import generation9_history_preserved
    return generation9_history_preserved(root, path, revision)


def _resolution_map(
    rows: list[EvidenceRow],
    criteria: list[CriterionRow],
    review: str,
    root: Path | None = None,
    path: Path | None = None,
    revision: str | None = None,
) -> tuple[dict[str, EvidenceRow], list[str]]:
    """Bind a later observation to an original result and explicit semantic review."""
    issues: list[str] = []
    by_id = {row.evidence: row for row in rows}
    resolved: dict[str, EvidenceRow] = {}
    mis_scoped: list[tuple[str, str]] = []
    for index, row in enumerate(rows):
        if row.resolves == "none":
            continue
        refs = _refs(row.resolves)
        if not refs or len(refs) != len(set(refs)):
            issues.append(f"{row.evidence} has invalid Resolves references")
        for old_id in refs:
            old = by_id.get(old_id)
            if (
                old is None
                or old not in rows[:index]
                or old.result not in {"FAIL", "ERROR", "NOT_RUN", "CANCELLED"}
            ):
                issues.append(
                    f"{row.evidence} does not resolve an earlier failed observation {old_id}"
                )
                continue
            if (
                set(_refs(old.criteria)) != set(_refs(row.criteria))
                or old.work_unit != row.work_unit
            ):
                # A committed claim cannot be rewritten; it blocks only when no
                # same-scope reviewed resolution of that failure exists.
                mis_scoped.append((row.evidence, old_id))
                continue
            # A changed command or candidate may be valid; a human review must
            # explain the exact mapping rather than treating an ID as proof.
            decision = " ".join(
                item.decision
                for item in criteria
                if item.criterion in _refs(row.criteria)
            )
            explained = (
                old_id in decision
                and row.evidence in decision
                and len(decision.split()) > 2
            ) or (
                old_id in review and row.evidence in review and len(review.split()) > 6
            )
            review_observed = any(
                candidate.result == "PASS"
                and candidate.work_unit == row.work_unit
                and set(_refs(candidate.criteria)) == set(_refs(row.criteria))
                and "independent" in candidate.check.casefold()
                and "review" in candidate.check.casefold()
                and candidate.location.casefold() not in {"none", "n/a"}
                for candidate in rows[index + 1 :]
            )
            independently_reviewed = (
                review_observed
                and all(
                    token in review.casefold() for token in ("independent", "review")
                )
                and old_id in review
                and row.evidence in review
            )
            if not (explained and independently_reviewed):
                issues.append(
                    f"{row.evidence} lacks independent semantic review of {old_id}"
                )
                continue
            if row.result == "PASS":
                resolved[old_id] = row
            elif row.result == "NOT_APPLICABLE":
                decisions = [
                    item for item in criteria if item.criterion in _refs(row.criteria)
                ]
                whole_scope = decisions and all(
                    scoped_criterion_nonapplicability(item, root, path, revision)
                    for item in decisions
                )
                check_scope = (
                    decisions
                    and all(
                        scoped_check_nonapplicability(
                            old, row, item, root, path, revision
                        )
                        for item in decisions
                    )
                    and any(
                        candidate.required == "true"
                        and candidate.result == "PASS"
                        and candidate.work_unit == row.work_unit
                        and set(_refs(candidate.criteria)) == set(_refs(row.criteria))
                        and not (
                            "independent" in candidate.check.casefold()
                            and "review" in candidate.check.casefold()
                        )
                        for candidate in rows[index + 1 :]
                    )
                )
                if whole_scope or check_scope:
                    resolved[old_id] = row
                else:
                    issues.append(f"{row.evidence} lacks scoped applicability proof")
            else:
                issues.append(f"{row.evidence} has no successful resolution result")
    issues.extend(
        f"{evidence} changes the resolved criterion or Work Unit"
        for evidence, old_id in mis_scoped
        if old_id not in resolved
    )
    return resolved, issues


def _scoped_nonapplicability(
    row: CriterionRow,
    root: Path | None,
    path: Path | None,
    revision: str | None,
) -> bool:
    return scoped_criterion_nonapplicability(row, root, path, revision)


def _work_units(
    root: Path | None, path: Path | None, revision: str | None
) -> dict[str, tuple[str, ...]] | None:
    if root is None or path is None:
        return None
    plan = path.parent.parent / "plan.md"
    if not plan.is_relative_to(root):
        return None
    if revision is None:
        if not plan.is_file() or plan.is_symlink():
            return None
        text = plan.read_text(encoding="utf-8")
    else:
        try:
            from .archive_history import revision_regular_text
        except ImportError:
            from archive_history import revision_regular_text
        text = revision_regular_text(root, revision, plan.relative_to(root).as_posix())
    parsed, errors = (
        parse_frontmatter(text, path=plan.as_posix()) if text else (None, ())
    )
    if parsed is None or errors:
        return None
    rows, valid = table_rows_v7(
        section_h3(parsed.body, "Work Breakdown", "Work Units"), PLAN_COLUMNS
    )
    if not valid or not rows or len({row[0] for row in rows}) != len(rows):
        return None
    return {row[0]: _refs(row[1]) for row in rows}


def _qualified_evidence(
    ref: str,
    criterion: str,
    root: Path | None,
    path: Path | None,
    revision: str | None,
) -> EvidenceRow | None:
    if root is not None:
        ref = git_lineage.current_id(root, ref)
    match = QUALIFIED_EVIDENCE.fullmatch(ref)
    if match is None or root is None or path is None or not path.is_relative_to(root):
        return None
    package = path.parent.parent
    package_number = package.name[:4]
    if match.group(1)[:9] != f"SPEC-{package_number}":
        return None
    try:
        from .document_path_binding import _package_structure
        from .archive_history import revision_regular_text
        from .task_generation7_items import live_work_units_v7
    except ImportError:
        from document_path_binding import _package_structure
        from archive_history import revision_regular_text
        from task_generation7_items import live_work_units_v7
    paths, issues = _package_structure(root, package, revision)
    if issues:
        return None
    matches: list[EvidenceRow] = []
    for peer in paths:
        source = (
            revision_regular_text(root, revision, peer.relative_to(root).as_posix())
            if revision
            else (
                peer.read_text(encoding="utf-8")
                if peer.is_file() and not peer.is_symlink()
                else None
            )
        )
        parsed, errors = (
            parse_frontmatter(source, path=peer.as_posix()) if source else (None, ())
        )
        if (
            parsed is None
            or errors
            or parsed.fields.get("artifact_id") is None
            or parsed.fields["artifact_id"].value != match.group(1)
        ):
            continue
        live_units = live_work_units_v7(source)
        if live_units is None:
            return None
        rows, valid = evidence_rows_v7(parsed.body)
        if not valid:
            return None
        matches.extend(
            row
            for row in rows
            if row.evidence == match.group(2)
            and criterion in _refs(row.criteria)
            and row.work_unit in live_units
        )
    return matches[0] if len(matches) == 1 else None


def effective_task_v7(
    text: str,
    *,
    root: Path | None = None,
    path: Path | None = None,
    revision: str | None = None,
    shape_only: bool = False,
) -> EffectiveTask:
    parsed, errors = parse_frontmatter(text, path=path.as_posix() if path else "<Task>")
    if parsed is None or errors:
        return EffectiveTask("unavailable", False, False, ("invalid Task frontmatter",))
    body = _visible_markdown(generation7_view(generation8_view(parsed.body)))
    fields = {name: field.value for name, field in parsed.fields.items()}
    issues: list[str] = []
    for name in (
        "Work Log",
        "Evidence",
        "Criterion Acceptance",
        "Review and Completion",
    ):
        if len(re.findall(rf"(?m)^## {re.escape(name)}\s*$", body)) != 1:
            issues.append(f"missing or duplicate {name} section")
    item_section = section_h3(body, "Work Log", "Execution Items")
    if item_section is None:
        items: list[list[str]] = []
        state = fields.get("status", "")
        if state not in STATES:
            issues.append("single Task requires a valid frontmatter status")
    else:
        items, items_valid = table_rows_v7(item_section, ITEM_COLUMNS)
        if "status" in fields:
            issues.append("Execution Items forbid frontmatter status")
        if not items_valid or len(items) < 2:
            issues.append("Execution Items require at least two valid rows")
        if len({row[0] for row in items}) != len(items):
            issues.append("duplicate Execution Item ID")
        if any(not ITEM_ID.fullmatch(row[0]) or row[3] not in STATES for row in items):
            issues.append("invalid Execution Item ID or status")
        if any(
            row[3] == "blocked" and row[4].casefold() in {"none", "n/a", "not blocked"}
            for row in items
        ):
            issues.append("blocked Execution Item needs a cause and resume condition")
        states = [row[3] for row in items]
        state = next(
            (
                candidate
                for candidate in ("blocked", "in-progress", "draft", "ready")
                if candidate in states
            ),
            None,
        )
        if state is None:
            state = (
                "cancelled"
                if states and all(value == "cancelled" for value in states)
                else "completed"
                if states
                and all(value in {"completed", "cancelled"} for value in states)
                else "unavailable"
            )
    evidence, evidence_valid = evidence_rows_v7(body)
    if not evidence_valid:
        issues.append("Evidence table is malformed")
    criteria, criteria_valid = criterion_rows_v7(body)
    criterion_section = _section(body, "Criterion Acceptance")
    if (
        not criteria_valid
        and criterion_section is not None
        and any(line.strip().startswith("|") for line in criterion_section.splitlines())
    ):
        issues.append("Criterion Acceptance table is malformed")
    if not criteria_valid:
        criteria = []
    work_units = _work_units(root, path, revision)
    if root is not None and path is not None and work_units is None:
        issues.append("Plan Work Breakdown is unavailable")
    by_id: dict[str, EvidenceRow] = {}
    for row in evidence:
        if not EVIDENCE_ID.fullmatch(row.evidence) or row.evidence in by_id:
            issues.append(f"duplicate or invalid Evidence ID {row.evidence}")
        by_id[row.evidence] = row
        refs = _refs(row.criteria)
        if not refs or any(CRITERION_ID.fullmatch(ref) is None for ref in refs):
            issues.append(f"{row.evidence} has invalid Criteria")
        if not WORK_UNIT.fullmatch(row.work_unit) or (
            work_units is not None
            and (
                row.work_unit not in work_units
                or not set(refs).issubset(work_units[row.work_unit])
            )
        ):
            issues.append(f"{row.evidence} has invalid Work Unit binding")
        if row.result not in RESULTS or row.required not in {"true", "false"}:
            issues.append(f"{row.evidence} has invalid Result or Required")
        if row.resolves != "none" and not all(
            EVIDENCE_ID.fullmatch(ref) for ref in _refs(row.resolves)
        ):
            issues.append(f"{row.evidence} has invalid Resolves ID")
        if row.result == "PASS" and row.location.casefold() in {
            "none",
            "n/a",
            "not available",
        }:
            issues.append(f"{row.evidence} PASS has no accessible Location")
        if not location_links_valid_v7(row.location, root, path, revision, parsed.body):
            issues.append(f"{row.evidence} Location link is unavailable")
    if not evidence and state == "completed":
        issues.append("completed Task has no Evidence")
    criterion_ids: list[str] = []
    for row in criteria:
        criterion_ids.append(row.criterion)
        if CRITERION_ID.fullmatch(row.criterion) is None or row.acceptance not in {
            "pending",
            "accepted",
            "rejected",
            "not-required",
        }:
            issues.append(f"invalid Criterion Acceptance {row.criterion}")
        if work_units is not None and not any(
            row.criterion in refs for refs in work_units.values()
        ):
            issues.append(f"Criterion Acceptance {row.criterion} is outside Plan")
        if not row.decision or not row.current_owner:
            issues.append(f"{row.criterion} lacks decision or owner")
        for ref in _refs(row.evidence):
            if ref == "none":
                continue
            local = ref.split("::")[-1]
            if (
                not EVIDENCE_ID.fullmatch(local)
                or ("::" not in ref and local not in by_id)
                or ("::" in ref and QUALIFIED_EVIDENCE.fullmatch(ref) is None)
            ):
                issues.append(f"{row.criterion} references invalid Evidence {ref}")
    if len(criterion_ids) != len(set(criterion_ids)):
        issues.append("duplicate Criterion Acceptance owner")
    item_acceptance = (
        tuple((row[0], tuple(work_units.get(row[1], ()))) for row in items)
        if work_units is not None
        else ()
    )
    if (
        any(row[1] not in work_units for row in items)
        if work_units is not None
        else False
    ):
        issues.append("Execution Item references missing Work Unit")
    decisions = tuple(
        (
            row.criterion,
            row.acceptance,
            _refs(row.evidence),
            row.decision,
            row.current_owner,
        )
        for row in criteria
    )
    item_issues: list[str] = []
    if not shape_only and any(row[3] == "completed" for row in items):
        resolved_items, _ = _resolution_map(
            evidence,
            criteria,
            _section(body, "Review and Completion") or "",
            root,
            path,
            revision,
        )
        for item in items:
            if item[3] != "completed":
                continue
            required = [
                row
                for row in evidence
                if row.work_unit == item[1] and row.required == "true"
            ]
            if not required or any(
                row.result != "PASS"
                and row.evidence not in resolved_items
                and not (
                    row.result == "NOT_APPLICABLE" and row in resolved_items.values()
                )
                for row in required
            ):
                item_issues.append(
                    f"{item[0]} completed without required successful Evidence"
                )
        item_issues.extend(
            completed_item_issues_v7(
                items,
                evidence,
                criteria,
                work_units,
                resolved_items,
                fields.get("artifact_id", ""),
                root,
                path,
                revision,
            )
        )
        if (
            root is not None
            and path is not None
            and not _history_preserved(root, path, revision, evidence)
        ):
            item_issues.append(
                "completed Execution Item changed retained Evidence history"
            )
    cancelled = [row for row in items if row[3] == "cancelled"]
    if cancelled or state == "cancelled":
        try:
            receipt = json.loads(fields.get("cancellation", ""))
        except (TypeError, ValueError):
            receipt = None
        if (
            not isinstance(receipt, dict)
            or set(receipt) != {"reason", "authorization_ref", "criteria_disposition"}
            or any(
                not isinstance(value, str) or not value.strip()
                for value in receipt.values()
            )
        ):
            issues.append("cancelled Task or Item lacks cancellation receipt")
        else:
            affected = {
                criterion
                for item, refs in item_acceptance
                if item in {row[0] for row in cancelled}
                for criterion in refs
            }
            if not cancelled:
                affected = set(criterion_ids)
            if any(
                criterion not in receipt["criteria_disposition"]
                for criterion in affected
            ):
                issues.append("cancellation receipt misses affected Criteria")
    if issues or item_issues:
        return EffectiveTask(
            "unavailable" if issues else state,
            False,
            False,
            tuple([*issues, *item_issues]),
            tuple(row[0] for row in items),
            tuple(criterion_ids),
            tuple((row[0], row[3]) for row in items),
            item_acceptance,
            decisions,
        )
    completion: list[str] = []
    if state == "completed" and not shape_only:
        if (
            root is not None
            and path is not None
            and not _history_preserved(root, path, revision, evidence)
        ):
            completion.append(
                "retained Evidence observations changed or history unavailable"
            )
        review = _section(body, "Review and Completion") or ""
        resolved, resolution_issues = _resolution_map(
            evidence, criteria, review, root, path, revision
        )
        completion.extend(resolution_issues)
        if any(
            row.acceptance != "accepted"
            and not _scoped_nonapplicability(row, root, path, revision)
            for row in criteria
        ):
            completion.append("Criterion Acceptance is unresolved")
        for row in evidence:
            scoped = any(
                _scoped_nonapplicability(item, root, path, revision)
                and item.criterion in _refs(row.criteria)
                and row.evidence in _refs(item.evidence)
                for item in criteria
            )
            if (
                row.required == "true"
                and row.result != "PASS"
                and row.evidence not in resolved
                and not (
                    row.result == "NOT_APPLICABLE"
                    and (scoped or row in resolved.values())
                )
            ):
                completion.append(f"required Evidence {row.evidence} is unresolved")
        for decision in criteria:
            if decision.acceptance != "accepted":
                continue
            evidence_ids = [ref for ref in _refs(decision.evidence) if ref != "none"]

            def observed(ref: str) -> EvidenceRow | None:
                return (
                    _qualified_evidence(ref, decision.criterion, root, path, revision)
                    if "::" in ref
                    else by_id.get(ref)
                )

            observed_rows = [observed(ref) for ref in evidence_ids]
            successful = [
                bool(
                    row
                    and decision.criterion in _refs(row.criteria)
                    and (
                        row.result == "PASS"
                        or (ref in resolved and resolved[ref].result == "PASS")
                    )
                )
                for ref, row in zip(evidence_ids, observed_rows)
            ]
            if (
                not evidence_ids
                or not all(successful)
                or not any(
                    row is not None and row.required == "true" and passed
                    for row, passed in zip(observed_rows, successful)
                )
            ):
                completion.append(
                    f"{decision.criterion} acceptance lacks successful Evidence"
                )
    return EffectiveTask(
        state,
        True,
        state == "completed" and not completion and not shape_only,
        tuple(completion),
        tuple(row[0] for row in items),
        tuple(criterion_ids),
        tuple((row[0], row[3]) for row in items),
        item_acceptance,
        decisions,
    )
