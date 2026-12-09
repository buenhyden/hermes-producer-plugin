"""Immutable registry-derived document identity resolution."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
import re
import sys
from typing import Any, Mapping, Protocol


class DocumentRegistryProtocol(Protocol):
    """Structural registry contract required by identity consumers."""

    profiles: tuple[Any, ...]


@dataclass(frozen=True, slots=True)
class ResolvedDocumentIdentity:
    profile_id: str
    path: str
    stable_key: str | None
    stable_value: str | None
    owner_value: str | None
    component: str | None
    lifecycle_class: str
    required_sections: tuple[str, ...]
    template: str


@dataclass(frozen=True, slots=True)
class IdentityDiagnostic:
    code: str
    severity: str
    path: str
    profile: str | None
    message: str


def _field_value(value: object | None) -> str | None:
    if isinstance(value, str):
        return value
    nested_value = getattr(value, "value", None)
    return nested_value if isinstance(nested_value, str) else None


def build_resolved_identity(
    registry: DocumentRegistryProtocol,
    profile: Any,
    path: str,
    fields: Mapping[str, str],
) -> ResolvedDocumentIdentity:
    """Project current registry controls into the frozen identity value."""

    stable_key = next(
        (
            key
            for key in profile.stable_identity.keys
            if _field_value(fields.get(key)) is not None
        ),
        None,
    )
    stable_value = _field_value(fields.get(stable_key)) if stable_key else None
    component_key = next(
        (
            key
            for key in profile.stable_identity.keys
            if key != stable_key and _field_value(fields.get(key)) is not None
        ),
        None,
    )
    component_value = _field_value(fields.get(component_key)) if component_key else None
    is_package_component = (
        profile.stable_identity.kind == "package" and component_value is not None
    )
    return ResolvedDocumentIdentity(
        profile_id=profile.id,
        path=path,
        stable_key=stable_key,
        stable_value=stable_value,
        owner_value=stable_value
        if is_package_component
        else component_value or stable_value,
        component=component_value if is_package_component else component_key,
        lifecycle_class=profile.lifecycle_class,
        required_sections=tuple(profile.required_sections),
        template=profile.template,
    )


def normalize_identity_diagnostics(
    diagnostics: list[Any],
) -> tuple[IdentityDiagnostic, ...]:
    """Expose one stable, consumer-safe diagnostic shape for failed resolution."""

    return tuple(
        IdentityDiagnostic(
            code="DOC_IDENTITY_MISMATCH",
            severity="error",
            path=diagnostic.path,
            profile=diagnostic.profile,
            message=f"{diagnostic.code}: {diagnostic.message}",
        )
        for diagnostic in diagnostics
    )


def _missing_stable_identity_keys(
    profile: Any,
    fields: Mapping[str, str],
) -> tuple[str, ...]:
    """Return Registry-declared identity keys without a non-blank value."""

    return tuple(
        key
        for key in profile.stable_identity.keys
        if (value := _field_value(fields.get(key))) is None or not value.strip()
    )


def _contracts_module() -> Any:
    """Find the shared contracts module under its supported import forms."""
    try:
        import document_contracts

        return document_contracts
    except ModuleNotFoundError:
        contracts_path = Path(__file__).with_name("document_contracts.py").resolve()

        def is_contracts_resolver(module: object) -> bool:
            module_file = getattr(module, "__file__", None)
            return (
                bool(module_file)
                and Path(module_file).resolve() == contracts_path
                and callable(getattr(module, "resolve_profile", None))
            )

        resolver_modules = (
            module for module in sys.modules.values() if is_contracts_resolver(module)
        )
        return next(resolver_modules)


_IDENTITY_FORM_TOKEN = re.compile(r"\{(?P<name>[a-z_]+)\}")
_IDENTITY_PATTERN_TOKENS = {"retired_prefix": r"[A-Z]+"}
_FOUR_DIGITS = re.compile(r"(?<![0-9])(?P<number>[0-9]{4})(?![0-9])")
_OWNER_ARTIFACT_ID = re.compile(r"^(?P<prefix>[A-Z]+)-(?P<number>[0-9]{4})$")


def owner_artifact_identity(value: object) -> tuple[str, int] | None:
    """Return the prefix and number of one owner-level artifact identity."""

    text = _field_value(value)
    match = _OWNER_ARTIFACT_ID.fullmatch(text) if text is not None else None
    if match is None:
        return None
    return match.group("prefix"), int(match.group("number"))


def _identity_path_token(name: str, path: str) -> str | None:
    """Resolve one path-derived identity token without touching the filesystem."""

    parts = PurePosixPath(path).parts
    if name == "filename_number":
        match = _FOUR_DIGITS.search(PurePosixPath(path).stem)
        return match.group("number") if match else None
    if name == "directory_number":
        # A numbered package directory may carry a lowercase family prefix, as
        # `inc-0001-<slug>` does, so the number is the first four-digit run that
        # a slug separator follows. A bare `2026` year directory carries no
        # separator and is left to `year_directory`.
        for segment in reversed(parts[:-1]):
            match = re.search(r"(?<![0-9])(?P<number>[0-9]{4})-", segment)
            if match:
                return match.group("number")
        return None
    if name == "year_directory":
        for segment in reversed(parts[:-1]):
            if re.fullmatch(r"[0-9]{4}", segment):
                return segment
        return None
    return None


def _identity_form_pattern(
    form: str, *, path: str, fields: Mapping[str, str]
) -> str | None:
    """Compile one Registry identity form into an exact match pattern.

    A form states the whole identifier, including the owner it belongs to, so
    a subordinate record cannot declare a number that means nothing outside
    its own directory. Tokens resolve from the document's other declared
    fields or from its path; `retired_prefix` is the one token that stays a
    pattern, because a Tombstone names an artifact that no longer exists.
    """

    pattern: list[str] = []
    last = 0
    for match in _IDENTITY_FORM_TOKEN.finditer(form):
        pattern.append(re.escape(form[last : match.start()]))
        name = match.group("name")
        if name in _IDENTITY_PATTERN_TOKENS:
            pattern.append(_IDENTITY_PATTERN_TOKENS[name])
        else:
            resolved = _identity_path_token(name, path)
            if resolved is None:
                resolved = _field_value(fields.get(name))
            if resolved is None:
                return None
            pattern.append(re.escape(resolved))
        last = match.end()
    pattern.append(re.escape(form[last:]))
    return "".join(pattern)


def _stable_value_issues(
    profile: Any, path: str, fields: Mapping[str, str]
) -> tuple[str, ...]:
    """Bind registered numeric identities and component discriminators to paths."""

    contracts = _contracts_module()
    issues: list[str] = []
    for key in profile.stable_identity.keys:
        value = _field_value(fields.get(key))
        if key == "component":
            expected = PurePosixPath(path).stem
            if value != expected:
                issues.append(
                    f"Component {value!r} must match {expected!r} in the registered path."
                )
            continue
        form = profile.stable_identity.identity_forms.get(key)
        if form is not None:
            pattern = _identity_form_pattern(form, path=path, fields=fields)
            if pattern is None or re.fullmatch(pattern, value or "") is None:
                issues.append(
                    f"Stable identity field {key!r} must match its registered "
                    f"identity form {form!r}."
                )
            continue
        prefix = profile.stable_identity.prefixes.get(key)
        match = (
            re.fullmatch(rf"{re.escape(prefix)}-(?P<number>[0-9]{{4}})", value or "")
            if prefix
            else None
        )
        if match is None:
            issues.append(
                f"Stable identity field {key!r} must use its registered "
                f"{prefix!r} prefix and four-digit number."
            )
            continue
        binding_profile = profile
        if profile.stable_identity.kind == "component" and key == "artifact_id":
            binding_profile = replace(
                profile,
                stable_identity=replace(
                    profile.stable_identity, path_number_source="filename"
                ),
            )
        if binding_profile.stable_identity.path_number_source == "none":
            continue
        path_number, _parent = contracts._profile_path_binding(binding_profile, path)
        if path_number is None or match.group("number") != path_number:
            issues.append(
                f"Stable identity field {key!r} must match the "
                f"Registry-selected path number {path_number!r}."
            )
    return tuple(issues)


def resolve_document_identity(
    registry: DocumentRegistryProtocol,
    *,
    path: str,
    fields: Mapping[str, str],
) -> tuple[ResolvedDocumentIdentity | None, tuple[IdentityDiagnostic, ...]]:
    """Return one registered identity or deterministic, fail-closed diagnostics."""

    profile, diagnostics = _contracts_module().resolve_profile(
        registry, path=path, fields=fields
    )
    if profile is None:
        return None, normalize_identity_diagnostics(diagnostics)
    missing_identity_keys = _missing_stable_identity_keys(profile, fields)
    if missing_identity_keys:
        return None, (
            IdentityDiagnostic(
                code="DOC_IDENTITY_MISMATCH",
                severity="error",
                path=path,
                profile=profile.id,
                message=(
                    f"Stable identity for profile '{profile.id}' requires non-empty "
                    f"fields: {', '.join(missing_identity_keys)}."
                ),
            ),
        )
    value_issues = _stable_value_issues(profile, path, fields)
    if value_issues:
        return None, tuple(
            IdentityDiagnostic(
                code="DOC_IDENTITY_MISMATCH",
                severity="error",
                path=path,
                profile=profile.id,
                message=message,
            )
            for message in value_issues
        )
    return build_resolved_identity(registry, profile, path, fields), ()


_REQUIREMENT_PACKAGE = r"[A-Za-z][A-Za-z0-9_.-]*-[0-9]{4}"
_REQUIREMENT_DEFINITION = re.compile(
    rf"^\s*[-*]\s+\*\*({_REQUIREMENT_PACKAGE}-(?:FR|NFR|IF)-[0-9]{{4}})\b", re.MULTILINE
)
_INTERFACE_COLUMNS = (
    "Requirement ID",
    "interface_refs",
    "Interface contract",
    "Legacy reference",
)


def scoped_acceptance_findings(text: str, identifiers: list[str]) -> tuple[str, ...]:
    """Check local and retained criterion spellings against their actual owner."""

    try:
        from .common_document import is_enveloped
        from .frontmatter_parsing import parse_frontmatter
        from .lifecycle_types import acceptance_identity
    except ImportError:
        from common_document import is_enveloped
        from frontmatter_parsing import parse_frontmatter
        from lifecycle_types import acceptance_identity
    if not is_enveloped(text):
        return ()
    parsed, _errors = parse_frontmatter(text, path="<Spec>")
    artifact = parsed.fields.get("artifact_id") if parsed is not None else None
    scoped: set[tuple[str, str]] = set()
    findings = []
    for identifier in identifiers:
        meaning = acceptance_identity(
            artifact.value if artifact is not None else "", identifier
        )
        if meaning is None or meaning in scoped:
            findings.append(
                f"duplicate, foreign or invalid scoped criterion `{identifier}`"
            )
        if meaning is not None:
            scoped.add(meaning)
    return tuple(findings)


def _requirement_view(body: str) -> str:
    try:
        from .common_document import role_view
        from .document_projection import _markdown_projection
    except ImportError:
        from common_document import role_view
        from document_projection import _markdown_projection
    return _markdown_projection(role_view(body))[0]


def _requirement_declarations(visible: str) -> set[str]:
    try:
        from .document_content import _table_cells, _table_shapes
    except ImportError:
        from document_content import _table_cells, _table_shapes
    found = set(_REQUIREMENT_DEFINITION.findall(visible))
    lines = visible.split("\n")
    for header, block in _table_shapes(visible):
        if len(header) < 2 or header[:2] not in (
            ["Requirement ID", "Statement"],
            ["Requirement ID", "Attribute"],
        ):
            continue
        for index in range(block.start + 2, block.stop):
            cells = _table_cells(lines[index])
            if cells and re.fullmatch(
                rf"{_REQUIREMENT_PACKAGE}-(?:FR|NFR|IF)-[0-9]{{4}}", cells[0].strip("`")
            ):
                found.add(cells[0].strip("`"))
    return found


def requirement_interface_data(
    body: str, *, package_id: str | None = None
) -> tuple[dict[str, str], tuple[str, ...]]:
    """Read interface ownership once; legacy IF references are aliases, not needs."""

    try:
        from .document_content import _table_cells, _table_shapes
        from .frontmatter_parsing import parse_frontmatter
    except ImportError:
        from document_content import _table_cells, _table_shapes
        from frontmatter_parsing import parse_frontmatter
    if package_id is None:
        parsed, _errors = parse_frontmatter(body, path="<Requirement>")
        artifact = parsed.fields.get("artifact_id") if parsed is not None else None
        package_id = artifact.value if artifact is not None else None
    visible = _requirement_view(body)
    declared = _requirement_declarations(visible)
    tables = [
        block
        for header, block in _table_shapes(visible)
        if tuple(header) == _INTERFACE_COLUMNS
    ]
    if not tables:
        return {}, (
            ("interface_refs needs its registered Interface References table",)
            if re.search(r"(?m)^#### Interface References\s*$", visible)
            else ()
        )
    if len(tables) != 1:
        return {}, ("interface_refs has more than one defining table",)
    aliases: dict[str, str] = {}
    refs: set[str] = set()
    issues: list[str] = []
    lines = visible.split("\n")
    for index in range(tables[0].start + 2, tables[0].stop):
        row = _table_cells(lines[index])
        if len(row) != len(_INTERFACE_COLUMNS):
            issues.append("interface_refs row needs four cells")
            continue
        owner, reference, contract, legacy = (cell.strip("`") for cell in row)
        match = re.fullmatch(rf"({_REQUIREMENT_PACKAGE})-(?:FR|NFR)-[0-9]{{4}}", owner)
        if (
            match is None
            or owner not in declared
            or (package_id is not None and match[1] != package_id)
        ):
            issues.append(
                f"interface_refs {reference} has no declared functional or quality owner {owner}"
            )
        if (
            not reference
            or reference.casefold() in {"none", "n/a", "unknown"}
            or re.search(r"\{\{|\b(?:TODO|TBD)\b", reference)
            or any(ord(char) < 32 or ord(char) == 127 for char in reference)
            or reference in refs
        ):
            issues.append(f"interface_refs {reference} is invalid or defined twice")
        refs.add(reference)
        if not contract or re.search(r"\{\{|\b(?:TODO|TBD)\b", contract):
            issues.append(
                f"interface_refs {reference} has no concrete interface contract"
            )
        if legacy.casefold() in {"none", "n/a"}:
            continue
        if match is None or not re.fullmatch(
            rf"{re.escape(match[1])}-IF-[0-9]{{4}}", legacy
        ):
            issues.append(
                f"interface_refs {reference} has a foreign or invalid legacy reference {legacy}"
            )
        elif legacy in aliases:
            issues.append(f"interface_refs legacy reference {legacy} is defined twice")
        else:
            aliases[legacy] = owner
    return (aliases if not issues else {}), tuple(issues)


def declared_requirement_ids(body: str) -> set[str]:
    """Expose current need IDs and explicit retained interface references."""

    try:
        from .common_document import is_enveloped
    except ImportError:
        from common_document import is_enveloped
    if not is_enveloped(body):
        return set(_REQUIREMENT_DEFINITION.findall(body))
    visible = _requirement_view(body)
    aliases, _issues = requirement_interface_data(body)
    return {
        value for value in _requirement_declarations(visible) if "-IF-" not in value
    } | set(aliases)


_REQUIREMENT_KIND_PATTERN = r"(?:FR|NFR|IF)"


def requirement_id_pattern(prefix: str | None) -> re.Pattern[str]:
    """Compile the shared internal-ID grammar for a registered Package prefix."""

    if not prefix:
        return re.compile(r"(?!)")
    return re.compile(
        rf"{re.escape(prefix)}-(?P<package_number>[0-9]{{4}})"
        rf"-{_REQUIREMENT_KIND_PATTERN}-[0-9]{{4}}"
    )


def check_requirement_identity(
    identity: ResolvedDocumentIdentity,
    body: str,
) -> tuple[IdentityDiagnostic, ...]:
    """Validate Requirement references against their resolved Package identity."""

    if identity.profile_id != "sdlc:requirement":
        return ()
    contracts = _contracts_module()
    visible, _has_comment = contracts._markdown_projection(body)
    pattern = requirement_id_pattern(
        identity.stable_value.rpartition("-")[0] if identity.stable_value else None
    )
    # Preserve malformed package numbers and missing local suffixes for validation.
    candidates = re.findall(
        r"(?<![\w.-])(?:[A-Za-z][\w.-]*-"
        rf"{_REQUIREMENT_KIND_PATTERN}(?:-[\w-]*)?"
        rf"|{_REQUIREMENT_KIND_PATTERN}-[\w-]*)(?![\w-])",
        visible,
        flags=re.IGNORECASE,
    )
    invalid = sorted(
        value
        for value in set(candidates)
        if pattern.fullmatch(value) is None
        or not value.startswith(f"{identity.stable_value}-")
    )
    try:
        from .common_document import is_enveloped
    except ImportError:
        from common_document import is_enveloped
    extra: list[IdentityDiagnostic] = []
    if is_enveloped(body) and not invalid:
        visible = _requirement_view(body)
        aliases, problems = requirement_interface_data(
            body, package_id=identity.stable_value
        )
        problems = (
            *problems,
            *(
                f"{value} has no explicit interface_refs owner"
                for value in sorted(
                    set(
                        re.findall(
                            rf"\b{_REQUIREMENT_PACKAGE}-IF-[0-9]{{4}}\b", visible
                        )
                    )
                    - set(aliases)
                )
            ),
            *(
                f"{value} must be owned by a functional or quality requirement through interface_refs"
                for value in sorted(_requirement_declarations(visible))
                if "-IF-" in value
            ),
        )
        extra = [
            IdentityDiagnostic(
                code="DOC_REQUIREMENT_INTERFACE_REFERENCE",
                severity="error",
                path=identity.path,
                profile=identity.profile_id,
                message=problem,
            )
            for problem in problems
        ]
    return tuple(extra) + tuple(
        IdentityDiagnostic(
            code="DOC_IDENTITY_MISMATCH",
            severity="error",
            path=identity.path,
            profile=identity.profile_id,
            message=(
                f"Requirement identity {value!r} must use the full "
                f"{identity.stable_value}-{{FR|NFR|IF}}-#### contract."
            ),
        )
        for value in invalid
    )


def check_identity(
    registry: DocumentRegistryProtocol,
    document: Mapping[str, object],
) -> tuple[IdentityDiagnostic, ...]:
    """Compatibility adapter for validators accepting path-and-fields input."""

    path = document.get("path")
    fields = document.get("fields")
    if not isinstance(path, str) or not isinstance(fields, Mapping):
        return (
            IdentityDiagnostic(
                code="DOC_IDENTITY_MISMATCH",
                severity="error",
                path=path if isinstance(path, str) else "<unknown>",
                profile=None,
                message="Document identity requires a path and string field mapping.",
            ),
        )
    string_fields = {
        key: value
        for key, value in fields.items()
        if isinstance(key, str) and isinstance(value, str)
    }
    if len(string_fields) != len(fields):
        return (
            IdentityDiagnostic(
                code="DOC_IDENTITY_MISMATCH",
                severity="error",
                path=path,
                profile=None,
                message="Document identity requires a path and string field mapping.",
            ),
        )
    _identity, diagnostics = resolve_document_identity(
        registry,
        path=path,
        fields=string_fields,
    )
    return diagnostics
