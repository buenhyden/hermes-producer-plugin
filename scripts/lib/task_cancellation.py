"""Approved Task cancellation and criterion reassignment proof."""

from __future__ import annotations

import json
import re

from pathlib import Path

try:
    from . import git_lineage
    from .archive_history import revision_regular_text
    from .document_path_binding import bound_reassignment_target
    from .document_projection import _visible_markdown
    from .form_generations import FROZEN, frozen_changed
    from .frontmatter_parsing import parse_frontmatter
    from .task_evidence import (
        _section,
        effective_task,
        historical_regular_blob,
    )
except ImportError:
    import git_lineage
    from archive_history import revision_regular_text
    from document_path_binding import bound_reassignment_target
    from document_projection import _visible_markdown
    from form_generations import FROZEN, frozen_changed
    from frontmatter_parsing import parse_frontmatter
    from task_evidence import (
        _section,
        effective_task,
        historical_regular_blob,
    )


def approved_cancelled_scope(
    root: Path,
    package: Path,
    paths: list[Path],
    revision: str | None = None,
    *,
    require_completion: bool = True,
) -> bool:
    """Bind every withdrawn AC to one specifically referenced approved scope."""

    for task_path in paths:
        task_text = (
            revision_regular_text(
                root, revision, task_path.relative_to(root).as_posix()
            )
            if revision
            else task_path.read_text(encoding="utf-8")
        )
        if task_text is None:
            return False
        parsed, errors = parse_frontmatter(task_text, path=task_path.as_posix())
        if parsed is None or errors or parsed.fields.get("cancellation") is None:
            return False
        try:
            receipt = json.loads(parsed.fields["cancellation"].value)
        except (ValueError, TypeError):
            return False
        if (
            not isinstance(receipt, dict)
            or set(receipt) != {"reason", "authorization_ref", "criteria_disposition"}
            or not all(
                isinstance(value, str) and value.strip() for value in receipt.values()
            )
        ):
            return False
        reference = receipt["authorization_ref"]
        match = re.fullmatch(
            r"(?:(?P<revision>[0-9a-f]{40,64}):)?(?P<path>docs/03\.specs/[^/]+/(?:spec|plan)\.md)",
            reference,
        )
        if match is None:
            return False
        relative, authority_revision = match.group("path"), match.group("revision")
        if relative not in {
            (package / "spec.md").relative_to(root).as_posix(),
            (package / "plan.md").relative_to(root).as_posix(),
        }:
            return False
        current = root / relative
        if revision is None and (current.is_symlink() or not current.is_file()):
            return False
        if authority_revision is None:
            source = (
                revision_regular_text(root, revision, relative)
                if revision
                else current.read_text(encoding="utf-8")
            )
        else:
            reachable = git_lineage.run(
                [
                    "git",
                    "merge-base",
                    "--is-ancestor",
                    authority_revision,
                    revision or "HEAD",
                ],
                cwd=root,
                capture_output=True,
                check=False,
            )
            if reachable.returncode or not historical_regular_blob(
                root, authority_revision, relative
            ):
                return False
            blob = git_lineage.run(
                ["git", "show", f"{authority_revision}:{relative}"],
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            if blob.returncode:
                return False
            source = blob.stdout
        authority, authority_errors = parse_frontmatter(source, path=relative)
        current_text = (
            revision_regular_text(root, revision, relative)
            if revision
            else current.read_text(encoding="utf-8")
        )
        current_authority, current_errors = (
            parse_frontmatter(current_text, path=relative)
            if current_text is not None
            else (None, ())
        )
        if (
            authority is None
            or current_authority is None
            or authority_errors
            or current_errors
        ):
            return False
        kind = "spec" if current.name == "spec.md" else "plan"
        if (
            authority.fields.get("type") is None
            or authority.fields["type"].value != f"sdlc/{kind}"
            or authority.fields.get("status") is None
            or authority.fields["status"].value
            not in {"approved", "in-progress", "blocked", "completed"}
        ):
            return False
        moved = frozen_changed(
            authority.body, current_authority.body, f"sdlc:{kind}", FROZEN[kind]
        )
        if moved or (
            moved is None
            and any(
                (_section(_visible_markdown(authority.body), heading) or "").strip()
                != (
                    _section(_visible_markdown(current_authority.body), heading) or ""
                ).strip()
                for heading in ("Scope", "Contracts", "Acceptance Criteria")
            )
        ):
            return False
        scope = "\n".join(
            (_section(_visible_markdown(authority.body), heading) or "")
            for heading in ("Scope", "Contracts", "Acceptance Criteria")
        )
        task_state = effective_task(
            task_text, root=root, path=task_path, revision=revision
        )
        cancelled_items = {
            item for item, state in task_state.item_states if state == "cancelled"
        }
        affected = (
            {
                criterion
                for item, criteria in task_state.item_acceptance
                if item in cancelled_items
                for criterion in criteria
            }
            if cancelled_items
            else set(task_state.acceptance_ids)
        )
        if (
            not task_state.valid
            or not affected
            or (task_state.state != "cancelled" and not cancelled_items)
        ):
            return False
        for criterion in affected:
            pattern = rf"(?im)^.*\b{re.escape(criterion)}\b.*(?:scope change|범위 변경).*?$|^.*(?:scope change|범위 변경).*\b{re.escape(criterion)}\b.*?$"
            if re.search(pattern, scope) and re.search(
                pattern, receipt["criteria_disposition"]
            ):
                continue
            columns = (
                "Work Unit",
                "Criteria",
                "Work",
                "Dependencies",
                "Task",
                "Verification",
            )
            try:
                from .task_generation7 import (
                    section_h3,
                    table_rows_v7,
                    accepted_criterion_v7,
                )
            except ImportError:
                from task_generation7 import (
                    section_h3,
                    table_rows_v7,
                    accepted_criterion_v7,
                )
            work_units, valid_units = table_rows_v7(
                section_h3(authority.body, "Work Breakdown", "Work Units"), columns
            )
            current_units, current_valid = table_rows_v7(
                section_h3(current_authority.body, "Work Breakdown", "Work Units"),
                columns,
            )
            if kind != "plan" or not valid_units or not current_valid:
                return False
            sibling_path = bound_reassignment_target(
                root,
                package,
                parsed.fields["artifact_id"].value,
                criterion,
                receipt["criteria_disposition"],
                work_units,
                revision,
            )
            if sibling_path is None or sibling_path != bound_reassignment_target(
                root,
                package,
                parsed.fields["artifact_id"].value,
                criterion,
                receipt["criteria_disposition"],
                current_units,
                revision,
            ):
                return False
            sibling_text = (
                revision_regular_text(
                    root, revision, sibling_path.relative_to(root).as_posix()
                )
                if revision
                else sibling_path.read_text(encoding="utf-8")
            )
            sibling = (
                effective_task(
                    sibling_text, root=root, path=sibling_path, revision=revision
                )
                if sibling_text
                else None
            )
            if (
                sibling is None
                or not sibling.valid
                or sibling.state == "cancelled"
                or criterion not in sibling.acceptance_ids
            ):
                return False
            if require_completion:
                try:
                    from .task_effective import (
                        _authority_changed_since_task,
                        _task_input_changed_since_proof,
                    )
                except ImportError:
                    from task_effective import (
                        _authority_changed_since_task,
                        _task_input_changed_since_proof,
                    )
            if require_completion and (
                not sibling.complete
                or not accepted_criterion_v7(sibling_text, criterion)
                or _task_input_changed_since_proof(
                    root, sibling_path, sibling_text, revision
                )
                or any(
                    _authority_changed_since_task(
                        root,
                        sibling_path.parent.parent / f"{name}.md",
                        sibling_path,
                        revision,
                    )
                    for name in ("spec", "plan")
                )
            ):
                return False
    return True
