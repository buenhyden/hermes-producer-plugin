"""Exact Spec and Plan authority graphs."""

from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path
import re

try:
    from .form_generations import CURRENT_GENERATION, READABLE_GENERATIONS
    from .role_core import (
        CORE_DIGEST,
        CORE_FORM,
        LOCAL_DOMAIN_ROLES,
        conformance_findings,
        core_roles,
    )
    from .semver_rules import valid_document_version
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import CURRENT_GENERATION, READABLE_GENERATIONS
    from role_core import (
        CORE_DIGEST,
        CORE_FORM,
        LOCAL_DOMAIN_ROLES,
        conformance_findings,
        core_roles,
    )
    from semver_rules import valid_document_version


def validate_spec_plan_graphs(registry, add) -> None:
    expected_edges = {
        "draft": ("in-review", "approved", "cancelled"),
        "in-review": ("draft", "approved", "cancelled", "superseded"),
        "approved": ("in-review", "cancelled", "superseded"),
        "cancelled": (),
        "superseded": (),
    }
    for owner in ("sdlc:spec", "sdlc:plan"):
        profile = next((item for item in registry.profiles if item.id == owner), None)
        if (
            profile is None
            or tuple(profile.allowed_statuses) != tuple(expected_edges)
            or {key: tuple(value) for key, value in profile.transitions.items()}
            != expected_edges
        ):
            add(
                "REG_INVALID_SPEC_PLAN_AUTHORITY",
                actual=owner if profile is None else dict(profile.transitions),
                expected=expected_edges,
                message="Selected Spec and Plan authority graph must be exact.",
                profile=profile,
            )


def validate_generation7_roles(registry, add) -> None:
    """Bind role contracts whose exact states and H2 order changed in G7."""
    if registry.schema_version not in READABLE_GENERATIONS:
        return
    active = {
        "draft": ("in-review",),
        "in-review": ("draft", "active"),
        "active": ("in-review", "deprecated", "superseded", "retired"),
        "deprecated": ("superseded", "retired"),
        "superseded": (),
        "retired": (),
    }
    graphs = {
        "governance:rule": active,
        "governance:control": active,
        "governance:contract": active,
        "sdlc:architecture-description": active,
        "operation:guide": active,
        "operation:policy": active,
        "operation:runbook": active,
        "sdlc:requirement": {
            "draft": ("in-review",),
            "in-review": ("draft", "approved"),
            "approved": ("in-review", "superseded", "retired"),
            "superseded": (),
            "retired": (),
        },
        "sdlc:architecture-decision": {
            "proposed": ("accepted", "rejected"),
            "accepted": ("deprecated", "superseded"),
            "rejected": (),
            "deprecated": ("superseded",),
            "superseded": (),
        },
        "sdlc:task": {
            "draft": ("ready", "cancelled"),
            "ready": ("in-progress", "blocked", "cancelled"),
            "in-progress": ("blocked", "completed", "cancelled"),
            "blocked": ("ready", "in-progress", "cancelled"),
            "completed": (),
            "cancelled": (),
        },
        "operation:incident": {
            "open": ("investigating",),
            "investigating": ("mitigated",),
            "mitigated": ("resolved",),
            "resolved": ("investigating", "closed"),
            "closed": (),
        },
        "operation:postmortem": {
            "draft": ("in-review",),
            "in-review": ("published",),
            "published": ("superseded",),
            "superseded": (),
        },
    }
    headings = {
        "archive:readme-catalog": (
            "Overview",
            "Scope",
            "Access and Recovery",
            "Related Documents",
        ),
    }
    profiles = {profile.id: profile for profile in registry.profiles}
    for profile_id, expected in graphs.items():
        profile = profiles.get(profile_id)
        if (
            profile is None
            or tuple(profile.allowed_statuses) != tuple(expected)
            or {key: tuple(value) for key, value in profile.transitions.items()}
            != expected
        ):
            add(
                "REG_INVALID_ROLE_GRAPH",
                actual=profile_id if profile is None else dict(profile.transitions),
                expected=expected,
                message="Generation-7 role status graph must be exact.",
                profile=profile,
            )
    # The bound forms register no conditional H2; former conditional sections
    # are H3s or content of a registered H3.
    optional: dict[str, tuple[str, ...]] = {}
    for profile_id, pin in FORM_PINS.items():
        profile = profiles.get(profile_id)
        bound = (
            None
            if profile is None
            else (profile.form_contract, profile.form_role, profile.form_digest)
        )
        if bound != pin:
            add(
                "REG_INVALID_ROLE_SECTIONS",
                actual=bound,
                expected=pin,
                message="An adopted role must bind its exact form sections.",
                profile=profile,
            )
    for profile in registry.profiles:
        if profile.form_contract is not None and profile.id not in FORM_PINS:
            add(
                "REG_INVALID_ROLE_SECTIONS",
                actual=profile.id,
                expected="a FORM_PINS entry for every profile binding a form",
                message="A profile binding a form needs a section digest pin.",
                profile=profile,
            )
    # A core-bound profile takes its H2 list from the adopted role core.
    roles = core_roles() or {}
    for profile in registry.profiles:
        if profile.form_contract == CORE_FORM and profile.form_role in roles:
            headings[profile.id] = tuple(
                section["title_en"] for section in roles[profile.form_role]["sections"]
            )
    for profile_id, expected in headings.items():
        profile = profiles.get(profile_id)
        if (
            profile is None
            or profile.required_sections != expected
            or profile.optional_sections != optional.get(profile_id, ())
        ):
            add(
                "REG_INVALID_ROLE_SECTIONS",
                actual=profile_id
                if profile is None
                else {
                    "required": profile.required_sections,
                    "optional": profile.optional_sections,
                },
                expected={
                    "required": expected,
                    "optional": optional.get(profile_id, ()),
                },
                message="Generation-7 role H2 order must be exact.",
                profile=profile,
            )
    validate_core_conformance(registry, add)


# Each role pin is the digest of its bound sections under
# `registry_form_parsing.form_sections_digest`; a change to any H2 or H3
# title, order, requiredness, condition or text must move the pin and the
# adoption record in the same reviewed change.
SURFACE_FORM = ("README-SURFACE-FORM-1", "1.0.0")
# Each adopted form edition and the digest of its source. A local form has no
# package file, so its source digest is the digest of its bound sections.
FORM_SOURCES = {
    SURFACE_FORM: "sha256:cfe41a66e66075f4397f47c7c619cfdb051239451f3b31a82dc80f4e66f02fbd",
    # The committed role core snapshot; `role_core` re-hashes the file.
    CORE_FORM: CORE_DIGEST,
}
# Contracts that bind no form; their scope names repository consumers, not
# profiles, and their digest is that of the package file or committed edition
# snapshot each record names.
CONTRACT_SOURCES = {
    (
        "WORKSPACE-DOCUMENT-CORE",
        "1.1.0",
    ): "sha256:d9f359861a84544f8d042cb531372292af22345e61aca7c64737a9213f5373d0",
    (
        "WORKSPACE-DOCUMENT-CORE",
        "1.1.1",
    ): "sha256:06557d66f41bcd69ba4523c2dabfe21b897848689259a3a65602546db6b0fc48",
    (
        "WORKSPACE-DOCUMENT-CORE",
        "1.2.0",
    ): "sha256:0b14f610a43006e8323755b5d99408e1456e7bc1fd0395f7a4aa90242dbe5be8",
    (
        "WORKSPACE-GOVERNANCE-OWNERSHIP",
        "1.0.1",
    ): "sha256:e0fe4a75ff542b52e7f97551e8bbe9755726bb179b6cf061dc00a4dbbeb3d213",
    (
        "TemplateDefinition",
        "18.0.0",
    ): "sha256:8b6ad1be5e2647a5806720a006ca14896ed695f33e2d8041dfd542134b0b9f89",
    (
        "repository-vocabulary",
        "3.0.1",
    ): "sha256:ce570deaa566c1f3fe74c5da39294644cf8360ebec19935d0975812ab9808ba6",
    (
        "repository-vocabulary",
        "4.0.0",
    ): "sha256:acb0164d6ea4c1f61370217872307a776a29ee53c78fad2efa61feef85fd009e",
    (
        "TemplateDefinition",
        "16.0.0",
    ): "sha256:b82c645806556afcc5bdef4d2558cc28d635a9aebb157a5f8efc96eb5a44c476",
    (
        "TemplateDefinition",
        "17.0.0",
    ): "sha256:40537c7a021d02d246532b6380336df6bc134dc4c480d54372b187b4f679af09",
    (
        "QA-STAGES-1",
        "1.0.0",
    ): "sha256:12d8962c96c769cd3bbc12bcc2e9d29b31d4e60e9a48190c2d1ad6934030e873",
    # The A02B contract's canonical JSON digest; architecture_archive.py
    # re-hashes the file before using it.
    (
        "ARCHITECTURE-ARCHIVE-CONTRACT",
        "1.0.0",
    ): "sha256:33722cfe98ddc8095267d0bf454b5b5e5eda7d391211d95a6da19a0052b79964",
    (
        "ARCHITECTURE-ARCHIVE-CONTRACT",
        "1.0.1",
    ): "sha256:2248e9e4da2b10fd9f3c87881ea132bb8c2eb261b917e049f142e87dfbf032e3",
}
ADOPTION_STATES = {"draft", "approved", "adopted"}


def _iso_date(value: object) -> bool:
    from datetime import date

    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


FORM_PINS = {
    "reference:data": (
        CORE_FORM,
        "data-reference",
        "sha256:7643d491d8b976157f7a80263c0790eb198824c2fdc47dfd984d625dbe7088ef",
    ),
    "reference:research": (
        CORE_FORM,
        "research",
        "sha256:1c60077dd2e681fa0875cad4476104ae313e11b33be6f3a9d90f5ca7045b72c8",
    ),
    "reference:audit": (
        CORE_FORM,
        "audit",
        "sha256:38c9319d5ce20cd7eb846b8276b2c0df99be09df9d98963a4b53dd2b4dd06f2a",
    ),
    "sdlc:spec": (
        CORE_FORM,
        "spec",
        "sha256:98aeacfe8e4cf1644d3d9f0c48e4faf7aaa1a1c2ea8a4813756dfd71ecdbdb02",
    ),
    "sdlc:plan": (
        CORE_FORM,
        "plan",
        "sha256:5f5562088968c896a269299756e40454b82340592894992d6eb07206ff3b2518",
    ),
    "sdlc:task": (
        CORE_FORM,
        "task",
        "sha256:09d308c2fe8bb8ccc15ec5cf63ff91fb1cc9204c810e31d60bec422882294e71",
    ),
    "operation:guide": (
        CORE_FORM,
        "guide",
        "sha256:4e430b6b0c6ebd75a654d994601426dd06bc5cd9372b6173c1e3bc9d8efa3b08",
    ),
    "operation:runbook": (
        CORE_FORM,
        "runbook",
        "sha256:5fd3c578a5b032e575d086d4d8f5ff2df8eb7ce955f5c90daf156fe3f8135ed1",
    ),
    "operation:policy": (
        CORE_FORM,
        "policy",
        "sha256:62ab8eaf6bef15d6723ca68ceea06a0f614d3739a299244fef1153dbbbf071db",
    ),
    "governance:rule": (
        CORE_FORM,
        "policy",
        "sha256:62ab8eaf6bef15d6723ca68ceea06a0f614d3739a299244fef1153dbbbf071db",
    ),
    "governance:control": (
        CORE_FORM,
        "policy",
        "sha256:62ab8eaf6bef15d6723ca68ceea06a0f614d3739a299244fef1153dbbbf071db",
    ),
    "governance:contract": (
        CORE_FORM,
        "policy",
        "sha256:62ab8eaf6bef15d6723ca68ceea06a0f614d3739a299244fef1153dbbbf071db",
    ),
    "operation:incident": (
        CORE_FORM,
        "incident",
        "sha256:0b06d86b618daf3b40ed1b8d52ff17a6dc0b87aaa2ae9ee1084b246e0e158d19",
    ),
    "operation:postmortem": (
        CORE_FORM,
        "postmortem",
        "sha256:04b64c177e97bb98538672a03611bdefcd3910fd8f2bf9a7da9445468b35a01a",
    ),
    "sdlc:requirement": (
        CORE_FORM,
        "requirement",
        "sha256:9585750c542fff087b576929bfd18e0b2d64f9bc4f059cf16adc8c30fb0ecff1",
    ),
    "sdlc:architecture-description": (
        CORE_FORM,
        "architecture",
        "sha256:5c46742f482da6d3f6227ecb1c63fd2ab8f25ed902f35d2baa8fed1aa63c52c3",
    ),
    "sdlc:architecture-decision": (
        CORE_FORM,
        "decision",
        "sha256:b4a65e0ac747c8590288020bf26f3fc4f4fa1b2aa6ea267bbf0463f79149d208",
    ),
    "common:readme-root": (
        CORE_FORM,
        "root-readme",
        "sha256:74a77e36c47a87aa8b0251ccf8e074cb6b3491c6be1ad58bd112b498fcc99096",
    ),
    "common:readme-service": (
        CORE_FORM,
        "service-readme",
        "sha256:6693833361ae2ebca6e2ad96026616c1efc3e3e1ef5d9a16977a41df59d293ef",
    ),
    "common:readme-docs-hub": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "common:readme-template-stage": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "common:readme-template-package": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "governance:readme-docs-stage": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "governance:readme-runtime-governance": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "governance:readme-repository-surface": (
        SURFACE_FORM,
        "surface-readme",
        "sha256:cfe41a66e66075f4397f47c7c619cfdb051239451f3b31a82dc80f4e66f02fbd",
    ),
    "governance:readme-scripts-surface": (
        SURFACE_FORM,
        "surface-readme",
        "sha256:cfe41a66e66075f4397f47c7c619cfdb051239451f3b31a82dc80f4e66f02fbd",
    ),
    "governance:readme-github-surface": (
        SURFACE_FORM,
        "surface-readme",
        "sha256:cfe41a66e66075f4397f47c7c619cfdb051239451f3b31a82dc80f4e66f02fbd",
    ),
    "sdlc:readme-docs-stage": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "operation:readme-docs-stage": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "operation:readme-package": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "reference:readme-docs-stage": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "reference:readme-package": (
        CORE_FORM,
        "stage-readme",
        "sha256:fffbb4b44c4c4f05fe01bb28c5d18f31e7944edebacadc1cc1abb7b20865bfff",
    ),
    "governance:readme-workspace": (
        SURFACE_FORM,
        "surface-readme",
        "sha256:cfe41a66e66075f4397f47c7c619cfdb051239451f3b31a82dc80f4e66f02fbd",
    ),
    "governance:agents-root": (
        CORE_FORM,
        "agent-instructions",
        "sha256:725fa643bce6c0bddd2699d8c409941bb96a769a92834cc6a4fd6648baa6bf82",
    ),
    "governance:agents-folder": (
        CORE_FORM,
        "agent-instructions",
        "sha256:725fa643bce6c0bddd2699d8c409941bb96a769a92834cc6a4fd6648baa6bf82",
    ),
    "governance:skill": (
        CORE_FORM,
        "skill",
        "sha256:39a61725998e5a00460f43542654c86f6afd5e9550f7f48030b26e19984c9b11",
    ),
}


def validate_form_adoptions(registry, add) -> None:
    """Bind every form-carrying profile to exactly one adoption record."""

    try:
        from .document_contract_types import CONTRACT_ADOPTION_KEYS
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from document_contract_types import CONTRACT_ADOPTION_KEYS

    profiles = {profile.id: profile for profile in registry.profiles}
    covered: dict[str, tuple[str, str]] = {}
    seen_editions: set[tuple[object, object]] = set()
    for record in registry.contract_adoptions:
        if (
            not isinstance(record, dict)
            or tuple(record) != CONTRACT_ADOPTION_KEYS
            or not all(
                isinstance(record[key], list)
                for key in ("scope", "exceptions", "extensions")
            )
            or not all(
                isinstance(record[key], str) and record[key].strip()
                for key in CONTRACT_ADOPTION_KEYS
                if key not in ("scope", "exceptions", "extensions")
            )
            or not valid_document_version(record["version"])
            or not valid_document_version(record["consumer_version"])
            or record["content_digest"]
            != {**FORM_SOURCES, **CONTRACT_SOURCES}.get(
                (record["contract_id"], record["version"])
            )
            or not record["scope"]
            or record["state"] not in ADOPTION_STATES
            # A current Registry's adoptions are consumed at its own generation.
            or (
                registry.schema_version == CURRENT_GENERATION
                and record["consumer_version"] != registry.schema_version
            )
            or not _iso_date(record["approved_at"])
            or not _iso_date(record["effective_from"])
            or record["approved_at"] > record["effective_from"]
            or not all(isinstance(item, str) and item for item in record["scope"])
            or (record["contract_id"], record["version"]) in seen_editions
        ):
            add(
                "REG_INVALID_FORM_ADOPTION",
                actual=record if not isinstance(record, dict) else list(record),
                expected=list(CONTRACT_ADOPTION_KEYS),
                message="A contract adoption record must carry every field in order.",
            )
            continue
        seen_editions.add((record["contract_id"], record["version"]))
        if (record["contract_id"], record["version"]) in CONTRACT_SOURCES:
            continue
        for profile_id in record["scope"]:
            profile = profiles.get(profile_id) if isinstance(profile_id, str) else None
            if (
                profile is None
                or profile_id in covered
                or profile.form_contract != (record["contract_id"], record["version"])
            ):
                add(
                    "REG_INVALID_FORM_ADOPTION",
                    actual=profile_id,
                    expected="a profile binding this contract edition, adopted once",
                    message="Adoption scope must name profiles that bind the adopted edition.",
                    profile=profile,
                )
            covered[profile_id] = (record["contract_id"], record["version"])
    template_ids: dict[str, str] = {}
    for profile in registry.profiles:
        if profile.template_definition is not None and not set(
            profile.template_definition["relationships"]
        ) <= set(registry.relation_kinds):
            add(
                "REG_INVALID_FORM_ADOPTION",
                actual=profile.template_definition["relationships"],
                expected=sorted(registry.relation_kinds),
                message="A TemplateDefinition names only Registry relation kinds.",
                profile=profile,
            )
        # DOC-11: every profile declares a TemplateDefinition, common form or not.
        if profile.template_definition is None:
            add(
                "REG_INVALID_FORM_ADOPTION",
                actual=profile.id,
                expected="a template_definition for every profile",
                message="Every profile must declare its TemplateDefinition.",
                profile=profile,
            )
        if profile.form_contract is not None and profile.id not in covered:
            add(
                "REG_INVALID_FORM_ADOPTION",
                actual=profile.id,
                expected="an adoption record naming the profile",
                message="A profile binding a form needs an adoption record.",
                profile=profile,
            )
        definition = profile.template_definition
        if definition is None:
            continue
        template_id = str(definition["template_id"])
        if template_id in template_ids:
            add(
                "REG_INVALID_FORM_ADOPTION",
                actual=template_id,
                expected="a template_id unique across profiles",
                message=f"Template id is already used by {template_ids[template_id]}.",
                profile=profile,
            )
        template_ids[template_id] = profile.id


def validate_key_definitions(registry, add) -> None:
    """DOC-04: one complete definition per canonical key, agreeing with profiles."""

    try:
        from .document_contract_types import (
            KEY_DEFINITION_KEYS,
            KEY_VALUE_TYPES,
            KEY_WRITERS,
            SCALAR_FORMAT_VALUE_TYPES,
        )
    except ImportError:  # direct scripts/lib import mode
        from document_contract_types import (
            KEY_DEFINITION_KEYS,
            KEY_VALUE_TYPES,
            KEY_WRITERS,
            SCALAR_FORMAT_VALUE_TYPES,
        )

    definitions = registry.key_definitions
    if not isinstance(definitions, dict) or list(definitions) != list(
        registry.canonical_key_order
    ):
        add(
            "REG_INVALID_KEY_DEFINITION",
            actual=list(definitions) if isinstance(definitions, dict) else definitions,
            expected=list(registry.canonical_key_order),
            message="key_definitions must define every canonical key, in order.",
        )
        definitions = definitions if isinstance(definitions, dict) else {}
    for key, definition in definitions.items():
        if (
            not isinstance(definition, dict)
            or tuple(definition) != KEY_DEFINITION_KEYS
            or not all(
                isinstance(definition[field], str) and definition[field].strip()
                for field in KEY_DEFINITION_KEYS
                if field != "consumers"
            )
            or definition["value_type"] not in KEY_VALUE_TYPES
            or definition["writer"] not in KEY_WRITERS
            or not isinstance(definition["consumers"], list)
            or not definition["consumers"]
            or not all(
                isinstance(path, str) and path for path in definition["consumers"]
            )
        ):
            add(
                "REG_INVALID_KEY_DEFINITION",
                actual=key,
                expected=list(KEY_DEFINITION_KEYS),
                message="A key definition needs every field, a known type and writer, and a consumer.",
            )
    for profile in registry.profiles:
        for key, scalar_format in profile.scalar_formats.items():
            definition = definitions.get(key)
            if isinstance(definition, dict) and SCALAR_FORMAT_VALUE_TYPES.get(
                scalar_format
            ) != definition.get("value_type"):
                add(
                    "REG_INVALID_KEY_DEFINITION",
                    actual=f"{key}: {scalar_format}",
                    expected=definition.get("value_type"),
                    message="A profile scalar format must match its key's value type.",
                    profile=profile,
                )


def validate_relation_contracts(registry, add) -> None:
    """DOC-07 and DOC-09: every relation kind and link class has one contract."""

    try:
        from .document_contract_types import (
            LINK_CLASS_FIELDS,
            LINK_CLASSES,
            RELATION_FIELDS,
            RELATION_KINDS,
            RELATION_REVERSES,
        )
    except ImportError:  # direct scripts/lib import mode
        from document_contract_types import (
            LINK_CLASS_FIELDS,
            LINK_CLASSES,
            RELATION_FIELDS,
            RELATION_KINDS,
            RELATION_REVERSES,
        )

    for table, names, fields in (
        (registry.relation_kinds, RELATION_KINDS, RELATION_FIELDS),
        (registry.link_classes, LINK_CLASSES, LINK_CLASS_FIELDS),
    ):
        if not isinstance(table, dict) or tuple(table) != names:
            add(
                "REG_INVALID_RELATION_CONTRACT",
                actual=list(table) if isinstance(table, dict) else table,
                expected=list(names),
                message="Relation kinds and link classes must each be listed once, in order.",
            )
            continue
        for name, entry in table.items():
            lists = ("enforcement", "required_properties")
            if (
                not isinstance(entry, dict)
                or tuple(entry) != fields
                or not all(
                    isinstance(entry[field], str) and entry[field].strip()
                    for field in fields
                    if field not in lists
                )
                or not all(
                    isinstance(entry[field], list)
                    and entry[field]
                    and all(
                        isinstance(item, str) and item.strip() for item in entry[field]
                    )
                    for field in fields
                    if field in lists
                )
                or ("reverse" in entry and entry["reverse"] not in RELATION_REVERSES)
            ):
                add(
                    "REG_INVALID_RELATION_CONTRACT",
                    actual=name,
                    expected=list(fields),
                    message="A relation or link contract needs every field and an enforcer.",
                )


@lru_cache(maxsize=1)
def _release_role_pattern() -> re.Pattern[str]:
    schema_path = (
        Path(__file__).resolve().parents[2]
        / "docs/99.templates/01.contracts/template-definition.schema.json"
    )
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return re.compile(schema["properties"]["role"]["not"]["pattern"])


def validate_no_release_role(registry, add) -> None:
    """W03: the separate Release document role is removed and stays removed.

    Git tags, GitHub Releases and the CHANGELOG surface remain; a profile that
    re-registers a Release document role under any family is rejected.
    """

    pattern = _release_role_pattern()
    for profile in registry.profiles:
        role = str(profile.id).split(":", 1)[-1]
        definition = profile.template_definition or {}
        if pattern.search(role) or pattern.search(str(definition.get("role", ""))):
            add(
                "REG_RELEASE_DOCUMENT_ROLE",
                actual=profile.id,
                expected="no separate Release document role",
                message=(
                    f"Profile {profile.id} re-registers the removed Release "
                    "document role; release facts belong to Task evidence, "
                    "operations procedures, tags, GitHub Releases or the CHANGELOG."
                ),
            )


def validate_core_conformance(registry, add) -> None:
    """A profile bound to the adopted role core renders that core role exactly."""

    for profile in registry.profiles:
        if profile.form_contract != CORE_FORM:
            continue
        tables = list((profile.template_definition or {}).get("tables", []))
        for finding in conformance_findings(
            profile.form_role or "", profile.form_sections, tables
        ):
            add(
                "REG_INVALID_ROLE_SECTIONS",
                actual=profile.id,
                expected=f"the {CORE_FORM[0]} {CORE_FORM[1]} role {profile.form_role}",
                message=f"A core-bound form must equal its core role: {finding}.",
                profile=profile,
            )
    # A profile with no core role is a native format or a recorded domain role.
    for profile in registry.profiles:
        if (
            profile.form_contract != CORE_FORM
            and profile.exception_class != "native-format"
            and profile.id not in LOCAL_DOMAIN_ROLES
        ):
            add(
                "REG_INVALID_ROLE_SECTIONS",
                actual=profile.id,
                expected="a core role, a native format or a recorded domain role",
                message="A profile with no core role must be classified.",
                profile=profile,
            )


def validate_canonical_key_order(registry, add) -> None:
    """Keep legacy key order until the new metadata contract is adopted."""
    try:
        from .document_contract_types import CANONICAL_KEYS
        from .common_document import common_contract_adopted
    except ImportError:
        from document_contract_types import CANONICAL_KEYS
        from common_document import common_contract_adopted
    expected_canonical_keys = (
        CANONICAL_KEYS
        if common_contract_adopted(registry)
        else tuple(key for key in CANONICAL_KEYS if key not in {"scope", "lifecycle"})
    )
    if registry.canonical_key_order != expected_canonical_keys or len(
        set(registry.canonical_key_order)
    ) != len(registry.canonical_key_order):
        add(
            "REG_INVALID_KEY_ORDER",
            actual=list(registry.canonical_key_order),
            expected=list(expected_canonical_keys),
            message="Canonical Frontmatter key order is invalid.",
        )
