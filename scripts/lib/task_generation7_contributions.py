"""Verified cross-Task RED/GREEN contribution for generation-seven TDD."""

from __future__ import annotations

from pathlib import Path

try:
    from . import git_lineage
    from .archive_history import revision_regular_text
    from .document_path_binding import _package_structure
    from .frontmatter_parsing import parse_frontmatter
    from .task_evidence import _section
    from .task_generation7_rows import (
        EvidenceRow,
        QUALIFIED_EVIDENCE,
        criterion_rows_v7,
        evidence_rows_v7,
    )
    from .task_generation7_items import live_work_units_v7
except ImportError:
    import git_lineage
    from archive_history import revision_regular_text
    from document_path_binding import _package_structure
    from frontmatter_parsing import parse_frontmatter
    from task_evidence import _section
    from task_generation7_rows import (
        EvidenceRow,
        QUALIFIED_EVIDENCE,
        criterion_rows_v7,
        evidence_rows_v7,
    )
    from task_generation7_items import live_work_units_v7


def qualified_tdd_pair(
    ref: str,
    criterion: str,
    root: Path,
    path: Path,
    revision: str | None = None,
) -> tuple[EvidenceRow, EvidenceRow] | None:
    """Return an actual peer FAIL→PASS pair only after peer semantic/history proof."""
    ref = git_lineage.current_id(root, ref)
    match = QUALIFIED_EVIDENCE.fullmatch(ref)
    if match is None or not path.is_relative_to(root):
        return None
    package = path.parent.parent
    if match.group(1)[:9] != f"SPEC-{package.name[:4]}":
        return None
    paths, issues = _package_structure(root, package, revision)
    if issues:
        return None
    try:
        from .task_generation7 import (
            _history_preserved,
            _resolution_map,
            _refs,
        )
    except ImportError:
        from task_generation7 import (
            _history_preserved,
            _resolution_map,
            _refs,
        )
    for peer in paths:
        if peer.name == path.name:  # peers may come from a pre-cutover `tasks/`
            continue
        source = (
            revision_regular_text(root, revision, peer.relative_to(root).as_posix())
            if revision
            else peer.read_text(encoding="utf-8")
            if peer.is_file() and not peer.is_symlink()
            else None
        )
        parsed, errors = (
            parse_frontmatter(source, path=peer.as_posix()) if source else (None, ())
        )
        if (
            parsed is None
            or errors
            or parsed.fields.get("artifact_id") is None
            or parsed.fields["artifact_id"].value != match.group(1)
            or parsed.fields.get("status")
            and parsed.fields["status"].value == "cancelled"
        ):
            continue
        live_units = live_work_units_v7(source)
        if live_units is None:
            return None
        evidence, evidence_valid = evidence_rows_v7(parsed.body)
        decisions, decisions_valid = criterion_rows_v7(parsed.body)
        if not evidence_valid or not decisions_valid and decisions:
            return None
        review = _section(parsed.body, "Review and Completion") or ""
        resolved, resolution_issues = _resolution_map(
            evidence, decisions, review, root, peer, revision
        )
        if resolution_issues or not _history_preserved(root, peer, revision, evidence):
            return None
        for index, green in enumerate(evidence):
            if (
                green.evidence != match.group(2)
                or green.result != "PASS"
                or green.required != "true"
                or criterion not in _refs(green.criteria)
                or green.work_unit not in live_units
            ):
                continue
            for old_id in _refs(green.resolves):
                if (
                    old_id == "none"
                    or old_id not in resolved
                    or resolved[old_id] != green
                ):
                    continue
                for red in evidence[:index]:
                    if (
                        red.evidence == old_id
                        and red.result == "FAIL"
                        and red.required == "true"
                        and red.work_unit == green.work_unit
                        and set(_refs(red.criteria)) == set(_refs(green.criteria))
                    ):
                        return red, green
        return None
    return None
