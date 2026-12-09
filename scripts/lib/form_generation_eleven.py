"""Generation 11: the Spec, Plan and Task forms of the adopted role core.

Registry 11.0.0 binds `sdlc:spec`, `sdlc:plan` and `sdlc:task` to the core
`spec`, `plan` and `task` roles (ADR-0024, SPEC-0109 WU8 and WU9). A body
written in the generation-10 form validates against the frozen generation-10
profiles in `GENERATION10_FORMS`; a generation-11 body validates against the
Registry profile.

Every Spec, Plan and Task reader reads the generation-10 form. `generation10_view`
projects a generation-11 body onto the generation-10 headings and tables, so
those readers, and the older views chained after them, keep one input shape.
Content the core has no section for sits in registered H4 extensions and
extension tables, which this view moves back to their generation-10 places.
"""

from __future__ import annotations

import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

try:
    from .form_generations import _leaves, _render, _translate
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import _leaves, _render, _translate

GENERATION10 = "10.0.0"
GENERATION11 = "11.0.0"
ROOT = Path(__file__).resolve().parents[2]
GENERATION10_FORMS = "docs/99.templates/01.contracts/sdlc-forms-generation-10.json"
# The frozen file's SHA-256; a changed snapshot is a new reviewed edition.
GENERATION10_DIGEST = (
    "sha256:6f9421a690849064804ad9faa3a525b1eb54c9630b506388d353a503eb38faa3"
)

# (generation-10 path, generation-11 path). A specific rule wins over a
# wildcard rule; `*` carries any other H4 title over unchanged.
_SPEC = (
    (("Overview",), ("Overview",)),
    (("Overview", "Intent"), ("Overview", "Goal")),
    (("Overview", "Owning Requirements"), ("Overview", "Goal", "Owning Requirements")),
    (("Overview", "Intent", "*"), ("Overview", "Goal", "*")),
    (("Overview", "Intent", "Consumers"), ("Overview", "Consumers")),
    (("Overview", "Intent", "*"), ("Overview", "Consumers", "*")),
    (("Scope",), ("Scope",)),
    (("Scope", "In Scope"), ("Scope", "In Scope")),
    (("Scope", "In Scope", "*"), ("Scope", "In Scope", "*")),
    (("Scope", "Non-goals"), ("Scope", "Out of Scope")),
    (("Scope", "Non-goals", "*"), ("Scope", "Out of Scope", "*")),
    (("Behavior Contract",), ("Behavior Contract",)),
    (
        ("Behavior Contract", "Normal Behavior"),
        ("Behavior Contract", "Inputs and Outputs"),
    ),
    (
        ("Behavior Contract", "Normal Behavior", "*"),
        ("Behavior Contract", "Inputs and Outputs", "*"),
    ),
    (
        ("Behavior Contract", "Failure and Edge Cases"),
        ("Behavior Contract", "Failure Behavior"),
    ),
    (
        ("Behavior Contract", "Failure and Edge Cases", "*"),
        ("Behavior Contract", "Failure Behavior", "*"),
    ),
    (("Acceptance Criteria",), ("Acceptance Criteria",)),
    (("Acceptance Criteria", "Criteria"), ("Acceptance Criteria", "Criteria")),
    (
        ("Acceptance Criteria", "Criteria", "*"),
        ("Acceptance Criteria", "Criteria", "*"),
    ),
    (
        ("Acceptance Criteria", "Evidence Requirements"),
        ("Acceptance Criteria", "Verification Strategy"),
    ),
    (
        ("References", "Normative and Evidence"),
        ("Acceptance Criteria", "Verification Strategy", "Normative and Evidence"),
    ),
    (
        ("References", "Historical and Navigation"),
        ("Acceptance Criteria", "Verification Strategy", "Historical and Navigation"),
    ),
    (
        ("Acceptance Criteria", "Evidence Requirements", "*"),
        ("Acceptance Criteria", "Verification Strategy", "*"),
    ),
)
_PLAN = (
    (("Overview",), ("Overview",)),
    (("Overview", "Goal and Boundary"), ("Overview", "Outcome")),
    (("Overview", "Goal and Boundary", "*"), ("Overview", "Outcome", "*")),
    (("Overview", "Assumptions"), ("Overview", "Constraints")),
    (
        ("Risks", "Risks and Mitigations"),
        ("Overview", "Constraints", "Risks and Mitigations"),
    ),
    (("Risks", "Escalation"), ("Overview", "Constraints", "Escalation")),
    (("Overview", "Assumptions", "*"), ("Overview", "Constraints", "*")),
    (("Dependencies",), ("Dependencies",)),
    (("Dependencies", "Prerequisites"), ("Dependencies", "Prerequisites")),
    (("Dependencies", "Prerequisites", "*"), ("Dependencies", "Prerequisites", "*")),
    (("Dependencies", "Dependency Order"), ("Dependencies", "Shared Resources")),
    (
        ("Dependencies", "Dependency Order", "*"),
        ("Dependencies", "Shared Resources", "*"),
    ),
    (("Implementation Strategy",), ("Work Breakdown",)),
    (("Implementation Strategy", "Work Breakdown"), ("Work Breakdown", "Work Units")),
    (
        ("Implementation Strategy", "Work Breakdown", "*"),
        ("Work Breakdown", "Work Units", "*"),
    ),
    (
        ("Implementation Strategy", "Work Breakdown", "Dependency Edges"),
        ("Work Breakdown", "Dependency Edges"),
    ),
    (
        ("Implementation Strategy", "Change and Rollback"),
        ("Work Breakdown", "Dependency Edges", "Change and Rollback"),
    ),
    (
        ("Implementation Strategy", "Work Breakdown", "*"),
        ("Work Breakdown", "Dependency Edges", "*"),
    ),
    (("Verification Plan",), ("Verification Plan",)),
    (
        ("Verification Plan", "Verification Matrix"),
        ("Verification Plan", "Selected Checks"),
    ),
    (
        ("Verification Plan", "Verification Matrix", "*"),
        ("Verification Plan", "Selected Checks", "*"),
    ),
    (("Verification Plan", "Stage Placement"), ("Verification Plan", "Evidence Plan")),
    (
        ("Verification Plan", "Stage Placement", "*"),
        ("Verification Plan", "Evidence Plan", "*"),
    ),
    (("Promotion Map",), ("Promotion Map",)),
    (("Promotion Map", "Owner and Receipt"), ("Promotion Map", "Durable Owners")),
    (
        ("Promotion Map", "Durable Meaning"),
        ("Promotion Map", "Durable Owners", "Durable Meaning"),
    ),
    (
        ("Promotion Map", "Owner and Receipt", "*"),
        ("Promotion Map", "Durable Owners", "*"),
    ),
    (
        ("Promotion Map", "Owner and Receipt", "Consumer Updates"),
        ("Promotion Map", "Consumer Updates"),
    ),
    (
        ("Promotion Map", "Owner and Receipt", "*"),
        ("Promotion Map", "Consumer Updates", "*"),
    ),
)
MAPS = {"sdlc:spec": _SPEC, "sdlc:plan": _PLAN}
# The H2 and H3 order the generation-10 readers expect.
_ORDER = {
    "sdlc:spec": (
        ("Overview", ("Intent", "Owning Requirements")),
        ("Scope", ("In Scope", "Non-goals")),
        ("Behavior Contract", ("Normal Behavior", "Failure and Edge Cases")),
        ("Acceptance Criteria", ("Criteria", "Evidence Requirements")),
        ("References", ("Normative and Evidence", "Historical and Navigation")),
    ),
    "sdlc:plan": (
        ("Overview", ("Goal and Boundary", "Assumptions")),
        ("Dependencies", ("Prerequisites", "Dependency Order")),
        ("Implementation Strategy", ("Work Breakdown", "Change and Rollback")),
        ("Verification Plan", ("Verification Matrix", "Stage Placement")),
        ("Risks", ("Risks and Mitigations", "Escalation")),
        ("Promotion Map", ("Durable Meaning", "Owner and Receipt")),
    ),
}

# The core Task keeps the generation-10 headings; only these evidence columns
# are renamed, as (generation-10, generation-11).
TASK_EVIDENCE_PATH = ("Verification Evidence", "Results")
TASK_EVIDENCE_RENAMES = (("Evidence", "Evidence ID"), ("Candidate", "Input"))
TASK_EVIDENCE_HEADER = (
    "Evidence ID",
    "Criteria",
    "Work Unit",
    "Method",
    "Input",
    "Tool and Config",
    "Command",
    "Exit",
    "Result",
    "Location",
    "Required",
    "Resolves",
)
TASK_DECISION_HEADER = (
    "Criterion",
    "Intent",
    "Acceptance",
    "Evidence",
    "Decision",
    "Accepted By",
    "Current Owner",
    "Reassigned To",
)
TASK_ITEM_HEADER = ("Item", "Work Unit", "Owner", "Status", "Blocker")
# The core Plan work-unit table, the extension table that assigns each Work
# Unit its Task, and the generation-10 table both project onto.
PLAN_WORK_UNITS = (
    "Work Unit",
    "Outcome",
    "Depends On",
    "Owner",
    "Write Scope",
    "Acceptance",
    "Checks",
)
PLAN_TASK_ASSIGNMENT = ("Work Unit", "Task")
PLAN_GENERATION10 = (
    "Work Unit",
    "Criteria",
    "Work",
    "Dependencies",
    "Task",
    "Verification",
)
_PLAN_SOURCE = {
    "Criteria": "Acceptance",
    "Work": "Outcome",
    "Dependencies": "Depends On",
    "Verification": "Checks",
}


def _cells(line: str) -> list[str] | None:
    try:
        from .task_generation7_rows import _cells as cells
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from task_generation7_rows import _cells as cells
    return cells(line)


def _row(cells) -> str:
    return "| " + " | ".join(cells) + " |\n"


def _tables(text: str) -> list[tuple[int, int, list[list[str]]]]:
    """Each pipe table in a leaf as (first line, end line, rows without separator)."""

    lines = text.splitlines(keepends=True)
    found: list[tuple[int, int, list[list[str]]]] = []
    index = 0
    while index < len(lines):
        if not lines[index].lstrip().startswith("|"):
            index += 1
            continue
        start = index
        rows: list[list[str]] = []
        while index < len(lines) and lines[index].lstrip().startswith("|"):
            cells = _cells(lines[index])
            if cells is not None and not all(
                re.fullmatch(r":?-+:?", cell.strip()) for cell in cells
            ):
                rows.append(cells)
            index += 1
        found.append((start, index, rows))
    return found


def _evidence_header(body: str) -> tuple[str, ...] | None:
    """The first table header under the Verification Evidence H2 or its H3s."""

    for path, text in _leaves(body)[1]:
        if path[0] == TASK_EVIDENCE_PATH[0] and len(path) <= 2:
            tables = _tables(text)
            if tables and tables[0][2]:
                return tuple(tables[0][2][0])
    return None


def generation11_profile(body: str) -> str | None:
    """The SDLC profile a generation-11 body is written in, or None."""

    leaves = _leaves(body)[1]
    h2 = {path[0] for path, _ in leaves}
    paths = {path for path, _ in leaves}
    if {
        "Work Breakdown",
        "Promotion Map",
    } <= h2 and "Implementation Strategy" not in h2:
        return "sdlc:plan"
    if "Behavior Contract" in h2 and (
        ("Overview", "Goal") in paths
        or ("Behavior Contract", "Inputs and Outputs") in paths
    ):
        return "sdlc:spec"
    if "Execution Log" in h2:
        header = _evidence_header(body)
        if header and header[0] == TASK_EVIDENCE_RENAMES[0][1]:
            return "sdlc:task"
    return None


def _plan_work_units(text: str) -> str:
    """Join the core work-unit table and the Task assignment into the old table."""

    tables = _tables(text)
    units = next(
        (t for t in tables if t[2] and tuple(t[2][0]) == PLAN_WORK_UNITS), None
    )
    if units is None:
        return text
    tasks = next(
        (t for t in tables if t[2] and tuple(t[2][0]) == PLAN_TASK_ASSIGNMENT), None
    )
    assigned = {
        row[0]: row[1] for row in (tasks[2][1:] if tasks else []) if len(row) == 2
    }
    rows = [_row(PLAN_GENERATION10), _row("---" for _ in PLAN_GENERATION10)]
    for cells in units[2][1:]:
        values = dict(zip(PLAN_WORK_UNITS, cells))
        # Owner and Write Scope have no generation-10 column; they ride in Work
        # so a proof or authority comparison still sees a change to them.
        values["Outcome"] = (
            f"{values.get('Outcome', '')} (owner: {values.get('Owner', '')}; "
            f"write scope: {values.get('Write Scope', '')})"
        )
        rows.append(
            _row(
                assigned.get(values.get("Work Unit", ""), "none")
                if column == "Task"
                else values.get(_PLAN_SOURCE.get(column, column), "")
                for column in PLAN_GENERATION10
            )
        )
    lines = text.splitlines(keepends=True)
    drop = {i for t in (units, tasks) if t for i in range(t[0], t[1])}
    out: list[str] = []
    for index, line in enumerate(lines):
        if index == units[0]:
            out.extend(rows)
        elif index not in drop:
            out.append(line)
    return "".join(out)


def _join_work_units(leaves):
    """Move the core work-unit table from the Work Breakdown H2 into Work Units.

    The core binds that table to the H2; the generation-10 table it joins with
    the Task assignment lives under the Work Units H3.
    """

    h2 = next((text for path, text in leaves if path == ("Work Breakdown",)), None)
    table = next(
        (t for t in _tables(h2 or "") if t[2] and tuple(t[2][0]) == PLAN_WORK_UNITS),
        None,
    )
    if table is None:
        return leaves
    lines = (h2 or "").splitlines(keepends=True)
    block = "".join(lines[table[0] : table[1]])
    rest = "".join(lines[: table[0]] + lines[table[1] :])
    out = []
    for path, text in leaves:
        if path == ("Work Breakdown",):
            text = rest
        elif path == ("Work Breakdown", "Work Units"):
            text = block + "\n" + text
        out.append((path, text))
    return out


def _lift(leaves, header: tuple[str, ...], sources, target: tuple[str, ...]):
    """Move the first table with `header` from `sources` to the start of `target`.

    The core binds some tables to an H2 that a generation-10 reader looks for
    under one H3 or H4. A missing target leaf is created after its parent's
    last descendant.
    """

    leaves = [[path, text] for path, text in leaves]
    block = None
    for item in leaves:
        if block is not None or item[0] not in sources:
            continue
        for start, end, rows in _tables(item[1]):
            if rows and tuple(rows[0]) == header:
                lines = item[1].splitlines(keepends=True)
                block = "".join(lines[start:end])
                item[1] = "".join(lines[:start] + lines[end:])
                break
    if block is None:
        return [tuple(item) for item in leaves]
    found = next((item for item in leaves if item[0] == target), None)
    if found is not None:
        found[1] = block + "\n" + found[1]
    else:
        parent = target[:-1]
        last = max(
            (i for i, item in enumerate(leaves) if item[0][: len(parent)] == parent),
            default=max(
                (i for i, item in enumerate(leaves) if item[0][:1] == target[:1]),
                default=len(leaves) - 1,
            ),
        )
        leaves.insert(last + 1, [target, "\n" + block])
    return [tuple(item) for item in leaves]


# A core Task table bound to an H2, and where its generation-10 reader reads it.
_TASK_TABLE_HOMES = (
    (
        TASK_EVIDENCE_HEADER,
        (("Verification Evidence",),),
        TASK_EVIDENCE_PATH,
    ),
    (
        TASK_DECISION_HEADER,
        (("Acceptance Decision",),),
        ("Acceptance Decision", "Criterion Decisions"),
    ),
    (
        TASK_ITEM_HEADER,
        (("Execution Log",), ("Execution Log", "Work Performed")),
        ("Execution Log", "Work Performed", "Execution Items"),
    ),
)
SPEC_CHECKS_HEADER = (
    "Check ID",
    "Guarantee",
    "Input",
    "Trust Boundary",
    "Required When",
    "Evidence",
)


def _task_view(body: str) -> str:
    """Rename the evidence columns and move H2-bound tables to their H3.

    The core binds the evidence and decision tables to their H2; a body may
    place them in the H2 text or under the H3. Every other line stays.
    """

    renamed = {new: old for old, new in TASK_EVIDENCE_RENAMES}
    preamble, leaves = _leaves(body)
    for header, sources, target in _TASK_TABLE_HOMES:
        leaves = _lift(leaves, header, sources, target)
    projected: list[tuple[tuple[str, ...], str]] = []
    for path, text in leaves:
        if path == TASK_EVIDENCE_PATH:
            lines = text.splitlines(keepends=True)
            for index, line in enumerate(lines):
                cells = _cells(line) if line.lstrip().startswith("|") else None
                if cells and cells[0] == TASK_EVIDENCE_RENAMES[0][1]:
                    lines[index] = _row(renamed.get(c, c) for c in cells)
                    break
            text = "".join(lines)
        projected.append((path, text))
    return _render(preamble, projected)


def _rank(profile: str, path: tuple[str, ...], seen: list[tuple[str, ...]]):
    order = _ORDER[profile]
    names = [name for name, _ in order]
    children = dict(order).get(path[0], ())
    return (
        names.index(path[0]) if path[0] in names else len(names),
        -1
        if len(path) == 1
        else children.index(path[1])
        if path[1] in children
        else len(children),
        len(path) > 2,
        seen.index(path),
    )


@lru_cache(maxsize=256)
def generation10_view(body: str) -> str:
    """Project a generation-11 Spec, Plan or Task body onto generation 10.

    Any other body is returned unchanged, so a reader may call this freely.
    """

    try:
        from .common_document import role_view
    except ImportError:
        from common_document import role_view
    body = role_view(body)
    profile = generation11_profile(body)
    if profile is None:
        return body
    if profile == "sdlc:task":
        return _task_view(body)
    preamble, leaves = _leaves(body)
    if profile == "sdlc:plan":
        leaves = _join_work_units(leaves)
    else:
        # The core checks table is bound to the Acceptance Criteria H2; the
        # criteria reader needs the H2 and Criteria to hold one table each.
        leaves = _lift(
            leaves,
            SPEC_CHECKS_HEADER,
            (
                ("Acceptance Criteria",),
                ("Acceptance Criteria", "Criteria"),
                ("Acceptance Criteria", "Verification Strategy"),
            ),
            ("Acceptance Criteria", "Verification Strategy", "Checks"),
        )
    moved: dict[tuple[str, ...], str] = {}
    seen: list[tuple[str, ...]] = []
    for path, text in leaves:
        target = _translate(path, MAPS[profile], forward=False) or path
        if profile == "sdlc:plan" and target == (
            "Implementation Strategy",
            "Work Breakdown",
        ):
            text = _plan_work_units(text)
        moved[target] = moved.get(target, "") + text
        if target not in seen:
            seen.append(target)
    ordered = sorted(seen, key=lambda path: _rank(profile, path, seen))
    return _render(preamble, [(path, moved[path]) for path in ordered])


@lru_cache(maxsize=1)
def generation10_forms(path: str = GENERATION10_FORMS) -> dict[str, dict]:
    """The frozen generation-10 `sdlc:spec`, `sdlc:plan` and `sdlc:task` profiles."""

    raw = (ROOT / path).read_bytes()
    if "sha256:" + hashlib.sha256(raw).hexdigest() != GENERATION10_DIGEST:
        raise ValueError(f"{path} differs from its pinned digest")
    data = json.loads(raw.decode("utf-8"))
    return {profile["id"]: profile for profile in data["profiles"]}


def generation11_receipt() -> dict:
    """Receipt entry 4: the generation-11 heading map and renamed columns."""

    return {
        "generation": GENERATION11,
        "profiles": {
            profile: [{"old": list(old), "new": list(new)} for old, new in pairs]
            for profile, pairs in MAPS.items()
        },
        "columns": {
            "sdlc:task": [
                {
                    "table": list(TASK_EVIDENCE_PATH),
                    "old": [old for old, _ in TASK_EVIDENCE_RENAMES],
                    "new": [new for _, new in TASK_EVIDENCE_RENAMES],
                }
            ],
            "sdlc:plan": [
                {
                    "table": ["Implementation Strategy", "Work Breakdown"],
                    "old": list(PLAN_GENERATION10),
                    "new": list(PLAN_WORK_UNITS) + [PLAN_TASK_ASSIGNMENT[1]],
                }
            ],
        },
    }


SDLC_PROFILES = frozenset({"sdlc:spec", "sdlc:plan", "sdlc:task"})


@lru_cache(maxsize=8)
def _frozen_profile(profile_id: str):
    try:
        from .registry_profile_parsing import Rejection, profile_from_data
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from registry_profile_parsing import Rejection, profile_from_data
    parsed = profile_from_data(generation10_forms()[profile_id])
    return None if isinstance(parsed, Rejection) else parsed


def form_profile(profile, body: str):
    """The profile a Spec, Plan or Task body validates against.

    A generation-11 body uses the Registry profile; any other body of a
    core-bound SDLC profile uses the frozen generation-10 profile.
    """

    if (
        profile.id not in SDLC_PROFILES
        or profile.form_contract is None
        or profile.form_contract[0] != "workspace-document-role-design"
        or generation11_profile(body) == profile.id
    ):
        return profile
    return _frozen_profile(profile.id) or profile


# Generation-10 required H3s that generation 11 keeps as registered H4s.
REQUIRED_EXTENSIONS = {
    "sdlc:spec": (
        ("Overview", "Goal", "Owning Requirements"),
        ("Acceptance Criteria", "Verification Strategy", "Normative and Evidence"),
    ),
    "sdlc:plan": (
        ("Overview", "Constraints", "Risks and Mitigations"),
        ("Overview", "Constraints", "Escalation"),
        ("Work Breakdown", "Dependency Edges", "Change and Rollback"),
        ("Promotion Map", "Durable Owners", "Durable Meaning"),
    ),
}


def _substantive(text: str) -> bool:
    """The test a generation-10 required H3 met, applied to its H4 extension."""

    try:
        from .document_content import _substantive_section
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from document_content import _substantive_section
    return _substantive_section(text)


def extension_findings(profile_id: str, body: str, add) -> None:
    """Report a missing or empty required extension of a generation-11 body."""

    if generation11_profile(body) != profile_id:
        return
    leaves = dict(_leaves(body)[1])
    for path in REQUIRED_EXTENSIONS.get(profile_id, ()):
        text = re.sub(r"(?s)<!--.*?-->", "", leaves.get(path, ""))
        if not _substantive(text):
            add(
                "DOC_MISSING_SUBSECTION",
                actual=" > ".join(path),
                expected="a substantive required extension",
                fixable=False,
                message=f"Required extension {' > '.join(path)!r} is missing or empty.",
            )


def current_plan_task_link(root: Path, plan: Path, cell: str) -> str:
    """Resolve a common Plan's canonical assignment through its issued Tasks."""
    try:
        from .common_document import is_enveloped, envelope_findings
        from .document_path_binding import _package_structure
    except ImportError:
        from common_document import is_enveloped, envelope_findings
        from document_path_binding import _package_structure
    identity = re.fullmatch(r"SPEC-([0-9]{4})-TSK-([0-9]{4})", cell.strip())
    if identity is None:
        return cell
    try:
        source = plan.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return cell
    if not is_enveloped(source) or envelope_findings(source):
        return cell
    if not plan.parent.name.startswith(identity[1] + "-"):
        return cell
    issued, issues = _package_structure(root, plan.parent)
    candidates = [
        path for path in issued if path.name.startswith(f"tsk-{identity[2]}-")
    ]
    if issues or len(candidates) != 1:
        return cell
    return f"[{cell.strip()}]({candidates[0].relative_to(plan.parent).as_posix()})"
