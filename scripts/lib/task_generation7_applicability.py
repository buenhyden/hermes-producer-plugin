"""Generation-seven criterion and check applicability from approved parents."""

from __future__ import annotations

import re
from pathlib import Path

try:
    from .archive_history import revision_regular_text
    from .document_projection import _visible_markdown
    from .frontmatter_parsing import parse_frontmatter
    from .task_evidence import _section
    from .task_generation7_rows import (
        PLAN_COLUMNS,
        CriterionRow,
        EvidenceRow,
        section_h3,
        table_rows_v7,
    )
except ImportError:
    from archive_history import revision_regular_text
    from document_projection import _visible_markdown
    from frontmatter_parsing import parse_frontmatter
    from task_evidence import _section
    from task_generation7_rows import (
        PLAN_COLUMNS,
        CriterionRow,
        EvidenceRow,
        section_h3,
        table_rows_v7,
    )


def _approved_parent(
    root: Path | None, path: Path | None, revision: str | None, name: str
):
    if root is None or path is None or not path.is_relative_to(root):
        return None
    parent = path.parent.parent / f"{name}.md"
    if not parent.is_relative_to(root):
        return None
    if revision:
        source = revision_regular_text(
            root, revision, parent.relative_to(root).as_posix()
        )
    else:
        source = (
            parent.read_text(encoding="utf-8")
            if parent.is_file() and not parent.is_symlink()
            else None
        )
    parsed, errors = (
        parse_frontmatter(source, path=parent.as_posix()) if source else (None, ())
    )
    return (
        parsed
        if parsed
        and not errors
        and parsed.fields.get("status")
        and parsed.fields["status"].value == "approved"
        else None
    )


def scoped_criterion_nonapplicability(
    row: CriterionRow,
    root: Path | None,
    path: Path | None,
    revision: str | None,
) -> bool:
    rationale = row.decision.casefold()
    if not (
        row.acceptance == "not-required"
        and "spec.md" in rationale
        and row.criterion.casefold() in rationale
        and row.evidence != "none"
        and ("scope" in rationale or "applicab" in rationale)
    ):
        return False
    spec = _approved_parent(root, path, revision, "spec")
    scope = _section(_visible_markdown(spec.body), "Scope") if spec else None
    if not scope:
        return False
    clauses = re.split(r"(?<=[.;])\s+|\n", scope)
    return any(
        row.criterion in clause
        and set(re.findall(r"(?<![A-Za-z0-9-])AC-[0-9]{4}-[0-9]{2,3}(?![0-9])", clause))
        == {row.criterion}
        and re.search(
            r"not applicable|not required|scope withdrawal", clause, re.IGNORECASE
        )
        for clause in clauses
    )


def scoped_check_nonapplicability(
    old: EvidenceRow,
    successor: EvidenceRow,
    decision: CriterionRow,
    root: Path | None,
    path: Path | None,
    revision: str | None,
) -> bool:
    """A still-required AC needs approved check scope and alternate actual proof."""
    if (
        decision.acceptance != "accepted"
        or successor.required != "true"
        or "plan.md" not in decision.decision.casefold()
        or old.evidence not in decision.decision
        or successor.evidence not in decision.decision
    ):
        return False
    plan = _approved_parent(root, path, revision, "plan")
    rows, valid = table_rows_v7(
        section_h3(plan.body, "Work Breakdown", "Work Units") if plan else None,
        PLAN_COLUMNS,
    )
    if not valid:
        return False
    return any(
        row[0] == old.work_unit
        and decision.criterion in row[1].split(";")
        and any(
            old.check.casefold() in clause.casefold()
            and "not applicable" in clause.casefold()
            for clause in re.split(r"(?<=[.;])\s+|\n", row[5])
        )
        for row in rows
    )
