"""Judge a changed Task's lifecycle movement against its `HEAD` version.

Extracted from `lifecycle_transitions` unchanged in behavior. Issued Execution
Items keep their IDs and mode, a terminal Task never reopens or issues Items, a
completed Task's acceptance stays frozen, and each Item follows the Task graph.
The caller turns a returned reason into its unresolved diagnostic.
"""

from __future__ import annotations

import re
from pathlib import Path

try:
    from .approval_text import non_consent
    from .archive_history import revision_regular_text
    from .document_path_binding import _package_structure
    from .form_generations import generation7_view
    from .frontmatter_parsing import parse_frontmatter
    from .markdown_links import visible_markdown
    from .policy_paths import names_approval_authority
    from .task_generation7_rows import section_h3, table_rows_v7
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from approval_text import non_consent
    from archive_history import revision_regular_text
    from document_path_binding import _package_structure
    from form_generations import generation7_view
    from frontmatter_parsing import parse_frontmatter
    from markdown_links import visible_markdown
    from policy_paths import names_approval_authority
    from task_generation7_rows import section_h3, table_rows_v7


def task_authorization_rows(source, control):
    """Read a current Task's registered authorization table."""
    section = section_h3(source, "Inputs and Authorization", control["heading"])
    return table_rows_v7(section, tuple(control["columns"]))


def fresh_parent_approval(
    root: Path,
    path: str,
    artifact: str,
    edge: str,
    control,
    base: str,
    revision: str | None,
) -> bool:
    """Find one newly recorded approval of this existing Spec or Plan move."""
    if not control:
        return False
    tasks, problems = _package_structure(root, (root / path).parent, revision)
    columns = control["columns"]
    required = {"Artifact", "Path", "Approving instruction", "Authority", "Evidence"}
    if problems or set(columns) != required:
        return False
    receipts = []
    for task in tasks:
        relative = task.relative_to(root).as_posix()
        try:
            current = (
                revision_regular_text(root, revision, relative)
                if revision
                else task.read_text(encoding="utf-8")
            )
        except (OSError, UnicodeError):
            return False
        parsed, _ = parse_frontmatter(current or "", path=relative)
        if parsed is None or (
            "status" in parsed.fields
            and parsed.fields["status"].value in {"cancelled", "completed"}
        ):
            continue
        rows, valid = task_authorization_rows(current, control)
        previous = revision_regular_text(root, base, relative) or ""
        retained, _ = task_authorization_rows(previous, control)
        if not valid:
            continue
        for row in rows:
            if row in retained:
                continue
            receipt = dict(zip(columns, row))
            if receipt["Artifact"] != artifact or receipt["Path"] != edge:
                continue
            instruction = receipt["Approving instruction"]
            evidence = re.search(r"docs/[^\s)]+\.md", receipt["Evidence"])
            if (
                not re.search(r"\{\{|\b(?:TODO|TBD)\b", instruction)
                and not non_consent(instruction, root)
                and names_approval_authority(receipt["Authority"])
                and evidence is not None
                and evidence.group() == relative
            ):
                receipts.append(receipt)
    return len(receipts) == 1


def _resume_notes(before: str, after: str) -> tuple[str, ...]:
    """Read new authored resume notes in the Task's blocker record."""
    old = section_h3(before, "Work Log", "Blockers") or ""
    new = section_h3(after, "Work Log", "Blockers") or ""
    pattern = r"^\s*[-+* ]*(?:resume(?:d)?|재개)\**\s*[:：][* ]*\S"
    return tuple(
        line
        for line in set(new.splitlines()) - set(old.splitlines())
        if re.search(pattern, line, re.IGNORECASE)
        and not re.search(r"\{\{|\b(?:TODO|TBD)\b", line)
    )


def requires_resume_evidence(profile, source: str, target: str) -> bool:
    event = (profile.transition_events or {}).get((source, target), {})
    return (
        source == "blocked"
        and target in {"ready", "in-progress"}
        and "Blockers and Decisions" in event.get("evidence", ())
    )


def task_has_approved_parents(
    root: Path, path: str, revision: str | None = None
) -> bool:
    """Check current parent authority and the actual issued Task membership."""
    try:
        from .spec_plan_authority import package_execution_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from spec_plan_authority import package_execution_view
    try:
        parents = package_execution_view(root, root / path, revision)
    except (OSError, UnicodeError):
        return False
    return (
        parents.parent_authority_statuses == ("approved", "approved")
        and root / path in parents.task_paths
    )


def enters_task_execution(before, after) -> bool:
    """Ready, execution and completion entries need present parent authority."""
    previous = dict(before)
    return any(
        state in {"ready", "in-progress", "completed"} and previous.get(item) != state
        for item, state in after
    )


def resume_evidence_reason(
    root: Path,
    path: str,
    before: str,
    after: str,
    affected_items: tuple[str, ...] = (),
    revision: str | None = None,
) -> str | None:
    notes = _resume_notes(before, after)
    for item in affected_items:
        pattern = rf"(?<![\w-]){re.escape(item)}(?![\w-])"
        if not any(re.search(pattern, note) for note in notes):
            return f"{item} requires fresh resume evidence in Blockers and Decisions"
    if not notes:
        return "the resume transition requires fresh resume evidence in Blockers and Decisions"
    if not task_has_approved_parents(root, path, revision):
        return "the resume transition requires approved Spec and Plan"
    return None


def resumed_items(profile, before, after) -> tuple[tuple[str, str], ...]:
    previous = dict(before)
    return tuple(
        (item, status)
        for item, status in after
        if requires_resume_evidence(profile, previous.get(item, ""), status)
    )


def _acceptance_section(source: str) -> str:
    heading = "Criterion Acceptance"
    match = re.search(
        rf"(?ms)^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)",
        visible_markdown(generation7_view(source), preserve_inline_code=True),
    )
    return match.group(1).strip() if match else ""


def task_movement(
    root: Path,
    path: str,
    previous_path: str,
    previous_text: str,
    previous,
    declared,
    current_text: str | None,
    initial_statuses: frozenset[str],
) -> tuple[str | None, bool]:
    """Return `(unresolved reason, items_govern)` for one changed Task.

    `items_govern` is true when issued Items, not the aggregate, carry the
    movement, so the caller skips the aggregate status check.
    """
    try:
        from .spec_plan_authority import select_contract_generation
        from .task_effective import effective_task
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from spec_plan_authority import select_contract_generation
        from task_effective import effective_task
    try:
        before_generation = select_contract_generation(
            root, root / previous_path, "HEAD"
        )
        after_generation = select_contract_generation(root, root / path)
    except ValueError as error:
        return str(error), False
    before = effective_task(
        previous_text,
        generation=before_generation,
        root=root,
        path=root / previous_path,
        revision="HEAD",
        task_targets=previous.profile.targets,
    )
    after = effective_task(
        current_text or "",
        generation=after_generation,
        root=root,
        path=root / path,
        task_targets=declared.profile.targets,
    )
    if (
        not before.valid
        or not after.valid
        or (
            bool(before.item_ids) != bool(after.item_ids)
            or not set(before.item_ids).issubset(after.item_ids)
        )
    ):
        return "issued Execution Item mode or IDs changed", False
    if before.state in {"completed", "cancelled"} and (
        set(after.item_ids) != set(before.item_ids) or after.state != before.state
    ):
        return "terminal Task cannot issue new Items or reopen", False
    old_items = dict(before.item_states)
    if previous.status == "completed" and _acceptance_section(
        previous_text
    ) != _acceptance_section(current_text or ""):
        return "completed Task Acceptance Criteria changed; issue a new Task", False
    for item_id, item_state in after.item_states:
        previous_item_state = old_items.get(item_id)
        if (
            previous_item_state is not None
            and item_state != previous_item_state
            and item_state
            not in declared.profile.transitions.get(previous_item_state, ())
        ):
            return (
                f"{item_id} has undeclared {previous_item_state}->{item_state} movement",
                False,
            )
        if previous_item_state is None and item_state not in initial_statuses:
            return f"{item_id} has no authorized initial {item_state} state", False
    affected = resumed_items(declared.profile, before.item_states, after.item_states)
    if affected:
        reason = resume_evidence_reason(
            root,
            path,
            previous_text,
            current_text or "",
            tuple(item for item, _ in affected),
        )
        if reason:
            return reason, False
    elif enters_task_execution(before.item_states, after.item_states) and not (
        task_has_approved_parents(root, path)
    ):
        return "the Task transition requires approved Spec and Plan", False
    return None, bool(after.item_ids)
