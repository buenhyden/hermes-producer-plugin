"""Read governed Task state, items and named execution evidence."""

from __future__ import annotations

import re

from dataclasses import dataclass
from pathlib import Path

try:
    from .form_generation_nine import generation8_view
    from .form_generations import generation7_view
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generation_nine import generation8_view
    from form_generations import generation7_view
try:
    from .task_resolution import historical_regular_blob  # noqa: F401
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from task_resolution import historical_regular_blob  # noqa: F401


STATES = frozenset(
    {"draft", "ready", "in-progress", "blocked", "completed", "cancelled"}
)
ITEM_ID = re.compile(r"ITEM-[0-9]{4}\Z")


@dataclass(frozen=True)
class EffectiveTask:
    state: str
    valid: bool
    complete: bool
    issues: tuple[str, ...]
    item_ids: tuple[str, ...] = ()
    acceptance_ids: tuple[str, ...] = ()
    item_states: tuple[tuple[str, str], ...] = ()
    item_acceptance: tuple[tuple[str, tuple[str, ...]], ...] = ()
    criterion_decisions: tuple[tuple[str, str, tuple[str, ...], str, str], ...] = ()
    # Generation 9 only: criteria this Task reassigned away, and not-required
    # decisions that name no new owner.
    reassigned: tuple[str, ...] = ()
    unowned_not_required: tuple[str, ...] = ()


def _section(
    body: str, heading: str, *, include_subsections: bool = True
) -> str | None:
    body = generation7_view(generation8_view(body))
    ending = r"^## " if include_subsections else r"^#{2,} "
    match = re.search(rf"(?ms)^## {re.escape(heading)}\s*\n(.*?)(?={ending}|\Z)", body)
    return match.group(1) if match else None


def _rows(
    section: str | None, columns: tuple[str, ...], *, allow_other_tables: bool = False
) -> tuple[list[list[str]], bool]:
    if section is None:
        return [], False
    runs: list[list[str]] = []
    lines: list[str] = []
    for line in section.splitlines():
        if line.strip().startswith("|"):
            lines.append(line.strip())
        elif lines:
            runs.append(lines)
            lines = []
    if lines:
        runs.append(lines)
    cells = lambda line: [cell.strip() for cell in line.strip().strip("|").split("|")]
    matching = [run for run in runs if run and tuple(cells(run[0])) == columns]
    if len(matching) != 1 or (not allow_other_tables and len(runs) != 1):
        return [], False
    lines = matching[0]
    if len(lines) < 2:
        return [], False
    if (
        tuple(cells(lines[0])) != columns
        or len(cells(lines[1])) != len(columns)
        or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells(lines[1]))
    ):
        return [], False
    rows = [cells(line) for line in lines[2:]]
    return rows, all(len(row) == len(columns) and all(row) for row in rows)


def _passed(result: str) -> bool:
    return result.strip() == "PASS"


def effective_task(
    text: str,
    *,
    generation: str | None = None,
    root: Path | None = None,
    path: Path | None = None,
    revision: str | None = None,
    task_targets: tuple[str, ...] = (),
    _seen: frozenset[str] = frozenset(),
    shape_only: bool = False,
) -> EffectiveTask:
    """Derive state; retained format checks cannot establish completion."""

    if generation is None and root is not None and path is not None:
        try:
            from .spec_plan_authority import select_contract_generation
        except ImportError:
            from spec_plan_authority import select_contract_generation
        try:
            select_contract_generation(root, path, revision)
        except ValueError as error:
            return EffectiveTask("unavailable", False, False, (str(error),))
    try:
        from .task_generation7 import effective_task_v7
        from .task_generation9 import apply_generation9
    except ImportError:
        from task_generation7 import effective_task_v7
        from task_generation9 import apply_generation9
    return apply_generation9(
        text,
        effective_task_v7(
            text, root=root, path=path, revision=revision, shape_only=shape_only
        ),
        root=root,
    )


try:
    from .task_history import had_retained_execution_start
except ImportError:
    from task_history import had_retained_execution_start  # noqa: F401
