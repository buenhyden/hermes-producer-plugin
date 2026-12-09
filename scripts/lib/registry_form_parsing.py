"""Bind a common document form and its TemplateDefinition from one profile."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

try:
    from .role_core import CORE_FORM
    from .semver_rules import valid_document_version
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from role_core import CORE_FORM
    from semver_rules import valid_document_version

try:
    from .document_contract_types import *
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from document_contract_types import *


@dataclass(frozen=True)
class Rejection:
    """The Registry field path that failed and the contract it violated.

    A parser used to answer only `None`, so its caller could report a position
    and nothing else. An author then had to bisect the Registry by hand to find
    which of a profile's twenty-odd fields the parser had refused.
    """

    field: str
    expected: str


def _form_sections(
    entries: object, parent_id: str | None, level: int
) -> list[FormSection] | Rejection:
    """Flatten one level of contract sections, checking ids, parents and order."""

    if not isinstance(entries, list):
        return Rejection("form_contract.sections", "list of section objects")
    flat: list[FormSection] = []
    titles: set[str] = set()
    for expected_order, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict) or set(entry) != FORM_SECTION_KEYS:
            return Rejection(
                "form_contract.sections", f"fields {sorted(FORM_SECTION_KEYS)}"
            )
        requiredness = entry["requiredness"]
        condition = entry["condition"]
        if (
            entry["level"] != level
            or entry["parent_id"] != parent_id
            or entry["order"] != expected_order
            or not isinstance(entry["section_id"], str)
            or not entry["section_id"].strip()
            or not isinstance(entry["content"], str)
            or not isinstance(requiredness, str)
            or not isinstance(entry["title"], str)
            or not entry["title"].strip()
            or entry["title"] in titles
            or requiredness not in {"required", "conditional"}
            or not isinstance(condition, str)
            or (requiredness == "required") != (condition == "always")
            or not isinstance(entry["empty_policy"], str)
            or not all(
                isinstance(entry[key], list)
                and all(isinstance(item, str) for item in entry[key])
                for key in ("required_content", "prohibited_content", "validation_ids")
            )
        ):
            return Rejection(
                "form_contract.sections",
                "level, parent, order, unique title and requiredness per section",
            )
        titles.add(entry["title"])
        flat.append(
            FormSection(
                section_id=entry["section_id"],
                level=level,
                parent_id=parent_id,
                title=entry["title"],
                order=entry["order"],
                requiredness=requiredness,
                condition=condition,
                empty_policy=entry["empty_policy"],
            )
        )
        if level == 3 and entry["children"]:
            return Rejection("form_contract.sections", "no section below H3")
        if level == 2:
            children = _form_sections(entry["children"], entry["section_id"], 3)
            if isinstance(children, Rejection):
                return children
            flat.extend(children)
    return flat


def _profile_form_contract(
    data: dict[str, object], arrays: dict[str, tuple[str, ...]]
) -> tuple[tuple[str, str] | None, tuple[FormSection, ...]] | Rejection:
    """Bind a common form contract; its H2 titles must equal the section lists."""

    declared = data.get("form_contract")
    if declared is None:
        # A profile-local form that declares H3 children is checked by
        # the same subsection reader as a bound form; one without stays H2-only.
        local = (data.get("template_definition") or {}).get("headings")
        if isinstance(local, list) and any(
            isinstance(h, dict) and h.get("children") for h in local
        ):
            sections = _form_sections(local, None, 2)
            if not isinstance(sections, Rejection):
                return None, tuple(sections)
        return None, ()
    if not isinstance(declared, dict) or set(declared) != FORM_CONTRACT_KEYS:
        return Rejection("form_contract", f"fields {sorted(FORM_CONTRACT_KEYS)}")
    if not all(
        isinstance(declared[key], str) and declared[key]
        for key in ("contract_id", "contract_version", "role_id", "extension_policy")
    ):
        return Rejection("form_contract", "non-empty contract strings")
    # COMMON-DOC-FORM-1 gives every role the H1 `{{document_title}}`.
    if not valid_document_version(declared["contract_version"]):
        return Rejection("form_contract.contract_version", "numeric X.Y.Z")
    if declared["h1"] != "{{document_title}}":
        return Rejection("form_contract.h1", "the H1 {{document_title}}")
    sections = _form_sections(declared["sections"], None, 2)
    if isinstance(sections, Rejection):
        return sections
    ids = [section.section_id for section in sections]
    if len(ids) != len(set(ids)):
        return Rejection("form_contract.sections", "unique section_id values")
    h2 = [section for section in sections if section.level == 2]
    if (
        tuple(s.title for s in h2 if s.requiredness == "required")
        != arrays["required_sections"]
        or tuple(s.title for s in h2 if s.requiredness == "conditional")
        != arrays["optional_sections"]
    ):
        return Rejection(
            "form_contract.sections",
            "H2 titles equal to required_sections and optional_sections in order",
        )
    return (declared["contract_id"], declared["contract_version"]), tuple(sections)


def form_sections_digest(sections: object) -> str:
    """Digest bound sections: UTF-8 JSON, sorted keys, no whitespace, no escapes.

    This is a project serialization rule, not RFC 8785; it pins the exact text
    of every bound section so a rename, drop or relaxed requirement is visible.
    """

    encoded = json.dumps(
        sections, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


EXTENSION_KEYS = {
    "extension_id",
    "location",
    "condition",
    "owner",
    "delta",
    "validation",
    "expiry_or_review",
}


TABLE_ATTRIBUTE_KEYS = {
    "name",
    "columns",
    "column_definitions",
    "minimum_rows",
    "row_identity",
}
COLUMN_DEFINITION_KEYS = {"key", "meaning", "data_type", "required"}


def _table_attributes_valid(table: dict) -> bool:
    definitions = table.get("column_definitions")
    return (
        isinstance(table.get("name"), str)
        and bool(table["name"].strip())
        and isinstance(table.get("minimum_rows"), int)
        and not isinstance(table["minimum_rows"], bool)
        and table["minimum_rows"] >= 0
        and isinstance(definitions, list)
        and all(
            isinstance(d, dict)
            and set(d) - {"allowed_values"} == COLUMN_DEFINITION_KEYS
            and isinstance(d["required"], bool)
            # A core enum column lists its values; a cell must be one of them.
            and (
                "allowed_values" not in d
                or (
                    isinstance(d["allowed_values"], list)
                    and d["allowed_values"]
                    and all(isinstance(v, str) and v for v in d["allowed_values"])
                    and len(set(d["allowed_values"])) == len(d["allowed_values"])
                )
            )
            and all(
                isinstance(d[k], str) and d[k].strip()
                for k in ("key", "meaning", "data_type")
            )
            for d in definitions
        )
        and [d["key"] for d in definitions] == table.get("columns")
        and table.get("row_identity") in table.get("columns", [])
    )


def _condition_valid(condition: dict[str, object]) -> bool:
    keys = set(condition)
    basis = condition.get("basis")
    if not isinstance(basis, str) or not basis.strip():
        return False
    if condition.get("evaluation") == "content-review":
        return keys == {"section_id", "evaluation", "basis"}
    lists = [condition.get(name) for name in ("keys_any", "statuses_any")]
    return (
        condition.get("evaluation") == "front-matter"
        and keys == {"section_id", "evaluation", "basis", "keys_any", "statuses_any"}
        and all(
            isinstance(items, list) and all(isinstance(i, str) and i for i in items)
            for items in lists
        )
        and any(lists)
    )


def _profile_template_definition(
    data: dict[str, object],
    form_contract: tuple[str, str] | None,
    *,
    legacy_local_edition: bool = False,
) -> dict[str, object] | None | Rejection:
    declared = data.get("template_definition")
    if declared is None:
        return None
    if not isinstance(declared, dict) or set(declared) != TEMPLATE_DEFINITION_KEYS:
        return Rejection(
            "template_definition", f"fields {sorted(TEMPLATE_DEFINITION_KEYS)}"
        )
    text_fields = (
        "template_id",
        "role",
        "contract_version",
        "purpose",
        "responsibility",
        "applicability",
    )
    list_fields = (
        "non_goals",
        "policy_refs",
        "vocabulary_refs",
        "extensions",
        "tables",
        "consumer_paths",
    )
    if not all(
        isinstance(declared[key], str) and declared[key].strip() for key in text_fields
    ) or not all(isinstance(declared[key], list) for key in list_fields):
        return Rejection("template_definition", "non-empty text fields and list fields")
    validation, migration = declared["validation"], declared["migration"]
    if not (
        isinstance(validation, dict)
        and set(validation) == {"positive", "negative", "regression"}
        and all(
            isinstance(cases, list)
            and cases
            and all(isinstance(case, str) and case.strip() for case in cases)
            for cases in validation.values()
        )
        and isinstance(migration, dict)
        and set(migration) == {"meaning_map", "retained_history", "rollback"}
        and all(isinstance(text, str) and text.strip() for text in migration.values())
    ):
        return Rejection(
            "template_definition",
            "validation case lists and migration meaning, history and rollback",
        )
    # A bound form owns its headings; a profile-local form registers its H2s
    # here, and a native file registers one Native Structure entry (R45-10).
    headings = declared["headings"]
    local_titles = list(data.get("required_sections", [])) + list(
        data.get("optional_sections", [])
    )
    parsed = _form_sections(headings, None, 2) if isinstance(headings, list) else None
    if form_contract is not None:
        headings_valid = headings == []
    elif not isinstance(parsed, list) or not parsed:
        headings_valid = False
    else:
        titles = [section.title for section in parsed if section.level == 2]
        headings_valid = titles == (local_titles or ["Native Structure"])
    if not headings_valid:
        return Rejection(
            "template_definition.headings",
            "the local H2 definitions, or none under a bound form",
        )
    if (
        not all(
            isinstance(item, str) and item
            for key in ("non_goals", "policy_refs", "vocabulary_refs", "consumer_paths")
            for item in declared[key]
        )
        or not declared["consumer_paths"]
        or not declared["vocabulary_refs"]
    ):
        return Rejection(
            "template_definition", "string entries with consumer and vocabulary refs"
        )
    section_ids = {
        section["section_id"]
        for h2 in (data.get("form_contract") or {}).get("sections", [])
        for section in [h2, *h2.get("children", [])]
    }
    # A profile without a common form addresses a table by its H2 and optional
    # H3 title instead of a bound section id (R45-10).
    local_sections = set(data.get("required_sections", [])) | set(
        data.get("optional_sections", [])
    )
    local_parsed = parsed if isinstance(parsed, list) else []
    h2_titles = {x.section_id: x.title for x in local_parsed if x.level == 2}
    local_h3s = {
        (h2_titles.get(x.parent_id), x.title) for x in local_parsed if x.level == 3
    }
    for table in declared["tables"]:
        # A bound table may name the core condition under which it renders;
        # without one it is required whenever its section is present.
        bound = (
            isinstance(table, dict)
            and set(table) - {"condition"} == {"section_id", *TABLE_ATTRIBUTE_KEYS}
            and isinstance(table["section_id"], str)
            and isinstance(table.get("condition", "always"), str)
            and bool(table.get("condition", "always").strip())
            and ("condition" not in table or form_contract == CORE_FORM)
        )
        local = (
            isinstance(table, dict)
            and form_contract is None
            and set(table) == {"heading_path", *TABLE_ATTRIBUTE_KEYS}
            and isinstance(table["heading_path"], list)
            and len(table["heading_path"]) in (1, 2)
            and all(isinstance(title, str) and title for title in table["heading_path"])
            and table["heading_path"][0] in local_sections
            and (
                len(table["heading_path"]) == 1
                or tuple(table["heading_path"]) in local_h3s
            )
        )
        if (
            not (bound or local)
            or (bound and table["section_id"] not in section_ids)
            or not isinstance(table["columns"], list)
            or len(table["columns"]) < 2
            or not all(isinstance(c, str) and c.strip() for c in table["columns"])
            or not _table_attributes_valid(table)
        ):
            return Rejection(
                "template_definition.tables",
                "a form section_id, or a heading_path without a form, and two or more columns",
            )
    # A registered extension is an H4 under a registered H3, with the
    # contract's condition, owner, delta, validation and review fields.
    titles = {
        (h2["title"], h3["title"])
        for h2 in (data.get("form_contract") or {}).get("sections", [])
        for h3 in h2.get("children", [])
    }
    extension_ids = [
        e.get("extension_id") for e in declared["extensions"] if isinstance(e, dict)
    ]
    if len(extension_ids) != len(set(map(str, extension_ids))):
        return Rejection(
            "template_definition.extensions",
            "registered H4 extensions under a form H3 with every contract field",
        )
    for extension in declared["extensions"]:
        location = extension.get("location") if isinstance(extension, dict) else None
        if (
            not isinstance(extension, dict)
            or set(extension) != EXTENSION_KEYS
            or not all(
                isinstance(extension[key], str) and extension[key].strip()
                for key in EXTENSION_KEYS - {"location"}
            )
            or not isinstance(location, list)
            or len(location) != 3
            or not all(isinstance(title, str) and title for title in location)
            or (titles and tuple(location[:2]) not in titles)
        ):
            return Rejection(
                "template_definition.extensions",
                "registered H4 extensions under a form H3 with every contract field",
            )
    # Each profile names the Registry relation kinds it takes part in (R45-10).
    relationships = declared["relationships"]
    if (
        not isinstance(relationships, list)
        or not relationships
        or len(relationships) != len(set(map(str, relationships)))
        or not all(isinstance(kind, str) for kind in relationships)
    ):
        return Rejection(
            "template_definition.relationships",
            "the Registry relation kinds the profile takes part in, once each",
        )
    # Each conditional bound section names how its condition is judged: from
    # front matter keys or statuses, or by content review where it is semantic.
    conditional = {
        section["section_id"]
        for h2 in (data.get("form_contract") or {}).get("sections", [])
        for section in [h2, *h2.get("children", [])]
        if section.get("requiredness") == "conditional"
    }
    conditions = declared["conditions"]
    judged = [
        c["section_id"]
        for c in (conditions if isinstance(conditions, list) else [])
        if isinstance(c, dict) and isinstance(c.get("section_id"), str)
    ]
    if (
        not isinstance(conditions, list)
        or sorted(judged) != sorted(conditional)
        or len(judged) != len(conditions)
        or not all(_condition_valid(c) for c in conditions)
        or not all(
            set(c.get("keys_any", []))
            <= set(data.get("required_keys", [])) | set(data.get("optional_keys", []))
            and set(c.get("statuses_any", [])) <= set(data.get("allowed_statuses", []))
            for c in conditions
        )
    ):
        return Rejection(
            "template_definition.conditions",
            "one front-matter or content-review entry per conditional section",
        )
    if data.get("template") not in declared["consumer_paths"]:
        return Rejection("template_definition.consumer_paths", "the profile template")
    form_role = (data.get("form_contract") or {}).get("role_id")
    if form_role is not None and (
        declared["role"].casefold().replace(" ", "-") != form_role
    ):
        return Rejection("template_definition.role", "the bound form_contract role")
    version = declared["contract_version"]
    if form_contract is None:
        if not valid_document_version(version) and not (
            legacy_local_edition and version == "profile-local"
        ):
            return Rejection("template_definition.contract_version", "numeric X.Y.Z")
    elif version != form_contract[1]:
        return Rejection(
            "template_definition.contract_version",
            "the bound form_contract version",
        )
    return dict(declared)
