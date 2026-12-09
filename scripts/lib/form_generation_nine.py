"""Generation 9: the Task and Plan tables whose columns change, and a view.

Registry 9.0.0 keeps every generation-8 heading and changes only the tables in
`GENERATION9_COLUMNS`. `generation8_view` projects a generation-9 body onto
the generation-8 columns, so generation-8 readers keep working; completed
packages in `FROZEN_GENERATION8` stay in the generation-8 form.
"""

from __future__ import annotations

import re
from functools import lru_cache

try:
    from .form_generations import (
        _FENCE,
        _HEADING,
        GENERATION8,
        GENERATION9,
        _leaves,
        profile_of,
    )
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import (
        _FENCE,
        _HEADING,
        GENERATION8,
        GENERATION9,
        _leaves,
        profile_of,
    )

# Generation 9 (Registry 9.0.0) keeps every generation-8 heading and changes
# only these tables, as (generation-8 columns, generation-9 columns). Spec
# tables do not change, so a Spec body reads the same in both generations.
GENERATION9_COLUMNS = {
    ("sdlc:task", ("Verification Evidence", "Results")): (
        ("Evidence", "Criteria", "Work Unit", "Check", "Input")
        + ("Result", "Location", "Required", "Resolves"),
        ("Evidence", "Criteria", "Work Unit", "Method", "Candidate")
        + ("Tool and Config", "Command", "Exit", "Result", "Location")
        + ("Required", "Resolves"),
    ),
    ("sdlc:task", ("Acceptance Decision", "Criterion Decisions")): (
        ("Criterion", "Acceptance", "Evidence", "Decision", "Current Owner"),
        ("Criterion", "Intent", "Acceptance", "Evidence", "Decision")
        + ("Accepted By", "Current Owner", "Reassigned To"),
    ),
    ("sdlc:task", ("Handoff", "Promotion Receipt")): (
        ("Durable contract", "Promoted to", "Where"),
        ("Promotion ID", "Durable contract", "Promoted to", "Where")
        + ("Target Commit", "Consumer Updated", "Verification Result")
        + ("Accepted By", "Residual"),
    ),
    ("sdlc:plan", ("Promotion Map", "Owner and Receipt")): (
        ("Promotion ID", "Target Owner", "Acceptance", "Evidence"),
        ("Promotion ID", "Origin", "Target Owner", "Target Document")
        + ("Consumer Update", "Verification", "Receipt Task"),
    ),
}
# A generation-8 column read from a differently named generation-9 column;
# every other generation-8 column keeps its name.
_GENERATION8_SOURCE = {
    ("Verification Evidence", "Results"): {"Check": "Command", "Input": "Candidate"},
    ("Promotion Map", "Owner and Receipt"): {
        "Acceptance": "Origin",
        "Evidence": "Receipt Task",
    },
}
# Completed packages written in generation 8; they stay frozen in that form.
FROZEN_GENERATION8 = (
    "docs/03.specs/0064-workspace-master-adoption",
    "docs/03.specs/0065-v14-2-intake-trace",
    "docs/03.specs/0091-w03-handoff-consolidation",
    "docs/03.specs/0092-w03-spec-plan-task-forms",
    "docs/03.specs/0093-w03-closing-checks",
    "docs/03.specs/0094-w03-closing-report",
    "docs/03.specs/0096-w04-sdlc-policy",
)


def accepted_columns(
    section_path: tuple[str, ...], generation: str
) -> tuple[str, ...] | None:
    """A changed table's columns in one generation; None for any other table."""

    for (_, path), (old, new) in GENERATION9_COLUMNS.items():
        if path == tuple(section_path):
            return {GENERATION8: old, GENERATION9: new}.get(generation)
    return None


def _row_cells(line: str) -> list[str] | None:
    try:
        from .task_generation7_rows import _cells
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from task_generation7_rows import _cells
    return _cells(line)


def _table_header(body: str, path: tuple[str, ...]) -> tuple[str, ...] | None:
    for leaf, text in _leaves(body)[1]:
        if leaf == path:
            for line in text.splitlines():
                if line.lstrip().startswith("|"):
                    cells = _row_cells(line)
                    return tuple(cells) if cells is not None else None
    return None


def generation_of_body(profile: str, body: str) -> str | None:
    """ "9.0.0" or "8.0.0" by a generation-8 body's changed table headers.

    None when one body mixes both headers. A body with none of the changed
    tables, and every Spec, reads as 8.0.0; callers detect generation 7 with
    `profile_of` first. A generation-11 body reads through its generation-10
    projection.
    """

    try:
        from .form_generation_eleven import generation10_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation10_view

    body = generation10_view(body)
    found = set()
    for (owner, path), (old, new) in GENERATION9_COLUMNS.items():
        if owner != profile:
            continue
        header = _table_header(body, path)
        if header == old:
            found.add(GENERATION8)
        elif header == new:
            found.add(GENERATION9)
    if len(found) > 1:
        return None
    return found.pop() if found else GENERATION8


def _row(cells: list[str] | tuple[str, ...]) -> str:
    return "| " + " | ".join(cells) + " |\n"


def _project_row(path, cells: list[str], new: tuple[str, ...], old) -> list[str]:
    values = dict(zip(new, cells))
    sources = _GENERATION8_SOURCE.get(path, {})
    projected = [values[sources.get(column, column)] for column in old]
    if path == ("Verification Evidence", "Results") and values["Method"] == "review":
        # A review row's Command is "review"; its reviewer and scope live in
        # Tool and Config, which the generation-8 Check must carry so the
        # resolution map can see the independent review.
        projected[old.index("Check")] = values["Tool and Config"]
    if path == ("Promotion Map", "Owner and Receipt"):
        origin = values["Origin"].strip("`")
        projected[old.index("Acceptance")] = (
            origin if re.fullmatch(r"AC-[0-9]{4}-[0-9]+", origin) else "none"
        )
    return projected


@lru_cache(maxsize=256)
def generation8_view(body: str) -> str:
    """Project a generation-9 Task or Plan body onto its generation-8 tables.

    Headings and every other line stay byte for byte; any body that is not
    generation 9 is returned unchanged, so a reader may call this freely.
    A generation-11 body is first projected onto generation 10.
    """

    try:
        from .form_generation_eleven import generation10_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation10_view

    body = generation10_view(body)
    profile = profile_of(body)
    if profile is None or generation_of_body(profile, body) != GENERATION9:
        return body
    out: list[str] = []
    path: tuple[str, ...] = ()
    fence: str | None = None
    table: tuple | None = None
    position = 0
    for line in body.splitlines(keepends=True):
        opening = _FENCE.match(line)
        if fence or opening:
            if fence is None:
                fence = opening.group(1)
            elif (
                opening
                and opening.group(1)[0] == fence[0]
                and len(opening.group(1)) >= len(fence)
            ):
                fence = None
            out.append(line)
            continue
        heading = _HEADING.match(line.rstrip("\n"))
        if heading and len(heading.group(1)) - 2 <= len(path):
            path = path[: len(heading.group(1)) - 2] + (heading.group(2),)
            table, position = None, 0
            out.append(line)
            continue
        key = (profile, path)
        if not line.lstrip().startswith("|") or key not in GENERATION9_COLUMNS:
            table, position = None, 0
            out.append(line)
            continue
        old, new = GENERATION9_COLUMNS[key]
        cells = _row_cells(line)
        position += 1
        if position == 1:
            table = new if cells is not None and tuple(cells) == new else None
            out.append(_row(old) if table else line)
        elif table and position == 2:
            out.append(_row(["---"] * len(old)))
        elif table and cells is not None and len(cells) == len(new):
            out.append(_row(_project_row(path, cells, new, old)))
        else:
            out.append(line)
    return "".join(out)
