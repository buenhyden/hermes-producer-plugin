"""Small immutable types shared by lifecycle validators."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

try:
    from .form_generations import generation7_view
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import generation7_view

if TYPE_CHECKING:
    try:
        from .document_contract_types import Diagnostic
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from document_contract_types import Diagnostic


ACCEPTANCE_ID = re.compile(r"\bAC-(?:[0-9]{4}-[0-9]{2,3}|[0-9]+)\b(?!-[0-9])")


def acceptance_identity(spec_id: str, value: str) -> tuple[str, str] | None:
    """Bind a local criterion or its retained display spelling to one Spec."""

    owner = re.fullmatch(r"SPEC-([0-9]{4})", spec_id)
    if owner is None:
        return None
    local = re.fullmatch(r"AC-([0-9]{4})", value)
    qualified = re.fullmatch(rf"AC-{owner[1]}-([0-9]{{2,3}})", value)
    matched = local or qualified
    if matched is None or int(matched[1]) == 0:
        return None
    return spec_id, f"AC-{int(matched[1]):04d}"


def _relation_identity(value: str | None) -> str | None:
    if value is None or not value.startswith("["):
        return value
    try:
        typed = json.loads(value)
    except ValueError:
        return value
    return (
        typed[0]
        if isinstance(typed, list) and len(typed) == 1 and isinstance(typed[0], str)
        else value
    )


def _section(body: str, heading: str) -> str:
    body = generation7_view(body)
    match = re.search(rf"(?ms)^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)", body)
    return match.group(1) if match else ""


def _authored(value: str) -> bool:
    stripped = re.sub(r"(?s)<!--.*?-->", "", value).strip()
    return bool(stripped and not re.search(r"\{\{|\b(?:TODO|TBD)\b", stripped))


@dataclass(frozen=True)
class TaskCancellationObservation:
    source: str
    has_cancelled_item: bool


@dataclass(frozen=True)
class LifecycleDocument:
    path: str
    profile_id: str
    status: str
    owner: str
    last_updated: date
    related_paths: tuple[str, ...]
    h2_sections: tuple[str, ...]
    stable_identity: str | None = None
    relationship_values: tuple[tuple[str, str], ...] = ()
    component: str | None = None
    conditional_values: tuple[tuple[str, str], ...] = ()
    body: str = ""
    task_cancellation: TaskCancellationObservation | None = None


def lifecycle_diagnostic(
    code: str,
    *,
    path: str,
    actual: object | None,
    expected: object | None,
    message: str,
) -> Diagnostic:
    """Create one consistently attributed lifecycle diagnostic."""

    try:
        from .document_contract_types import Diagnostic
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from document_contract_types import Diagnostic

    return Diagnostic(
        code=code,
        path=path,
        profile=None,
        actual=actual,
        expected=expected,
        contract="document-lifecycle-contract",
        template=None,
        fixable=False,
        message=message,
    )


__all__ = (
    "ACCEPTANCE_ID",
    "acceptance_identity",
    "LifecycleDocument",
    "lifecycle_diagnostic",
)


# Stages 01-03 hold current authority only; a replaced or abandoned document
# leaves the tree for Git history. A cancelled Task may stay in a live package.
CURRENT_ONLY_STAGES = (
    "docs/01.requirements/",
    "docs/02.architecture/",
    "docs/03.specs/",
)
NONCURRENT_STATUSES = frozenset(
    {"superseded", "deprecated", "retired", "rejected", "cancelled"}
)


def noncurrent_status_findings(
    documents: tuple[LifecycleDocument, ...],
) -> list[Diagnostic]:
    return [
        lifecycle_diagnostic(
            "LIFECYCLE_NONCURRENT_STATUS",
            path=document.path,
            actual=document.status,
            expected="a current status; remove the document and keep it in Git history",
            message="Stages 01-03 cannot hold a superseded, deprecated, retired, rejected or cancelled document.",
        )
        for document in documents
        if document.path.startswith(CURRENT_ONLY_STAGES)
        and document.status in NONCURRENT_STATUSES
        and not (document.profile_id == "sdlc:task" and document.status == "cancelled")
    ]
