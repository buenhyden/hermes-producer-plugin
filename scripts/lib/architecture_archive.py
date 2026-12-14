"""Enforce the A02B architecture, template-kind and archive contract.

The contract `docs/99.templates/01.contracts/architecture-archive-contract.json`
owns the folder `artifact_id` prefixes, the required role-payload sections of
each template kind, the Stage 98 archive metadata (`archived_at`,
`archive_reason`, `superseded_by`) and the persistent-document reference
direction. Product descriptions may name a `target_persistent_owner`, and new
workspace kinds record `created`. This module only reads; every finding is a
deterministic failure, and the explicit P17 migration exceptions in the
contract must still describe the tree exactly, so a stale exception fails too.
"""

from __future__ import annotations

from datetime import date
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

try:
    from .common_document import _HEADING, _visible_lines, role_view
    from .frontmatter_parsing import parse_frontmatter
    from .markdown_links import (
        confined_local_link_target,
        local_markdown_link_occurrences,
    )
    from .registry_role_graphs import CONTRACT_SOURCES
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from common_document import _HEADING, _visible_lines, role_view
    from frontmatter_parsing import parse_frontmatter
    from markdown_links import (
        confined_local_link_target,
        local_markdown_link_occurrences,
    )
    from registry_role_graphs import CONTRACT_SOURCES

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

CONTRACT = "docs/99.templates/01.contracts/architecture-archive-contract.json"
REGISTRY = "docs/99.templates/registry.json"


def contract_digest(value: object) -> str:
    canonical = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def load_contract(root: Path) -> dict:
    """Read the contract and refuse an edition whose bytes are not adopted."""

    value = json.loads((root / CONTRACT).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{CONTRACT}: contract must be an object")
    expected = CONTRACT_SOURCES.get((value.get("contract_id"), value.get("version")))
    if expected is None or contract_digest(value) != expected:
        raise ValueError(f"{CONTRACT}: digest differs from its adopted edition")
    return value


def _files(root: Path) -> list[str]:
    try:
        top = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=True,
            text=True,
        ).stdout.strip()
        if os.path.realpath(top) == os.path.realpath(root):
            listed = subprocess.run(
                [
                    "git",
                    "-C",
                    str(root),
                    "ls-files",
                    "-z",
                    "--cached",
                    "--others",
                    "--exclude-standard",
                ],
                capture_output=True,
                check=True,
            ).stdout.decode("utf-8")
            return sorted(
                path for path in listed.split("\0") if path and (root / path).is_file()
            )
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError):
        pass
    found: list[str] = []
    for current, directories, names in os.walk(root):
        directories[:] = [name for name in directories if name != ".git"]
        for name in names:
            found.append((Path(current) / name).relative_to(root).as_posix())
    return sorted(found)


def _fields(text: str, path: str) -> dict[str, str] | None:
    parsed, errors = parse_frontmatter(text, path=path)
    if parsed is None or errors:
        return None
    return {key: value.value for key, value in parsed.fields.items()}


def payload_headings(text: str) -> set[str]:
    """H4 and H5 headings of the role payload (or H2/H3 of a legacy body)."""

    return {
        match[2].strip()
        for line in _visible_lines(role_view(text))
        if (match := _HEADING.fullmatch(line)) and len(match[1]) in {2, 3}
    }


def _direct_member(path: str, folder: str, navigation: set[str]) -> bool:
    if not path.startswith(folder) or not path.endswith(".md"):
        return False
    remainder = path[len(folder) :]
    return "/" not in remainder and remainder not in navigation


def prefix_findings(root: Path, contract: dict, files: list[str]) -> list[str]:
    exceptions = set(contract["migration_exceptions"]["unprefixed_documents"])
    navigation = set(contract["navigation_files"])
    findings: list[str] = []
    seen: set[str] = set()
    for rule in contract["folder_prefixes"]:
        prefixes = [rule["prefix"], *rule["legacy_prefixes"]]
        grammar = re.compile(
            "^(?:" + "|".join(map(re.escape, prefixes)) + r")-[0-9]{4}$"
        )
        for path in files:
            if not _direct_member(path, rule["folder"], navigation):
                continue
            fields = _fields((root / path).read_text(encoding="utf-8"), path)
            artifact = (fields or {}).get("artifact_id")
            if artifact is None:
                if path in exceptions:
                    seen.add(path)
                    continue
                findings.append(
                    f"{path}: ARCHIVE_CONTRACT_PREFIX declares no artifact_id; "
                    f"documents in {rule['folder']} use {rule['prefix']}-####"
                )
            elif grammar.fullmatch(artifact) is None:
                findings.append(
                    f"{path}: ARCHIVE_CONTRACT_PREFIX artifact_id {artifact} does not "
                    f"use the folder prefix {rule['prefix']}-####"
                )
            elif path in exceptions:
                findings.append(
                    f"{path}: ARCHIVE_CONTRACT_STALE_EXCEPTION declares an artifact_id "
                    "but remains an unprefixed migration exception"
                )
    for path in sorted(exceptions - seen):
        if path not in files:
            findings.append(
                f"{path}: ARCHIVE_CONTRACT_STALE_EXCEPTION names no current document"
            )
    return findings


def _profiles(root: Path) -> dict[str, dict]:
    data = json.loads((root / REGISTRY).read_text(encoding="utf-8"))
    return {profile["id"]: profile for profile in data["profiles"]}


def section_findings(root: Path, contract: dict, files: list[str]) -> list[str]:
    try:
        from .document_path_binding import _posix_glob_match
    except ImportError:  # pragma: no cover - direct scripts/lib import mode
        from document_path_binding import _posix_glob_match

    profiles = _profiles(root)
    recorded = {
        item["path"]: set(item["missing"])
        for item in contract["migration_exceptions"]["missing_sections"]
    }
    findings: list[str] = []
    checked: set[str] = set()
    for kind in contract["kinds"]:
        profile = profiles.get(kind["profile"])
        if profile is None:
            findings.append(
                f"{CONTRACT}: ARCHIVE_CONTRACT_KIND {kind['kind']} names unregistered "
                f"profile {kind['profile']}"
            )
            continue
        required = [section["heading"] for section in kind["sections"]]
        targets = [
            target
            for target in profile["targets"]
            if not target.startswith("docs/98.archive/")
        ]
        members = [profile["template"]] + [
            path
            for path in files
            if any(_posix_glob_match(target, path) for target in targets)
        ]
        expected_type = profile.get("authored_type") or (
            f"{profile['type']}/{profile['profile']}"
        )
        for path in members:
            if not (root / path).is_file():
                continue
            text = (root / path).read_text(encoding="utf-8")
            if path != profile["template"]:
                doc_fields = _fields(text, path)
                doc_type = (doc_fields or {}).get("type")
                if doc_type is not None and doc_type != expected_type:
                    continue
            headings = payload_headings(text)
            missing = {heading for heading in required if heading not in headings}
            checked.add(path)
            if missing == recorded.get(path, set()):
                continue
            if path in recorded and missing < recorded[path]:
                findings.append(
                    f"{path}: ARCHIVE_CONTRACT_STALE_EXCEPTION records sections now "
                    f"present: {sorted(recorded[path] - missing)}"
                )
                continue
            findings.append(
                f"{path}: ARCHIVE_CONTRACT_SECTION kind {kind['kind']} is missing "
                f"required H4 sections {sorted(missing - recorded.get(path, set()))}"
            )
    for path in sorted(set(recorded) - checked):
        findings.append(
            f"{path}: ARCHIVE_CONTRACT_STALE_EXCEPTION names no document of a kind"
        )
    return findings


def _valid_date(value: str | None) -> bool:
    try:
        return value is not None and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def archive_findings(root: Path, contract: dict, files: list[str]) -> list[str]:
    rule = contract["archive"]
    findings: list[str] = []
    for path in files:
        if (
            not path.startswith(rule["root"])
            or not path.endswith(".md")
            or path in rule["exempt"]
        ):
            continue
        fields = _fields((root / path).read_text(encoding="utf-8"), path)
        if fields is None:
            findings.append(
                f"{path}: ARCHIVE_CONTRACT_METADATA has no readable Frontmatter"
            )
            continue
        lifecycle = fields.get("lifecycle") or (
            rule["lifecycle"]
            if fields.get("status") in rule["deprecated_statuses"]
            else fields.get("status")
        )
        if lifecycle != rule["lifecycle"]:
            findings.append(
                f"{path}: ARCHIVE_CONTRACT_METADATA lifecycle {lifecycle!r} is not "
                f"{rule['lifecycle']!r}"
            )
        missing = [key for key in rule["required_keys"] if not fields.get(key)]
        if fields.get("status") in rule["superseded_by_required_statuses"] and not (
            fields.get("superseded_by")
        ):
            missing.append("superseded_by")
        if missing:
            findings.append(f"{path}: ARCHIVE_CONTRACT_METADATA is missing {missing}")
        if fields.get("archived_at") and not _valid_date(fields.get("archived_at")):
            findings.append(
                f"{path}: ARCHIVE_CONTRACT_METADATA archived_at is not YYYY-MM-DD"
            )
    return findings


def reference_findings(root: Path, contract: dict, files: list[str]) -> list[str]:
    rule = contract["references"]
    allowed = {
        (item["source"], item["target"])
        for item in contract["migration_exceptions"]["references"]
    }
    real_root = Path(os.path.realpath(root))
    findings: list[str] = []
    observed: set[tuple[str, str]] = set()
    for path in files:
        if not path.endswith(".md") or not path.startswith(
            tuple(rule["persistent_roots"])
        ):
            continue
        source = real_root / path
        text = source.read_text(encoding="utf-8")
        for _offset, link, _fragment in local_markdown_link_occurrences(text):
            if not link:
                continue
            target = confined_local_link_target(real_root, source, link)
            if target is None or not target.is_file():
                continue
            relative = PurePosixPath(
                Path(os.path.realpath(target)).relative_to(real_root).as_posix()
            ).as_posix()
            if not relative.startswith(tuple(rule["forbidden_target_roots"])):
                continue
            if relative in rule["navigation_targets"]:
                continue
            if (path, relative) in allowed:
                observed.add((path, relative))
                continue
            findings.append(
                f"{path}: ARCHIVE_CONTRACT_REFERENCE persistent document links "
                f"{relative}"
            )
    for source, target in sorted(allowed - observed):
        findings.append(
            f"{source}: ARCHIVE_CONTRACT_STALE_EXCEPTION no longer links {target}"
        )
    return findings


def findings(root: Path | None = None) -> list[str]:
    root = Path(__file__).resolve().parents[2] if root is None else root
    try:
        contract = load_contract(root)
    except (OSError, ValueError, KeyError) as error:
        return [f"{CONTRACT}: ARCHIVE_CONTRACT_SOURCE {error}"]
    files = _files(root)
    return (
        prefix_findings(root, contract, files)
        + section_findings(root, contract, files)
        + archive_findings(root, contract, files)
        + reference_findings(root, contract, files)
    )


def run_cli(argv: list[str], *, default_root: Path) -> int:
    """Run the A02B architecture/archive validator as a deterministic CLI."""

    import argparse

    parser = argparse.ArgumentParser(prog="documents.py architecture-archive")
    parser.add_argument(
        "--root",
        default=os.environ.get("PROJECT_TEMPLATE_ROOT", str(default_root)),
    )
    parsed = parser.parse_args(argv)
    issues = findings(Path(parsed.root).resolve())
    print("=== Architecture & Archive Contract Validation ===")
    for issue in issues:
        print(f"  ERROR: {issue}")
    print(f"diagnostics={len(issues)}")
    return 1 if issues else 0
