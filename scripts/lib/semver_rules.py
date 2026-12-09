"""Validate current document editions and order product and historical SemVer."""

from __future__ import annotations

import json
import re
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

_SCHEMA = (
    Path(__file__).resolve().parents[2]
    / "docs/99.templates/01.contracts/document-frontmatter.schema.json"
)
_PRODUCT_VERSION_PATTERN = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
    r"(?:\.(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*))*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)


@lru_cache(maxsize=1)
def document_version_pattern() -> str:
    """Return the frontmatter schema's numeric edition pattern."""
    schema = json.loads(_SCHEMA.read_text(encoding="utf-8"))
    return schema["properties"]["version"]["pattern"]


def valid_document_version(value: object) -> bool:
    return (
        isinstance(value, str)
        and re.fullmatch(document_version_pattern(), value) is not None
    )


def parse_document_version(value: str) -> tuple[int, int, int]:
    if not valid_document_version(value):
        raise ValueError("document edition must be an exact X.Y.Z string")
    # Decimal construction is exact and avoids int's text conversion limit.
    major, minor, patch = (int(Decimal(part)) for part in value.split("."))
    return major, minor, patch


def historical_document_version(value: str) -> tuple[tuple[int, int, int], bool]:
    """Read the baseline's numeric core and whether that core was a prerelease."""
    if valid_document_version(value):
        return parse_document_version(value), False
    if not _PRODUCT_VERSION_PATTERN.fullmatch(value):
        raise ValueError("historical document edition is not SemVer")
    core, prerelease, _ = value.partition("+")[0].partition("-")
    return parse_document_version(core), bool(prerelease)


def increment_document_patch(value: str) -> str:
    _, _, patch = parse_document_version(value)
    return f"{value.rsplit('.', 1)[0]}.{Decimal(patch + 1):f}"


def parse_semver(value: object) -> tuple[int, int, int, tuple[str, ...]]:
    """Return `(major, minor, patch, prerelease)`; build metadata is dropped."""
    if not isinstance(value, str) or _PRODUCT_VERSION_PATTERN.fullmatch(value) is None:
        raise ValueError(f"not a SemVer 2.0.0 value: {value!r}")
    core, _, prerelease = value.partition("+")[0].partition("-")
    major, minor, patch = (int(part) for part in core.split("."))
    return major, minor, patch, tuple(prerelease.split(".")) if prerelease else ()


def compare_semver(left: str, right: str) -> int:
    """Return -1, 0 or 1 by SemVer 2.0.0 section 11 precedence."""
    a, b = parse_semver(left), parse_semver(right)
    if a[:3] != b[:3]:
        return (a[:3] > b[:3]) - (a[:3] < b[:3])
    if not a[3] or not b[3]:
        return (not a[3]) - (not b[3])
    for x, y in zip(a[3], b[3]):
        if x == y:
            continue
        if x.isdigit() and y.isdigit():
            return (int(x) > int(y)) - (int(x) < int(y))
        if x.isdigit() != y.isdigit():
            return -1 if x.isdigit() else 1
        return (x > y) - (x < y)
    return (len(a[3]) > len(b[3])) - (len(a[3]) < len(b[3]))
