"""Resolve the Registry-owned README index location."""

from __future__ import annotations

import re
from collections.abc import Mapping

try:
    from .form_generations import READABLE_GENERATIONS
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from form_generations import READABLE_GENERATIONS


def documents_section(
    sections: Mapping[str, str], readme: Mapping[str, object], generation: str
) -> str | None:
    if generation not in READABLE_GENERATIONS:
        return sections.get("Documents")
    parent_name = readme.get("documents_parent")
    heading = readme.get("documents_heading")
    if not isinstance(parent_name, str) or not isinstance(heading, str):
        return None
    parent = sections.get(parent_name)
    if parent is None:
        return None
    matches = list(re.finditer(r"(?m)^###[ \t]+(.+?)[ \t]*#*[ \t]*$", parent))
    selected = [
        index for index, item in enumerate(matches) if item.group(1).strip() == heading
    ]
    if len(selected) != 1:
        return None
    index = selected[0]
    end = matches[index + 1].start() if index + 1 < len(matches) else len(parent)
    return parent[matches[index].end() : end].strip()


def canonical_documents_table(content: str | None) -> bool:
    """Find the canonical two- or three-column G7 index table."""
    if content is None:
        return False
    lines = content.splitlines()
    for header_line, rule_line in zip(lines, lines[1:]):
        header_line, rule_line = header_line.rstrip(), rule_line.rstrip()
        if not (
            header_line.startswith("|")
            and header_line.endswith("|")
            and rule_line.startswith("|")
            and rule_line.endswith("|")
        ):
            continue
        header = tuple(cell.strip() for cell in header_line[1:-1].split("|"))
        rules = tuple(cell.strip() for cell in rule_line[1:-1].split("|"))
        if header not in {("Path", "Purpose"), ("Path", "Purpose", "Owner")}:
            continue
        if len(rules) == len(header) and all(
            re.fullmatch(r":?-{3,}:?", cell) for cell in rules
        ):
            return True
    return False
