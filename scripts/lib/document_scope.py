"""Invocation-local document index and changed/inbound validation scope."""

from __future__ import annotations

import os
import posixpath
import re
import subprocess
import sys
from collections.abc import Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from document_contracts import (
    DocumentRegistry,
    _posix_glob_match,
    load_registry,
    parse_profile_frontmatter,
)
from frontmatter_parsing import frontmatter_invocation, parse_frontmatter
from markdown_links import local_markdown_link_paths
from policy_paths import relocated_link_target

SOURCE_TREES = ()
MEMBERS = frozenset(
    {
        "document-contract-all",
        "cross-links",
        "document-relations",
        "lifecycle-corpus",
        "lifecycle-transitions",
    }
)
_CURRENT: ContextVar[DocumentScope | None] = ContextVar("document_scope", default=None)
IDENTITY = re.compile(
    r"\b(?:SPEC|REQ|ADR|AD|RUN|GDE|POL|AUD|DATA)-[0-9]{4}(?:-(?:PLAN|TSK|FR|NFR|IF)-[0-9]{4})?\b"
)


def is_archive_payload(path: str) -> bool:
    """Stage 98 payload bodies are history, while its catalog stays current."""
    return path.startswith("docs/98.archive/") and path != "docs/98.archive/README.md"


def _safe(root: Path, value: str) -> str:
    path = PurePosixPath(value)
    if (
        not value
        or path.is_absolute()
        or path.as_posix() != value
        or "\\" in value
        or any(ord(c) < 32 or ord(c) == 127 for c in value)
        or any(p in {".", ".."} for p in path.parts)
    ):
        raise ValueError(
            "document scope requires a normalized repository-relative path"
        )
    current = root
    for part in path.parts:
        current = current / part
        if current.is_symlink() or current.is_mount():
            raise ValueError("document scope must not traverse symlinks")
    return value


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        capture_output=True,
        check=True,
        timeout=10,
        env={
            **{
                key: value
                for key, value in os.environ.items()
                if not key.startswith("GIT_")
            },
            "GIT_NO_REPLACE_OBJECTS": "1",
        },
    )
    return result.stdout


def is_link_source(path: str) -> bool:
    parts = PurePosixPath(path).parts
    return path.endswith(".md") and (
        len(parts) == 1
        or parts[0] in {"docs", ".agents", ".claude", ".codex"}
        or path in {"scripts/AGENTS.md", "tests/AGENTS.md"}
    )


def _package(path: str) -> str | None:
    parts = PurePosixPath(path).parts
    if len(parts) >= 4 and parts[:2] == ("docs", "03.specs"):
        return "/".join(parts[:3])
    if len(parts) >= 6 and parts[:3] == ("docs", "05.operations", "04.incidents"):
        return "/".join(parts[:5])
    return None


@dataclass(frozen=True)
class DocumentScope:
    root: Path
    sources: frozenset[str]
    inventory: frozenset[str]
    paths: frozenset[str] | None
    texts: Mapping[str, str]
    parsed: Mapping[str, object]
    registry: object
    registry_diagnostics: tuple

    def text(self, path: str) -> str:
        return (
            self.texts[path]
            if path in self.texts
            else (self.root / _safe(self.root, path)).read_text(encoding="utf-8")
        )

    def includes(self, path: str) -> bool:
        return self.paths is None or path in self.paths


def current_scope(root: Path | None = None) -> DocumentScope | None:
    scope = _CURRENT.get()
    return (
        scope
        if scope is not None and (root is None or scope.root == root.resolve())
        else None
    )


@contextmanager
def document_scope(
    root: Path, changed_paths: tuple[str, ...] | None, *, base: str | None = None
):
    """Index current authorities once; no result or parse survives the invocation."""
    with (
        frontmatter_invocation(),
        _document_scope(root, changed_paths, base=base) as scope,
    ):
        yield scope


@contextmanager
def _document_scope(
    root: Path, changed_paths: tuple[str, ...] | None, *, base: str | None
):
    root = root.resolve()
    top = os.fsdecode(_git(root, "rev-parse", "--show-toplevel")).strip()
    if Path(top).resolve() != root:
        raise ValueError("document scope root must be the Git top level")
    listed = frozenset(
        os.fsdecode(p)
        for p in _git(
            root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"
        ).split(b"\0")
        if p
    )
    registry_path = root / _safe(root, "docs/99.templates/registry.json")
    registry, diagnostics = (
        load_registry(registry_path, repo_root=root)
        if registry_path.is_file()
        else (None, [])
    )
    sources = frozenset(
        _safe(root, p)
        for p in listed
        if (
            is_link_source(p)
            or (
                registry is not None
                and any(
                    _posix_glob_match(target, p)
                    for profile in registry.profiles
                    for target in profile.targets
                )
            )
        )
        and (root / p).is_file()
    )
    texts = {p: (root / p).read_text(encoding="utf-8") for p in sorted(sources)}
    parsed = {p: parse_frontmatter(text, path=p)[0] for p, text in texts.items()}
    if changed_paths is None:
        paths = None
    else:
        changed = frozenset(_safe(root, p) for p in changed_paths)
        identities = {
            p: (
                item.fields.get("artifact_id").value
                if item is not None and item.fields.get("artifact_id") is not None
                else None
            )
            for p, item in parsed.items()
        }
        links = {}
        for path, text in texts.items():
            targets = set()
            for link in local_markdown_link_paths(text):
                if link:
                    target = posixpath.normpath(
                        link.lstrip("/")
                        if link.startswith("/")
                        else posixpath.join(posixpath.dirname(path), link)
                    )
                    if target != ".." and not target.startswith("../"):
                        target = (
                            Path(relocated_link_target(root, path, str(root / target)))
                            .relative_to(root)
                            .as_posix()
                        )
                    targets.add(target)
            links[path] = targets
        identifiers = {identities[p] for p in changed if identities.get(p)}
        if base is not None:
            resolved = os.fsdecode(
                _git(
                    root,
                    "rev-parse",
                    "--verify",
                    "--end-of-options",
                    f"{base}^{{commit}}",
                )
            ).strip()
            previous_paths = _git(
                root, "ls-tree", "--name-only", "-z", resolved, "--", *sorted(changed)
            ).split(b"\0")
            for encoded in previous_paths:
                if not encoded:
                    continue
                path = os.fsdecode(encoded)
                previous = _git(root, "show", f"{resolved}:{path}")
                item, _ = parse_frontmatter(previous.decode("utf-8"), path=path)
                value = item.fields.get("artifact_id") if item else None
                if value is not None:
                    identifiers.add(value.value)
        paths = changed | frozenset(
            p
            for p in sources
            if any(
                target == c
                or (target != "." and c.startswith(target.rstrip("/") + "/"))
                for target in links[p]
                for c in changed
            )
            or bool(set(IDENTITY.findall(texts[p])) & identifiers)
        )
        while True:
            packages = {_package(p) for p in paths} - {None}
            expanded = paths | frozenset(p for p in sources if _package(p) in packages)
            parent_ids = set()
            for p in expanded:
                item = parsed.get(p)
                if item is not None:
                    for key in ("parent_ids", "supersedes", "superseded_by"):
                        value = item.fields.get(key)
                        if value is not None:
                            parent_ids.update(IDENTITY.findall(str(value.value)))
            expanded |= frozenset(
                p for p, identity in identities.items() if identity in parent_ids
            )
            if expanded == paths:
                break
            paths = expanded
    scope = DocumentScope(
        root,
        sources,
        listed,
        paths,
        MappingProxyType(texts),
        MappingProxyType(parsed),
        registry,
        tuple(diagnostics),
    )
    token = _CURRENT.set(scope)
    try:
        yield scope
    finally:
        _CURRENT.reset(token)


def parse_registered_frontmatter(registry: DocumentRegistry, path: str, text: str):
    """Select native parsing only after exactly one Registry path match."""
    scope = current_scope()
    if scope is not None and path in scope.parsed and scope.text(path) == text:
        parsed = scope.parsed[path]
        if parsed is not None:
            return parsed, []
    matches = [
        profile
        for profile in registry.profiles
        if any(_posix_glob_match(target, path) for target in profile.targets)
    ]
    if len(matches) == 1:
        return parse_profile_frontmatter(text, path=path, profile=matches[0])
    return parse_frontmatter(text, path=path)


def read_text(root: Path, path: str) -> str:
    scope = current_scope(root)
    return scope.text(path) if scope else (root / path).read_text(encoding="utf-8")


def registry_for_scope(root: Path):
    scope = current_scope(root)
    if scope is not None:
        return scope.registry, list(scope.registry_diagnostics)
    return load_registry(root / "docs/99.templates/registry.json", repo_root=root)


def _tracked_paths(root: Path) -> set[str] | None:
    """Return tracked and unignored paths, or None outside a Git top level."""

    scope = current_scope(root)
    if scope is not None:
        return set(scope.inventory)
    try:
        top = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=True,
            text=True,
        ).stdout.strip()
        # A copy nested in another work tree, such as a release preview, is
        # not its own repository; only a root that is a top level is checked.
        if os.path.realpath(top) != os.path.realpath(root):
            return None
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
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError):
        return None
    return {path for path in listed.split("\0") if path}


def run_document_member(
    member: str, *, root: Path, base: str | None = None
) -> int | None:
    """Keep the existing five leaf outcomes while sharing one invocation index."""
    if member not in MEMBERS:
        return None
    import docs_relations
    import documents
    import transitions

    if member == "document-contract-all":
        return documents.main(["contracts", "--root", str(root), "--mode", "all"])
    if member == "cross-links":
        return documents._validate_cross_links(root=root)
    if member == "lifecycle-corpus":
        return documents._validate_lifecycle(root=root)
    if member == "lifecycle-transitions":
        return transitions.validate_transitions(root=root, base=base)
    problems = docs_relations.downstream_findings(
        root
    ) + docs_relations.superseded_reference_findings(root)
    for problem in problems:
        print(f"- {problem}")
    return int(bool(problems))
