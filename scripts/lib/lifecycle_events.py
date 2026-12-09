"""Changed-document checks: declared transition events and document revisions.

A status move may change only the front matter keys its Registry event
declares, and must leave the evidence that event names. A governed document
whose own content changed must raise its `version` (Documentation Protocol
section 4; Versioning). Status, `updated` and `version` themselves are not
content, and neither are the keys the move's declared event may change, so a
status move alone needs no new version. A lower `version` is a downgrade and
is rejected whether or not the content changed.

These checks run before a commit against `HEAD`; `range_findings` and the
`--base` command line compare a committed range for hosted wiring.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

try:
    from .document_contract_types import DocumentProfile, ScalarValue
    from .frontmatter_parsing import parse_frontmatter, parse_profile_frontmatter
    from .lifecycle_task_transitions import (
        enters_task_execution,
        fresh_parent_approval,
        requires_resume_evidence,
        resume_evidence_reason,
        resumed_items,
        task_has_approved_parents,
    )
    from .semver_rules import historical_document_version, parse_document_version
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from document_contract_types import DocumentProfile, ScalarValue
    from frontmatter_parsing import parse_frontmatter, parse_profile_frontmatter
    from lifecycle_task_transitions import (
        enters_task_execution,
        fresh_parent_approval,
        requires_resume_evidence,
        resume_evidence_reason,
        resumed_items,
        task_has_approved_parents,
    )
    from semver_rules import historical_document_version, parse_document_version

_BOOKKEEPING = {"status", "updated", "version"}
_TASK_APPROVAL_RECEIPT = "Task approval receipt"


@dataclass
class _MergeDocument:
    profile: DocumentProfile
    source: str
    parent_sources: dict[str, str] = field(default_factory=dict)


def _split(text: str) -> tuple[dict[str, ScalarValue], str]:
    parsed, _ = parse_frontmatter(text, path="")
    return (parsed.fields, parsed.body) if parsed else ({}, text)


def _value(field: ScalarValue | None) -> str:
    return field.value if field is not None else ""


def _present(item: str, keys: dict[str, ScalarValue], body: str) -> bool:
    """A non-empty front matter key, or a non-empty section of that name."""

    if item in keys:
        return bool(_value(keys[item]))
    try:
        from .common_document import _HEADING, _visible_lines, role_view
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from common_document import _HEADING, _visible_lines, role_view
    lines = _visible_lines(role_view(body))
    for index, line in enumerate(lines):
        match = _HEADING.fullmatch(line)
        if not match or not 2 <= len(match[1]) <= 4 or match[2] != item:
            continue
        level = len(match.group(1))
        for following in lines[index + 1 :]:
            deeper = _HEADING.fullmatch(following)
            if deeper and len(deeper.group(1)) <= level:
                break
            if following.strip() and not following.lstrip().startswith("<!--"):
                return True
    return False


def transition_event_reason(profile, before: str, after: str) -> str | None:
    """Why a declared status move is not the event the Registry describes."""

    events = getattr(profile, "transition_events", None) or {}
    old, _ = _split(before)
    new, body = _split(after)
    edge = (_value(old.get("status")), _value(new.get("status")))
    if not events or edge[0] == edge[1] or edge not in events:
        return None
    event = events[edge]
    allowed = set(event["changed_fields"]) | _BOOKKEEPING
    changed = sorted(key for key in set(old) | set(new) if old.get(key) != new.get(key))
    extra = [key for key in changed if key not in allowed]
    if extra:
        return f"the {edge[0]}>{edge[1]} event may not change {extra}"
    missing = [
        item
        for item in event["evidence"]
        if item != _TASK_APPROVAL_RECEIPT and not _present(item, new, body)
    ]
    if missing:
        return f"the {edge[0]}>{edge[1]} event leaves no evidence {missing}"
    return None


def transition_receipt_reason(
    registry,
    profile,
    before: str,
    after: str,
    *,
    root: Path,
    path: str,
    base: str = "HEAD",
    revision: str | None = None,
) -> str | None:
    """Require fresh Task evidence on transitions whose authored Registry asks for it."""
    old, _ = _split(before)
    new, _ = _split(after)
    edge = (_value(old.get("status")), _value(new.get("status")))
    evidence = (profile.transition_events or {}).get(edge, {}).get("evidence", ())
    if _TASK_APPROVAL_RECEIPT in evidence and not fresh_parent_approval(
        root,
        path,
        _value(new.get("artifact_id")),
        "->".join(edge),
        registry.lifecycle_controls.authorization,
        base,
        revision,
    ):
        return "the authority transition requires a current Task approval receipt"
    if profile.id != "sdlc:task":
        return None
    if requires_resume_evidence(profile, *edge):
        return resume_evidence_reason(root, path, before, after, revision=revision)
    if edge == ("", "") and any(
        requires_resume_evidence(profile, "blocked", target)
        for target in ("ready", "in-progress")
    ):
        affected_items = tuple(
            item
            for item, _ in resumed_items(
                profile, _item_states(before), _item_states(after)
            )
        )
        if affected_items:
            return resume_evidence_reason(
                root, path, before, after, affected_items, revision
            )
    old_states = _item_states(before) if edge == ("", "") else (("task", edge[0]),)
    new_states = _item_states(after) if edge == ("", "") else (("task", edge[1]),)
    if enters_task_execution(old_states, new_states) and not task_has_approved_parents(
        root, path, revision
    ):
        return "the Task transition requires approved Spec and Plan"
    return None


def _item_states(text: str) -> tuple[tuple[str, str], ...]:
    try:
        from .task_generation7 import effective_task_v7
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from task_generation7 import effective_task_v7
    return effective_task_v7(text, shape_only=True).item_states


def unchanged_version_reason(
    before: str,
    after: str,
    profile=None,
    *,
    path: str = "",
    previous_path: str | None = None,
    single_revision: bool = False,
    monotonic_only: bool = False,
) -> str | None:
    """Why a content change that keeps or lowers `version` is not a revision."""

    parsing_profile = (
        profile if getattr(profile, "frontmatter_mode", None) == "agent-skill" else None
    )
    old_path = previous_path or path
    old, _ = parse_profile_frontmatter(before, path=old_path, profile=parsing_profile)
    if old is None and parsing_profile is not None:
        old, _ = parse_frontmatter(before, path=old_path)  # Historical flat Skills.
    new, _ = parse_profile_frontmatter(after, path=path, profile=parsing_profile)
    if (
        old is None
        or new is None
        or "version" not in old.fields
        or "version" not in new.fields
    ):
        return None
    previous_edition = old.fields["version"].value
    edition = new.fields["version"].value
    try:
        previous, prerelease = historical_document_version(previous_edition)
    except ValueError:
        return None  # Some historical documents predate version validation.
    try:
        current = parse_document_version(edition)
    except ValueError as error:
        return str(error)
    if current < previous:
        return f"version {edition} lowers {previous_edition}; a version never goes down"
    if monotonic_only:
        return None
    if single_revision:
        if current[0] > previous[0] and any(current[1:]):
            return "a MAJOR increment must reset MINOR and PATCH to zero"
        if current[0] == previous[0] and current[1] > previous[1] and current[2]:
            return "a MINOR increment must reset PATCH to zero"

    def state(document):
        status = document.fields.get("status")
        return status.value if status is not None else ""

    edge = (state(old), state(new))
    events = getattr(profile, "transition_events", None) or {}
    declared = set(events[edge]["changed_fields"]) if edge in events else set()
    ignored = _BOOKKEEPING | declared

    def content(document):
        return (
            {k: v.raw for k, v in document.fields.items() if k not in ignored},
            document.body,
        )

    if content(old) == content(new):
        return None
    if current == previous and not prerelease:
        return (
            f"content changed but version {edition} does not raise {previous_edition}"
        )
    return None


def range_findings(
    root: Path, base: str, head: str = "HEAD", *, replay: bool = False, registry=None
) -> list[str]:
    """The revision and event checks over a committed `base..head` range."""

    try:
        from .document_contracts import load_registry
        from .lifecycle_transitions import _run_git
        from .registry_parsing import _parse_registry_text
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from document_contracts import load_registry
        from lifecycle_transitions import _run_git
        from registry_parsing import _parse_registry_text

    registry_path = "docs/99.templates/registry.json"
    if registry is None:
        registry, _ = load_registry(root / registry_path, repo_root=root)
    if registry is None:
        return ["the candidate Registry could not be read"]
    # Compare from where head left base, so a base that moved ahead is not
    # read as head undoing its changes (review M10).
    resolved = _run_git(
        root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}"
    )
    if resolved is None:
        return [
            (
                f"base ref {base} is not available in this clone; fetch it first "
                "(for example `git fetch origin dev`) and rerun"
            )
        ]
    head_commit = _run_git(
        root, "rev-parse", "--verify", "--end-of-options", f"{head}^{{commit}}"
    )
    if head_commit is None:
        return [f"head ref {head} is not available in this clone"]
    base, head = resolved.stdout.strip(), head_commit.stdout.strip()
    fork = _run_git(root, "merge-base", base, head)
    if fork is None:
        return [f"range {base}..{head} has no merge base"]
    if not replay:
        return _revision_findings(root, registry, fork.stdout.strip(), head)
    commits = _run_git(
        root,
        "rev-list",
        "--reverse",
        "--topo-order",
        "--parents",
        f"{base}..{head}",
    )
    if commits is None:
        return [f"authored commits in {base}..{head} are unavailable"]
    findings = _revision_findings(
        root, registry, fork.stdout.strip(), head, monotonic_only=True
    )

    @lru_cache(maxsize=16)
    def historical_registry(source: str):
        return _parse_registry_text(source, source_path=registry_path, historical=True)

    for line in commits.stdout.splitlines():
        commit, *parents = line.split()
        if not parents:
            return [f"an authored commit in {base}..{head} has no comparable parent"]
        source = _run_git(root, "show", f"{commit}:{registry_path}")
        if source is None:
            return [f"the authored Registry at {commit} is unavailable"]
        authored_registry, errors = historical_registry(source.stdout)
        if authored_registry is None or errors:
            return [f"the authored Registry at {commit} could not be read"]
        single_revision = len(parents) == 1
        merge_documents = None if single_revision else {}
        for parent in parents:
            findings.extend(
                _revision_findings(
                    root,
                    authored_registry,
                    parent,
                    commit,
                    single_revision=single_revision,
                    monotonic_only=not single_revision,
                    merge_documents=merge_documents,
                )
            )
        if merge_documents:
            findings.extend(
                _merge_transition_findings(
                    root, authored_registry, commit, parents, merge_documents
                )
            )
    return list(dict.fromkeys(findings))


def _revision_findings(
    root,
    registry,
    base,
    head,
    *,
    single_revision=False,
    monotonic_only=False,
    merge_documents: dict[str, _MergeDocument] | None = None,
):
    try:
        from .document_projection import _path_profiles
        from .lifecycle_transitions import _parse_diff_name_status, _run_git
        from .registry_loading import resolve_profile
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from document_projection import _path_profiles
        from lifecycle_transitions import _parse_diff_name_status, _run_git
        from registry_loading import resolve_profile

    changed = _run_git(
        root, "diff", "--name-status", "-z", "-M", base, head, "--", "*.md", "*.mdx"
    )
    changes = _parse_diff_name_status(changed.stdout) if changed is not None else None
    if changes is None:
        return [f"range {base}..{head} is unavailable"]
    findings: list[str] = []
    for change in changes:
        if change.kind not in {"modified", "renamed"}:
            continue
        new_path = change.path
        old_path = change.old_path or new_path
        if new_path.startswith("docs/99.templates/02.templates/"):
            continue  # A template's version is the seed of new documents.
        candidates = _path_profiles(registry, new_path)
        if not candidates:
            continue
        before = _run_git(root, "show", f"{base}:{old_path}")
        after = _run_git(root, "show", f"{head}:{new_path}")
        if before is None or after is None:
            findings.append(f"{new_path}: revision text is unavailable")
            continue
        profile = candidates[0] if len(candidates) == 1 else None
        if profile is None:
            fields, _ = _split(after.stdout)
            profile, _ = resolve_profile(
                registry, path=new_path, fields={"type": _value(fields.get("type"))}
            )
        if profile is None or profile.frontmatter_mode == "absent":
            continue
        reasons = [
            unchanged_version_reason(
                before.stdout,
                after.stdout,
                profile,
                path=new_path,
                previous_path=old_path,
                single_revision=single_revision,
                monotonic_only=monotonic_only,
            )
        ]
        if merge_documents is not None and _governs_merge_transitions(profile):
            document = merge_documents.setdefault(
                new_path, _MergeDocument(profile, after.stdout)
            )
            document.parent_sources[base] = before.stdout
        if single_revision:
            reasons.append(
                transition_receipt_reason(
                    registry,
                    profile,
                    before.stdout,
                    after.stdout,
                    root=root,
                    path=new_path,
                    base=base,
                    revision=head,
                )
            )
        if not single_revision and not monotonic_only:
            reasons.append(
                transition_event_reason(profile, before.stdout, after.stdout)
            )
        for reason in reasons:
            if reason:
                findings.append(f"{new_path}: {reason}")
    return findings


def _governs_merge_transitions(profile: DocumentProfile) -> bool:
    return any(
        _TASK_APPROVAL_RECEIPT in event["evidence"]
        or requires_resume_evidence(profile, *edge)
        for edge, event in profile.transition_events.items()
    )


def _merge_transition_findings(root, registry, commit, parents, documents):
    for path, document in documents.items():
        sources = tuple(_matching_merge_parent_sources(root, parents, path, document))
        if not sources:
            continue
        after = document.source
        profile = document.profile
        target = _value(_split(after)[0].get("status"))
        if target:
            states = tuple(
                (base, source, _value(_split(source)[0].get("status")))
                for base, source in sources
            )

            def receipt(
                base, source, _status, *, profile=profile, after=after, path=path
            ):
                return transition_receipt_reason(
                    registry,
                    profile,
                    source,
                    after,
                    root=root,
                    path=path,
                    base=base,
                    revision=commit,
                )

            reason = _merge_edge_reason(profile, states, target, receipt)
            if reason:
                yield f"{path}: {reason}"
        elif profile.id == "sdlc:task":
            for reason in _merge_item_findings(
                root, profile, path, commit, after, sources
            ):
                yield f"{path}: {reason}"


def _merge_item_findings(root, profile, path, commit, after, sources):
    parent_items = [
        (base, source, dict(_item_states(source))) for base, source in sources
    ]
    for item, target in _item_states(after):
        states = tuple(
            (base, source, items[item])
            for base, source, items in parent_items
            if item in items
        )
        if not states:
            continue

        def receipt(_base, source, status, *, target=target, item=item):
            if requires_resume_evidence(profile, status, target):
                return resume_evidence_reason(
                    root, path, source, after, (item,), commit
                )
            return None

        reason = _merge_edge_reason(profile, states, target, receipt)
        if reason:
            yield f"{item}: {reason}"


def _merge_edge_reason(profile, states, target, receipt):
    """Accept retained states and novel states with a proven parent edge."""
    if any(source == target for _, _, source in states):
        return None
    blocked = tuple(
        entry for entry in states if requires_resume_evidence(profile, entry[2], target)
    )
    findings = []
    # A novel state must address a blocker for this same Task or Item.
    for base, content, source in blocked or states:
        if target not in profile.transitions.get(source, ()):
            continue
        reason = receipt(base, content, source)
        if reason is None:
            return None
        findings.append(reason)
    return next(
        iter(findings), f"the merge has no declared parent transition to {target}"
    )


def _matching_merge_parent_sources(root, parents, path, document):
    try:
        from .lifecycle_transitions import _run_git
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from lifecycle_transitions import _run_git

    fields, _ = _split(document.source)
    keys = ("type", "artifact_id")
    expected = tuple(_value(fields.get(key)) for key in keys)
    if not all(expected):
        return
    for parent in parents:
        source = document.parent_sources.get(parent)
        if source is None:
            unchanged = _run_git(root, "show", f"{parent}:{path}")
            source = unchanged.stdout if unchanged is not None else ""
        former, _ = _split(source)
        if tuple(_value(former.get(key)) for key in keys) == expected:
            yield parent, source


if __name__ == "__main__":  # pragma: no cover - command line
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", default="HEAD")
    arguments = parser.parse_args()
    found = range_findings(
        Path(__file__).resolve().parents[2], arguments.base, arguments.head
    )
    for item in found:
        print(f"  ERROR: {item}")
    print(f"diagnostics={len(found)}")
    raise SystemExit(1 if found else 0)
