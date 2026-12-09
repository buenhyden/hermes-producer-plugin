"""Check a G7 profile's initial status against its actual copy form."""

from __future__ import annotations

from pathlib import Path, PurePosixPath

try:
    from .document_contract_types import DocumentProfile
    from .frontmatter_parsing import parse_profile_frontmatter
except ImportError:  # direct scripts/lib import mode
    from document_contract_types import DocumentProfile
    from frontmatter_parsing import parse_profile_frontmatter


def validate_initial_status_form(
    profile: DocumentProfile,
    template_path: PurePosixPath,
    repo_root: Path,
    add,
    *,
    require_outer: bool = False,
    registry=None,
) -> None:
    """Require the declared initial value to equal the form's status scalar."""
    if profile.initial_status is None:
        return
    if registry is not None:
        try:
            from .common_document import common_contract_adopted
        except ImportError:
            from common_document import common_contract_adopted
        require_outer = common_contract_adopted(registry)
    try:
        text = (repo_root / template_path).read_text(encoding="utf-8")
        if profile.frontmatter_mode == "agent-skill":
            try:
                from .common_document import native_payload
            except ImportError:
                from common_document import native_payload
            text = native_payload(
                text,
                require_outer=require_outer,
                root=repo_root,
                profile_id=profile.id if require_outer else None,
                path=profile.template,
            )
    except (OSError, UnicodeError, ValueError):
        add(
            "REG_INVALID_INITIAL_STATUS",
            actual="unreadable form",
            expected=profile.initial_status,
            message="Initial status could not be checked against its form.",
            profile=profile,
        )
        return
    parsed, errors = parse_profile_frontmatter(
        text, path=profile.template, profile=profile, template=True
    )
    field = parsed.fields.get("status") if parsed is not None and not errors else None
    actual = field.value if field is not None else None
    if actual != profile.initial_status:
        add(
            "REG_INVALID_INITIAL_STATUS",
            actual=actual,
            expected=profile.initial_status,
            message="Declared initial status must equal the form status default.",
            profile=profile,
        )
