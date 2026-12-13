"""The adopted common document role core and its form conformance check.

`docs/99.templates/01.contracts/workspace-document-role-design-4.0.0.json` is a
byte copy of the workspace governance package 4.2.0 role core (design D24).
A profile whose `form_contract` binds that edition must render the core role
named by its `role_id` exactly: section IDs, H2 and H3 titles and order,
requiredness, and each core table's section, columns, value types and
requiredness. Local tables beyond the core are extensions. A title-only match
is not conformance.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

CORE_FORM = ("workspace-document-role-design", "4.0.0")
CORE_PATH = (
    Path(__file__).resolve().parents[2]
    / "docs/99.templates/01.contracts/workspace-document-role-design-4.0.0.json"
)
CORE_DIGEST = "sha256:3ac2806ec2db8b9f7cd320faa1b5bfe36675624555e63269783be8cdc2039a0e"
# Profiles with no core role, by the local domain role SPEC-0109 classified them
# under. Every other profile binds the core or is a native format; a profile in
# none of the three is unclassified (ADR-0024).
LOCAL_DOMAIN_ROLES = {
    "governance:readme-repository-surface": "surface-readme",
    "governance:readme-scripts-surface": "surface-readme",
    "governance:readme-github-surface": "surface-readme",
    "governance:readme-workspace": "surface-readme",
    "governance:role": "role-definition",
    "governance:provider": "provider-support",
    "governance:skill-reference": "skill-reference",
    "governance:prompt": "prompt-contract",
    "governance:knowledge": "vocabulary",
    "governance:workspace-glossary": "workspace-glossary",
    "governance:workspace-architecture": "workspace-architecture",
    "governance:workspace-maintenance": "workspace-maintenance",
    "governance:workspace-project": "workspace-project",
    "governance:workspace-decision": "workspace-decision",
    "governance:workspace-process": "workspace-process",
    "governance:workspace-quality": "workspace-quality",
    "governance:workspace-environment": "workspace-environment",
    "governance:project-map": "project-map",
    "reference:audit-pack": "reference-package-readme",
    "reference:research-pack": "reference-package-readme",
    "reference:data-pack": "reference-package-readme",
    "archive:readme-catalog": "archive-catalog",
    "archive:tombstone": "archive-tombstone",
    "sdlc:data-model": "data-model",
}


@lru_cache(maxsize=1)
def core_roles(path: Path = CORE_PATH) -> dict[str, dict] | None:
    """The core roles by name, or None when the snapshot is missing or changed."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if "sha256:" + hashlib.sha256(data).hexdigest() != CORE_DIGEST:
        return None
    document = json.loads(data)
    if (document.get("contract_id"), document.get("contract_version")) != CORE_FORM:
        return None
    return {role["role"]: role for role in document["roles"]}


def core_sections(role: dict) -> list[tuple[str, int, str | None, str, bool]]:
    """(section_id, level, parent_id, title, required) in rendered order."""
    rows = []
    for section in role["sections"]:
        rows.append(
            (
                section["section_id"],
                2,
                None,
                section["title_en"],
                section["required_when"] == "always",
            )
        )
        for child in section["subsections"]:
            rows.append(
                (
                    child["section_id"],
                    3,
                    section["section_id"],
                    child["title_en"],
                    child["required_when"] == "always",
                )
            )
    return rows


def _literals(values) -> tuple[str, ...] | None:
    """Allowed values as table literals: booleans render as true and false."""
    if values is None:
        return None
    return tuple(
        ("true" if v else "false") if isinstance(v, bool) else str(v) for v in values
    )


def core_tables(role: dict) -> list[dict]:
    """Each core table as the bound Registry table it requires."""
    return [
        {
            "section_id": table["section_id"],
            "name": table["table_id"],
            "condition": table["required_when"],
            "columns": [column["label"] for column in table["columns"]],
            "column_definitions": [
                (
                    column["label"],
                    column["value_type"],
                    column["required"],
                    _literals(column.get("allowed_values")),
                )
                for column in table["columns"]
            ],
        }
        for table in role["tables"]
    ]


def conformance_findings(role_name: str, sections, tables: list[dict]) -> list[str]:
    """Differences between one bound form and its core role; empty when equal.

    `sections` are the profile's flattened form sections in rendered order
    (each with section_id, level, parent_id, title and requiredness) and
    `tables` its `template_definition.tables`.
    """
    roles = core_roles()
    if roles is None:
        return ["core snapshot missing or its digest changed"]
    role = roles.get(role_name)
    if role is None:
        return [f"role_id {role_name!r} is not a core role"]
    actual = [
        (
            section.section_id,
            section.level,
            section.parent_id,
            section.title,
            section.requiredness == "required",
        )
        for section in sections
    ]
    findings = []
    if actual != core_sections(role):
        findings.append(
            "sections differ from the core in ID, title, order or requiredness"
        )
    names = [table.get("name") for table in tables]
    by_name = {table.get("name"): table for table in tables}
    for expected in core_tables(role):
        if names.count(expected["name"]) > 1:
            findings.append(f"core table {expected['name']} is declared twice")
    for expected in core_tables(role):
        table = by_name.get(expected["name"])
        if table is None:
            findings.append(f"core table {expected['name']} is missing")
            continue
        definitions = [
            (
                d["key"],
                d["data_type"],
                d["required"],
                tuple(d["allowed_values"]) if "allowed_values" in d else None,
            )
            for d in table.get("column_definitions", [])
        ]
        if (
            table.get("section_id") != expected["section_id"]
            or table.get("condition", "always") != expected["condition"]
            or table.get("columns") != expected["columns"]
            or definitions != expected["column_definitions"]
        ):
            findings.append(
                f"core table {expected['name']} differs in section, condition, "
                "columns, types, requiredness or allowed values"
            )
    return findings
