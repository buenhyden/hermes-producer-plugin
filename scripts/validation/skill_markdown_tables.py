"""Recognize table headers in visible governed Skill prose."""

from __future__ import annotations

import re


TABLE_DELIMITER_ROW = re.compile(r"\|(?:\s*:?-{3,}:?\s*\|)+")


def markdown_table_header_columns(text: str) -> list[list[str]]:
    """Return the lowercased header columns of every table in unfenced prose."""

    headers: list[list[str]] = []
    lines = text.splitlines()
    for index in range(len(lines) - 1):
        header = lines[index].strip()
        if not header.startswith("|"):
            continue
        if not TABLE_DELIMITER_ROW.fullmatch(lines[index + 1].strip()):
            continue
        headers.append([cell.strip().lower() for cell in header.strip("|").split("|")])
    return headers
