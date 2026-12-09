#!/usr/bin/env python3
"""Select and render the direct-member rows of a README Documents table.

The index generator, the history reset, and the index check all read this
module, so a row is chosen and an empty table is written one way everywhere.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from pathlib import PurePosixPath
import re

try:
    from common_document import is_enveloped, role_view
except ImportError:  # package imports in contract tests
    from scripts.lib.common_document import is_enveloped, role_view

DOCUMENTS_HEADER = (
    "| Path | Purpose |",
    "| --- | --- |",
)
# One sentence that stays true on every surface: it says nothing about a
# branch, a reset, or what used to be here.
EMPTY_DOCUMENTS_ROW = "| None | No direct child documents are indexed. |"
EMPTY_DOCUMENTS_ROW_G7 = "| None | 직접 하위 문서가 없습니다. |"
# Every suffix a registered Stage 99 form uses.
INDEXED_SUFFIXES = frozenset(
    {".md", ".yaml", ".yml", ".graphql", ".proto", ".json", ".toml"}
)


def direct_members(relative_dir: str, paths: Iterable[str]) -> list[str]:
    """Return the direct members of a directory: `name/` for a child directory."""

    root = PurePosixPath(relative_dir)
    members: set[str] = set()
    for path in paths:
        try:
            relative = (
                PurePosixPath(path)
                if root == PurePosixPath(".")
                else PurePosixPath(path).relative_to(root)
            )
        except ValueError:
            continue
        if not relative.parts or relative.parts[0].startswith("."):
            continue
        if len(relative.parts) > 1:
            members.add(f"{relative.parts[0]}/")
        elif (
            relative.name != "README.md" and relative.suffix.lower() in INDEXED_SUFFIXES
        ):
            members.add(relative.name)
    return sorted(members, key=lambda member: member.rstrip("/"))


def member_row(member: str, purpose: str, owner: str | None = None) -> str:
    cells = f"| [{member.rstrip('/')}](./{member}) | {purpose} |"
    return (
        cells
        if owner is None
        else f"| [{member.rstrip('/')}](./{member}) | {purpose} | {owner} |"
    )


def section_span(
    text: str, heading: str, *, parent: str | None
) -> tuple[int, int] | None:
    """Locate the physical role section in a common outer or legacy document."""

    shift = 2 if is_enveloped(text) else 0
    if shift and role_view(text) == text:
        return None
    h2, h3 = "#" * (2 + shift), "#" * (3 + shift)
    if parent is None:
        matches = list(
            re.finditer(
                rf"(?ms)^{h2} {re.escape(heading)}\s*\n.*?(?=^{h2} |^## |\Z)", text
            )
        )
        return matches[0].span() if len(matches) == 1 else None
    if re.search(rf"(?m)^{h2} {re.escape(heading)}\s*$", text):
        return None
    if len(re.findall(rf"(?m)^{h3} {re.escape(heading)}\s*$", text)) != 1:
        return None
    parents = list(
        re.finditer(
            rf"(?ms)^{h2} {re.escape(parent)}\s*\n(?P<body>.*?)(?=^{h2} |^## |\Z)", text
        )
    )
    if len(parents) != 1:
        return None
    section = parents[0]
    body = section.group("body")
    headings = list(re.finditer(rf"(?m)^{h3} {re.escape(heading)}\s*$", body))
    if len(headings) != 1:
        return None
    start = section.start("body") + headings[0].start()
    following = re.search(
        rf"(?m)^{h3} |^{h2} |^## ",
        text[start + len(headings[0].group()) : section.end()],
    )
    end = (
        start + len(headings[0].group()) + following.start()
        if following
        else section.end()
    )
    return start, end


def nested_section_span(
    text: str, *, parent: str, heading: str, child: str
) -> tuple[int, int] | None:
    """Locate the physical Documents child beneath its registered role pair."""

    shift = 2 if is_enveloped(text) else 0
    h2, h3, h4 = ("#" * (level + shift) for level in (2, 3, 4))
    if len(re.findall(rf"(?m)^{h4} {re.escape(child)}\s*$", text)) != 1:
        return None
    container = section_span(text, heading, parent=parent)
    if container is None:
        return None
    body = text[container[0] : container[1]]
    match = re.search(rf"(?m)^{h4} {re.escape(child)}\s*$", body)
    if match is None:
        return None
    start = container[0] + match.start()
    following = re.search(
        rf"(?m)^{h4} |^{h3} |^{h2} |^## ",
        text[start + len(match.group()) : container[1]],
    )
    end = start + len(match.group()) + following.start() if following else container[1]
    return start, end


def document_table_span(
    text: str, *, parent: str | None, heading: str | None = None
) -> tuple[int, int] | None:
    """Resolve G7's retained H4 Documents anchor inside its role section."""

    if parent is None:
        return section_span(text, "Documents", parent=None)
    if not heading:
        return None
    return nested_section_span(text, parent=parent, heading=heading, child="Documents")


def readme_index_shape(registry: object, path: str) -> tuple[str | None, str | None]:
    """Read the unique Registry-owned role section for a README path."""

    from form_generations import READABLE_GENERATIONS

    if registry.schema_version not in READABLE_GENERATIONS:
        return None, None
    from document_contracts import _posix_glob_match

    matches = [
        profile
        for profile in registry.profiles
        if profile.readme
        and profile.readme.get("documents_table")
        and any(_posix_glob_match(target, path) for target in profile.targets)
    ]
    if len(matches) != 1:
        raise ValueError(f"{path}: README index profile is unavailable or ambiguous")
    metadata = matches[0].readme
    parent, heading = (
        metadata.get("documents_parent"),
        metadata.get("documents_heading"),
    )
    if not isinstance(parent, str) or not isinstance(heading, str):
        raise ValueError(f"{path}: README index role section is unavailable")
    return parent, heading


def render_documents_section(
    rows: Sequence[str], *, with_owner: bool = False, level: int = 4
) -> str:
    header = (
        ("| Path | Purpose | Owner |", "| --- | --- | --- |")
        if with_owner
        else DOCUMENTS_HEADER
    )
    empty_text = EMPTY_DOCUMENTS_ROW_G7 if level in {4, 6} else EMPTY_DOCUMENTS_ROW
    empty = empty_text[:-1] + " - |" if with_owner else empty_text
    if level not in {2, 4, 6}:
        raise ValueError("Documents heading level must be 2, 4 or 6")
    return (
        f"{'#' * level} Documents\n\n" + "\n".join([*header, *(rows or [empty])]) + "\n"
    )
