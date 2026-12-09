#!/usr/bin/env python3
"""Check the Requirement's Verification Links owners against the Architecture Description.

DOC-09 keeps one writer per relation. The Architecture Description's Requirement
Disposition table writes which current AD and accepted ADRs answer each
requirement; the Requirement's Verification Links table repeats those rows and
derives its Architecture owners column from it with
`scripts/docs/derive-requirement-owners.py`. This check only reads.
"""

from __future__ import annotations

from pathlib import Path
import json
import posixpath
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from commonmark_blocks import _parse_commonmark_blocks  # noqa: E402
from commonmark_projection import _without_raw_html_code  # noqa: E402
from commonmark_state import RAW_SEMANTIC_HTML_OPEN_RE  # noqa: E402
from form_generation_eleven import generation10_view  # noqa: E402
from document_content import _FORM_HEADING, _table_cells, _table_shapes  # noqa: E402
from document_projection import _markdown_projection  # noqa: E402
from frontmatter_parsing import parse_frontmatter  # noqa: E402
from document_identity import declared_requirement_ids  # noqa: E402
from markdown_links import local_markdown_link_paths  # noqa: E402
from document_scope import current_scope, read_text  # noqa: E402
from common_relations import semantic_relations  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = "docs/99.templates/registry.json"
PROFILES = ("sdlc:requirement", "sdlc:architecture-description")
REQUIREMENT_HEADING = "### Verification Links"
ARCHITECTURE_HEADING = "#### Requirement Disposition"
OWNER_ID = re.compile(r"^(?:AD-\d{4}|ADR-\d{4})$")
DECLARED_REQUIREMENT = re.compile(
    r"^\s*[-*]\s+\*\*(REQ-\d{4}-(?:FR|IF|NFR)-\d{4})\b", re.MULTILINE
)
REQUIREMENT_RANGE = re.compile(
    r"REQ-(\d{4})-(FR|IF|NFR)-(\d{4})(?:\s*(?:–|-|to)\s*(?:REQ-\d{4}-(?:FR|IF|NFR)-)?(\d{4}))?"
)
FENCE = re.compile(r"(?ms)^ {0,3}(```|~~~).*?^ {0,3}\1[^\n]*$")


def split_row(line: str) -> list[str]:
    """Split a Markdown table row, keeping escaped pipes inside their cell."""

    cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return [cell.strip() for cell in cells]


def table(text: str, heading: str) -> tuple[int, list[list[str]]] | None:
    """Return the first body line and rows of the table under a heading, outside code."""

    from common_document import role_view

    text = role_view(text)
    visible = FENCE.sub(lambda match: "\n" * match.group(0).count("\n"), text)
    lines = visible.split("\n")
    if heading not in lines:
        return None
    start = lines.index(heading)
    first = None
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("#"):
            return None
        if lines[i].startswith("|"):
            first = i
            break
    if first is None:
        return None
    end = first
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return first + 2, [split_row(line) for line in lines[first + 2 : end]]


def requirement_ids(cell: str) -> set[str]:
    ids: set[str] = set()
    for match in REQUIREMENT_RANGE.finditer(cell):
        number, kind, first, last = match.groups()
        for value in range(int(first), int(last or first) + 1):
            ids.add(f"REQ-{number}-{kind}-{value:04d}")
    return ids


def _has_heading(text: str, heading: str) -> bool:
    """A heading line outside code, ignoring trailing spaces."""
    from common_document import role_view

    text = role_view(text)
    return heading in (
        line.rstrip() for line in FENCE.sub("", generation10_view(text)).split("\n")
    )


def relation_documents(
    root: Path = ROOT,
) -> tuple[tuple[tuple[str, ...], str, str] | None, str | None]:
    """Find every current Requirement and the one Architecture Description.

    Every current Requirement carries its own Verification Links table; one
    Architecture Description is the single writer of the Requirement
    Disposition table. A project without an AD, such as a new derived project
    with a Requirement only, has no relation and is silent; an AD carrying the
    table with no current Requirement has orphaned rows and fails closed. Two ADs carrying the table, or an AD without a
    readable identity, is a problem, so the checks that depend on it fail
    closed.
    """

    registry = root / REGISTRY
    if not registry.is_file():
        return None, None
    profiles = {
        p.get("id"): p
        for p in json.loads(registry.read_text(encoding="utf-8")).get("profiles", [])
    }
    documents: list[list[str]] = []
    for profile_id in PROFILES:
        current = [
            target
            for target in (profiles.get(profile_id) or {}).get("targets", [])
            if not target.startswith("docs/98.")
        ]
        documents.append(
            sorted(
                path.relative_to(root).as_posix()
                for target in current
                for path in root.glob(target)
                if path.is_file()
            )
        )
    requirements, descriptions = documents
    if not descriptions:
        return None, None
    if not requirements:
        # Disposition rows answer requirements; with none current they are
        # orphaned (DOC-09). An AD without the table has nothing to answer.
        carrying = [
            d
            for d in descriptions
            if _has_heading(
                (root / d).read_text(encoding="utf-8"), ARCHITECTURE_HEADING
            )
        ]
        return None, (
            f"{carrying[0]}: Requirement Disposition rows answer no current Requirement"
            if carrying
            else None
        )
    # One current AD is the writer whatever its headings, so a renamed table
    # heading is still reported; among several, the heading outside code
    # chooses, and anything but one candidate is ambiguous.
    matches = (
        descriptions
        if len(descriptions) == 1
        else [
            d
            for d in descriptions
            if _has_heading(
                (root / d).read_text(encoding="utf-8"), ARCHITECTURE_HEADING
            )
        ]
    )
    if len(matches) != 1:
        return None, (
            f"{PROFILES[1]}: the relation table owner is ambiguous: "
            f"{len(matches)} current documents carry `{ARCHITECTURE_HEADING}`"
            if matches
            else f"{PROFILES[1]}: none of {len(descriptions)} current documents "
            f"carries `{ARCHITECTURE_HEADING}`"
        )
    description = matches[0]
    parsed, errors = parse_frontmatter(
        (root / description).read_text(encoding="utf-8"), path=description
    )
    field = parsed.fields.get("artifact_id") if parsed is not None else None
    if errors or field is None or not str(field.value).strip():
        return None, (
            f"{description}: the Architecture Description has no readable artifact_id"
        )
    return (tuple(requirements), description, str(field.value).strip()), None


def relation_pair(root: Path = ROOT) -> tuple[str, str, str] | None:
    """The first current Requirement, the AD and its ID; None without them."""

    found = relation_documents(root)[0]
    return None if found is None else (found[0][0], found[1], found[2])


def _metadata(path: Path) -> dict[str, str]:
    """Parsed frontmatter scalars; empty when the metadata is unreadable."""

    parsed, errors = parse_frontmatter(path.read_text(encoding="utf-8"), path=path.name)
    if errors or parsed is None:
        return {}
    return {key: str(field.value).strip() for key, field in parsed.fields.items()}


def _named_ids(value: str) -> set[str]:
    """A relation key's IDs: a JSON flow list or one scalar."""

    if not value.startswith("["):
        return {value} if value else set()
    try:
        items = json.loads(value)
    except ValueError:
        return set()
    return {item.strip() for item in items if isinstance(item, str)}


def current_owners(root: Path) -> set[str]:
    found = relation_documents(root)[0]
    owners = {found[2]} if found else set()
    for path in (root / "docs/02.architecture/02.decisions").glob("0*.md"):
        fields = _metadata(path)
        if fields.get("status") == "accepted" and fields.get("artifact_id"):
            owners.add(fields["artifact_id"])
    return owners


def disposition_rows(root: Path) -> list[list[str]] | None:
    pair = relation_pair(root)
    if pair is None:
        return None
    parsed = table((root / pair[1]).read_text(encoding="utf-8"), ARCHITECTURE_HEADING)
    return None if parsed is None else parsed[1]


def disposition_owners(root: Path = ROOT) -> dict[str, set[str]] | None:
    """Map each Requirement ID to its Disposition owners; None without the table."""

    rows = disposition_rows(root)
    if rows is None:
        return None
    owners: dict[str, set[str]] = {}
    for row in rows:
        if len(row) >= 2:
            for requirement in requirement_ids(row[0]):
                owners.setdefault(requirement, set()).update(
                    item.strip() for item in row[1].split(",")
                )
    return owners


# A link to a Spec Package, its Spec or its Plan, or a SPEC or Plan ID, names
# a consumer; for a live package that is hand-written reverse state. A link
# into a package's `tasks/`, a SPEC-NNNN-TSK-NNNN ID or "SPEC-NNNN Task N" is
# Task evidence, not a consumer. Inline, full and shortcut reference, HTML and
# autolink targets are read, and `..` is resolved before the target is judged.
INLINE_TARGET = re.compile(
    r"\]\(\s*<?([^)\s>]+)"  # [text](target)
    r"|href\s*=\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s>\"']+))"  # HTML, quoted or not
    r"|<([^<>\s]+)>"  # autolink
)
REFERENCE_USE = re.compile(r"\[([^\]]+)\]\[([^\]]*)\]")
# A shortcut reference `[label]`, not part of [text](...), [text][ref] or a definition.
REFERENCE_SHORTCUT = re.compile(r"(?<!\])\[([^\]]+)\](?![\[(:])")
REFERENCE_DEFINITION = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*<?([^\s>]+)", re.MULTILINE)
PACKAGE_TARGET = re.compile(r"(?:^|/)03\.specs/(\d{4})-[^/]+(?:/([^/]*))?")
SPEC_ID = re.compile(r"\bSPEC-(\d{4})\b(?!-TSK-)(?!\s+(?i:tasks?)\s+\d)")


def reference_definitions(text: str) -> dict[str, str]:
    return {
        label.strip().casefold(): target
        for label, target in REFERENCE_DEFINITION.findall(text)
    }


def named_specs(cell: str, references: dict[str, str] | None = None) -> set[str]:
    # ponytail: percent-encoded targets and bare code-span paths are not read.
    references = references or {}
    targets = [next(filter(None, groups)) for groups in INLINE_TARGET.findall(cell)]
    targets += [
        references.get((label or text).strip().casefold(), "")
        for text, label in REFERENCE_USE.findall(cell)
    ]
    targets += [
        references.get(label.strip().casefold(), "")
        for label in REFERENCE_SHORTCUT.findall(cell)
    ]
    linked = set()
    for target in targets:
        path = posixpath.normpath(target.split("#", 1)[0]) if target else ""
        match = PACKAGE_TARGET.search(path)
        if match and match.group(2) not in {"01.tasks", "tasks"}:
            linked.add(match.group(1))
    return linked | set(SPEC_ID.findall(cell))


def live_specs(root: Path = ROOT) -> set[str]:
    return {
        path.name[:4]
        for path in (root / "docs/03.specs").glob("[0-9][0-9][0-9][0-9]-*")
        if path.is_dir()
    }


def spec_consumers(root: Path = ROOT) -> dict[str, set[str]]:
    """Derive each requirement's live Spec consumers from the Specs' Criteria.

    The Spec's Acceptance Criteria Requirement ID column is the single writer
    of the Spec-to-Requirement relation; this is its reverse lookup.
    """

    consumers: dict[str, set[str]] = {}
    for spec in sorted((root / "docs/03.specs").glob("[0-9][0-9][0-9][0-9]-*/spec.md")):
        spec_id = f"SPEC-{spec.parent.name[:4]}"
        for cell in _section_cells(
            spec.read_text(encoding="utf-8"),
            ("Acceptance Criteria", "Criteria"),
            {"Requirement ID"},
        ):
            for requirement in requirement_ids(cell):
                consumers.setdefault(requirement, set()).add(spec_id)
    return consumers


def _section_cells(text: str, section: tuple[str, str], columns: set[str]) -> list[str]:
    """Named-column cells of the visible `### title` table under `## parent`."""

    text = generation10_view(text)
    blocks = _parse_commonmark_blocks(text, for_sections=True)
    visible, _ = _markdown_projection(blocks.text, detect_fences=False)
    headings = list(_FORM_HEADING.finditer(visible))
    parent = ""
    cells: list[str] = []
    for index, match in enumerate(headings):
        marker, title = match.groups()
        if marker == "##":
            parent = title
        if marker != "###" or (parent, title) != section:
            continue
        end = next(
            (h.start() for h in headings[index + 1 :] if len(h[1]) <= 3), len(visible)
        )
        cells += _normative_cells(visible[match.end() : end], columns)
    return cells


RELATION_KEYS = ("parent_ids", "supersedes", "superseded_by")


def change_propagation(artifact_id: str, root: Path = ROOT) -> set[str]:
    """Derive the documents a change to `artifact_id` lands on (W03 R07).

    Change Propagation has no writer of its own: a consumer is a current
    document whose `parent_ids`, `supersedes` or `superseded_by` names the
    changed document, or, for a requirement, a Spec whose Criteria verify it.
    """

    affected = set(spec_consumers(root).get(artifact_id, set()))
    for path in sorted((root / "docs").rglob("*.md")):
        if "98.archive" in path.parts:
            continue
        fields = _metadata(path)
        named = {i for key in RELATION_KEYS for i in _named_ids(fields.get(key, ""))}
        if fields.get("artifact_id") and artifact_id in named:
            affected.add(fields["artifact_id"])
    return affected


def downstream_findings(root: Path = ROOT) -> list[str]:
    """Report Verification Links rows or owners that differ from the AD table."""

    findings = semantic_relations(root)[1]
    found, problem = relation_documents(root)
    if problem:
        return findings + [problem]
    if found is None:
        return findings
    requirements, ARCHITECTURE, _ = found
    expected = disposition_rows(root)
    if expected is None:
        return findings + [f"{ARCHITECTURE}: Requirement Disposition table is missing"]
    if any(len(row) < 3 for row in expected):
        return findings + [
            f"{ARCHITECTURE}: a Requirement Disposition row needs three cells"
        ]
    current = current_owners(root)
    for row in expected:
        owners = [item.strip() for item in row[1].split(",")]
        if len(owners) != len(set(owners)):
            findings.append(f"{ARCHITECTURE}: {row[0]} lists an owner twice")
        for owner in owners:
            if not OWNER_ID.match(owner) or owner not in current:
                findings.append(
                    f"{ARCHITECTURE}: Requirement Disposition owner `{owner}` for "
                    f"{row[0]} is not the current AD or an accepted ADR"
                )
    texts = {path: (root / path).read_text(encoding="utf-8") for path in requirements}
    declared_by = {path: declared_requirement_ids(text) for path, text in texts.items()}
    declared = set().union(*declared_by.values())
    seen: set[str] = set()
    for row in expected:
        ids = requirement_ids(row[0])
        for twice in sorted(ids & seen):
            findings.append(
                f"{ARCHITECTURE}: Requirement Disposition lists {twice} in two rows"
            )
        for unknown in sorted(ids - declared):
            findings.append(
                f"{ARCHITECTURE}: Requirement Disposition row {row[0]} names "
                f"{unknown}, which no current Requirement declares"
            )
        seen |= ids
    for missing in sorted(declared - seen):
        findings.append(
            f"{ARCHITECTURE}: Requirement Disposition has no row for {missing}"
        )
    live = live_specs(root)
    for path, text in texts.items():
        # Each Requirement's Verification Links repeat the Disposition rows for
        # the requirement IDs it declares, in the AD's order.
        own = [row for row in expected if requirement_ids(row[0]) & declared_by[path]]
        actual = table(text, REQUIREMENT_HEADING)
        references = reference_definitions(text)
        if actual is None:
            if own:
                findings.append(f"{path}: Verification Links table is missing")
            continue
        if any(len(row) < 3 for row in actual[1]):
            findings.append(f"{path}: a Verification Links row needs three cells")
            continue
        if [row[0] for row in actual[1]] != [row[0] for row in own]:
            findings.append(
                f"{path}: Verification Links rows must follow the Architecture "
                "Description's Requirement Disposition rows, in order"
            )
            continue
        for row, derived in zip(actual[1], own):
            if row[1] != derived[1]:
                findings.append(
                    f"{path}: Verification Links owners for {row[0]} are "
                    f"`{row[1]}`, derived `{derived[1]}`; run "
                    "scripts/docs/derive-requirement-owners.py"
                )
            # Live Spec consumers have one writer, the Specs' Criteria; the
            # reverse lookup is derived (`--consumers`), never written here.
            # A removed package's ID is never live, so a "(Git history)"
            # reference to it needs no exemption.
            for number in sorted(named_specs(row[-1], references) & live):
                findings.append(
                    f"{path}: Verification Links row {row[0]} names live SPEC-{number}; "
                    "live Spec consumers are derived from the Specs' Acceptance "
                    "Criteria (docs_relations.py --consumers), not written here"
                )
    return findings


AUTHORITY_ID = re.compile(
    r"\b(?:ADR|AD)-\d{4}\b|\bREQ-\d{4}(?:-(?:FR|IF|NFR)-\d{4})?\b"
)
STALE_STATUSES = {"superseded", "deprecated"}
# Sources may contain retained historical citations. Only explicit normative
# headings and the registered Spec authority columns declare current authority.
NORMATIVE_HEADINGS = frozenset({"Normative", "Normative Links"})
SPEC_AUTHORITY_COLUMNS = {
    ("Acceptance Criteria", "Criteria"): {"Requirement ID"},
    ("References", "Normative and Evidence"): {"Requirement ID", "Architecture ID"},
}
ARCHIVE_PREFIX = "docs/98.archive/"


def _normative_cells(body: str, columns: set[str]) -> list[str]:
    lines = body.split("\n")
    return [
        cell
        for header, rows in _table_shapes(body)
        for index in range(rows.start + 2, rows.stop)
        for name, cell in zip(header, _table_cells(lines[index]))
        if name in columns
    ]


def _archive_link_targets(path: Path, fragment: str, definitions: str) -> set[str]:
    parent = path.parent.as_posix()
    targets = {
        posixpath.normpath(
            link.removeprefix("/")
            if link.startswith("/")
            else posixpath.join(parent, link)
        )
        for link in local_markdown_link_paths(fragment + "\n\n" + definitions)
    }
    return {
        target
        for target in targets
        if target.startswith(ARCHIVE_PREFIX) and target != ARCHIVE_PREFIX + "README.md"
    }


def _current_authority_findings(
    path: Path, text: str, stale: set[str], *, spec: bool
) -> list[str]:
    if spec:
        text = generation10_view(text)
    explicit_titles = NORMATIVE_HEADINGS | (
        {title for _parent, title in SPEC_AUTHORITY_COLUMNS} if spec else set()
    )
    if not any(match[2] in explicit_titles for match in _FORM_HEADING.finditer(text)):
        return []

    blocks = _parse_commonmark_blocks(text, for_sections=True)
    visible, _ = _markdown_projection(blocks.text, detect_fences=False)
    if RAW_SEMANTIC_HTML_OPEN_RE.search(visible):
        visible = _without_raw_html_code(visible, definitions=dict(blocks.definitions))
    definitions = "\n".join(
        f"[{label}]: {target}" for label, target in blocks.definitions
    )
    headings = list(_FORM_HEADING.finditer(visible))
    findings: list[str] = []
    parent = ""
    covered_until = 0
    for index, match in enumerate(headings):
        if match.start() < covered_until:
            continue
        marker, title = match.groups()
        if marker == "##":
            parent = title
        columns = (
            SPEC_AUTHORITY_COLUMNS.get((parent, title))
            if spec and marker == "###"
            else None
        )
        if title not in NORMATIVE_HEADINGS and columns is None:
            continue
        end = next(
            (
                following.start()
                for following in headings[index + 1 :]
                if len(following[1]) <= len(marker)
            ),
            len(visible),
        )
        if columns is None:
            covered_until = end
        body = visible[match.end() : end]
        fragments = _normative_cells(body, columns) if columns is not None else [body]
        cited = {
            identifier
            for fragment in fragments
            for identifier in AUTHORITY_ID.findall(fragment)
        }
        citation = title if columns is not None else "a Normative section"
        findings.extend(
            f"{path}: {citation} cites {identifier}, which is superseded"
            for identifier in sorted(cited & stale)
        )
        targets: set[str] = set()
        for fragment in fragments:
            try:
                targets.update(_archive_link_targets(path, fragment, definitions))
            except ValueError as error:
                findings.append(
                    f"{path}: {title} has an invalid normative link: {error}"
                )
        findings.extend(
            f"{path}: {title} cites archived {target} as current authority"
            for target in sorted(targets)
        )
    return findings


def superseded_authorities(root: Path = ROOT) -> set[str]:
    """IDs no longer current: superseded or deprecated in place, or archived as
    superseded under Stage 98, with every requirement such a document declares."""

    found: set[str] = set()
    archive = root / "docs/98.archive/01.superseded"
    sources = list(archive.rglob("*.md"))
    for stage in ("docs/01.requirements", "docs/02.architecture"):
        sources.extend((root / stage).rglob("*.md"))
    for path in sources:
        text = path.read_text(encoding="utf-8")
        parsed, _ = parse_frontmatter(text, path=path.relative_to(root).as_posix())
        fields = parsed.fields if parsed is not None else {}
        status = fields.get("status")
        if not path.is_relative_to(archive) and (
            status is None or status.value not in STALE_STATUSES
        ):
            continue
        identity = fields.get("artifact_id")
        if identity is not None:
            found.add(identity.value)
        found.update(declared_requirement_ids(text))
    return found


def superseded_reference_findings(root: Path = ROOT) -> list[str]:
    """Report superseded IDs and archive paths in current authority citations."""

    stale = superseded_authorities(root)
    findings: list[str] = []
    for spec in sorted((root / "docs/03.specs").glob("*/spec.md")):
        scope = current_scope(root)
        if scope is not None and not scope.includes(spec.relative_to(root).as_posix()):
            continue
        text = read_text(root, spec.relative_to(root).as_posix())
        findings.extend(
            _current_authority_findings(spec.relative_to(root), text, stale, spec=True)
        )
    for stage in ("docs/01.requirements", "docs/02.architecture"):
        for path in sorted((root / stage).rglob("*.md")):
            relative = path.relative_to(root)
            scope = current_scope(root)
            if scope is not None and not scope.includes(relative.as_posix()):
                continue
            source_text = read_text(root, relative.as_posix())
            parsed, _ = parse_frontmatter(source_text, path=relative.as_posix())
            status = parsed.fields.get("status") if parsed is not None else None
            if status and status.value in STALE_STATUSES:
                continue
            findings.extend(
                _current_authority_findings(relative, source_text, stale, spec=False)
            )
    return findings


def known_artifact(
    artifact_id: str, root: Path = ROOT, requirement_only: bool = False
) -> bool:
    """True for a declared requirement ID, or with `requirement_only` False,
    any current document's artifact ID (a relation node)."""

    if artifact_id in spec_consumers(root):
        return True
    return any(
        artifact_id in declared_requirement_ids(path.read_text(encoding="utf-8"))
        or (not requirement_only and _metadata(path).get("artifact_id") == artifact_id)
        for path in (root / "docs").rglob("*.md")
        if "98.archive" not in path.parts
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--semantic-relations"]:
        edges, problems = semantic_relations()
        print(
            json.dumps(
                {"relations": edges, "findings": problems}, ensure_ascii=False, indent=2
            )
        )
        sys.exit(1 if problems else 0)
    if len(sys.argv) > 1 and sys.argv[1] in ("--consumers", "--propagation"):
        # The derived reverse lookups: Spec consumers of a requirement, and
        # every current document a change to an artifact lands on.
        if len(sys.argv) != 3:
            print(f"usage: docs_relations.py {sys.argv[1]} <artifact ID>")
            sys.exit(2)
        consumers = sys.argv[1] == "--consumers"
        if not known_artifact(sys.argv[2], requirement_only=consumers):
            kind = "requirement" if consumers else "artifact or requirement"
            print(f"- {sys.argv[2]} is not a current {kind} ID")
            sys.exit(1)
        if sys.argv[1] == "--consumers":
            found = spec_consumers().get(sys.argv[2], set())
        else:
            found = change_propagation(sys.argv[2])
        print("\n".join(sorted(found)))
        sys.exit(0)
    problems = downstream_findings() + superseded_reference_findings()
    for problem in problems:
        print(f"- {problem}")
    sys.exit(1 if problems else 0)
