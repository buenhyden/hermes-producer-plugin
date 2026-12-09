"""Spec, Plan and Task form generations and the one heading map between them.

Registry `schema_version` 8.0.0 bound `sdlc:spec`, `sdlc:plan` and `sdlc:task`
to COMMON-DOC-FORM-1, and 11.0.0 binds them to the role core
(`form_generation_eleven`); 7.0.0 Registries and their documents stay readable. The
Registry records the migration in `identity_controls.form_generations`, which
must equal `FORM_MIGRATION` below (DOC-11, the user's "Migration receipt").

Every generation-7 reader keeps its literal headings and reads a generation-8
document through `generation7_view`, the inverse of `migrate`. The two
directions use the same map, so a document migrated without a content change
projects back to the same sections, and the completed-Task immutability check
sees no change.
"""

from __future__ import annotations

from functools import lru_cache
import re

CURRENT_GENERATION = "11.0.0"
# The generation receipt entries 1 and 2 record; pinned so a later
# CURRENT_GENERATION never re-labels them.
GENERATION8 = "8.0.0"
GENERATION9 = "9.0.0"
# Generations whose Registry carries the generation-7 contract surface.
READABLE_GENERATIONS = frozenset(
    {"7.0.0", GENERATION8, GENERATION9, "10.0.0", CURRENT_GENERATION}
)

# A leaf is (H2,), (H2, H3) or (H2, H3, H4). `*` stands for any other title at
# that level, carried over unchanged.
_TASK = (
    (("Overview",), ("Scope", "Objective and Parent")),
    (("Related Documents",), ("Scope", "Objective and Parent", "Related Documents")),
    (("Inputs and Authorization",), ("Scope",)),
    (("Inputs and Authorization", "*"), ("Scope", "Inputs and Authority", "*")),
    (("Work Log",), ("Execution Log",)),
    (("Work Log", "Blockers"), ("Execution Log", "Blockers and Decisions")),
    (("Work Log", "Handoff"), ("Handoff", "Next Owner")),
    (("Work Log", "*"), ("Execution Log", "Work Performed", "*")),
    (("Evidence",), ("Verification Evidence",)),
    (("Evidence", "Observations"), ("Verification Evidence", "Results")),
    (("Evidence", "*"), ("Verification Evidence", "Results", "*")),
    (("Criterion Acceptance",), ("Acceptance Decision",)),
    (
        ("Criterion Acceptance", "Decisions"),
        ("Acceptance Decision", "Criterion Decisions"),
    ),
    (
        ("Criterion Acceptance", "*"),
        ("Acceptance Decision", "Criterion Decisions", "*"),
    ),
    (("Review and Completion",), ("Handoff",)),
    (
        ("Review and Completion", "Delivery"),
        ("Verification Evidence", "Resolution Links"),
    ),
    (("Review and Completion", "Promotion"), ("Handoff", "Promotion Receipt")),
    (
        ("Review and Completion", "*"),
        ("Verification Evidence", "Resolution Links", "*"),
    ),
)
_SPEC = (
    (("Overview",), ("Overview", "Intent")),
    (("Scope",), ("Scope", "In Scope")),
    (("Contracts",), ("Behavior Contract",)),
    (("Contracts", "Inputs and Behaviors"), ("Behavior Contract", "Normal Behavior")),
    (("Contracts", "*"), ("Behavior Contract", "Normal Behavior", "*")),
    (("Acceptance Criteria",), ("Acceptance Criteria",)),
    (("Acceptance Criteria", "Criteria"), ("Acceptance Criteria", "Criteria")),
    (
        ("Acceptance Criteria", "Planned Evidence"),
        ("Acceptance Criteria", "Evidence Requirements"),
    ),
    (("Acceptance Criteria", "*"), ("Acceptance Criteria", "Criteria", "*")),
    (("Failure Conditions",), ("References",)),
    (
        ("Failure Conditions", "Errors and Boundaries"),
        ("Behavior Contract", "Failure and Edge Cases"),
    ),
    (("Failure Conditions", "Traceability"), ("References", "Normative and Evidence")),
    (("Failure Conditions", "*"), ("Behavior Contract", "Failure and Edge Cases", "*")),
    (("Related Documents",), ("References", "Historical and Navigation")),
)
_PLAN = (
    (("Overview",), ("Overview", "Goal and Boundary")),
    (("Scope",), ("Overview", "Goal and Boundary", "Scope")),
    (("Related Documents",), ("Overview", "Goal and Boundary", "Related Documents")),
    (("Work Breakdown",), ("Implementation Strategy",)),
    (("Work Breakdown", "Work Units"), ("Implementation Strategy", "Work Breakdown")),
    (("Work Breakdown", "*"), ("Implementation Strategy", "Work Breakdown", "*")),
    (("Verification Plan",), ("Verification Plan",)),
    (("Verification Plan", "Selection"), ("Verification Plan", "Verification Matrix")),
    (("Verification Plan", "*"), ("Verification Plan", "Verification Matrix", "*")),
    (("Risks and Recovery",), ("Risks",)),
    (("Risks and Recovery", "Risks"), ("Risks", "Risks and Mitigations")),
    (
        ("Risks and Recovery", "Recovery"),
        ("Implementation Strategy", "Change and Rollback"),
    ),
    (("Risks and Recovery", "*"), ("Risks", "Risks and Mitigations", "*")),
)
# Generation-8 H3s that no generation-7 section feeds. A migrated document
# states this sentence there; the projection drops a leaf that equals it.
# The first migration's sentences (receipt entry 1). Kept verbatim so the
# recorded re-migration can recognize exactly them and nothing else.
_ADDED_V1 = {
    "sdlc:spec": {
        (
            "Overview",
            "Owning Requirements",
        ): "The Traceability table under References names the owning requirements; this Spec was written before the section existed.",
        (
            "Scope",
            "Non-goals",
        ): "None stated separately; this Spec was written before the section existed, and In Scope states its boundary.",
    },
    "sdlc:plan": {
        (
            "Overview",
            "Assumptions",
        ): "None stated separately; this Plan was written before the section existed.",
        (
            "Dependencies",
            "Prerequisites",
        ): "The Work Breakdown table's Dependencies column names the prerequisites; this Plan was written before the section existed.",
        (
            "Dependencies",
            "Dependency Order",
        ): "The Work Breakdown table orders the work units; this Plan was written before the section existed.",
        (
            "Implementation Strategy",
            "Change and Rollback",
        ): "None stated separately; this Plan was written before the section existed.",
        (
            "Verification Plan",
            "Stage Placement",
        ): "Checks run at commit and in the hosted PR checks, as the Verification Matrix states; this Plan was written before the section existed.",
        (
            "Risks",
            "Escalation",
        ): "Escalation follows Approval Boundaries; this Plan was written before the section existed.",
        (
            "Promotion Map",
            "Durable Meaning",
        ): "The Task's Promotion Receipt records the durable meaning; this Plan was written before the Plan owned planned promotion.",
        (
            "Promotion Map",
            "Owner and Receipt",
        ): "The Task's Promotion Receipt names each owner and receipt; this Plan was written before the Plan owned planned promotion, so its map has no rows.\n\n| Promotion ID | Target Owner | Acceptance | Evidence |\n| --- | --- | --- | --- |",
    },
    "sdlc:task": {
        (
            "Execution Log",
            "Blockers and Decisions",
        ): "No blocker or decision was recorded beyond this; this Task was written before the section existed.",
        (
            "Execution Log",
            "Work Performed",
        ): "This Task was written before the section existed; its work records, if any, follow as H4 sections.",
        (
            "Verification Evidence",
            "Resolution Links",
        ): "No earlier failure needed a resolution link; this Task was written before the section existed.",
        (
            "Acceptance Decision",
            "Remaining Conditions",
        ): "None recorded; this Task was written before the section existed, and its Criterion Decisions state each outcome.",
        (
            "Handoff",
            "Promotion Receipt",
        ): "No promotion receipt; this Task was not its package's integration Task.",
        (
            "Handoff",
            "Next Owner",
        ): "No next owner was recorded; this Task was written before the section existed.",
    },
}
# Receipt entry 2: accurate sentences for sections that did not exist when a
# document was completed, saying where its record lives, never "none
# recorded" (user decision 2026-11-14, "Correct via a recorded migration fix").
_REVISED = {
    "sdlc:spec": {
        (
            "Scope",
            "Non-goals",
        ): "This section did not exist when this Spec was approved; In Scope states its boundary, and no non-goal was stated separately.",
    },
    "sdlc:plan": {
        (
            "Overview",
            "Assumptions",
        ): "This section did not exist when this Plan was approved; no assumption was stated separately.",
        (
            "Implementation Strategy",
            "Change and Rollback",
        ): "This section did not exist when this Plan was approved; its recovery, where stated, is under Risks.",
        (
            "Verification Plan",
            "Stage Placement",
        ): "This section did not exist when this Plan was approved; the Plan named no commit, push, PR or merge placement, and the Task evidence records where its checks ran.",
        (
            "Risks",
            "Escalation",
        ): "This section did not exist when this Plan was approved; escalation follows Approval Boundaries.",
    },
    "sdlc:task": {
        (
            "Execution Log",
            "Blockers and Decisions",
        ): "This section did not exist when this Task was completed; any blocker or decision it recorded is in its Verification Evidence and Resolution Links.",
        (
            "Execution Log",
            "Work Performed",
        ): "This section did not exist when this Task was completed; its work is recorded in any records that follow and in its Verification Evidence and Resolution Links.",
        (
            "Verification Evidence",
            "Resolution Links",
        ): "This section did not exist when this Task was completed; the Resolves column of Results and any delivery text that follows map each resolution.",
        (
            "Acceptance Decision",
            "Remaining Conditions",
        ): "This section did not exist when this Task was completed; conditions it left open are recorded in its Execution Log and Verification Evidence, not restated here.",
        (
            "Handoff",
            "Next Owner",
        ): "This section did not exist when this Task was completed; any hand-off it made is recorded in its Execution Log and Verification Evidence.",
    },
}
_ADDED = {
    profile: {**sentences, **_REVISED.get(profile, {})}
    for profile, sentences in _ADDED_V1.items()
}
# Each revised sentence, old to new, as receipt entry 2 records it.
SENTENCE_REVISIONS = {
    profile: {
        path: (_ADDED_V1[profile][path], sentence) for path, sentence in revised.items()
    }
    for profile, revised in _REVISED.items()
}


def remigrate(body: str, profile: str) -> str:
    """Apply receipt entry 2 to a generation-8 body: each recorded first-
    migration sentence is replaced by its revision, and nothing else moves."""

    for old, new in SENTENCE_REVISIONS.get(profile, {}).values():
        body = body.replace(old, new)
    return body


FORM_MIGRATION = {"sdlc:spec": _SPEC, "sdlc:plan": _PLAN, "sdlc:task": _TASK}
GENERATION8_H2 = {
    "sdlc:spec": (
        "Overview",
        "Scope",
        "Behavior Contract",
        "Acceptance Criteria",
        "References",
    ),
    "sdlc:plan": (
        "Overview",
        "Dependencies",
        "Implementation Strategy",
        "Verification Plan",
        "Risks",
        "Promotion Map",
    ),
    "sdlc:task": (
        "Scope",
        "Execution Log",
        "Verification Evidence",
        "Acceptance Decision",
        "Handoff",
    ),
}
GENERATION8_H3 = {
    "sdlc:spec": {
        "Overview": ("Intent", "Owning Requirements"),
        "Scope": ("In Scope", "Non-goals"),
        "Behavior Contract": ("Normal Behavior", "Failure and Edge Cases"),
        "Acceptance Criteria": ("Criteria", "Evidence Requirements"),
        "References": ("Normative and Evidence", "Historical and Navigation"),
    },
    "sdlc:plan": {
        "Overview": ("Goal and Boundary", "Assumptions"),
        "Dependencies": ("Prerequisites", "Dependency Order"),
        "Implementation Strategy": ("Work Breakdown", "Change and Rollback"),
        "Verification Plan": ("Verification Matrix", "Stage Placement"),
        "Risks": ("Risks and Mitigations", "Escalation"),
        "Promotion Map": ("Durable Meaning", "Owner and Receipt"),
    },
    "sdlc:task": {
        "Scope": ("Objective and Parent", "Inputs and Authority"),
        "Execution Log": ("Work Performed", "Blockers and Decisions"),
        "Verification Evidence": ("Results", "Resolution Links"),
        "Acceptance Decision": ("Criterion Decisions", "Remaining Conditions"),
        "Handoff": ("Promotion Receipt", "Next Owner"),
    },
}
GENERATION7_H2 = {
    "sdlc:spec": (
        "Overview",
        "Scope",
        "Contracts",
        "Acceptance Criteria",
        "Failure Conditions",
        "Related Documents",
    ),
    "sdlc:plan": (
        "Overview",
        "Scope",
        "Work Breakdown",
        "Verification Plan",
        "Risks and Recovery",
        "Related Documents",
    ),
    "sdlc:task": (
        "Overview",
        "Inputs and Authorization",
        "Work Log",
        "Evidence",
        "Criterion Acceptance",
        "Review and Completion",
        "Related Documents",
    ),
}
# The H3 that leads its H2 in generation 7, and the one that closes it.
_GENERATION7_FIRST = {"Work Log": "Blockers", "Inputs and Authorization": "Ownership"}
_GENERATION7_LAST = {"Work Log": "Handoff"}
_TABLE_ONLY = {("Review and Completion", "Promotion")}
# A generation-8 body is recognized by an H2 only its form has.
_MARKER = {
    "sdlc:task": "Execution Log",
    "sdlc:spec": "Behavior Contract",
    "sdlc:plan": "Implementation Strategy",
}
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_HEADING = re.compile(r"^(#{2,4})[ \t]+(.+?)[ \t]*#*[ \t]*$")


def _placeholder_only(text: str) -> bool:
    """The values Documentation Protocol treats as an empty section body."""

    value = re.sub(r"[\s.:*_`>|-]+", " ", text).strip().lower()
    return value in {"n/a", "na", "todo", "tbd", "none", "없음", ""}


def receipt() -> list[dict]:
    """The Registry form-migration record this map must equal."""

    return [
        {
            "generation": GENERATION8,
            "profiles": {
                profile: [{"old": list(old), "new": list(new)} for old, new in pairs]
                for profile, pairs in FORM_MIGRATION.items()
            },
        },
        {
            "generation": GENERATION8,
            "sentences": {
                profile: [
                    {"path": list(path), "old": old, "new": new}
                    for path, (old, new) in revisions.items()
                ]
                for profile, revisions in SENTENCE_REVISIONS.items()
            },
        },
        generation9_receipt(),
        generation11_receipt(),
    ]


def generation11_receipt() -> dict:
    """Receipt entry 4, owned by `form_generation_eleven`."""

    try:
        from .form_generation_eleven import generation11_receipt as entry
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation11_receipt as entry
    return entry()


def generation9_receipt() -> dict:
    """Receipt entry 3: the generation-9 tables and the frozen generation-8 set."""

    try:
        from .form_generation_nine import FROZEN_GENERATION8, GENERATION9_COLUMNS
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_nine import FROZEN_GENERATION8, GENERATION9_COLUMNS
    columns: dict[str, list[dict]] = {}
    for (profile, path), (old, new) in GENERATION9_COLUMNS.items():
        columns.setdefault(profile, []).append(
            {"table": list(path), "old": list(old), "new": list(new)}
        )
    return {
        "generation": GENERATION9,
        "columns": columns,
        "frozen": list(FROZEN_GENERATION8),
    }


def generation_tables(path, tables: list) -> list:
    """Keep generation-8 columns and row rules in frozen packages."""

    try:
        from .form_generation_nine import (
            FROZEN_GENERATION8,
            GENERATION9_COLUMNS,
            accepted_columns,
        )
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_nine import (
            FROZEN_GENERATION8,
            GENERATION9_COLUMNS,
            accepted_columns,
        )
    if not any(str(path).startswith(root + "/") for root in FROZEN_GENERATION8):
        return tables
    older = {
        accepted_columns(section, GENERATION9): list(
            accepted_columns(section, GENERATION8)
        )
        for _, section in GENERATION9_COLUMNS
    }
    return [
        {
            **table,
            "columns": older.get(tuple(table["columns"]), table["columns"]),
            "require_cells": False,
        }
        for table in tables
    ]


def _leaves(body: str) -> tuple[str, list[tuple[tuple[str, ...], str]]]:
    """Split a body into its preamble and (heading path, own text) leaves."""
    try:
        from .common_document import role_view
    except ImportError:
        from common_document import role_view
    body = role_view(body)

    preamble: list[str] = []
    leaves: list[tuple[tuple[str, ...], list[str]]] = []
    path: tuple[str, ...] = ()
    fence: str | None = None
    for line in body.splitlines(keepends=True):
        opening = _FENCE.match(line)
        if fence:
            if (
                opening
                and opening.group(1)[0] == fence[0]
                and len(opening.group(1)) >= len(fence)
            ):
                fence = None
        elif opening:
            fence = opening.group(1)
        else:
            heading = _HEADING.match(line.rstrip("\n"))
            if heading:
                level = len(heading.group(1)) - 2
                if level <= len(path):
                    path = path[:level] + (heading.group(2),)
                    leaves.append((path, []))
                    continue
        (leaves[-1][1] if leaves else preamble).append(line)
    return "".join(preamble), [(p, "".join(text)) for p, text in leaves]


def _match(pattern: tuple[str, ...], path: tuple[str, ...]) -> dict | None:
    if len(pattern) != len(path):
        return None
    if any(p != "*" and p != v for p, v in zip(pattern, path)):
        return None
    return {"*": path[-1]} if pattern[-1] == "*" else {}


def _translate(path, pairs, *, forward: bool):
    for old, new in pairs:
        source, target = (old, new) if forward else (new, old)
        # A specific rule wins over a wildcard rule for the same parent.
        if "*" in source:
            continue
        if source == path:
            return target
    for old, new in pairs:
        source, target = (old, new) if forward else (new, old)
        if "*" not in source:
            continue
        bound = _match(source, path)
        if bound is not None:
            specific = {
                s for o, n in pairs for s in [(o if forward else n)] if "*" not in s
            }
            if path in specific:
                continue
            return tuple(bound["*"] if part == "*" else part for part in target)
    return None


def profile_of(body: str) -> str | None:
    """The generation-8 profile a body is written in, or None."""

    _, leaves = _leaves(body)
    h2 = {path[0] for path, _ in leaves}
    for profile, marker in _MARKER.items():
        if marker in h2:
            return profile
    return None


def _render(preamble: str, leaves: list[tuple[tuple[str, ...], str]]) -> str:
    out = [preamble]
    emitted: set[tuple[str, ...]] = set()
    for path, text in leaves:
        for depth in range(1, len(path) + 1):
            prefix = path[:depth]
            if prefix in emitted:
                continue
            emitted.add(prefix)
            if out and out[-1] and not out[-1].endswith("\n\n"):
                out.append("\n" if out[-1].endswith("\n") else "\n\n")
            out.append(f"{'#' * (depth + 1)} {prefix[-1]}\n")
            if prefix != path:
                out.append("\n")
        out.append(text if text.strip() else "\n")
    return re.sub(r"\n{3,}", "\n\n", "".join(out)).rstrip("\n") + "\n"


def migrate(body: str, profile: str) -> str:
    """Rewrite a generation-7 body in the generation-8 form, moving no text."""

    preamble, leaves = _leaves(body)
    pairs = FORM_MIGRATION[profile]
    moved: dict[tuple[str, ...], str] = {}
    order: list[tuple[str, ...]] = []
    for path, text in leaves:
        target = _translate(path, pairs, forward=True)
        if target is None:
            raise ValueError(f"{profile}: no generation-8 place for {' > '.join(path)}")
        if target in moved:
            moved[target] = moved[target].rstrip("\n") + "\n\n" + text.lstrip("\n")
        else:
            moved[target] = text
            order.append(target)
    for path, sentence in _ADDED[profile].items():
        if not moved.get(path, "").strip():
            if path not in moved:
                order.append(path)
            moved[path] = f"\n{sentence}\n\n"
        elif _placeholder_only(moved[path]):
            # A bare "None." no longer satisfies a required H3; the note is
            # appended, never substituted, and the projection removes it.
            moved[path] = moved[path].rstrip("\n") + f"\n\n{sentence}\n\n"

    def rank(path: tuple[str, ...]):
        h2 = GENERATION8_H2[profile].index(path[0])
        children = GENERATION8_H3[profile][path[0]]
        h3 = -1 if len(path) == 1 else children.index(path[1])
        return (h2, h3, len(path) > 2, order.index(path))

    return _render(preamble, [(p, moved[p]) for p in sorted(order, key=rank)])


@lru_cache(maxsize=256)
def generation7_view(body: str) -> str:
    """Project a generation-8 Spec, Plan or Task body onto generation-7 headings.

    Any other body is returned unchanged, so a reader may call this freely.
    A generation-11 body is first projected onto generation 10.
    """

    try:
        from .form_generation_eleven import generation10_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation10_view

    body = generation10_view(body)
    profile = profile_of(body)
    if profile is None:
        return body
    preamble, leaves = _leaves(body)
    pairs = FORM_MIGRATION[profile]
    added = _ADDED[profile]
    moved: dict[tuple[str, ...], str] = {}
    order: list[tuple[str, ...]] = []
    for path, text in leaves:
        if added.get(path) == text.strip():
            continue
        if path in added and text.rstrip().endswith(added[path]):
            text = text.rstrip()[: -len(added[path])].rstrip() + "\n\n"
        target = _translate(path, pairs, forward=False)
        if target is None:
            continue
        # Generation 7 had a Promotion H3 only in the integration Task, always
        # as a table; prose in a Promotion Receipt is not that table.
        if target in _TABLE_ONLY and not re.search(r"(?m)^\s*\|", text):
            continue
        moved[target] = moved.get(target, "") + text
        if target not in order:
            order.append(target)
    h2_order = GENERATION7_H2[profile]

    def rank(path: tuple[str, ...]):
        first = _GENERATION7_FIRST.get(path[0])
        last = _GENERATION7_LAST.get(path[0])
        position = (
            0
            if len(path) == 1
            else 1
            if path[-1] == first
            else 3
            if path[-1] == last
            else 2
        )
        return (
            h2_order.index(path[0]) if path[0] in h2_order else len(h2_order),
            position,
            order.index(path),
        )

    return _render(preamble, [(p, moved[p]) for p in sorted(order, key=rank)])


def leaf_map(body: str) -> list[tuple[tuple[str, ...], str]]:
    """Each heading path and its own text, whitespace-trimmed, in document order.

    A list, so a duplicate sibling heading stays visible to a comparison.
    """

    return [(path, text.strip()) for path, text in _leaves(generation7_view(body))[1]]


# Sections a completed Task or an approved Spec or Plan may not change.
FROZEN = {
    "task": (("Scope",), ("Execution Log",), ("Handoff", "Next Owner")),
    "spec": (
        ("Overview", "Owning Requirements"),
        ("Scope",),
        ("Behavior Contract",),
        ("Acceptance Criteria",),
    ),
    "plan": (("Overview", "Goal and Boundary", "Scope"),),
}
# Navigation links stay editable, as generation 7's separate Related Documents
# H2 was never frozen.
UNFROZEN = (("Scope", "Objective and Parent", "Related Documents"),)


def frozen_changed(
    old: str, new: str, profile: str, prefixes: tuple[tuple[str, ...], ...]
) -> bool | None:
    """Compare frozen generation-8 sections; None when both are generation 7.

    A generation-7 revision is first migrated, and the migration is mechanical,
    so the new sections must equal it exactly: any extra or edited leaf under
    a frozen prefix is a change, including text no generation-7 reader sees.
    A generation-11 revision is compared through its generation-10 projection.
    """

    try:
        from .form_generation_eleven import generation10_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from form_generation_eleven import generation10_view

    old, new = generation10_view(old), generation10_view(new)
    old_profile, new_profile = profile_of(old), profile_of(new)
    if old_profile is None and new_profile is None:
        return None
    if new_profile != profile or old_profile not in (None, profile):
        return True
    try:
        expected = old if old_profile else migrate(old, profile)
    except ValueError:
        return True

    # An ordered list, not a dict: a duplicate sibling heading inserted
    # before or after the real one is a change, not a hidden overwrite.
    def frozen(text: str) -> list[tuple[tuple[str, ...], str]]:
        return [
            (path, body.strip())
            for path, body in _leaves(text)[1]
            if not any(path[: len(skip)] == skip for skip in UNFROZEN)
            and (
                any(path[: len(prefix)] == prefix for prefix in prefixes)
                # An unregistered H2 is a structural change wherever it appears.
                or path[0] not in GENERATION8_H2[profile]
            )
        ]

    if frozen(expected) == frozen(new):
        return False
    # Receipt entry 2 is the only accepted change to a generation-8 frozen
    # section: the recorded sentence revision, exactly.
    return frozen(remigrate(expected, profile)) != frozen(new)


def leaves(body: str) -> list[tuple[tuple[str, ...], str]]:
    """Each (H2, H3, H4) heading path and its own text, outside code fences."""

    return _leaves(body)[1]


def _commit_exists(root, revision: str) -> bool:
    import subprocess

    try:
        result = subprocess.run(
            ["git", "-C", str(root), "cat-file", "-e", f"{revision}^{{commit}}"],
            capture_output=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0


def receipt_commit_findings(registry, repo_root) -> list[dict]:
    """The receipt's base commit must resolve where the template's history is.

    A derived project or an isolated copy lacks the template's own history,
    shown by its first numbering generation's base revision, and cannot check.
    """

    identity = registry.identity_controls
    if (
        identity is None
        or not identity.form_base_commit
        or not identity.lineage_base_commit
        or not _commit_exists(repo_root, identity.lineage_base_commit)
        or _commit_exists(repo_root, identity.form_base_commit)
    ):
        return []
    return [
        {
            "actual": identity.form_base_commit,
            "expected": "a commit in this repository's history",
            "message": "The form-migration receipt's base commit does not resolve.",
        }
    ]
