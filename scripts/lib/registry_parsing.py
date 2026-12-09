"""Closed JSON parsing and structure loading for the document Registry."""

from __future__ import annotations

import json
import re
from pathlib import Path
from types import MappingProxyType

try:
    from .form_generations import CURRENT_GENERATION, READABLE_GENERATIONS
    from .semver_rules import valid_document_version
    from .form_generations import receipt as form_receipt
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import CURRENT_GENERATION, READABLE_GENERATIONS
    from semver_rules import valid_document_version
    from form_generations import receipt as form_receipt

try:
    from .document_contract_types import *
    from .registry_profile_parsing import Rejection, _string_tuple, profile_from_data
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from document_contract_types import *
    from registry_profile_parsing import Rejection, _string_tuple, profile_from_data


def _registry_diagnostic(
    code: str,
    *,
    path: str,
    actual: object | None,
    expected: object | None,
    message: str,
    profile: str | None = None,
    template: str | None = None,
) -> Diagnostic:
    return Diagnostic(
        code=code,
        path=path,
        profile=profile,
        actual=actual,
        expected=expected,
        contract=REGISTRY_CONTRACT,
        template=template,
        fixable=False,
        message=message,
    )


def _control_field(prefix: str, rejection: Rejection) -> str:
    """Name the Registry key path a control rejection refers to."""

    return f"{prefix}.{rejection.field}" if rejection.field else prefix


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateJsonKey(key)
        result[key] = value
    return result


def _lifecycle_control_profile(
    item: object,
    *,
    field: str,
) -> LifecycleProfileControl | Rejection:
    if not isinstance(item, dict) or set(item) != LIFECYCLE_PROFILE_CONTROL_FIELDS:
        return Rejection(field, f"fields {sorted(LIFECYCLE_PROFILE_CONTROL_FIELDS)}")
    profile_id = item.get("profile_id")
    wip_statuses = _string_tuple(item.get("wip_statuses"))
    identity = item.get("identity")
    limit = item.get("limit")
    if not isinstance(profile_id, str):
        return Rejection(f"{field}.profile_id", "string")
    if wip_statuses is None:
        return Rejection(f"{field}.wip_statuses", "array of strings")
    if identity not in LIFECYCLE_CONTROL_IDENTITIES:
        return Rejection(
            f"{field}.identity", f"one of {sorted(LIFECYCLE_CONTROL_IDENTITIES)}"
        )
    if not isinstance(limit, int) or isinstance(limit, bool):
        return Rejection(f"{field}.limit", "integer")
    return LifecycleProfileControl(
        profile_id=profile_id,
        wip_statuses=wip_statuses,
        identity=identity,
        limit=limit,
    )


def _lifecycle_controls_from_data(data: object) -> LifecycleControls | Rejection:
    """Build the lifecycle controls, or name the field that violates them."""

    expected_fields = LIFECYCLE_CONTROL_FIELDS | {"authorization"}
    if not isinstance(data, dict) or set(data) != expected_fields:
        return Rejection("", f"fields {sorted(expected_fields)}")
    authority_data = data.get("authority")
    profiles_data = data.get("profiles")
    if (
        not isinstance(authority_data, dict)
        or set(authority_data) != AUTHORITY_CONTROL_FIELDS
    ):
        return Rejection("authority", f"fields {sorted(AUTHORITY_CONTROL_FIELDS)}")
    if not isinstance(profiles_data, list):
        return Rejection("profiles", "array")

    authority_arrays: dict[str, tuple[str, ...]] = {}
    for field in ("decision_profiles", "decision_statuses"):
        converted = _string_tuple(authority_data.get(field))
        if converted is None:
            return Rejection(f"authority.{field}", "array of strings")
        authority_arrays[field] = converted
    controls: list[LifecycleProfileControl] = []
    for index, item in enumerate(profiles_data):
        control = _lifecycle_control_profile(item, field=f"profiles[{index}]")
        if isinstance(control, Rejection):
            return control
        controls.append(control)

    declared = data["authorization"]
    if not isinstance(declared, dict) or set(declared) != {
        "task_profile",
        "heading",
        "columns",
        "key",
    }:
        return Rejection("authorization", "task_profile, heading, columns, key")
    if not all(
        isinstance(declared[key], str) and declared[key]
        for key in ("task_profile", "heading", "key")
    ):
        return Rejection("authorization", "non-empty task_profile, heading, key")
    columns = _string_tuple(declared["columns"])
    if columns is None or not columns or len(columns) != len(set(columns)):
        return Rejection("authorization.columns", "non-empty unique string array")
    authorization = MappingProxyType({**declared, "columns": columns})
    return LifecycleControls(
        authority=AuthorityControls(
            decision_profiles=authority_arrays["decision_profiles"],
            decision_statuses=authority_arrays["decision_statuses"],
        ),
        profiles=tuple(controls),
        authorization=authorization,
    )


def _stable_identity_controls_from_data(
    data: dict[str, object],
    *,
    historical: bool = False,
) -> tuple[
    TopologyControls | None,
    IdentityControls | None,
    str | None,
]:
    """Parse the all-or-nothing closed repository identity controls."""

    present = STABLE_IDENTITY_CONTROL_FIELDS & set(data)
    if not present:
        return None, None, None
    if present != STABLE_IDENTITY_CONTROL_FIELDS:
        return None, None, "REG_INVALID_TOPOLOGY_CONTROL"

    topology_data = data["topology_controls"]
    if (
        not isinstance(topology_data, dict)
        or set(topology_data) != TOPOLOGY_CONTROL_FIELDS
    ):
        return None, None, "REG_INVALID_TOPOLOGY_CONTROL"
    active_roots = _string_tuple(topology_data.get("active_roots"))
    forbid_date_paths = topology_data.get("forbid_date_paths")
    date_path_exceptions = _string_tuple(topology_data.get("date_path_exceptions"))
    if (
        active_roots is None
        or not isinstance(forbid_date_paths, bool)
        or date_path_exceptions is None
    ):
        return None, None, "REG_INVALID_TOPOLOGY_CONTROL"

    identity_data = data["identity_controls"]
    if (
        not isinstance(identity_data, dict)
        or not IDENTITY_CONTROL_FIELDS
        <= set(identity_data)
        <= IDENTITY_CONTROL_FIELDS | OPTIONAL_IDENTITY_CONTROL_FIELDS
    ):
        return None, None, "REG_INVALID_IDENTITY_CONTROL"
    # DOC-11: the form-migration receipt equals the one map readers use, and a
    # current-generation Registry must carry it.
    form_generations = identity_data.get("form_generations")
    # DOC-11: a current Registry is at the current generation and carries a
    # form-migration receipt equal to the one map readers use; only a
    # historical revision may be an earlier generation.
    if not historical and (
        data.get("schema_version") != CURRENT_GENERATION
        or not isinstance(form_generations, list)
        or [
            {k: v for k, v in item.items() if k != "base_commit_id"}
            for item in form_generations
            if isinstance(item, dict)
        ]
        != [
            {k: v for k, v in item.items() if k != "base_commit_id"}
            for item in form_receipt()
        ]
        or not all(
            isinstance(item, dict)
            and isinstance(item.get("base_commit_id"), str)
            and re.fullmatch(r"[0-9a-f]{40}", item["base_commit_id"])
            for item in form_generations
        )
    ):
        return None, None, "REG_INVALID_IDENTITY_CONTROL"
    declaration_key = identity_data.get("declaration_key")
    component_keys = _string_tuple(identity_data.get("component_keys"))
    excluded_roots = _string_tuple(identity_data.get("excluded_roots"))
    uniqueness_scope = identity_data.get("uniqueness_scope")
    path_identity_match = identity_data.get("path_identity_match")
    issued_high_water = identity_data.get("issued_high_water")
    if (
        not isinstance(declaration_key, str)
        or component_keys is None
        or excluded_roots is None
        or uniqueness_scope != "component-owner"
        or not isinstance(path_identity_match, bool)
    ):
        return None, None, "REG_INVALID_IDENTITY_CONTROL"
    if (
        not isinstance(issued_high_water, dict)
        or (not issued_high_water and not historical)
        or not all(
            isinstance(prefix, str)
            and re.fullmatch(r"[A-Z]+", prefix) is not None
            and isinstance(value, int)
            and not isinstance(value, bool)
            and value > 0
            for prefix, value in issued_high_water.items()
        )
    ):
        return None, None, "REG_INVALID_IDENTITY_HIGH_WATER"

    return (
        TopologyControls(active_roots, forbid_date_paths, date_path_exceptions),
        IdentityControls(
            declaration_key,
            component_keys,
            excluded_roots,
            uniqueness_scope,
            path_identity_match,
            MappingProxyType(dict(sorted(issued_high_water.items()))),
            form_base_commit=(
                form_generations[-1].get("base_commit_id")
                if isinstance(form_generations, list)
                and form_generations
                and isinstance(form_generations[-1], dict)
                else None
            ),
            lineage_base_commit=next(
                (
                    item.get("base_revision")
                    for item in identity_data.get("numbering_generations") or []
                    if isinstance(item, dict)
                ),
                None,
            ),
        ),
        None,
    )


RETIRED_CUTOVER_CONTROLS = (
    "previous_generation",
    "document_contract_cutover",
    "spec_plan_authority_adoption",
    "role_contract_adoption",
)


def _fill_pre_conformance_fields(data: dict) -> None:
    """Give a pre-SPEC-0087 base the form fields it predates.

    ponytail: compared bases only need statuses and transitions; drop this once
    no compared base predates SPEC-0087.
    """

    for profile in data.get("profiles") or []:
        if not isinstance(profile, dict):
            continue
        form = profile.get("form_contract")
        if isinstance(form, dict):
            form.setdefault("h1", "{{document_title}}")
        definition = profile.get("template_definition")
        if isinstance(definition, dict) and "conditions" not in definition:
            sections = form.get("sections", []) if isinstance(form, dict) else []
            definition["conditions"] = [
                {
                    "section_id": section["section_id"],
                    "evaluation": "content-review",
                    "basis": "A pre-SPEC-0087 Registry declared no judgement.",
                }
                for h2 in sections
                if isinstance(h2, dict)
                for section in [h2, *h2.get("children", [])]
                if isinstance(section, dict)
                and section.get("requiredness") == "conditional"
            ]
        if isinstance(definition, dict):
            _fill_pre_definition_fields(profile, definition, form)
    # Compatibility read, a cutover target: an adoption record
    # from before adoption states gains an `unrecorded` approval, so the
    # historical `origin/main` Registry (schema 6.0.0) still loads as the
    # transition and release-projection base. Every current record carries
    # `state`; remove this once `main` carries a generation-8 or later Registry.
    for record in data.get("contract_adoptions") or []:
        if isinstance(record, dict) and "state" not in record:
            filled = {}
            for key, value in record.items():
                filled[key] = value
                if key == "single_authoring_owner":
                    filled.update(
                        approved_by="unrecorded",
                        approved_at=record.get("effective_from", "1970-01-01"),
                        state="adopted",
                    )
            record.clear()
            record.update(filled)


def _fill_pre_definition_fields(profile: dict, definition: dict, form) -> None:
    """Give a pre-SPEC-0089 TemplateDefinition the fields it predates."""

    basis = "A pre-SPEC-0089 Registry declared none."
    definition.setdefault("relationships", ["authority"])
    if isinstance(definition.get("validation"), str):
        definition["validation"] = {
            "positive": [definition["validation"]],
            "negative": [basis],
            "regression": [basis],
        }
    if isinstance(definition.get("migration"), str):
        definition["migration"] = {
            "meaning_map": definition["migration"],
            "retained_history": basis,
            "rollback": basis,
        }
    if "headings" not in definition:
        titles = list(profile.get("required_sections") or []) + list(
            profile.get("optional_sections") or []
        )
        definition["headings"] = (
            []
            if isinstance(form, dict)
            else [
                {
                    "section_id": f"pre-{order}",
                    "level": 2,
                    "parent_id": None,
                    "title": title,
                    "order": order,
                    "requiredness": "required",
                    "condition": "always",
                    "content": basis,
                    "required_content": [basis],
                    "prohibited_content": [basis],
                    "empty_policy": "explain_none_or_not_applicable",
                    "validation_ids": ["FORM-STRUCTURE"],
                    "children": [],
                }
                for order, title in enumerate(titles or ["Native Structure"], start=1)
            ]
        )
    for table in definition.get("tables") or []:
        if isinstance(table, dict) and "column_definitions" not in table:
            columns = table.get("columns") or []
            table.update(
                name=basis,
                column_definitions=[
                    {"key": c, "meaning": basis, "data_type": "text", "required": True}
                    for c in columns
                ],
                minimum_rows=0,
                row_identity=columns[0] if columns else basis,
            )


def _parse_registry_text(
    text: str, *, source_path: str, historical: bool = False
) -> tuple[DocumentRegistry | None, list[Diagnostic]]:
    """Parse registry text without consulting repository paths."""

    try:
        data = json.loads(text, object_pairs_hook=_unique_object)
    except _DuplicateJsonKey as error:
        return None, [
            _registry_diagnostic(
                "REG_DUPLICATE_JSON_KEY",
                path=source_path,
                actual=str(error),
                expected="unique JSON object keys",
                message=f"Registry JSON key {str(error)!r} is duplicated.",
            )
        ]
    except json.JSONDecodeError as error:
        return None, [
            _registry_diagnostic(
                "REG_INVALID_JSON",
                path=source_path,
                actual=f"line {error.lineno}, column {error.colno}",
                expected="valid JSON",
                message="Registry is not valid JSON.",
            )
        ]

    if not isinstance(data, dict):
        return None, [
            _registry_diagnostic(
                "REG_INVALID_SHAPE",
                path=source_path,
                actual=type(data).__name__,
                expected="JSON object",
                message="Registry top level must be an object.",
            )
        ]
    controls = data.get("lifecycle_controls")
    if historical and isinstance(controls, dict):
        # ponytail: a pre-ADR-0016 base still declares these generation-7
        # cutover keys; drop the shim once no compared base predates SPEC-0049.
        for key in RETIRED_CUTOVER_CONTROLS:
            controls.pop(key, None)
    if historical:
        _fill_pre_conformance_fields(data)
    if "family_contracts" not in data:
        return None, [
            _registry_diagnostic(
                "REG_INVALID_FAMILY_CONTRACTS",
                path=source_path,
                actual="missing family_contracts",
                expected="closed type-to-authority mapping",
                message="Registry family_contracts is required.",
            )
        ]
    schema_version = data.get("schema_version")
    if schema_version in READABLE_GENERATIONS:
        expected_graph = {
            "draft": ["in-review", "approved", "cancelled"],
            "in-review": ["draft", "approved", "cancelled", "superseded"],
            "approved": ["in-review", "cancelled", "superseded"],
            "cancelled": [],
            "superseded": [],
        }
        profiles = data.get("profiles")
        authorities = (
            {item.get("id"): item for item in profiles if isinstance(item, dict)}
            if isinstance(profiles, list)
            else {}
        )
        for owner in ("sdlc:spec", "sdlc:plan"):
            profile = authorities.get(owner)
            if (
                not isinstance(profile, dict)
                or profile.get("allowed_statuses") != list(expected_graph)
                or profile.get("transitions") != expected_graph
            ):
                return None, [
                    _registry_diagnostic(
                        "REG_INVALID_SPEC_PLAN_AUTHORITY",
                        path=source_path,
                        actual=owner,
                        expected=expected_graph,
                        message="Selected Spec/Plan authority graph must be exact.",
                    )
                ]
    expected_top_level_fields = REGISTRY_TOP_LEVEL_FIELDS | (
        (CONTRACT_ADOPTION_FIELDS | REGISTRY_DEFINITION_FIELDS) & set(data)
    )
    # Historical Registries carry Archive controls; they are accepted and ignored.
    if ARCHIVE_CONTROL_FIELDS & set(data):
        expected_top_level_fields = expected_top_level_fields | ARCHIVE_CONTROL_FIELDS
    if STABLE_IDENTITY_CONTROL_FIELDS & set(data):
        expected_top_level_fields = (
            expected_top_level_fields | STABLE_IDENTITY_CONTROL_FIELDS
        )
    if set(data) != expected_top_level_fields:
        return None, [
            _registry_diagnostic(
                "REG_UNKNOWN_FIELD",
                path=source_path,
                actual=sorted(set(data) - expected_top_level_fields),
                expected=sorted(expected_top_level_fields),
                message="Registry top-level fields must match the closed contract.",
            )
        ]
    expected_tail = (
        ("topology_controls", "identity_controls")
        if STABLE_IDENTITY_CONTROL_FIELDS & set(data)
        else ()
    ) + (("archive_controls",) if ARCHIVE_CONTROL_FIELDS & set(data) else ())
    if expected_tail and tuple(data)[-len(expected_tail) :] != expected_tail:
        return None, [
            _registry_diagnostic(
                "REG_INVALID_TOPOLOGY_CONTROL",
                path=source_path,
                actual=list(data),
                expected=[*REGISTRY_TOP_LEVEL_FIELDS, *expected_tail],
                message="Registry extension controls must occupy the final top-level fields.",
            )
        ]
    string_fields = ("schema_version", "policy_authority", "human_contract")
    if not all(isinstance(data[field], str) for field in string_fields):
        return None, [
            _registry_diagnostic(
                "REG_INVALID_SHAPE",
                path=source_path,
                actual="non-string authority field",
                expected="string",
                message="Registry version and authority fields must be strings.",
            )
        ]
    family_contracts = data["family_contracts"]
    canonical_key_order = _string_tuple(data["canonical_key_order"])
    types = _string_tuple(data["types"])
    forbidden_keys = data["forbidden_keys"]
    template_defaults = data["template_defaults"]
    profiles_data = data["profiles"]
    lifecycle_controls = _lifecycle_controls_from_data(data["lifecycle_controls"])
    (
        topology_controls,
        identity_controls,
        stable_identity_diagnostic,
    ) = _stable_identity_controls_from_data(data, historical=historical)
    if stable_identity_diagnostic is not None:
        return None, [
            _registry_diagnostic(
                stable_identity_diagnostic,
                path=source_path,
                actual="invalid stable identity control object",
                expected="closed stable identity control schema",
                message="Registry stable identity controls do not match the closed contract.",
            )
        ]
    invalid_family_contracts = not isinstance(family_contracts, dict) or not all(
        isinstance(key, str) and isinstance(value, str)
        for key, value in family_contracts.items()
    )
    if (
        invalid_family_contracts
        or canonical_key_order is None
        or types is None
        or not isinstance(forbidden_keys, dict)
        or not all(
            isinstance(key, str) and isinstance(value, str)
            for key, value in forbidden_keys.items()
        )
        or not isinstance(template_defaults, dict)
        or not all(
            isinstance(key, str)
            and key in (canonical_key_order or ())
            and isinstance(value, str)
            and value
            and (key != "version" or historical or valid_document_version(value))
            for key, value in template_defaults.items()
        )
        or not isinstance(profiles_data, list)
        or isinstance(lifecycle_controls, Rejection)
    ):
        if not invalid_family_contracts and isinstance(lifecycle_controls, Rejection):
            return None, [
                _registry_diagnostic(
                    "REG_INVALID_LIFECYCLE_CONTROL",
                    path=source_path,
                    actual=_control_field("lifecycle_controls", lifecycle_controls),
                    expected=lifecycle_controls.expected,
                    message="Registry lifecycle control field does not match its contract.",
                )
            ]
        return None, [
            _registry_diagnostic(
                (
                    "REG_INVALID_FAMILY_CONTRACTS"
                    if invalid_family_contracts
                    else "REG_INVALID_SHAPE"
                ),
                path=source_path,
                actual="invalid registry collection",
                expected="closed string collections",
                message="Registry collections do not match the contract.",
            )
        ]

    profiles: list[DocumentProfile] = []
    for index, item in enumerate(profiles_data):
        if not isinstance(item, dict):
            return None, [
                _registry_diagnostic(
                    "REG_INVALID_SHAPE",
                    path=source_path,
                    actual=index,
                    expected="profile object",
                    message="Every registry profile must be an object.",
                )
            ]
        optional_profile_fields = {
            "initial_status",
            "frontmatter",
            "layer",
            "required_keys_by_status",
            "key_conditions",
            "supersession",
            "authorized_initial_statuses",
            "current_allowed_statuses",
            "authored_type",
            "section_rules",
            "prose_language",
            "form_contract",
            "template_definition",
            "transition_events",
        }
        item_fields = set(item)
        if (
            not item_fields.issubset(PROFILE_FIELDS)
            or not PROFILE_FIELDS - optional_profile_fields <= item_fields
        ):
            return None, [
                _registry_diagnostic(
                    "REG_UNKNOWN_FIELD",
                    path=source_path,
                    actual=sorted(item_fields - PROFILE_FIELDS),
                    expected=sorted(PROFILE_FIELDS),
                    message=f"Profile {index} fields must match the closed contract.",
                )
            ]
        document_type = item.get("type")
        family_contract = (
            family_contracts.get(document_type, REGISTRY_CONTRACT)
            if isinstance(document_type, str)
            else REGISTRY_CONTRACT
        )
        profile = profile_from_data(
            item, family_contract=family_contract, schema_version=schema_version
        )
        if isinstance(profile, Rejection):
            identifier = item["id"] if isinstance(item.get("id"), str) else index
            return None, [
                _registry_diagnostic(
                    "REG_INVALID_SHAPE",
                    path=source_path,
                    actual={"profile": identifier, "field": profile.field},
                    expected=profile.expected,
                    message="Registry profile field does not match its contract.",
                    profile=identifier if isinstance(identifier, str) else None,
                )
            ]
        profiles.append(profile)

    registry = DocumentRegistry(
        schema_version=data["schema_version"],
        policy_authority=data["policy_authority"],
        human_contract=data["human_contract"],
        family_contracts=dict(family_contracts),
        canonical_key_order=canonical_key_order,
        forbidden_keys=dict(forbidden_keys),
        template_defaults=dict(template_defaults),
        types=types,
        profiles=tuple(profiles),
        lifecycle_controls=lifecycle_controls,
        topology_controls=topology_controls,
        identity_controls=identity_controls,
        contract_adoptions=_adoption_records(data.get("contract_adoptions", [])),
        key_definitions=data.get("key_definitions", {}),
        relation_kinds=data.get("relation_kinds", {}),
        link_classes=data.get("link_classes", {}),
    )
    return registry, []


def _parse_registry_bytes(
    data: bytes, *, source_path: str
) -> tuple[DocumentRegistry | None, list[Diagnostic]]:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        return None, [
            _registry_diagnostic(
                "REG_READ_ERROR",
                path=source_path,
                actual=f"byte {error.start}: {error.reason}",
                expected="valid UTF-8 JSON registry",
                message="Document-contract registry is not valid UTF-8 text.",
            )
        ]
    return _parse_registry_text(text, source_path=source_path)


def _adoption_records(value: object) -> tuple[object, ...]:
    """Keep every adoption record; a non-list becomes one invalid record."""

    return tuple(value) if isinstance(value, list) else (None,)


def load_registry_structure(
    path: Path,
) -> tuple[DocumentRegistry | None, list[Diagnostic]]:
    """Load and validate the closed registry data model without filesystem policy."""

    source_path = str(path)
    try:
        data = path.read_bytes()
    except OSError as error:
        return None, [
            _registry_diagnostic(
                "REG_MISSING_REGISTRY",
                path=source_path,
                actual=str(error),
                expected="existing readable JSON registry",
                message="Document-contract registry could not be read.",
            )
        ]
    return _parse_registry_bytes(data, source_path=source_path)


def _registry_source_diagnostics(
    diagnostics: list[Diagnostic], *, source_path: str
) -> list[Diagnostic]:
    return [
        Diagnostic(
            code=item.code,
            path=source_path,
            profile=item.profile,
            actual=item.actual,
            expected=item.expected,
            contract=item.contract,
            template=item.template,
            fixable=item.fixable,
            message=item.message,
        )
        for item in diagnostics
    ]


__all__ = tuple(
    name
    for name, value in globals().items()
    if callable(value) and getattr(value, "__module__", None) == __name__
)
