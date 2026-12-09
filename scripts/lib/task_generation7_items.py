"""Per-item completion checks for generation-seven multi-item Tasks."""

from __future__ import annotations

from pathlib import Path

try:
    from .archive_history import revision_regular_text
    from .document_path_binding import _package_structure
    from .form_generations import generation7_view
    from .frontmatter_parsing import parse_frontmatter
    from .task_generation7_applicability import scoped_criterion_nonapplicability
    from .task_generation7_rows import (
        CriterionRow,
        EvidenceRow,
        criterion_rows_v7,
        evidence_rows_v7,
        section_h3,
        table_rows_v7,
        ITEM_COLUMNS,
    )
except ImportError:
    from archive_history import revision_regular_text
    from document_path_binding import _package_structure
    from form_generations import generation7_view
    from frontmatter_parsing import parse_frontmatter
    from task_generation7_applicability import scoped_criterion_nonapplicability
    from task_generation7_rows import (
        CriterionRow,
        EvidenceRow,
        criterion_rows_v7,
        evidence_rows_v7,
        section_h3,
        table_rows_v7,
        ITEM_COLUMNS,
    )


def _refs(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(";") if part.strip())


def _peer_decisions(
    root: Path | None, path: Path | None, revision: str | None
) -> list[CriterionRow] | None:
    if root is None or path is None:
        return []
    paths, issues = _package_structure(root, path.parent.parent, revision)
    if issues:
        return None
    try:
        from .task_generation7 import _work_units
    except ImportError:
        from task_generation7 import _work_units
    work_units = _work_units(root, path, revision)
    if work_units is None:
        return None
    decisions: list[CriterionRow] = []
    for peer in paths:
        if peer.name == path.name:  # peers may come from a pre-cutover `tasks/`
            continue
        source = (
            revision_regular_text(root, revision, peer.relative_to(root).as_posix())
            if revision
            else peer.read_text(encoding="utf-8")
            if peer.is_file() and not peer.is_symlink()
            else None
        )
        parsed, errors = (
            parse_frontmatter(source, path=peer.as_posix()) if source else (None, ())
        )
        if parsed is None or errors:
            return None
        status = parsed.fields.get("status")
        if status and status.value == "cancelled":
            continue
        items, valid_items = table_rows_v7(
            section_h3(parsed.body, "Work Log", "Execution Items"), ITEM_COLUMNS
        )
        if valid_items and items and all(item[3] == "cancelled" for item in items):
            continue
        withdrawn = {
            criterion
            for item in items
            if item[3] == "cancelled"
            for criterion in work_units.get(item[1], ())
        }
        rows, valid = criterion_rows_v7(parsed.body)
        body = generation7_view(parsed.body)
        if not valid and any("|" in line for line in body.splitlines()):
            # A contributor may have prose instead of an empty verdict table.
            if "## Criterion Acceptance" in body:
                section = body.split("## Criterion Acceptance", 1)[1].split("\n## ", 1)[
                    0
                ]
                if any(line.lstrip().startswith("|") for line in section.splitlines()):
                    return None
        decisions.extend(row for row in rows if row.criterion not in withdrawn)
    return decisions


def completed_item_issues_v7(
    items: list[list[str]],
    evidence: list[EvidenceRow],
    criteria: list[CriterionRow],
    work_units: dict[str, tuple[str, ...]] | None,
    resolved: dict[str, EvidenceRow],
    task_id: str,
    root: Path | None,
    path: Path | None,
    revision: str | None,
) -> tuple[str, ...]:
    completed = [item for item in items if item[3] == "completed"]
    if not completed:
        return ()
    needed = {
        criterion
        for item in completed
        for criterion in (
            work_units.get(item[1], ())
            if work_units is not None
            else {
                criterion
                for row in evidence
                if row.work_unit == item[1]
                for criterion in _refs(row.criteria)
            }
        )
    }
    peers = (
        []
        if needed.issubset({row.criterion for row in criteria})
        else _peer_decisions(root, path, revision)
    )
    if peers is None:
        return ("completed item decision owners are unavailable",)
    issues: list[str] = []
    for item in completed:
        relevant = (
            work_units.get(item[1], ())
            if work_units is not None
            else {
                criterion
                for row in evidence
                if row.work_unit == item[1]
                for criterion in _refs(row.criteria)
            }
        )
        for criterion in relevant:
            owners = [row for row in [*criteria, *peers] if row.criterion == criterion]
            if len(owners) != 1:
                issues.append(f"{item[0]} completed before {criterion} was accepted")
                continue
            owner = owners[0]
            if owner.acceptance == "not-required" and scoped_criterion_nonapplicability(
                owner, root, path, revision
            ):
                continue
            if owner.acceptance != "accepted":
                issues.append(f"{item[0]} completed before {criterion} was accepted")
                continue
            if owner in peers and not any(
                f"{task_id}::{row.evidence}" in _refs(owners[0].evidence)
                for row in evidence
                if row.work_unit == item[1]
                and row.required == "true"
                and row.result == "PASS"
                and criterion in _refs(row.criteria)
            ):
                issues.append(f"{item[0]} lacks qualified {criterion} owner proof")
            refs = [ref for ref in _refs(owner.evidence) if ref != "none"]
            if not refs:
                issues.append(f"{item[0]} accepted {criterion} without cited proof")
                continue
            try:
                from .task_generation7 import _qualified_evidence
            except ImportError:
                from task_generation7 import _qualified_evidence
            if not any(
                (
                    observed := (
                        _qualified_evidence(ref, criterion, root, path, revision)
                        if "::" in ref
                        else next(
                            (row for row in evidence if row.evidence == ref), None
                        )
                    )
                )
                and observed.required == "true"
                and criterion in _refs(observed.criteria)
                and (
                    observed.result == "PASS"
                    or ref in resolved
                    and resolved[ref].result == "PASS"
                )
                for ref in refs
            ):
                issues.append(
                    f"{item[0]} accepted {criterion} without successful proof"
                )
    return tuple(issues)


def live_work_units_v7(task_source: str) -> set[str] | None:
    """Return live contributing WUs; None means the Task shape is unavailable.

    A cancelled Item withdraws its whole WU from contribution even when another
    Item for that WU is live. Cancellation of an unrelated WU is independent.
    """
    try:
        from .task_generation7 import effective_task_v7
    except ImportError:
        from task_generation7 import effective_task_v7
    shape = effective_task_v7(task_source, shape_only=True)
    if not shape.valid:
        return None
    if shape.state == "cancelled":
        return set()
    parsed, errors = parse_frontmatter(task_source, path="<Task>")
    if parsed is None or errors:
        return None
    section = section_h3(parsed.body, "Work Log", "Execution Items")
    if section is not None:
        items, valid = table_rows_v7(section, ITEM_COLUMNS)
        if not valid:
            return None
        cancelled = {item[1] for item in items if item[3] == "cancelled"}
        return {item[1] for item in items if item[3] != "cancelled"} - cancelled
    evidence, valid = evidence_rows_v7(parsed.body)
    return {row.work_unit for row in evidence} if valid else None
