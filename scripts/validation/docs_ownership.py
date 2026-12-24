#!/usr/bin/env python3
"""Validate WORKSPACE-GOVERNANCE-OWNERSHIP (1.0.0 / 1.0.1) contracts and paths."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from architecture_archive import contract_digest  # noqa: E402
from docs_scan import ROOT  # noqa: E402
from markdown_links import anchor_present  # noqa: E402
from registry_parsing import _unique_object  # noqa: E402
from registry_role_graphs import CONTRACT_SOURCES  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

OWNERSHIP_PATH = "docs/99.templates/01.contracts/governance-ownership.json"
SCHEMA_PATH = "docs/99.templates/01.contracts/governance-ownership.schema.json"
CONTRACT_ID = "WORKSPACE-GOVERNANCE-OWNERSHIP"
SUPPORTED_VERSIONS = {"1.0.0", "1.0.1"}
SCHEMA_VERSION = "1.0.1"
ALLOWED_SCOPES = {"workspace", "agent", "provider", "product", "template"}
ALLOWED_STATUSES = {"planned", "active", "retiring"}
ALLOWED_FORMATS = {"markdown", "json", "yaml", "toml", "native"}
WORKSPACE_RELATIVE_RE = re.compile(
    r"^(?!/)(?![\s\S]*(?:^|/)\.\.(?:/|(?![\s\S])))[^\\:\x00-\x1f\x7f]+(?![\s\S])"
)
JSON_POINTER_RE = re.compile(r"(?:/(?:[^~/]|~[01])*)*")
ARRAY_INDEX_RE = re.compile(r"0|[1-9][0-9]*")
ENTRY_REQUIRED = {
    "rule_id",
    "owner_role",
    "scope",
    "status",
    "normative_owner",
    "consumers",
    "projections",
}
ENTRY_ALLOWED = ENTRY_REQUIRED | {"value_owner"}
SOURCE_REQUIRED = {"path", "format"}
SOURCE_ALLOWED = SOURCE_REQUIRED | {"anchor", "pointer"}
PROJECTION_REQUIRED = {"path", "format", "generated_from"}
PROJECTION_ALLOWED = PROJECTION_REQUIRED | {"generator"}


def is_valid_workspace_relative_path(value: object) -> bool:
    """Check strict 1.0.1 workspaceRelativePath syntax without shell/URI decoding."""
    return isinstance(value, str) and bool(WORKSPACE_RELATIVE_RE.match(value))


def _read_json(path: Path) -> object:
    """Parse a JSON file and refuse a duplicate key."""
    return json.loads(
        path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object
    )


def _resolve_json_pointer(document: object, pointer: str) -> bool:
    if pointer == "":
        return True
    current = document
    for raw_token in pointer[1:].split("/"):
        token = raw_token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and token in current:
            current = current[token]
        elif (
            isinstance(current, list)
            and ARRAY_INDEX_RE.fullmatch(token)
            and int(token) < len(current)
        ):
            current = current[int(token)]
        else:
            return False
    return True


def _check_containment(
    root: Path, rel_path: str, *, must_exist: bool, label: str
) -> list[str]:
    errors: list[str] = []
    if not is_valid_workspace_relative_path(rel_path):
        return [f"{label}: invalid workspaceRelativePath {rel_path!r}"]
    canonical_root = root.resolve()
    candidate = root.joinpath(*rel_path.split("/"))
    if must_exist:
        if not candidate.exists():
            return [f"{label}: active target does not exist: {rel_path}"]
        try:
            resolved = candidate.resolve(strict=True)
        except OSError as exc:
            return [f"{label}: cannot resolve {rel_path}: {exc}"]
        try:
            resolved.relative_to(canonical_root)
        except ValueError:
            return [f"{label}: path escapes canonical workspace root: {rel_path}"]
        if resolved == canonical_root or not resolved.is_file():
            return [f"{label}: active target must be a file inside root: {rel_path}"]
        return errors

    probe = candidate
    while not probe.exists():
        parent = probe.parent
        if parent == probe:
            return [f"{label}: no existing parent inside root for {rel_path}"]
        probe = parent
    try:
        resolved_parent = probe.resolve(strict=True)
        resolved_parent.relative_to(canonical_root)
    except (OSError, ValueError):
        return [f"{label}: planned path parent escapes workspace root: {rel_path}"]
    return errors


def _validate_source(
    root: Path,
    source: object,
    *,
    must_exist: bool,
    label: str,
) -> list[str]:
    if not isinstance(source, dict):
        return [f"{label}: source must be an object"]
    keys = set(source)
    missing = SOURCE_REQUIRED - keys
    extra = keys - SOURCE_ALLOWED
    if missing or extra:
        return [
            f"{label}: source keys mismatch (missing={sorted(missing)}, extra={sorted(extra)})"
        ]
    if "anchor" in source and "pointer" in source:
        return [f"{label}: source cannot set both anchor and pointer"]
    fmt = source.get("format")
    if fmt not in ALLOWED_FORMATS:
        return [f"{label}: unsupported format {fmt!r}"]
    rel_path = source.get("path")
    errors = _check_containment(
        root,
        str(rel_path) if isinstance(rel_path, str) else "",
        must_exist=must_exist,
        label=label,
    )
    if not isinstance(rel_path, str):
        errors = [f"{label}: path must be a string"]
    if "anchor" in source and (
        not isinstance(source["anchor"], str) or not source["anchor"]
    ):
        errors.append(f"{label}: anchor must be a non-empty string")
    elif "anchor" in source and fmt != "markdown":
        errors.append(f"{label}: an anchor needs a markdown target")
    elif "anchor" in source and not errors and must_exist:
        try:
            text = root.joinpath(*rel_path.split("/")).read_text(encoding="utf-8")
        except (OSError, ValueError) as exc:
            errors.append(f"{label}: unreadable target {rel_path}: {exc}")
        else:
            if not anchor_present(text, source["anchor"]):
                errors.append(
                    f"{label}: anchor {source['anchor']!r} not found in {rel_path}"
                )
    if "pointer" in source:
        pointer = source["pointer"]
        if not isinstance(pointer, str) or not JSON_POINTER_RE.fullmatch(pointer):
            errors.append(f"{label}: invalid JSON pointer {pointer!r}")
        elif fmt != "json":
            errors.append(f"{label}: a JSON pointer needs a json target")
        elif not errors and must_exist:
            target = root.joinpath(*rel_path.split("/"))
            try:
                parsed = _read_json(target)
            except (OSError, ValueError) as exc:
                errors.append(f"{label}: unreadable JSON target {rel_path}: {exc}")
            else:
                if not _resolve_json_pointer(parsed, pointer):
                    errors.append(
                        f"{label}: JSON pointer {pointer!r} not found in {rel_path}"
                    )
    return errors


def validate_ownership_document(data: object, root: Path = ROOT) -> list[str]:
    """Validate a parsed governance-ownership mapping (1.0.0 or 1.0.1)."""
    if not isinstance(data, dict):
        return [f"{OWNERSHIP_PATH}: root must be an object"]
    keys = set(data)
    if keys != {"contract_id", "version", "entries"}:
        return [f"{OWNERSHIP_PATH}: unexpected top-level keys {sorted(keys)}"]
    if data.get("contract_id") != CONTRACT_ID:
        return [f"{OWNERSHIP_PATH}: contract_id must be {CONTRACT_ID!r}"]
    version = data.get("version")
    if version not in SUPPORTED_VERSIONS:
        return [f"{OWNERSHIP_PATH}: unsupported version {version!r}"]
    entries = data.get("entries")
    if not isinstance(entries, list):
        return [f"{OWNERSHIP_PATH}: entries must be a list"]

    errors: list[str] = []
    seen_rules: set[str] = set()
    for index, entry in enumerate(entries):
        prefix = f"{OWNERSHIP_PATH}:entries[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: entry must be an object")
            continue
        ekeys = set(entry)
        missing = ENTRY_REQUIRED - ekeys
        extra = ekeys - ENTRY_ALLOWED
        if missing or extra:
            errors.append(
                f"{prefix}: entry keys mismatch (missing={sorted(missing)}, extra={sorted(extra)})"
            )
            continue
        rule_id = entry["rule_id"]
        if not isinstance(rule_id, str) or not rule_id:
            errors.append(f"{prefix}: rule_id must be a non-empty string")
            continue
        if rule_id in seen_rules:
            errors.append(f"{prefix}: duplicate rule_id {rule_id!r}")
        seen_rules.add(rule_id)
        if not isinstance(entry["owner_role"], str) or not entry["owner_role"]:
            errors.append(f"{prefix}({rule_id}): owner_role must be a non-empty string")
        if entry["scope"] not in ALLOWED_SCOPES:
            errors.append(f"{prefix}({rule_id}): invalid scope {entry['scope']!r}")
        status = entry["status"]
        if status not in ALLOWED_STATUSES:
            errors.append(f"{prefix}({rule_id}): invalid status {status!r}")
            continue
        must_exist = status == "active"

        errors.extend(
            _validate_source(
                root,
                entry["normative_owner"],
                must_exist=must_exist,
                label=f"{prefix}({rule_id}).normative_owner",
            )
        )
        if "value_owner" in entry:
            errors.extend(
                _validate_source(
                    root,
                    entry["value_owner"],
                    must_exist=must_exist,
                    label=f"{prefix}({rule_id}).value_owner",
                )
            )
        consumers = entry["consumers"]
        if not isinstance(consumers, list):
            errors.append(f"{prefix}({rule_id}).consumers: must be a list")
        else:
            for c_idx, consumer in enumerate(consumers):
                errors.extend(
                    _validate_source(
                        root,
                        consumer,
                        must_exist=must_exist,
                        label=f"{prefix}({rule_id}).consumers[{c_idx}]",
                    )
                )
        projections = entry["projections"]
        if not isinstance(projections, list):
            errors.append(f"{prefix}({rule_id}).projections: must be a list")
        else:
            for p_idx, proj in enumerate(projections):
                plabel = f"{prefix}({rule_id}).projections[{p_idx}]"
                if not isinstance(proj, dict):
                    errors.append(f"{plabel}: projection must be an object")
                    continue
                pkeys = set(proj)
                pmiss = PROJECTION_REQUIRED - pkeys
                pextra = pkeys - PROJECTION_ALLOWED
                if pmiss or pextra:
                    errors.append(
                        f"{plabel}: keys mismatch (missing={sorted(pmiss)}, extra={sorted(pextra)})"
                    )
                    continue
                if proj.get("format") not in ALLOWED_FORMATS:
                    errors.append(f"{plabel}: invalid format {proj.get('format')!r}")
                ppath = proj.get("path")
                if not isinstance(ppath, str):
                    errors.append(f"{plabel}.path: must be a string")
                else:
                    errors.extend(
                        _check_containment(
                            root, ppath, must_exist=must_exist, label=f"{plabel}.path"
                        )
                    )
                errors.extend(
                    _validate_source(
                        root,
                        proj["generated_from"],
                        must_exist=must_exist,
                        label=f"{plabel}.generated_from",
                    )
                )
                if "generator" in proj:
                    gen = proj["generator"]
                    if not isinstance(gen, str):
                        errors.append(f"{plabel}.generator: must be a string")
                    else:
                        errors.extend(
                            _check_containment(
                                root,
                                gen,
                                must_exist=must_exist,
                                label=f"{plabel}.generator",
                            )
                        )
    return errors


def schema_findings(root: Path = ROOT) -> list[str]:
    """Compare the schema file with the digest of its adopted edition."""
    try:
        value = _read_json(root / SCHEMA_PATH)
    except (OSError, ValueError) as exc:
        return [f"{SCHEMA_PATH}: unreadable schema: {exc}"]
    if contract_digest(value) != CONTRACT_SOURCES[(CONTRACT_ID, SCHEMA_VERSION)]:
        return [f"{SCHEMA_PATH}: digest differs from its adopted edition"]
    return []


def findings(root: Path = ROOT) -> list[str]:
    """Read and validate the repository's governance-ownership.json."""
    target = root / OWNERSHIP_PATH
    if not target.is_file():
        return [f"{OWNERSHIP_PATH}: missing governance ownership contract"]
    try:
        data = _read_json(target)
    except (OSError, ValueError) as exc:
        return [f"{OWNERSHIP_PATH}: invalid JSON: {exc}"]
    return schema_findings(root) + validate_ownership_document(data, root=root)


def main() -> int:
    issues = findings()
    print("=== Governance Ownership Validation ===")
    for issue in issues:
        print(f"  ERROR: {issue}")
    print(f"diagnostics={len(issues)}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
