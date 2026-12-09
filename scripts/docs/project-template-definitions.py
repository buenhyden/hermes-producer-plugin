#!/usr/bin/env python3
"""Project every Registry profile into the current TemplateDefinition shape.

The Registry keeps its own serialization; this projection is the explicit
adapter R45-10 allows. It reads the Registry and adopted common contract/bindings
without inventing authority, so a
profile whose projection fails `docs/99.templates/01.contracts/template-definition.schema.json`
is a Registry gap. The command prints each adopted form edition's semantic
projection digest and the adopted common document contract's normalized source
digest, which other repositories adopting the same edition compare, and fails on any schema error. It needs Python `jsonschema` 4.10.3, as the
maintenance contract tests do.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import common_document  # noqa: E402
from registry_role_graphs import CONTRACT_SOURCES  # noqa: E402


def canonical_json(value: object) -> bytes:
    """UTF-8 JSON, sorted keys, no whitespace, no escapes.

    A project serialization rule, not RFC 8785; a digest of it shows a byte
    change and proves neither meaning, authority nor approval.
    """

    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value)).hexdigest()


def _metadata(profile: dict, keys: dict) -> list[dict]:
    by_status: dict[str, list[str]] = {}
    for status, names in (profile.get("required_keys_by_status") or {}).items():
        for name in names:
            by_status.setdefault(name, []).append(status)
    supersession = profile.get("supersession") or {}
    if supersession.get("superseded_by_key"):
        by_status.setdefault(supersession["superseded_by_key"], []).append(
            supersession["superseded_status"]
        )
    rows = []
    for requiredness, names in (
        ("required", profile.get("required_keys", [])),
        ("optional", profile.get("optional_keys", [])),
        ("forbidden", profile.get("forbidden_keys", [])),
    ):
        for name in names:
            definition = keys[name]
            condition = "always"
            stated = (profile.get("key_conditions") or {}).get(name)
            if name in by_status:
                requiredness_out = "conditional"
                condition = "required at status " + ", ".join(by_status[name])
            elif stated:
                requiredness_out = "conditional"
                condition = stated
            else:
                requiredness_out = requiredness
                if requiredness == "optional":
                    condition = "when the writer records it"
            rows.append(
                {
                    "name": name,
                    "meaning": definition["purpose"],
                    "data_type": definition["value_type"],
                    "requiredness": requiredness_out,
                    "condition": condition,
                    "writer": definition["writer"],
                    "consumers": list(definition["consumers"]) or ["none"],
                }
            )
    return rows


def _relationships(profile: dict, relations: dict) -> list[str]:
    return [
        f"{kind}: {relations[kind]['meaning']} Direction: "
        f"{relations[kind]['direction']}. Cardinality: "
        f"{relations[kind]['cardinality']}. Reverse: {relations[kind]['reverse']}."
        for kind in profile["template_definition"]["relationships"]
    ]


def _common_document(profile: dict, registry: dict) -> dict:
    """Project the adopted meaning and its one explicit local binding."""
    from common_document import CONTRACT, profile_binding

    contract = json.loads((ROOT / CONTRACT).read_text(encoding="utf-8"))
    binding_source = json.loads(
        (
            ROOT / "docs/99.templates/01.contracts/common-document-bindings.json"
        ).read_text(encoding="utf-8")
    )
    edition = (contract["contract_id"], contract["version"])
    records = [
        row
        for row in registry["contract_adoptions"]
        if (row["contract_id"], row["version"]) == edition
    ]
    if (
        len(records) != 1
        or records[0]["state"] != "adopted"
        or records[0]["content_digest"] != digest(contract)
        or CONTRACT_SOURCES.get(edition) != digest(contract)
    ):
        raise ValueError(
            "Common document adoption digest does not match its actual source"
        )
    binding = profile_binding(ROOT, profile["id"])
    overrides = binding_source["profiles"][profile["id"]]["target_overrides"]
    if not set(overrides).issubset(profile["targets"]):
        raise ValueError(
            "Common document overrides must name registered target patterns"
        )
    return {
        "contract_id": contract["contract_id"],
        "version": contract["version"],
        "kind": binding["kind"],
        "native_payload": binding["native_payload"],
        "scope_layer": binding["scope_layer"],
        "status_mapping": binding["status_mapping"],
        "target_overrides": overrides,
        "headings": contract["headings"],
        "metadata": contract["metadata"],
        "payload_profile": contract["payload_profiles"][binding["kind"]],
        "field_adapter_rules": contract["field_adapter_rules"],
        "relation_kinds": contract["relation_kinds"],
        "relation_table": {
            "columns": ["Relation", "Target", "Purpose"],
            "required": False,
            "locations": [["관계와 출처", "관련 문서"], ["관계와 출처", "외부 근거"]],
        },
    }


def project_profile(profile: dict, registry: dict) -> dict:
    definition = profile["template_definition"]
    form = profile.get("form_contract")
    return {
        "template_id": definition["template_id"],
        "common_document": _common_document(profile, registry),
        "contract_id": form["contract_id"] if form else definition["template_id"],
        "contract_version": definition["contract_version"],
        "role": definition["role"],
        "purpose": definition["purpose"],
        "responsibility": definition["responsibility"],
        "non_goals": definition["non_goals"],
        "policy_refs": definition["policy_refs"],
        "vocabulary_refs": definition["vocabulary_refs"],
        "applicability": definition["applicability"],
        "metadata": _metadata(profile, registry["key_definitions"]),
        "headings": form["sections"] if form else definition["headings"],
        "conditions": definition["conditions"],
        "tables": [
            {
                "name": table["name"],
                "section": table.get("section_id") or " > ".join(table["heading_path"]),
                # TemplateDefinition 17.0.0 columns carry these four keys; a
                # core enum's allowed values stay in the Registry (SPEC-0109).
                "columns": [
                    {
                        key: column[key]
                        for key in ("key", "meaning", "data_type", "required")
                    }
                    for column in table["column_definitions"]
                ],
                "minimum_rows": table["minimum_rows"],
                "row_identity": table["row_identity"],
            }
            for table in definition["tables"]
        ],
        "relationships": _relationships(profile, registry["relation_kinds"]),
        "lifecycle": " ; ".join(
            [
                "statuses " + ", ".join(profile.get("allowed_statuses", [])),
                "transitions "
                + json.dumps(profile.get("transitions", {}), sort_keys=True),
                "retention " + profile.get("retention_mode", ""),
            ]
        ),
        "language": profile.get("prose_language", ""),
        "consumer_paths": definition["consumer_paths"],
        "validation": definition["validation"],
        "migration": definition["migration"],
        "extensions": [
            {
                "condition": "at "
                + " > ".join(extension["location"])
                + ": "
                + extension["condition"],
                "owner": extension["owner"],
                "delta": extension["delta"],
                "validation": extension["validation"],
                "expiry_or_review": extension["expiry_or_review"],
            }
            for extension in definition["extensions"]
        ],
    }


def project(registry: dict) -> dict[str, dict]:
    """Return every profile's projection, keyed by profile id."""

    return {
        profile["id"]: project_profile(profile, registry)
        for profile in registry["profiles"]
    }


# Fields and parts that bind to this repository: paths, commands, tests and
# local history. The edition digest leaves them out so that another repository
# adopting the same edition can reproduce it.
# Section conditions in headings remain portable. The separately exported
# validation bindings refer to profile-local keys, statuses and review.
LOCAL_FIELDS = {
    "common_document",
    "conditions",
    "consumer_paths",
    "policy_refs",
    "vocabulary_refs",
    "migration",
}


def _portable(value: dict) -> dict:
    # The edition key already names the shared contract.
    portable = {
        k: v for k, v in value.items() if k not in LOCAL_FIELDS and k != "contract_id"
    }
    portable["metadata"] = [
        {k: v for k, v in row.items() if k != "consumers"} for row in value["metadata"]
    ]
    portable["validation"] = {
        k: v for k, v in value["validation"].items() if k != "regression"
    }
    portable["extensions"] = [
        {k: v for k, v in row.items() if k != "validation"}
        for row in value["extensions"]
    ]
    return portable


def edition_digests(registry: dict) -> dict[str, str]:
    """Digest each adopted form edition's portable projections.

    The adopted common document contract, which binds no form, is compared by
    its pinned normalized source digest instead.

    Paths, commands, tests, policy links and migration history are local
    bindings and stay out, so the digest compares meaning only.
    """

    projections = project(registry)
    digests = {}
    for record in registry.get("contract_adoptions", []):
        edition = f"{record['contract_id']}/{record['version']}"
        scoped = {
            profile_id: _portable(projections[profile_id])
            for profile_id in record["scope"]
            if profile_id in projections
        }
        if scoped:
            digests[edition] = digest(scoped)
        # The adopted common document contract binds no form; compare its pinned
        # normalized source so common meaning such as section_rules is compared
        # across workspaces. Local schema and vocabulary digests stay out.
        elif (
            record["state"] == "adopted"
            and common_document.CONTRACT in record["scope"]
            and (record["contract_id"], record["version"]) in CONTRACT_SOURCES
        ):
            digests[edition] = CONTRACT_SOURCES[
                (record["contract_id"], record["version"])
            ]
    return digests


def schema_validator():
    """Read the local schema bundle and return its validator and edition digest."""

    import jsonschema

    contracts = ROOT / "docs/99.templates/01.contracts"
    schema = json.loads(
        (contracts / "template-definition.schema.json").read_text(encoding="utf-8")
    )
    frontmatter = json.loads(
        (contracts / "document-frontmatter.schema.json").read_text(encoding="utf-8")
    )
    resolver = jsonschema.RefResolver.from_schema(
        schema, store={frontmatter["$id"]: frontmatter}
    )
    edition_digest = digest(
        {"schema": schema, "version": frontmatter["properties"]["version"]}
    )
    return jsonschema.Draft202012Validator(schema, resolver=resolver), edition_digest


def main() -> int:
    registry = json.loads(
        (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
    )
    validator, edition_digest = schema_validator()
    adoptions = [
        record
        for record in registry["contract_adoptions"]
        if record["contract_id"] == "TemplateDefinition"
    ]
    version = adoptions[0].get("version") if len(adoptions) == 1 else None
    if (
        not isinstance(version, str)
        or adoptions[0].get("content_digest") != edition_digest
        or CONTRACT_SOURCES.get(("TemplateDefinition", version)) != edition_digest
    ):
        print(
            "TemplateDefinition adoption digest does not match the local schemas and adopted edition.",
            file=sys.stderr,
        )
        return 1
    failures = [
        f"{profile_id}: {error.message}"
        for profile_id, value in project(registry).items()
        for error in validator.iter_errors(value)
    ]
    for failure in failures:
        print(f"- {failure}")
    for edition, value in sorted(edition_digests(registry).items()):
        print(f"{edition} {value}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
