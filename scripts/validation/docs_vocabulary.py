#!/usr/bin/env python3
"""Check that the Repository Vocabulary keeps one meaning per term.

The common glossary's Repository Vocabulary table holds the common terms at the
common contract version, and the workspace glossary's Local Extensions table
holds workspace terms. Both
tables have the seven columns Term ID | Term | Korean | Definition | Not to
Confuse | Policy Owner | Contract Version. A common row's Contract Version is
the adopted edition's X.Y.Z alone; the contract ID and any external label stay
out of it, and a local row states None. A Term ID or term name appears once
across both tables, so a local term never redefines a common term, and a Term
ID named under Not to Confuse exists. The Registry declares both tables'
columns. This check only reads.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import docs_relations  # noqa: E402
from semver_rules import valid_document_version  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GLOSSARY = ".agents/knowledge/glossary.md"
LOCAL_GLOSSARY = "docs/00.workspace/01.project/0002-glossary.md"
REGISTRY = "docs/99.templates/registry.json"
CONTRACT = "repository-vocabulary"
# The adopted edition's committed snapshot; its digest is the adoption record's
# content_digest, so every common row, including local additions, is covered.
SNAPSHOT = "docs/99.templates/01.contracts/repository-vocabulary-{version}.json"
TABLES = (
    (GLOSSARY, "## Repository Vocabulary", True),
    (LOCAL_GLOSSARY, "## Local Extensions", False),
)
TERM_ID = re.compile(r"\b(?:TERM|LOCAL)-[A-Z0-9-]*[A-Z0-9]\b")
POLICY_OWNER = re.compile(r"None|\[[^\]]+\]\([^)]+\)")


def vocabulary_findings(root: Path = ROOT) -> list[str]:
    if not any((root / relative).is_file() for relative, _, _ in TABLES):
        registry = root / REGISTRY
        if not registry.is_file():
            return []
        try:
            data = json.loads(registry.read_text(encoding="utf-8"))
            records = data.get("contract_adoptions", [])
            declared_owner = any(
                relative in profile.get("targets", [])
                for profile in data.get("profiles", [])
                for relative, _, _ in TABLES
            )
            if (
                not declared_owner
                and isinstance(records, list)
                and all(
                    isinstance(record, dict)
                    and isinstance(record.get("contract_id"), str)
                    and record["contract_id"]
                    for record in records
                )
                and not any(record.get("contract_id") == CONTRACT for record in records)
            ):
                return []
        except (OSError, UnicodeError, ValueError, AttributeError, TypeError):
            pass
    findings: list[str] = []
    ids: set[str] = set()
    terms: dict[str, str] = {}
    versions: set[str] = set()
    rows: list[tuple[str, list[str]]] = []
    common_text = ""
    for relative, heading, common in TABLES:
        path = root / relative
        if not path.is_file():
            findings.append(f"{relative}: vocabulary owner is missing")
            continue
        text = path.read_text(encoding="utf-8")
        if common:
            common_text = text
        parsed = docs_relations.table(text, heading)
        # A workspace may have no local terms, but never no common terms.
        if parsed is None or (common and not parsed[1]):
            findings.append(f"{relative}: {heading[3:]} table is missing or empty")
            continue
        for row in parsed[1]:
            if len(row) != 7:
                findings.append(f"{relative}: {row[0]} needs seven cells")
                continue
            term_id, term, korean, _, _, owner, row_version = row
            if not korean.strip():
                findings.append(f"{relative}: {term_id} needs a Korean term")
            if not TERM_ID.fullmatch(term_id) or (
                not common and not term_id.startswith("LOCAL-")
            ):
                expected = "TERM- or LOCAL-" if common else "LOCAL-"
                findings.append(f"{relative}: {term_id} must start with {expected}")
            if term_id in ids:
                findings.append(f"{relative}: Term ID {term_id} is defined twice")
            if term.casefold() in terms:
                findings.append(
                    f"{relative}: {term_id} redefines `{term}` from "
                    f"{terms[term.casefold()]}"
                )
            valid = (
                valid_document_version(row_version) if common else row_version == "None"
            )
            if not valid:
                findings.append(
                    f"{relative}: {term_id} contract version `{row_version}` "
                    "does not fit its table"
                )
            if not POLICY_OWNER.fullmatch(owner):
                findings.append(
                    f"{relative}: {term_id} Policy Owner must be a link or None"
                )
            elif common and owner == "None":
                # A common term's meaning has one owning policy; only a local
                # extension may wait for one.
                findings.append(
                    f"{relative}: common term {term_id} must link its Policy Owner"
                )
            if common and valid:
                versions.add(row_version)
            ids.add(term_id)
            terms.setdefault(term.casefold(), term_id)
            rows.append((relative, row))
    if len(versions) > 1:
        findings.append(
            f"{GLOSSARY}: common terms mix contract versions {sorted(versions)}"
        )
    findings.extend(_pin_findings(root, versions))
    findings.extend(_snapshot_findings(root, common_text))
    for relative, row in rows:
        for named in sorted(set(TERM_ID.findall(row[4])) - ids):
            findings.append(f"{relative}: {row[0]} names unknown {named}")
    return findings


def _pin_findings(root: Path, versions: set[str]) -> list[str]:
    """Pin the common rows to the edition the Registry ledger adopted."""

    registry = root / REGISTRY
    if not registry.is_file():
        return []
    try:
        data = json.loads(registry.read_text(encoding="utf-8"))
        entries = data.get("contract_adoptions", [])
        if not isinstance(entries, list) or not all(
            isinstance(record, dict)
            and isinstance(record.get("contract_id"), str)
            and record["contract_id"]
            for record in entries
        ):
            raise TypeError("contract_adoptions must be a list of adoption records")
        records = [
            record for record in entries if record.get("contract_id") == CONTRACT
        ]
    except (UnicodeDecodeError, ValueError, AttributeError, TypeError) as error:
        return [f"{REGISTRY}: the adoption ledger is malformed ({error!r})"]
    if not records:
        return [f"{REGISTRY}: {CONTRACT} has no adoption record to pin the glossary"]
    if len(records) > 1:
        return [f"{REGISTRY}: {CONTRACT} has {len(records)} adoption records"]
    if records[0].get("state") != "adopted":
        return [
            f"{REGISTRY}: {CONTRACT} is `{records[0].get('state')}`, not adopted, "
            "so it cannot pin the glossary"
        ]
    adopted = str(records[0].get("version"))
    return [
        f"{GLOSSARY}: common terms use `{version}`, not the adopted "
        f"`{CONTRACT} {adopted}`"
        for version in sorted(versions - {adopted})
    ]


def _adopted_record(root: Path) -> dict | None:
    """The single repository-vocabulary adoption record, or None."""

    registry = root / REGISTRY
    if not registry.is_file():
        return None
    try:
        entries = json.loads(registry.read_text(encoding="utf-8")).get(
            "contract_adoptions", []
        )
        if not isinstance(entries, list):
            return None
        records = [
            record for record in entries if record.get("contract_id") == CONTRACT
        ]
    except (UnicodeDecodeError, ValueError, AttributeError, TypeError):
        return None
    return records[0] if len(records) == 1 else None


def snapshot_path(root: Path = ROOT) -> str | None:
    """Return the adopted edition's snapshot path, or None without a record."""

    record = _adopted_record(root)
    return None if record is None else SNAPSHOT.format(version=record.get("version"))


def _snapshot_findings(root: Path, text: str) -> list[str]:
    """The glossary's common rows must equal the adopted edition snapshot."""

    relative = snapshot_path(root)
    if relative is None:
        return []
    path = root / relative
    if not path.is_file():
        return [f"{relative}: the adopted edition snapshot is missing"]
    parsed = docs_relations.table(text, TABLES[0][1])
    rows = [] if parsed is None else parsed[1]
    expected = [
        {
            "term_id": row[0],
            "term": row[1],
            "korean": row[2],
            "definition": row[3],
            "not_to_confuse": row[4],
            "contract_version": row[6],
        }
        for row in rows
        if len(row) == 7
    ]
    record = _adopted_record(root) or {}
    try:
        snapshot = json.loads(path.read_text(encoding="utf-8"))
        terms = snapshot.get("terms")
    except (UnicodeDecodeError, ValueError, AttributeError) as error:
        return [f"{relative}: the edition snapshot is malformed ({error!r})"]
    if (snapshot.get("contract_id"), snapshot.get("version")) != (
        CONTRACT,
        record.get("version"),
    ):
        return [
            f"{relative}: the snapshot names edition "
            f"{snapshot.get('contract_id')} {snapshot.get('version')}, not the "
            f"adopted {CONTRACT} {record.get('version')}"
        ]
    digest = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != record.get("content_digest"):
        return [
            f"{relative}: its digest {digest} is not the adoption record's "
            f"content_digest {record.get('content_digest')}"
        ]
    if terms != expected:
        return [
            f"{GLOSSARY}: common rows differ from the adopted edition snapshot "
            f"{relative}"
        ]
    return []


if __name__ == "__main__":
    problems = vocabulary_findings()
    for problem in problems:
        print(f"- {problem}")
    sys.exit(1 if problems else 0)
