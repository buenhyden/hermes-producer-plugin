"""Shared immutable types and closed values for document contracts."""

from __future__ import annotations

from dataclasses import dataclass, field as dataclass_field
import re
from typing import Literal, Mapping


FRONTMATTER_CONTRACT = "strict-flat-frontmatter"
REGISTRY_CONTRACT = "document-contract-registry"
SDLC_FLOW_CONTRACT = "sdlc-flow-contract"
KEY_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
BLOCK_SCALAR_HEADER_PATTERN = re.compile(r"^[|>](?:[+-](?:[1-9])?|[1-9][+-]?)?$")


@dataclass(frozen=True)
class ScalarValue:
    raw: str
    value: str
    quoted: bool


@dataclass(frozen=True)
class ParsedDocument:
    fields: dict[str, ScalarValue]
    key_order: tuple[str, ...]
    body: str
    frontmatter_end_line: int
    path: str = ""


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    profile: str | None
    actual: object | None
    expected: object | None
    contract: str
    template: str | None
    fixable: bool
    message: str


@dataclass(frozen=True)
class AuthorityControls:
    decision_profiles: tuple[str, ...]
    decision_statuses: tuple[str, ...]


@dataclass(frozen=True)
class LifecycleProfileControl:
    profile_id: str
    wip_statuses: tuple[str, ...]
    identity: Literal["scope", "spec", "owner"]
    limit: int


@dataclass(frozen=True)
class LifecycleControls:
    authority: AuthorityControls
    profiles: tuple[LifecycleProfileControl, ...]
    authorization: Mapping[str, object] | None = None


@dataclass(frozen=True)
class TopologyControls:
    active_roots: tuple[str, ...]
    forbid_date_paths: bool
    date_path_exceptions: tuple[str, ...]


@dataclass(frozen=True)
class IdentityControls:
    declaration_key: str
    component_keys: tuple[str, ...]
    excluded_roots: tuple[str, ...]
    uniqueness_scope: str
    path_identity_match: bool
    issued_high_water: Mapping[str, int]
    # The form-migration receipt's base commit, and the first numbering
    # generation's base revision that shows the template's own history is present.
    form_base_commit: str | None = None
    lineage_base_commit: str | None = None


@dataclass(frozen=True)
class StableIdentity:
    """Registry-owned identity declaration for one document profile."""

    kind: str
    keys: tuple[str, ...]
    path_number_source: str
    prefixes: dict[str, str] = dataclass_field(default_factory=dict)
    identity_forms: dict[str, str] = dataclass_field(default_factory=dict)


@dataclass(frozen=True)
class Supersession:
    """Closed profile declaration for one bidirectional authority relation."""

    identity_key: str
    superseded_status: str
    superseded_by_key: str
    supersedes_key: str
    target_profile: str
    bidirectional: bool


@dataclass(frozen=True)
class FormSection:
    """One H2 or H3 of a common document form, bound from its contract."""

    section_id: str
    level: int
    parent_id: str | None
    title: str
    order: int
    requiredness: str
    condition: str
    empty_policy: str


@dataclass(frozen=True)
class DocumentProfile:
    id: str
    document_type: str
    profile: str
    targets: tuple[str, ...]
    required_keys: tuple[str, ...]
    optional_keys: tuple[str, ...]
    forbidden_keys: tuple[str, ...]
    scalar_formats: dict[str, str]
    allowed_statuses: tuple[str, ...]
    transitions: dict[str, tuple[str, ...]]
    required_sections: tuple[str, ...]
    optional_sections: tuple[str, ...]
    forbidden_sections: tuple[str, ...]
    template: str
    readme: dict[str, object]
    placeholders: dict[str, object]
    exception_class: str
    required_keys_by_status: dict[str, tuple[str, ...]] = dataclass_field(
        default_factory=dict
    )
    family_contract: str = REGISTRY_CONTRACT
    lifecycle_class: str = "authority"
    retention_mode: str = "retain-in-place"
    layer: str = ""
    stable_identity: StableIdentity = dataclass_field(
        default_factory=lambda: StableIdentity(
            kind="path", keys=(), path_number_source="none"
        )
    )
    supersession: Supersession | None = None
    frontmatter_mode: str = "flat"
    section_rules: dict[str, bool] = dataclass_field(default_factory=dict)
    prose_language: str | None = None
    authorized_initial_statuses: tuple[str, ...] = ()
    current_allowed_statuses: tuple[str, ...] = ()
    authored_type: str | None = None
    initial_status: str | None = None
    form_contract: tuple[str, str] | None = None
    form_role: str | None = None
    form_digest: str | None = None
    form_sections: tuple[FormSection, ...] = ()
    template_definition: dict[str, object] | None = None
    transition_events: dict[tuple[str, str], dict] = dataclass_field(
        default_factory=dict
    )


@dataclass(frozen=True)
class DocumentRegistry:
    schema_version: str
    policy_authority: str
    human_contract: str
    family_contracts: dict[str, str]
    canonical_key_order: tuple[str, ...]
    forbidden_keys: dict[str, str]
    template_defaults: dict[str, str]
    types: tuple[str, ...]
    profiles: tuple[DocumentProfile, ...]
    lifecycle_controls: LifecycleControls
    topology_controls: TopologyControls | None = None
    identity_controls: IdentityControls | None = None
    contract_adoptions: tuple[dict[str, object], ...] = ()
    key_definitions: dict[str, dict[str, object]] = dataclass_field(
        default_factory=dict
    )
    relation_kinds: dict[str, dict[str, object]] = dataclass_field(default_factory=dict)
    link_classes: dict[str, dict[str, object]] = dataclass_field(default_factory=dict)


class _DuplicateJsonKey(ValueError):
    pass


REGISTRY_TOP_LEVEL_FIELDS = {
    "schema_version",
    "policy_authority",
    "human_contract",
    "family_contracts",
    "canonical_key_order",
    "forbidden_keys",
    "template_defaults",
    "types",
    "profiles",
    "lifecycle_controls",
}
STABLE_IDENTITY_CONTROL_FIELDS = {
    "topology_controls",
    "identity_controls",
}
ARCHIVE_CONTROL_FIELDS = {"archive_controls"}
CONTRACT_ADOPTION_FIELDS = {"contract_adoptions"}
REGISTRY_DEFINITION_FIELDS = {"key_definitions", "relation_kinds", "link_classes"}
# DOC-09 (W03 §2): the relation kinds a governed link can carry, in this order.
RELATION_KINDS = (
    "authority",
    "structural_ownership",
    "constraint",
    "traceability",
    "promotion",
    "supersession",
    "change_impact",
    "change_propagation",
)
RELATION_FIELDS = (
    "meaning",
    "direction",
    "cardinality",
    "writer",
    "reverse",
    "enforcement",
)
# derived: computed from the one written side; atomic-pair: both sides written by
# hand and checked together; manual: a hand-kept reverse awaiting derivation.
RELATION_REVERSES = {"derived", "atomic-pair", "manual", "none"}
# DOC-07 (W03 §2): the four link classes, in this order.
LINK_CLASSES = ("normative", "evidence", "historical", "navigation")
LINK_CLASS_FIELDS = ("meaning", "required_properties", "marker", "enforcement")
# DOC-04: one definition per canonical front-matter key, fields in this order.
KEY_DEFINITION_KEYS = (
    "purpose",
    "value_type",
    "writer",
    "duplicates",
    "consumers",
    "lifecycle",
    "migration",
)
KEY_VALUE_TYPES = {
    "text",
    "semver",
    "date",
    "datetime",
    "identifier",
    "identifier-list",
    "enum",
    "object",
}
KEY_WRITERS = {"authored", "derived", "reserved"}
# The value type a profile scalar format implies for its key.
SCALAR_FORMAT_VALUE_TYPES = {
    "semver": "semver",
    "quoted-date": "date",
    "stable-task-id": "identifier",
    "non-empty": "text",
    "iso8601-offset-datetime": "datetime",
    "quoted-string": "text",
    "stable-artifact-id": "identifier",
}
CONTRACT_ADOPTION_KEYS = (
    "contract_id",
    "version",
    "single_authoring_owner",
    "approved_by",
    "approved_at",
    "state",
    "source_revision",
    "content_digest",
    "approval_ref",
    "scope",
    "exceptions",
    "effective_from",
    "migration",
    "rollback",
    "local_adapter",
    "extensions",
    "consumer_version",
)
FORM_SECTION_KEYS = {
    "section_id",
    "level",
    "parent_id",
    "title",
    "order",
    "requiredness",
    "condition",
    "content",
    "required_content",
    "prohibited_content",
    "empty_policy",
    "validation_ids",
    "children",
}
FORM_CONTRACT_KEYS = {
    "contract_id",
    "h1",
    "contract_version",
    "role_id",
    "extension_policy",
    "sections",
}
TEMPLATE_DEFINITION_KEYS = {
    "template_id",
    "role",
    "contract_version",
    "purpose",
    "responsibility",
    "non_goals",
    "policy_refs",
    "vocabulary_refs",
    "applicability",
    "headings",
    "extensions",
    "conditions",
    "tables",
    "relationships",
    "consumer_paths",
    "validation",
    "migration",
}
TOPOLOGY_CONTROL_FIELDS = {
    "active_roots",
    "forbid_date_paths",
    "date_path_exceptions",
}
IDENTITY_CONTROL_FIELDS = {
    "declaration_key",
    "component_keys",
    "excluded_roots",
    "uniqueness_scope",
    "path_identity_match",
    "issued_high_water",
}
OPTIONAL_IDENTITY_CONTROL_FIELDS = {"numbering_generations", "form_generations"}
STABLE_ACTIVE_ROOTS = (
    ".agents",
    "docs/00.workspace",
    "docs/01.requirements",
    "docs/02.architecture",
    "docs/03.specs",
    "docs/05.operations",
    "docs/90.references",
    "docs/98.archive",
    "docs/99.templates",
)
STABLE_DATE_PATH_EXCEPTIONS = (
    "docs/05.operations/04.incidents",
    "docs/98.archive/03.resolved/05.operations/04.incidents",
)
STABLE_COMPONENT_KEYS = ("spec_id",)
STABLE_EXCLUDED_ROOTS = (".agents", "docs/00.workspace", "docs/99.templates")
LIFECYCLE_CONTROL_FIELDS = {"authority", "profiles"}
AUTHORITY_CONTROL_FIELDS = {
    "decision_profiles",
    "decision_statuses",
}
LIFECYCLE_PROFILE_CONTROL_FIELDS = {
    "profile_id",
    "wip_statuses",
    "identity",
    "limit",
}
LIFECYCLE_CONTROL_IDENTITIES = {"scope", "spec", "owner"}
PROFILE_FIELDS = {
    "form_contract",
    "template_definition",
    "initial_status",
    "authored_type",
    "section_rules",
    "prose_language",
    "frontmatter",
    "authorized_initial_statuses",
    "current_allowed_statuses",
    "id",
    "type",
    "profile",
    "layer",
    "lifecycle_class",
    "retention_mode",
    "stable_identity",
    "targets",
    "required_keys",
    "required_keys_by_status",
    "optional_keys",
    "key_conditions",
    "forbidden_keys",
    "scalar_formats",
    "allowed_statuses",
    "transitions",
    "transition_events",
    "required_sections",
    "optional_sections",
    "forbidden_sections",
    "template",
    "readme",
    "placeholders",
    "exception_class",
    "supersession",
}
SUPERSESSION_FIELDS = {
    "identity_key",
    "superseded_status",
    "superseded_by_key",
    "supersedes_key",
    "target_profile",
    "bidirectional",
}
SUPERSESSION_METADATA_KEYS = {"supersedes", "superseded_by"}
LIFECYCLE_CLASSES = {"authority", "execution", "evidence", "archive"}
RETENTION_MODES = {
    "git-history-only",
    "move-frozen-body",
    "retain-in-place",
    "sealed-record",
}
STABLE_IDENTITY_FIELDS = {
    "kind",
    "keys",
    "path_number_source",
    "prefixes",
    "identity_forms",
}
STABLE_IDENTITY_KINDS = {"path", "package", "artifact", "component", "native"}
STABLE_IDENTITY_KEYS = {
    "artifact_id",
    "component",
    "spec_id",
}
PATH_NUMBER_SOURCES = {"none", "directory", "filename"}
README_FIELDS = {"documents_table", "index", "related_section"}
PLACEHOLDER_FIELDS = {
    "tokens",
    "reject_authoring_comments",
}
DOCUMENT_TYPES = {
    "archive",
    "common",
    "governance",
    "operation",
    "reference",
    "sdlc",
}
STATUS_VALUES = {
    "active",
    "accepted",
    "approved",
    "blocked",
    "cancelled",
    "closed",
    "completed",
    "deprecated",
    "detected",
    "draft",
    "in-progress",
    "in-review",
    "investigating",
    "mitigated",
    "planned",
    "open",
    "proposed",
    "published",
    "ready",
    "rejected",
    "released",
    "resolved",
    "retired",
    "review",
    "rolled-back",
    "sealed",
    "superseded",
}
SCALAR_FORMATS = {
    "boolean",
    "non-empty",
    "quoted-string",
    "semver",
    "quoted-date",
    "iso8601-offset-datetime",
    "stable-artifact-id",
    "stable-task-id",
}
EXCEPTION_CLASSES = {
    "none",
    "native-format",
    "metadata-link-only-history",
}
CANONICAL_KEYS = (
    "name",
    "description",
    "title",
    "version",
    "type",
    "status",
    "owner",
    "updated",
    "created",
    "layer",
    "artifact_id",
    "parent_ids",
    "spec_id",
    "component",
    "initial_authorization",
    "cancellation",
    "resolved_at",
    "resolution_evidence",
    "supersedes",
    "superseded_by",
    "archived_at",
    "archive_reason",
    "review_trigger",
    "target_persistent_owner",
    "scope",
    "lifecycle",
)
README_ARCHIVE_INDEX = "docs/98.archive/README.md"


@dataclass(frozen=True)
class DocumentValidationResult:
    """One document's diagnostics and its exact validation parse, when available."""

    diagnostics: tuple[Diagnostic, ...]
    parsed: ParsedDocument | None
    parsed_for_history: bool
    validated_registry: DocumentRegistry | None = None


__all__ = tuple(
    name
    for name, value in globals().items()
    if name.isupper() or (isinstance(value, type) and value.__module__ == __name__)
)
