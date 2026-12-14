"""Read and resolve explicit common-document relations without network access."""

from __future__ import annotations

import json
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urlsplit

try:
    from .common_document import (
        _HEADING,
        _visible_lines,
        envelope_findings,
        is_enveloped,
    )
    from .document_content import _table_cells, _table_shapes
    from .document_identity import declared_requirement_ids, requirement_interface_data
    from .document_scope import _safe, _tracked_paths, current_scope, read_text
    from .frontmatter_parsing import parse_frontmatter
    from .form_generations import generation7_view
    from .lifecycle_types import acceptance_identity
    from .markdown_links import anchor_present, section_destinations, visible_markdown
    from . import policy_paths
except ImportError:  # pragma: no cover - direct validation entrypoint
    from common_document import (
        _HEADING,
        _visible_lines,
        envelope_findings,
        is_enveloped,
    )
    from document_content import _table_cells, _table_shapes
    from document_identity import declared_requirement_ids, requirement_interface_data
    from document_scope import _safe, _tracked_paths, current_scope, read_text
    from frontmatter_parsing import parse_frontmatter
    from form_generations import generation7_view
    from lifecycle_types import acceptance_identity
    from markdown_links import anchor_present, section_destinations, visible_markdown
    import policy_paths

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = "docs/99.templates/01.contracts/common-document-contract.json"
SOURCE_TREES = ()
_COLUMNS = ["Relation", "Target", "Purpose"]
_OWNER = re.compile(r"SPEC-[0-9]{4}(?=\Z|-)")
_PLACEHOLDER = re.compile(r"\{\{|\b(?:TODO|TBD)\b", re.I)


def semantic_relation_rows(
    text: str, root: Path = ROOT
) -> tuple[list[dict], list[str]]:
    """Read only authored tables in the physical common relation sections."""

    if not is_enveloped(text):
        return [], []
    projected = visible_markdown(text, preserve_inline_code=True)
    lines = projected.split("\n")
    locations: dict[int, tuple[str | None, str | None]] = {}
    h2 = h3 = None
    headings = _visible_lines(text)
    for number, _line in enumerate(lines):
        heading = (
            _HEADING.fullmatch(headings[number]) if number < len(headings) else None
        )
        if heading and len(heading[1]) in {2, 3}:
            if len(heading[1]) == 2:
                h2, h3 = heading[2], None
            else:
                h3 = heading[2]
        locations[number] = (h2, h3)
    tables = [
        (columns, span)
        for columns, span in _table_shapes(projected)
        if locations[span.start]
        in {("관계와 출처", "관련 문서"), ("관계와 출처", "외부 근거")}
        and columns
        and columns[0] == "Relation"
    ]
    if not tables:
        return [], []
    malformed = envelope_findings(text, root=root)
    if malformed:
        return [], ["COMMON_RELATION_ENVELOPE: " + str(item) for item in malformed]
    try:
        kinds = json.loads((root / _safe(root, CONTRACT)).read_text(encoding="utf-8"))[
            "relation_kinds"
        ]
        if not isinstance(kinds, list) or not all(isinstance(k, str) for k in kinds):
            raise ValueError("relation_kinds must be strings")
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [], [f"COMMON_RELATION_CONTRACT: {error}"]
    rows, issues = [], []
    for columns, span in tables:
        if columns != _COLUMNS:
            issues.append(
                f"COMMON_RELATION_COLUMNS: line {span.start + 1} needs Relation, Target, Purpose"
            )
            continue
        for number in range(span.start + 2, span.stop):
            cells = _table_cells(lines[number])
            if len(cells) != 3:
                issues.append(
                    f"COMMON_RELATION_ROW: line {number + 1} needs three cells"
                )
                continue
            kind, target, purpose = cells
            if kind not in kinds:
                issues.append(f"COMMON_RELATION_KIND: line {number + 1}: {kind!r}")
            if not purpose or _PLACEHOLDER.search(purpose):
                issues.append(f"COMMON_RELATION_PURPOSE: line {number + 1}")
            if not target or _PLACEHOLDER.search(target):
                issues.append(f"COMMON_RELATION_TARGET: line {number + 1}")
            rows.append(
                dict(kind=kind, target=target, purpose=purpose, line=number + 1)
            )
    return rows, issues


def _identity(text: str, path: str) -> str | None:
    parsed, errors = parse_frontmatter(text, path=path)
    value = (
        parsed.fields.get("artifact_id") if parsed is not None and not errors else None
    )
    return str(value.value) if value is not None else None


def _sources(root: Path) -> list[Path]:
    # Reuse the canonical confined CommonMark source inventory and its checks.
    try:
        from scripts.validation.documents import _link_sources
    except ImportError:  # pragma: no cover - CLI imports from scripts/validation
        from documents import _link_sources

    return _link_sources(root, None)


def _criterion(target: str, source_id: str | None, texts: dict[str, str]) -> str:
    spelling = r"AC-(?:[0-9]{4}-[0-9]{2,3}|[0-9]{4})"
    qualified = re.fullmatch(rf"(SPEC-[0-9]{{4}})::({spelling})", target)
    owner_match = _OWNER.match(source_id or "")
    if qualified:
        owner, criterion = qualified.groups()
    elif re.fullmatch(spelling, target) and owner_match:
        owner, criterion = owner_match[0], target
    else:
        raise ValueError("local acceptance target requires an explicit owning Spec")
    expected = acceptance_identity(owner, criterion)
    matches = []
    for path, text in texts.items():
        if _identity(text, path) != owner:
            continue
        lines = _visible_lines(generation7_view(text))
        headings = [
            (number, heading[2])
            for number, line in enumerate(lines)
            if (heading := _HEADING.fullmatch(line)) and len(heading[1]) == 2
        ]
        sections = [
            "\n".join(
                lines[
                    start + 1 : headings[index + 1][0]
                    if index + 1 < len(headings)
                    else len(lines)
                ]
            )
            for index, (start, title) in enumerate(headings)
            if title == "Acceptance Criteria"
        ]
        if len(sections) == 1:
            for columns, span in _table_shapes(sections[0]):
                if not columns or columns[0] not in {"Criterion", "AC ID", "ID"}:
                    continue
                rows = sections[0].split("\n")
                matches.extend(
                    acceptance_identity(owner, _table_cells(rows[i])[0].strip("`"))
                    for i in range(span.start + 2, span.stop)
                )
    if expected is None or matches.count(expected) != 1:
        raise ValueError("acceptance target is absent or ambiguous in its owning Spec")
    return f"{owner}::{expected[1]}"


def _file_target(
    value: str, source: str, root: Path, inventory: set[str] | None
) -> str:
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or parsed.query:
        raise ValueError("target must be a relative file and optional anchor")
    path = unquote(parsed.path, encoding="utf-8", errors="strict")
    fragment = unquote(parsed.fragment, encoding="utf-8", errors="strict")
    if (
        path.startswith("/")
        or "\\" in path
        or any(ord(c) < 32 for c in path + fragment)
    ):
        raise ValueError("unsafe relative target")
    relative = (
        posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
        if path
        else source
    )
    _safe(root, relative)
    candidate = root / relative
    if not candidate.is_file():
        relocated = Path(
            policy_paths.relocated_link_target(root, source, str(candidate))
        )
        if relocated != candidate and relocated.is_file():
            relative = relocated.relative_to(root).as_posix()
            _safe(root, relative)
            candidate = relocated
    if not candidate.is_file() or (inventory is not None and relative not in inventory):
        raise ValueError("target is not an available repository file")
    if fragment and (
        candidate.suffix != ".md"
        or not anchor_present(read_text(root, relative), fragment)
    ):
        raise ValueError("target anchor does not exist")
    return relative + (f"#{fragment}" if fragment else "")


def _target(
    row: dict,
    source: str,
    text: str,
    root: Path,
    texts: dict[str, str],
    identities: dict[str, list[str]],
    aliases: dict[str, str],
    inventory: set[str] | None,
) -> str:
    destinations = section_destinations(row["target"], text)
    if destinations:
        if len(destinations) != 1:
            raise ValueError("exactly one relation target is required")
        destination = destinations[0]
        parsed = urlsplit(destination)
        if parsed.scheme in {"http", "https"}:
            if (
                row["kind"] != "cites"
                or not parsed.hostname
                or parsed.username is not None
                or parsed.password is not None
                or any(ord(c) < 33 for c in destination)
            ):
                raise ValueError("only cites accepts an external HTTP(S) source")
            return destination
        return _file_target(destination, source, root, inventory)
    target = row["target"].strip("`")
    if target.startswith("AC-") or "::AC-" in target:
        return _criterion(target, _identity(text, source), texts)
    if len(identities.get(target, [])) != 1:
        raise ValueError(
            "target must be a known unambiguous artifact ID or Markdown link"
        )
    return aliases.get(target, target)


def semantic_relations(root: Path = ROOT) -> tuple[list[dict], list[str]]:
    """Resolve explicit edges; navigation links never acquire inferred meaning."""

    try:
        sources = _sources(root)
        scope = current_scope(root)
        inventory = scope.inventory if scope is not None else _tracked_paths(root)
        paths = (
            set(scope.sources)
            if scope is not None
            else {p.relative_to(root).as_posix() for p in sources}
        )
        texts = {
            path: read_text(root, _safe(root, path))
            for path in sorted(paths)
            if path.endswith(".md") and (inventory is None or path in inventory)
        }
    except (OSError, ValueError, UnicodeError) as error:
        return [], [f"COMMON_RELATION_SOURCE: {error}"]
    selected = {}
    issues = []
    for source_path in sources:
        source = source_path.relative_to(root).as_posix()
        if source not in texts:
            continue
        rows, errors = semantic_relation_rows(texts[source], root)
        issues.extend(f"{source}: {error}" for error in errors)
        if rows and not errors:
            selected[source] = rows
    if not selected:
        return [], issues
    identities: dict[str, list[str]] = {}
    aliases = {}
    for path, text in texts.items():
        ids = declared_requirement_ids(text)
        identity = _identity(text, path)
        if identity:
            ids.add(identity)
        for value in ids:
            identities.setdefault(value, []).append(path)
        if is_enveloped(text):
            aliases.update(requirement_interface_data(text)[0])
    edges, seen = [], set()
    for source, rows in selected.items():
        text = texts[source]
        for row in rows:
            try:
                target = _target(
                    row, source, text, root, texts, identities, aliases, inventory
                )
                key = (source, row["kind"], target)
                if key in seen:
                    raise ValueError("duplicate relation edge")
                seen.add(key)
                edges.append({**row, "source": source, "target": target})
            except (OSError, ValueError, UnicodeError) as error:
                issues.append(
                    f"{source}:{row['line']}: COMMON_RELATION_TARGET: {error}"
                )
    return edges, issues
