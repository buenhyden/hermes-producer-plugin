"""Fail-closed check that Spec or Plan authority changed since Task proof."""

from __future__ import annotations

import re
import subprocess

from pathlib import Path

try:
    from . import git_lineage
    from .archive_history import revision_regular_text
    from .document_projection import _visible_markdown
    from .frontmatter_parsing import parse_frontmatter
    from .task_evidence import _section
    from .form_generations import FROZEN, frozen_changed
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
    from archive_history import revision_regular_text
    from document_projection import _visible_markdown
    from frontmatter_parsing import parse_frontmatter
    from task_evidence import _section
    from form_generations import FROZEN, frozen_changed


def _proof_before(root: Path, proof: str, base: str) -> bool:
    return (
        subprocess.run(
            ["git", "merge-base", "--is-ancestor", proof, base],
            cwd=root,
            capture_output=True,
            check=False,
        ).returncode
        == 0
    )


def authority_changed_since_task(
    root: Path,
    authority: Path,
    task: Path,
    task_revision: str,
    revision: str | None = None,
) -> bool:
    relatives = tuple(item.relative_to(root).as_posix() for item in (authority, task))
    proven = git_lineage.proven_at_base(root, relatives) if revision is None else None
    # A proof rebased past the conversion is already read in current paths.
    if proven is not None and _proof_before(root, task_revision, proven[0]):
        base, (old_authority, old_task) = proven
        with git_lineage.disabled():
            return authority_changed_since_task(
                root,
                root / old_authority,
                root / old_task,
                task_revision,
                base,
            )
    former = git_lineage.run(
        ["git", "show", f"{task_revision}:{authority.relative_to(root).as_posix()}"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    if former.returncode:
        return True
    old, errors = parse_frontmatter(former.stdout, path=authority.as_posix())
    current_text = (
        revision_regular_text(root, revision, authority.relative_to(root).as_posix())
        if revision
        else authority.read_text(encoding="utf-8")
    )
    if current_text is None:
        return True
    current, current_errors = parse_frontmatter(current_text, path=authority.as_posix())
    if old is None or current is None or errors or current_errors:
        return True
    kind = "plan" if authority.name == "plan.md" else "spec"
    moved = frozen_changed(old.body, current.body, f"sdlc:{kind}", FROZEN[kind])
    if moved:
        return True
    headings = (
        ("Scope",)
        if authority.name == "plan.md"
        else ("Scope", "Contracts", "Acceptance Criteria")
    )
    normalize = lambda body, heading: re.sub(
        r"\bAC-[0-9]+:\s*", "", _section(_visible_markdown(body), heading) or ""
    ).strip()
    changed_units = False
    if authority.name == "plan.md":
        try:
            from .task_generation7 import section_h3, table_rows_v7, PLAN_COLUMNS
        except ImportError:
            from task_generation7 import section_h3, table_rows_v7, PLAN_COLUMNS
        old_units, old_valid = table_rows_v7(
            section_h3(old.body, "Work Breakdown", "Work Units"), PLAN_COLUMNS
        )
        current_units, current_valid = table_rows_v7(
            section_h3(current.body, "Work Breakdown", "Work Units"), PLAN_COLUMNS
        )
        changed_units = not old_valid or not current_valid or old_units != current_units
    return changed_units or (
        moved is None
        and any(
            normalize(old.body, heading) != normalize(current.body, heading)
            for heading in headings
        )
    )
