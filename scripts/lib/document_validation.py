"""Profile-selected document validation."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import json
import re

try:
    from .form_generations import READABLE_GENERATIONS, generation_tables
    from .form_generation_eleven import extension_findings, form_profile
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import READABLE_GENERATIONS, generation_tables
    from form_generation_eleven import extension_findings, form_profile

try:
    from .document_contract_types import *
    from .document_path_binding import _ambig, _normalized_repo_path, _posix_glob_match
    from .frontmatter_parsing import parse_profile_frontmatter
    from .registry_loading import resolve_profile
    from .repository_contracts import *
    from .document_diagnostics import *
    from .document_projection import *
    from .task_effective import effective_task
    from .spec_plan_authority import selected_package_registry, ContractSelectionError
    from .document_scalar_validation import _valid_iso8601_offset_datetime
    from .document_index_validation import canonical_documents_table, documents_section
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from document_contract_types import *
    from document_path_binding import _ambig, _normalized_repo_path, _posix_glob_match
    from frontmatter_parsing import parse_profile_frontmatter
    from registry_loading import resolve_profile
    from repository_contracts import *
    from document_diagnostics import *
    from document_projection import *
    from task_effective import effective_task
    from spec_plan_authority import selected_package_registry, ContractSelectionError
    from document_scalar_validation import _valid_iso8601_offset_datetime
    from document_index_validation import canonical_documents_table, documents_section

try:
    from .document_content import (
        _form_markdown,
        _native_diagnostic,
        _section_map,
        form_heading_findings,
        form_subsection_findings,
        h1_findings,
        condition_findings,
        form_table_findings,
        _substantive_section,
        _valid_date,
        _valid_version,
        _validate_native_content,
    )
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from document_content import (
        _form_markdown,
        _native_diagnostic,
        _section_map,
        form_heading_findings,
        form_subsection_findings,
        h1_findings,
        condition_findings,
        form_table_findings,
        _substantive_section,
        _valid_date,
        _valid_version,
        _validate_native_content,
    )


def _result(
    diagnostics: list[Diagnostic],
    *,
    parsed: ParsedDocument | None = None,
    parsed_for_history: bool = False,
) -> DocumentValidationResult:
    return DocumentValidationResult(tuple(diagnostics), parsed, parsed_for_history)


def validate_document_result(
    registry: DocumentRegistry,
    *,
    path: str,
    text: str,
    root: Path | None = None,
) -> DocumentValidationResult:
    """Validate a document and hand its same-contract parse to the caller."""

    selected_registry = registry
    if (
        registry.schema_version in READABLE_GENERATIONS
        and path.startswith("docs/03.specs/")
        and (
            path.endswith("/spec.md")
            or path.endswith("/plan.md")
            or "/01.tasks/" in path
            or "/tasks/" in path
        )
    ):
        candidate_root = root or Path(__file__).resolve().parents[2]
        if root is not None or (candidate_root / path).is_file():
            try:
                selected = selected_package_registry(
                    candidate_root, candidate_root / path
                )
            except ContractSelectionError as error:
                return _result(
                    [
                        Diagnostic(
                            code=error.code,
                            path=path,
                            profile=None,
                            actual=error.message,
                            expected="one Git-proven Spec/Plan contract generation",
                            contract=registry.human_contract,
                            template=None,
                            fixable=False,
                            message=error.message,
                        )
                    ]
                )
            selected_registry = registry if selected == registry else selected
            root = candidate_root
    result = _validate_document_result(
        selected_registry, path=path, text=text, root=root
    )
    return replace(result, validated_registry=selected_registry)


def validate_document(
    registry: DocumentRegistry,
    *,
    path: str,
    text: str,
    root: Path | None = None,
) -> list[Diagnostic]:
    """Preserve the public list-returning document validation API."""

    return list(
        validate_document_result(registry, path=path, text=text, root=root).diagnostics
    )


def read_diagnostic(
    path: str,
    registry: DocumentRegistry,
    error: OSError | UnicodeError,
) -> Diagnostic:
    """Report a selected document that cannot be read as UTF-8."""

    return Diagnostic(
        code="DOC_READ_ERROR",
        path=path,
        profile=None,
        actual=str(error),
        expected="readable UTF-8 file",
        contract=registry.human_contract,
        template=None,
        fixable=False,
        message="Selected document could not be read.",
    )


def _validate_document(
    registry: DocumentRegistry,
    *,
    path: str,
    text: str,
    identity: object | None = None,
    root: Path | None = None,
) -> list[Diagnostic]:
    """Preserve the identity-aware private list-returning API."""

    return list(
        _validate_document_result(
            registry, path=path, text=text, identity=identity, root=root
        ).diagnostics
    )


def _validate_document_result(
    registry: DocumentRegistry,
    *,
    path: str,
    text: str,
    identity: object | None = None,
    root: Path | None = None,
) -> DocumentValidationResult:
    """Validate one generated governed Markdown document."""

    normalized_path = _normalized_repo_path(path)
    if normalized_path is None:
        return _result(
            [
                Diagnostic(
                    code="DOC_UNSAFE_PATH",
                    path=path,
                    profile=None,
                    actual=path,
                    expected="normalized repository-relative POSIX path",
                    contract=registry.human_contract,
                    template=None,
                    fixable=False,
                    message="Document path is unsafe or not normalized.",
                )
            ]
        )
    template_profiles = [
        profile for profile in registry.profiles if profile.template == path
    ]
    if template_profiles:
        profile = template_profiles[0]
        return _result(
            [
                _document_diagnostic(
                    registry,
                    profile,
                    "DOC_TEMPLATE_AS_OUTPUT",
                    path=path,
                    actual=path,
                    expected=list(profile.targets),
                    fixable=False,
                    message="A registered template asset cannot be validated as generated output.",
                )
            ]
        )

    path_matches = [
        profile
        for profile in registry.profiles
        if any(_posix_glob_match(target, path) for target in profile.targets)
    ]
    native_matches = [
        profile
        for profile in path_matches
        if profile.exception_class == "native-format"
    ]
    if len(native_matches) > 1:
        return _result(
            [
                _native_diagnostic(
                    registry,
                    "DOC_NATIVE_AMBIGUOUS_PATH",
                    path=path,
                    actual=sorted(profile.id for profile in native_matches),
                    expected="exactly one native-format profile",
                    message="Generated native-format path resolves to multiple profiles.",
                )
            ]
        )
    if _ambig(path_matches, native_matches):
        return _result(
            [
                _native_diagnostic(
                    registry,
                    "DOC_AMBIGUOUS_PROFILE_PATH",
                    path=path,
                    actual=sorted(profile.id for profile in path_matches),
                    expected="exactly one profile matching the generated path",
                    message="Generated path resolves to multiple profiles.",
                )
            ]
        )
    if native_matches:
        return _result(
            _validate_native_content(
                registry,
                native_matches[0],
                path=path,
                text=text,
                template=False,
            )
        )

    parsed, diagnostics = parse_profile_frontmatter(
        text, path=path, profile=path_matches[0] if path_matches else None
    )
    if parsed is None:
        return _result(
            sorted(diagnostics, key=_document_sort_key), parsed_for_history=True
        )

    resolved_identity = identity
    if resolved_identity is None:
        resolved_identity, identity_diagnostics = _resolve_document_identity(
            registry,
            path=path,
            fields=parsed.fields,
        )
        if resolved_identity is None:
            return _result(
                sorted(
                    [
                        _identity_diagnostic(registry, item)
                        for item in identity_diagnostics
                    ],
                    key=_document_sort_key,
                ),
                parsed=parsed,
                parsed_for_history=True,
            )
    profile = next(
        (
            candidate
            for candidate in registry.profiles
            if candidate.id == resolved_identity.profile_id
        ),
        None,
    )
    if profile is None or resolved_identity.path != path:
        return _result(
            [
                Diagnostic(
                    code="DOC_IDENTITY_MISMATCH",
                    path=path,
                    profile=resolved_identity.profile_id
                    if profile is not None
                    else None,
                    actual=resolved_identity.path,
                    expected="identity resolved by the current registry for this path",
                    contract=registry.human_contract,
                    template=profile.template if profile is not None else None,
                    fixable=False,
                    message="Provided document identity does not match the current registry path.",
                )
            ],
            parsed=parsed,
            parsed_for_history=True,
        )

    result: list[Diagnostic] = [
        _identity_diagnostic(registry, diagnostic)
        for diagnostic in _document_identity_module().check_requirement_identity(
            resolved_identity, parsed.body
        )
    ]

    def add(
        code: str,
        *,
        actual: object | None,
        expected: object | None,
        fixable: bool,
        message: str,
    ) -> None:
        result.append(
            _document_diagnostic(
                registry,
                profile,
                code,
                path=path,
                actual=actual,
                expected=expected,
                fixable=fixable,
                message=message,
            )
        )

    try:
        from .common_document import validate_common_document
    except ImportError:
        from common_document import validate_common_document
    validate_common_document(
        registry, profile, text=text, path=path, root=root, add=add
    )

    if profile.id == "sdlc:task":
        effective = effective_task(
            text,
            generation=registry.schema_version,
            root=root,
            path=(root / path) if root is not None else None,
        )
        for issue in effective.issues:
            if not effective.valid or effective.state == "completed":
                add(
                    "DOC_TASK_EFFECTIVE_UNAVAILABLE",
                    actual=issue,
                    expected="valid Task state and satisfied completion evidence",
                    fixable=False,
                    message=issue,
                )

    keys = set(parsed.fields)
    status_value = parsed.fields.get("status")
    conditional_required = (
        profile.required_keys_by_status.get(status_value.value, ())
        if status_value is not None
        else ()
    )
    required = set(profile.required_keys) | set(conditional_required)
    optional = set(profile.optional_keys)
    forbidden = set(profile.forbidden_keys) | set(registry.forbidden_keys)
    for key in sorted(required - keys):
        add(
            "DOC_MISSING_KEY",
            actual=sorted(keys),
            expected=key,
            fixable=True,
            message=f"Required Frontmatter key {key!r} is missing.",
        )
    for key in sorted(keys & forbidden):
        add(
            "DOC_FORBIDDEN_KEY",
            actual=key,
            expected="omitted",
            fixable=True,
            message=f"Frontmatter key {key!r} is forbidden for this profile.",
        )
    for key in sorted(keys - required - optional - forbidden):
        add(
            "DOC_UNKNOWN_KEY",
            actual=key,
            expected=list(profile.required_keys + profile.optional_keys),
            fixable=True,
            message=f"Frontmatter key {key!r} is not registered for this profile.",
        )

    actual_canonical = tuple(
        key for key in parsed.key_order if key in registry.canonical_key_order
    )
    expected_canonical = tuple(
        key for key in registry.canonical_key_order if key in actual_canonical
    )
    if actual_canonical != expected_canonical:
        add(
            "DOC_INVALID_KEY_ORDER",
            actual=list(parsed.key_order),
            expected=list(expected_canonical),
            fixable=True,
            message="Frontmatter keys are not in canonical presentation order.",
        )
    for key, scalar in parsed.fields.items():
        if profile.scalar_formats.get(key) == "boolean":
            continue
        if key in {
            "parent_ids",
            "supersedes",
            "superseded_by",
            "cancellation",
            "scope",
        } and scalar.raw.startswith(("[", "{")):
            continue
        if not scalar.quoted or not scalar.raw.startswith('"'):
            add(
                "DOC_NONCANONICAL_SCALAR_QUOTE",
                actual={key: scalar.raw},
                expected="double-quoted string scalar",
                fixable=True,
                message=(
                    "Current governed Frontmatter scalars must use "
                    "canonical double quotes."
                ),
            )

    for key in ("parent_ids", "supersedes", "superseded_by"):
        relation = parsed.fields.get(key)
        if relation is None or profile.scalar_formats.get(key) == "stable-artifact-id":
            continue
        # Registry: `parent_ids` is a list; the supersession keys name a single document.
        single = key != "parent_ids"
        try:
            items = json.loads(relation.raw) if relation.raw.startswith("[") else None
        except json.JSONDecodeError:
            items = None
        if not isinstance(items, list) or (single and len(items) != 1):
            add(
                "DOC_INVALID_RELATION_ARRAY",
                actual=relation.raw,
                expected="a one-item JSON array" if single else "a JSON array",
                fixable=False,
                message=f"Frontmatter key {key!r} must be a typed identifier array.",
            )

    declared_layer = parsed.fields.get("layer")
    if profile.layer and declared_layer is not None:
        if declared_layer.value != profile.layer:
            add(
                "DOC_INVALID_LAYER",
                actual=declared_layer.value,
                expected=profile.layer,
                fixable=True,
                message="Layer does not match the value the profile declares.",
            )

    for key, scalar_format in sorted(profile.scalar_formats.items()):
        scalar = parsed.fields.get(key)
        if scalar is None:
            continue
        if scalar_format == "boolean" and (
            scalar.quoted or scalar.raw not in {"true", "false"}
        ):
            add(
                "DOC_INVALID_BOOLEAN",
                actual=scalar.raw,
                expected="unquoted true or false",
                fixable=True,
                message=f"Frontmatter key {key!r} requires a typed boolean.",
            )
            continue
        if scalar_format == "semver":
            if not _valid_version(scalar.value):
                add(
                    "DOC_INVALID_VERSION",
                    actual=scalar.value,
                    expected="semantic version X.Y.Z",
                    fixable=True,
                    message="Version does not use the registered semantic-version format.",
                )
            if not scalar.quoted:
                add(
                    "DOC_UNQUOTED_VERSION",
                    actual=scalar.raw,
                    expected="quoted semantic version",
                    fixable=True,
                    message="Semantic versions must be quoted for stable scalar typing.",
                )
        elif scalar_format == "quoted-date":
            if not _valid_date(scalar.value):
                add(
                    "DOC_INVALID_DATE",
                    actual=scalar.value,
                    expected="YYYY-MM-DD calendar date",
                    fixable=True,
                    message="Date does not use the registered calendar-date format.",
                )
            if not scalar.quoted:
                add(
                    "DOC_UNQUOTED_DATE",
                    actual=scalar.raw,
                    expected="quoted YYYY-MM-DD",
                    fixable=True,
                    message="Dates must be quoted for stable scalar typing.",
                )
        elif scalar_format == "iso8601-offset-datetime":
            if not _valid_iso8601_offset_datetime(scalar.value) or not scalar.quoted:
                add(
                    "DOC_INVALID_OFFSET_DATETIME",
                    actual=scalar.raw,
                    expected="quoted ISO 8601 datetime with explicit offset",
                    fixable=True,
                    message=f"Frontmatter key {key!r} requires a real datetime with offset.",
                )
        elif scalar_format == "quoted-string" and not scalar.quoted:
            add(
                "DOC_UNQUOTED_STRING",
                actual=scalar.raw,
                expected="quoted string",
                fixable=True,
                message=f"Frontmatter key {key!r} must use a quoted string.",
            )
        elif scalar_format == "stable-artifact-id" and (
            not scalar.quoted
            or re.fullmatch(r"[A-Z][A-Z0-9]*-[0-9]{4}", scalar.value) is None
        ):
            add(
                "DOC_INVALID_STABLE_ARTIFACT_ID",
                actual=scalar.raw,
                expected="quoted stable artifact ID such as ADR-0001",
                fixable=True,
                message=f"Frontmatter key {key!r} must be a quoted stable artifact ID.",
            )
        elif scalar_format == "stable-task-id" and (
            not scalar.quoted
            or re.fullmatch(r"SPEC-[0-9]{4}-TSK-[0-9]{4}", scalar.value) is None
        ):
            add(
                "DOC_INVALID_STABLE_TASK_ID",
                actual=scalar.raw,
                expected="quoted stable Task ID such as SPEC-0001-TSK-0001",
                fixable=True,
                message=f"Frontmatter key {key!r} must be a quoted stable Task ID.",
            )
        elif scalar_format == "non-empty" and not scalar.value.strip():
            add(
                "DOC_EMPTY_VALUE",
                actual=scalar.raw,
                expected="non-empty scalar",
                fixable=True,
                message=f"Frontmatter key {key!r} must not be empty.",
            )

    status = parsed.fields.get("status")
    if status is not None and status.value not in profile.allowed_statuses:
        add(
            "DOC_INVALID_STATUS",
            actual=status.value,
            expected=list(profile.allowed_statuses),
            fixable=False,
            message="Document status is not allowed for the resolved profile.",
        )
    if profile.supersession is None:
        for key in ("supersedes", "superseded_by"):
            if key in parsed.fields:
                add(
                    "DOC_FORBIDDEN_KEY",
                    actual=key,
                    expected="omitted for profiles without supersession",
                    fixable=True,
                    message=f"Frontmatter key {key!r} is reserved for supersession-capable profiles.",
                )
    elif status is not None and status.value == profile.supersession.superseded_status:
        if profile.supersession.superseded_by_key not in parsed.fields:
            add(
                "DOC_MISSING_SUPERSEDED_BY",
                actual=sorted(parsed.fields),
                expected=profile.supersession.superseded_by_key,
                fixable=True,
                message="A superseded document must name its replacement authority.",
            )

    if profile.exception_class == "metadata-link-only-history":
        return _result(
            sorted(result, key=_document_sort_key),
            parsed=parsed,
            parsed_for_history=True,
        )
    profile = form_profile(profile, parsed.body)
    root_setext_h2: list[str] = []
    form_body = _form_markdown(parsed.body, root_setext_h2=root_setext_h2)
    sections, duplicate_sections = _section_map(form_body, projected=True)
    section_names = set(sections)
    required_names = set(profile.required_sections)
    form_heading_findings(
        form_body, sections, profile, add, root_setext_h2=root_setext_h2
    )
    for section in sorted(required_names - section_names):
        add(
            "DOC_MISSING_SECTION",
            actual=sorted(section_names),
            expected=section,
            fixable=False,
            message=f"Required section {section!r} is missing.",
        )
    for section in sorted(required_names & section_names):
        if not sections[section]:
            add(
                "DOC_EMPTY_SECTION",
                actual=section,
                expected="non-empty section body",
                fixable=False,
                message=f"Required section {section!r} is empty.",
            )
        if profile.section_rules.get("substantive") and not _substantive_section(
            sections[section]
        ):
            add(
                "DOC_NONSUBSTANTIVE_SECTION",
                actual=section,
                expected="visible authored content beyond Markdown scaffolding",
                fixable=False,
                message=f"Required section {section!r} has no substantive content.",
            )
    for section in sorted(set(profile.forbidden_sections) & section_names):
        add(
            "DOC_FORBIDDEN_SECTION",
            actual=section,
            expected="omitted",
            fixable=False,
            message=f"Section {section!r} is forbidden for this profile.",
        )
    allowed_sections = required_names.union(
        profile.optional_sections, profile.forbidden_sections
    )
    for section in sorted(section_names - allowed_sections):
        add(
            "DOC_UNKNOWN_SECTION",
            actual=section,
            expected=sorted(
                set(profile.required_sections) | set(profile.optional_sections)
            ),
            fixable=False,
            message=f"Section {section!r} is not registered for this profile.",
        )
    title = parsed.fields.get("title")
    if "title" in profile.required_keys and title is not None:
        h1_findings(_form_markdown(parsed.body, role_payload=False), title.value, add)
    form_subsection_findings(
        sections,
        profile.form_sections,
        bool(profile.section_rules.get("substantive")),
        add,
    )
    extension_findings(profile.id, form_body, add)
    if profile.template_definition is not None:
        condition_findings(
            sections,
            profile.form_sections,
            list(profile.template_definition["conditions"]),
            parsed.fields,
            add,
        )
        form_table_findings(
            sections,
            profile.form_sections,
            generation_tables(
                normalized_path, list(profile.template_definition["tables"])
            ),
            add,
        )
    for section in sorted(duplicate_sections):
        add(
            "DOC_DUPLICATE_SECTION",
            actual=section,
            expected="unique second-level section",
            fixable=False,
            message=f"Section {section!r} occurs more than once.",
        )

    visible_body, has_authoring_comment = _markdown_projection(parsed.body)
    placeholder_source = (
        "\n".join(scalar.raw for scalar in parsed.fields.values()) + "\n" + visible_body
    )
    placeholder_tokens = [
        token
        for token in profile.placeholders.get("tokens", [])
        if isinstance(token, str) and token in placeholder_source
    ]
    placeholder_tokens.extend(re.findall(r"\{\{[^}\n]+\}\}", text))
    if placeholder_tokens:
        add(
            "DOC_PLACEHOLDER",
            actual=sorted(placeholder_tokens),
            expected="all registered placeholders replaced",
            fixable=False,
            message="Generated document retains registered placeholder tokens.",
        )
    if profile.placeholders.get("reject_authoring_comments") and has_authoring_comment:
        add(
            "DOC_AUTHORING_COMMENT",
            actual="HTML comment",
            expected="authoring comments removed",
            fixable=True,
            message="Generated document retains an authoring comment.",
        )

    # Which documents these three checks read is the profile's own
    # declaration, not the document's filename. The two agreed only by
    # coincidence: every profile that governed an index happened to target
    # the name `README.md`. A governed index under any other name -- the
    # GitHub surface, which cannot be called README.md without competing
    # with the root one -- would have passed all three without being read.
    if profile.readme.get("index"):
        documents_content = documents_section(
            sections, profile.readme, registry.schema_version
        )
        requires_documents_table = bool(profile.readme.get("documents_table"))
        if registry.schema_version in READABLE_GENERATIONS:
            has_documents_table = canonical_documents_table(documents_content)
            table_mismatch = requires_documents_table and not has_documents_table
        else:
            has_documents_table = bool(
                documents_content
                and re.search(r"(?m)^\|[^\n]+\|\s*\n\|\s*:?-{3,}", documents_content)
            )
            table_mismatch = has_documents_table != requires_documents_table
        if table_mismatch:
            add(
                "DOC_README_DOCUMENTS_TABLE",
                actual=has_documents_table,
                expected=requires_documents_table,
                fixable=False,
                message="README body does not match the profile Documents-table contract.",
            )

        # This check exists because an index README must route to policy rather
        # than restate it. A README that owns a document does not route: a
        # Requirement Package or a change manifest states its own content, and
        # the registry already separates the two by whether the profile requires
        # a Documents table. Applying the rule to an owner would force a
        # requirement to be reworded to dodge a pattern aimed at navigation
        # prose.
        policy_residue = (
            documentation_policy_residue(visible_body)
            if requires_documents_table
            else {}
        )
        if policy_residue:
            add(
                "README_POLICY_PROSE",
                actual=sorted(policy_residue),
                expected="router, inventory, or topic introduction",
                fixable=False,
                message="README prose must route to policy or contracts instead of owning them.",
            )

    return _result(
        sorted(result, key=_document_sort_key), parsed=parsed, parsed_for_history=True
    )


__all__ = tuple(
    name
    for name, value in globals().items()
    if callable(value) and getattr(value, "__module__", None) == __name__
)
