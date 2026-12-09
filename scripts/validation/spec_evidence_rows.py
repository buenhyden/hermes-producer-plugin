"""Read and classify Task evidence table cells for Spec readiness checks."""

from __future__ import annotations

import re
from pathlib import Path

from docs_scan import split_markdown_row
from document_projection import _markdown_section, _normalized_task_cell
from lifecycle_types import ACCEPTANCE_ID


MEANINGLESS_TASK_CELLS = {
    "",
    "-",
    "—",
    "n/a",
    "not run",
    "pending",
    "todo",
    "[action]",
}


def meaningful_task_cell(value: str) -> bool:
    stripped = value.strip().strip("`").strip().casefold()
    if stripped in MEANINGLESS_TASK_CELLS:
        return False
    return bool(re.search(r"[a-z0-9가-힣]", stripped))


def meaningful_evidence_cell(value: str) -> bool:
    normalized = _normalized_task_cell(value)
    unavailable = (
        "n/a",
        "not applicable",
        "not run",
        "pending",
        "skipped",
        "unavailable",
    )
    return meaningful_task_cell(value) and not normalized.startswith(unavailable)


def _successful_completion_result(value: str) -> bool:
    normalized = _normalized_task_cell(value)
    return meaningful_evidence_cell(value) and not normalized.startswith(
        ("fail", "error", "not applicable")
    )


def task_section_rows(
    text: str, heading: str
) -> list[tuple[dict[str, int], list[str]]]:
    lines = _markdown_section(text, heading).splitlines()
    rows: list[tuple[dict[str, int], list[str]]] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip().startswith("|"):
            index += 1
            continue
        table_lines = []
        for candidate in lines[index:]:
            if not candidate.strip().startswith("|"):
                break
            table_lines.append(candidate)
        if len(table_lines) < 2 or not all(
            set(cell) <= {"-", ":", " "} for cell in split_markdown_row(table_lines[1])
        ):
            index += max(1, len(table_lines))
            continue
        headers = [
            _normalized_task_cell(header)
            for header in split_markdown_row(table_lines[0])
        ]
        header_index = {header: position for position, header in enumerate(headers)}
        for row in table_lines[2:]:
            cells = split_markdown_row(row)
            if len(cells) >= len(headers):
                rows.append((header_index, cells))
        index += len(table_lines)
    return rows


def qualified_peer_tdd_rows(
    task_id: str, text: str, path: Path | None
) -> list[tuple[str, str]]:
    """Use only owner-accepted, Plan-bound peer observations for RED/GREEN."""

    if (
        path is None
        or path.parent.name not in {"01.tasks", "tasks"}
        or path.parent.parent.parent.name != "03.specs"
        or path.parent.parent.parent.parent.name != "docs"
    ):
        return []
    root = path.parent.parent.parent.parent.parent
    from task_generation7 import _work_units, criterion_rows_v7
    from task_generation7_contributions import qualified_tdd_pair
    from task_generation7_rows import QUALIFIED_EVIDENCE

    decisions, valid = criterion_rows_v7(text)
    work_units = _work_units(root, path, None)
    if not valid or work_units is None:
        return []
    observations: list[tuple[str, str]] = []
    for decision in decisions:
        if decision.acceptance != "accepted":
            continue
        for ref in (part.strip() for part in decision.evidence.split(";")):
            match = QUALIFIED_EVIDENCE.fullmatch(ref)
            if match is None or match.group(1) == task_id:
                continue
            pair = qualified_tdd_pair(ref, decision.criterion, root, path)
            if (
                pair is not None
                and decision.criterion in work_units.get(pair[1].work_unit, ())
                and all(
                    meaningful_evidence_cell(cell)
                    for row in pair
                    for cell in (row.check, row.input, row.location)
                )
            ):
                observations.extend((row.check, row.result) for row in pair)
    return observations


def work_unit_coverage(
    criteria: set[str],
    cells: list[str],
    task_state: object,
    task: Path,
) -> bool:
    """Bind owner acceptance and planned contributor scope."""

    from document_path_binding import bound_work_unit_acceptance

    local_acceptance = task_state.acceptance_ids
    from task_generation7 import evidence_rows_v7

    task_source = task.read_text(encoding="utf-8")
    owned = criteria & set(local_acceptance)
    if owned and not bound_work_unit_acceptance(owned, cells[5], local_acceptance):
        return False
    contributed = criteria - owned
    if not contributed:
        return bool(owned)
    from task_generation7_items import live_work_units_v7

    live_units = live_work_units_v7(task_source)
    if live_units is None or cells[0] not in live_units:
        return False
    rows, valid = evidence_rows_v7(task_source)
    return valid and all(
        any(
            row.work_unit == cells[0]
            and criterion in ACCEPTANCE_ID.findall(row.criteria)
            for row in rows
        )
        for criterion in contributed
    )


def work_unit_dependency_findings(plan: Path, rows: list[list[str]]) -> list[str]:
    """Reject a Work Unit dependency on an unknown Work Unit or a cycle.

    Rows are six-column generation-10 Work Units. Other tokens in the
    Dependencies cell, such as `none`, another Spec or a Work Unit qualified
    by another Spec, are not local Work Units.
    """
    import graphlib

    def local(cell: str) -> set[str]:
        cell = re.sub(r"SPEC-[0-9]{4}[\w-]*(?:\s+WU[0-9]+)?", " ", cell)
        return set(re.findall(r"(?<![\w-])WU[0-9]+(?![\w-])", cell))

    graph = {cells[0].strip().strip("`"): local(cells[3]) for cells in rows}
    findings = [
        f"{plan}: {unit} depends on unknown Work Unit {dependency}"
        for unit, dependencies in graph.items()
        for dependency in sorted(dependencies - graph.keys())
    ]
    try:
        graphlib.TopologicalSorter(
            {unit: deps & graph.keys() for unit, deps in graph.items()}
        ).prepare()
    except graphlib.CycleError as error:
        findings.append(
            f"{plan}: Work Unit dependencies form a cycle: {' -> '.join(error.args[1])}"
        )
    return findings
