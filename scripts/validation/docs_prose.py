#!/usr/bin/env python3
"""Validate document language, table shape, and wording hygiene."""

from __future__ import annotations

from pathlib import Path
from pathlib import PurePosixPath
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from form_generations import READABLE_GENERATIONS  # noqa: E402
from docs_scan import (  # noqa: E402
    DOCUMENT_CONTRACT_REGISTRY,
    ROOT,
    split_markdown_row,
    vendored_readmes,
)
from document_contracts import (  # noqa: E402
    _posix_glob_match,
    load_registry,
)
from readme_index import (  # noqa: E402
    document_table_span,
    readme_index_shape,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

LOCALIZED_OVERVIEW_PATTERN = re.compile(
    r"^##\s+" + "Overview" + r"\s+\(" + "KR" + r"\)\s*$",
    re.MULTILINE,
)


STAGE00_METADATA_EXEMPTION_MARKER = (
    "Common governance documents are not project stage documents"
)


STAGE00_FRONTMATTER_LIKE = re.compile(
    r"(?m)^---\n(?=[\s\S]{0,300}(?:title|version|owner|layer|stage|status|updated):)"
)


def strip_fenced_code(text: str) -> str:
    visible: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^[ \t]*```", line):
            in_fence = not in_fence
            continue
        if not in_fence:
            visible.append(line)
    return "\n".join(visible)


def is_markdown_table_separator(line: str) -> bool:
    if not line.strip().startswith("|"):
        return False
    cells = split_markdown_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def _table_cells(line: str) -> list[str] | None:
    """Read Markdown cells without splitting an escaped literal pipe."""

    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return None
    cells: list[str] = []
    slashes = 0
    start = 1
    for index, character in enumerate(stripped[1:], start=1):
        if character == "|" and slashes % 2 == 0:
            cells.append(stripped[start:index].strip())
            start = index + 1
        slashes = slashes + 1 if character == "\\" else 0
    return cells if start == len(stripped) else None


def validate_policy_markdown_tables() -> list[str]:
    errors: list[str] = []
    paths = [ROOT / "docs/00.workspace/03.process/0002-documentation-protocol.md"]
    for path in paths:
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        index = 0
        while index < len(lines) - 1:
            header = lines[index]
            separator = lines[index + 1]
            if not header.strip().startswith("|") or not is_markdown_table_separator(
                separator
            ):
                index += 1
                continue

            expected_columns = len(split_markdown_row(header))
            separator_columns = len(split_markdown_row(separator))
            rel = path.relative_to(ROOT)
            if separator_columns != expected_columns:
                errors.append(
                    f"{rel}:{index + 2}: Markdown table separator has "
                    f"{separator_columns} columns; expected {expected_columns}"
                )

            row_index = index + 2
            while row_index < len(lines) and lines[row_index].strip().startswith("|"):
                actual_columns = len(split_markdown_row(lines[row_index]))
                if actual_columns != expected_columns:
                    errors.append(
                        f"{rel}:{row_index + 1}: Markdown table row has "
                        f"{actual_columns} columns; expected {expected_columns}"
                    )
                row_index += 1
            index = row_index
    return errors


def validate_stage00_metadata_policy() -> list[str]:
    errors: list[str] = []
    protocol = ROOT / "docs/00.workspace/03.process/0002-documentation-protocol.md"
    protocol_text = protocol.read_text(encoding="utf-8", errors="ignore")
    if STAGE00_METADATA_EXEMPTION_MARKER not in protocol_text:
        errors.append(
            f"{protocol.relative_to(ROOT)}: missing Stage 00 metadata exemption marker"
        )

    stage00 = (ROOT / ".agents", ROOT / "docs/00.workspace")
    for path in sorted(p for root in stage00 for p in root.rglob("*.md")):
        if path.name == "README.md":
            continue
        text = strip_fenced_code(path.read_text(encoding="utf-8", errors="ignore"))
        match = STAGE00_FRONTMATTER_LIKE.search(text)
        if match and match.start() != 0:
            errors.append(
                f"{path.relative_to(ROOT)}: YAML frontmatter block must start at line 1 "
                "or be removed under the Stage 00 exemption policy"
            )

    return errors


ARCHIVE_PAYLOAD = re.compile(r"^docs/98\.archive/[^/]+/")
KOREAN_FIRST_PROSE_MIN_WORDS = 6
UNCHECKED_KOREAN_FIRST_SECTIONS = re.compile(
    r"^## (?:Documents|Retention Envelopes|Retention Assessments)\n.*?(?=^## |\Z)",
    re.M | re.S,
)


def profile_language(profile) -> str:
    """Return the Registry's prose policy, with a frozen-profile fallback."""

    if profile.prose_language is not None:
        return profile.prose_language
    if profile.exception_class == "native-format":
        return "native"

    live_targets = [
        target
        for target in profile.targets
        if not target.startswith("docs/98.archive/")
    ]
    if profile.readme.get("index") or any(
        target.startswith("docs/05.operations/") or target.endswith("README.md")
        for target in live_targets
    ):
        return "ko-first"
    return "owner-defined"


def template_languages(registry) -> tuple[dict[str, str], list[str]]:
    """Map each form to the one language every profile that uses it writes."""

    languages: dict[str, set[str]] = {}
    for profile in registry.profiles:
        languages.setdefault(profile.template, set()).add(profile_language(profile))
    errors = [
        f"{template}: one form serves profiles of different languages"
        for template, found in sorted(languages.items())
        if len(found) > 1
    ]
    return {template: min(found) for template, found in languages.items()}, errors


def _registry():
    registry, diagnostics = load_registry(DOCUMENT_CONTRACT_REGISTRY, repo_root=ROOT)
    return None if diagnostics else registry


def korean_first_paths(tracked_paths: frozenset[str], root: Path = ROOT) -> list[str]:
    """Return every tracked Korean-first Markdown document outside frozen payloads.

    A vendored README is third-party content kept as received and is skipped.
    """

    registry = _registry()
    korean_targets = [
        target
        for profile in (registry.profiles if registry else ())
        if profile_language(profile) == "ko-first"
        for target in profile.targets
    ]
    selected = frozenset(
        path
        for path in tracked_paths
        if path.endswith(".md")
        and not ARCHIVE_PAYLOAD.match(path)
        and any(_posix_glob_match(target, path) for target in korean_targets)
    )
    return sorted(selected - vendored_readmes(root, selected, korean_targets))


def english_first_paths(tracked_paths: frozenset[str]) -> list[str]:
    """Return current non-README files whose profile is English-first."""

    registry = _registry()
    english_targets = [
        target
        for profile in (registry.profiles if registry else ())
        if profile_language(profile) == "en-first"
        for target in profile.targets
        if not target.startswith("docs/98.archive/")
    ]
    return sorted(
        path
        for path in tracked_paths
        if path.endswith(".md")
        and not path.endswith("README.md")
        and any(_posix_glob_match(target, path) for target in english_targets)
    )


def _prose_units(text: str, *, skip_quotes: bool = False) -> list[str]:
    """Extract visible paragraphs, list items, and table cells."""

    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"^ {0,3}(```|~~~).*?^ {0,3}\1[^\n]*$", "", text, flags=re.M | re.S)
    text = UNCHECKED_KOREAN_FIRST_SECTIONS.sub("", text)
    units: list[str] = []
    for block in re.split(r"\n\s*\n", text):
        # A code span closes inside its paragraph; a stray backtick hides nothing.
        block = re.sub(r"`[^`]*`", "", block)
        block = re.sub(r"\]\([^)]*\)|\{\{[A-Z0-9_]+\}\}", "]", block)
        current: int | None = None
        for line in block.splitlines():
            stripped = line.strip()
            if (
                not stripped
                or stripped.startswith("#")
                or (skip_quotes and stripped.startswith(">"))
            ):
                current = None
            elif stripped.startswith("|"):
                cells = _table_cells(stripped)
                units.extend(cells if cells is not None else [stripped])
                current = None
            elif current is None or re.match(r"(?:[-*+]|\d+[.)])\s", stripped):
                current = len(units)
                units.append(stripped)
            else:
                units[current] += " " + stripped
    return units


def _hide_data_table(
    text: str, span: tuple[int, int] | None, headers: frozenset[str]
) -> str:
    """Hide only a well-shaped registered data table, preserving nearby prose."""

    if span is None:
        return text
    start, end = span
    lines = text[start:end].splitlines(keepends=True)
    matches = [index for index, line in enumerate(lines) if line.strip() in headers]
    if len(matches) != 1:
        return text
    index = matches[0]
    if index + 1 >= len(lines) or not is_markdown_table_separator(lines[index + 1]):
        return text
    width = len(_table_cells(lines[index]) or ())
    if len(_table_cells(lines[index + 1]) or ()) != width:
        return text
    last = index + 2
    while last < len(lines) and lines[last].lstrip().startswith("|"):
        if len(_table_cells(lines[last]) or ()) != width:
            return text
        last += 1
    lines[index:last] = ["\n"]
    return text[:start] + "".join(lines) + text[end:]


def _without_registered_data_tables(rel_path: str, text: str, registry=None) -> str:
    """Exclude G7 README and Archive rows, not authored explanatory paragraphs."""

    if not rel_path.endswith("README.md"):
        return text
    registry = registry if registry is not None else _registry()
    if registry is None or registry.schema_version not in READABLE_GENERATIONS:
        return text
    try:
        parent, heading = readme_index_shape(registry, rel_path)
    except ValueError:
        parent, heading = None, None
    if parent is not None:
        text = _hide_data_table(
            text,
            document_table_span(text, parent=parent, heading=heading),
            frozenset({"| Path | Purpose |", "| Path | Purpose | Owner |"}),
        )
    return text


def korean_first_prose_issues(rel_path: str, text: str, registry=None) -> list[str]:
    """Report English-only prose in a Korean-first document.

    A paragraph, a list item, or a table cell of six or more Latin words with no
    Hangul is English prose. Code, links, tokens, and the index and ledger
    tables are not prose. A short English fragment passes; review owns it.
    """

    issues = []
    for unit in _prose_units(_without_registered_data_tables(rel_path, text, registry)):
        if re.search("[가-힣]", unit):
            continue
        if len(re.findall(r"[A-Za-z]{2,}", unit)) >= KOREAN_FIRST_PROSE_MIN_WORDS:
            issues.append(
                f"{rel_path}: DOC_KOREAN_FIRST_PROSE English-only prose in a "
                f"Korean-first document: {unit[:80]}"
            )
    return issues


def _without_korean_columns(text: str) -> str:
    """Blank the `Korean` column of a vocabulary table (DOC-06, Q09).

    The Repository Vocabulary carries each term's Korean form in its own
    column; that cell is a name, not explanatory prose.
    """

    lines = text.splitlines(keepends=True)
    column: int | None = None
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|"):
            column = None
            continue
        cells = _table_cells(stripped)
        if cells is None:
            continue
        following = lines[index + 1].strip() if index + 1 < len(lines) else ""
        if column is None and is_markdown_table_separator(following):
            vocabulary = "Korean" in cells and "Term ID" in cells
            column = cells.index("Korean") if vocabulary else -1
            continue
        if column is not None and 0 <= column < len(cells):
            cells[column] = ""
            lines[index] = "| " + " | ".join(cells) + " |\n"
    return "".join(lines)


def english_first_prose_issues(rel_path: str, text: str) -> list[str]:
    """Report Hangul in explanatory prose while retaining quoted evidence."""

    if ("/01.tasks/" in rel_path or "/tasks/" in rel_path) and re.match(
        r'\A---\n(?:(?!---\n)[^\n]*\n)*status:\s*["\']?completed["\']?\s*\n',
        text,
    ):
        return []
    issues = []
    text = re.sub(r"\[[^]]+\]\([^)]*\)", "", _without_korean_columns(text))
    for unit in _prose_units(text, skip_quotes=True):
        if re.search(r"[가-힣]", unit):
            issues.append(
                f"{rel_path}: DOC_ENGLISH_FIRST_PROSE Hangul prose in an "
                f"English-first document: {unit[:80]}"
            )
    return issues


def validate_korean_first_prose() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=False, capture_output=True
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        return [f"Korean-first prose check needs git ls-files: {detail}"]
    tracked = frozenset(
        path for path in result.stdout.decode("utf-8").split("\0") if path
    )
    try:
        documents = korean_first_paths(tracked)
    except RuntimeError as exc:
        return [str(exc)]
    registry = _registry()
    issues: list[str] = []
    for rel_path in documents:
        path = ROOT / rel_path
        if path.is_file():
            issues.extend(
                korean_first_prose_issues(
                    rel_path,
                    path.read_text(encoding="utf-8", errors="ignore"),
                    registry,
                )
            )
    return issues


def validate_english_first_prose() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=False, capture_output=True
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        return [f"English-first prose check needs git ls-files: {detail}"]
    tracked = frozenset(
        path for path in result.stdout.decode("utf-8").split("\0") if path
    )
    issues: list[str] = []
    for rel_path in english_first_paths(tracked):
        path = ROOT / rel_path
        if path.is_file():
            issues.extend(
                english_first_prose_issues(
                    rel_path, path.read_text(encoding="utf-8", errors="ignore")
                )
            )
    return issues


def validate_form_languages(registry=None) -> list[str]:
    """Report a form that serves profiles of two languages."""

    registry = registry if registry is not None else _registry()
    if registry is None:
        return ["form language check requires a valid Registry"]
    return template_languages(registry)[1]


def is_active_overview_heading_scan_path(rel: str) -> bool:
    """Select active Markdown while preserving protected Archive history."""

    return PurePosixPath(rel).suffix.lower() == ".md" and not rel.startswith(
        "docs/98.archive/"
    )


def validate_overview_heading_language_suffixes() -> list[str]:
    errors: list[str] = []
    try:
        tracked = subprocess.run(
            ["git", "ls-files"],
            cwd=ROOT,
            check=True,
            text=True,
            capture_output=True,
        ).stdout.splitlines()
    except subprocess.CalledProcessError as exc:
        return [f"git ls-files failed while checking overview headings: {exc}"]

    for rel in tracked:
        path = ROOT / rel
        if not is_active_overview_heading_scan_path(rel) or not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        match = LOCALIZED_OVERVIEW_PATTERN.search(text)
        if match:
            line_number = text[: match.start()].count("\n") + 1
            errors.append(
                f"{rel}:{line_number}: overview headings must not include "
                "language suffixes"
            )
    return errors
