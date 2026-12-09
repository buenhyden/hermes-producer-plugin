"""Exact generation-seven Task tables and row types."""

from __future__ import annotations

import re
from dataclasses import astuple, dataclass

try:
    from .task_evidence import _section
    from .frontmatter_parsing import parse_frontmatter
    from .document_projection import _visible_markdown
except ImportError:
    from task_evidence import _section
    from frontmatter_parsing import parse_frontmatter
    from document_projection import _visible_markdown
try:
    from .form_generation_nine import generation8_view
    from .form_generations import generation7_view
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generation_nine import generation8_view
    from form_generations import generation7_view


EVIDENCE_ID = re.compile(r"EVD-[0-9]{4}\Z")
CRITERION_ID = re.compile(r"AC-(?:[0-9]{4}-[0-9]{2,3}|[0-9]{4})\Z")
QUALIFIED_EVIDENCE = re.compile(r"(SPEC-[0-9]{4}-TSK-[0-9]{4})::(EVD-[0-9]{4})\Z")
WORK_UNIT = re.compile(r"WU[0-9]+\Z")
RESULTS = frozenset({"PASS", "FAIL", "ERROR", "NOT_RUN", "CANCELLED", "NOT_APPLICABLE"})
EVIDENCE_COLUMNS = (
    "Evidence",
    "Criteria",
    "Work Unit",
    "Check",
    "Input",
    "Result",
    "Location",
    "Required",
    "Resolves",
)
CRITERION_COLUMNS = ("Criterion", "Acceptance", "Evidence", "Decision", "Current Owner")
ITEM_COLUMNS = ("Item", "Work Unit", "Owner", "Status", "Blocker")
PROMOTION_COLUMNS = ("Durable contract", "Promoted to", "Where")
PLAN_COLUMNS = ("Work Unit", "Criteria", "Work", "Dependencies", "Task", "Verification")


@dataclass(frozen=True)
class EvidenceRow:
    evidence: str
    criteria: str
    work_unit: str
    check: str
    input: str
    result: str
    location: str
    required: str
    resolves: str

    def as_tuple(self) -> tuple[str, ...]:
        return astuple(self)


@dataclass(frozen=True)
class CriterionRow:
    criterion: str
    acceptance: str
    evidence: str
    decision: str
    current_owner: str


def section_h3(body: str, parent: str, child: str) -> str | None:
    """Read one exact H3 under one exact H2, never a same-named sibling."""
    visible = _visible_markdown(generation7_view(generation8_view(body)))
    if len(re.findall(rf"(?m)^## {re.escape(parent)}\s*$", visible)) != 1:
        return None
    section = _section(visible, parent)
    if (
        section is None
        or len(re.findall(rf"(?m)^### {re.escape(child)}\s*$", section)) != 1
    ):
        return None
    match = re.search(
        rf"(?ms)^### {re.escape(child)}\s*\n(.*?)(?=^#{{2,3}} |\Z)", section
    )
    return match.group(1) if match else None


def _cells(line: str) -> list[str] | None:
    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return None
    values: list[str] = []
    start = 1
    for index, character in enumerate(stripped[1:], start=1):
        if character != "|":
            continue
        slash_count = 0
        cursor = index - 1
        while cursor >= start and stripped[cursor] == "\\":
            slash_count += 1
            cursor -= 1
        if slash_count % 2:
            continue
        values.append(stripped[start:index].strip())
        start = index + 1
    return values if start == len(stripped) else None


def table_rows_v7(
    section: str | None, columns: tuple[str, ...]
) -> tuple[list[list[str]], bool]:
    if section is None:
        return [], False
    runs: list[list[str]] = []
    current: list[str] = []
    for line in section.splitlines():
        if line.strip().startswith("|"):
            current.append(line)
        elif current:
            runs.append(current)
            current = []
    if current:
        runs.append(current)
    if len(runs) != 1 or len(runs[0]) < 2:
        return [], False
    parsed = [_cells(line) for line in runs[0]]
    if any(row is None or len(row) != len(columns) for row in parsed):
        return [], False
    assert all(row is not None for row in parsed)
    if tuple(parsed[0]) != columns or not all(
        re.fullmatch(r":?-{3,}:?", cell) for cell in parsed[1]
    ):
        return [], False
    rows = parsed[2:]
    return rows, all(all(cell for cell in row) for row in rows)


def spec_criteria_rows_v7(section: str | None) -> tuple[list[list[str]], bool]:
    """Read the Spec criteria table; the form's Planned Evidence table follows it."""
    if section is not None:
        section = section.split("\n### Planned Evidence", 1)[0]
    return table_rows_v7(section, ("ID", "Observable result", "Requirement ID"))


def evidence_rows_v7(body: str) -> tuple[list[EvidenceRow], bool]:
    section = _section(_visible_markdown(body), "Evidence")
    if section is not None and not any(
        line.strip().startswith("|") for line in section.splitlines()
    ):
        return [], True
    rows, valid = table_rows_v7(section, EVIDENCE_COLUMNS)
    return [EvidenceRow(*row) for row in rows], valid


def criterion_rows_v7(body: str) -> tuple[list[CriterionRow], bool]:
    rows, valid = table_rows_v7(
        _section(_visible_markdown(body), "Criterion Acceptance"), CRITERION_COLUMNS
    )
    return [CriterionRow(*row) for row in rows], valid


def promotion_rows_v7(task_source: str) -> tuple[list[tuple[str, str, str]], bool]:
    parsed, errors = parse_frontmatter(task_source, path="<Task>")
    if parsed is None or errors:
        return [], False
    rows, valid = table_rows_v7(
        section_h3(parsed.body, "Review and Completion", "Promotion"), PROMOTION_COLUMNS
    )
    return [tuple(row) for row in rows], valid
