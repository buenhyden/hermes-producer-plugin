"""Share the section, date, and native-header primitives both validators use."""

from __future__ import annotations

from datetime import date
from pathlib import Path
import re

import yaml

try:
    from .commonmark_blocks import _project_commonmark_blocks
    from .commonmark_containers import _starts_leaf_block
    from .commonmark_state import LIST_MARKER_RE
    from .document_contract_types import *
    from .document_path_binding import _normalized_repo_path, _posix_glob_match
    from .frontmatter_parsing import parse_frontmatter
    from .registry_loading import resolve_profile
    from .repository_contracts import *
    from .document_diagnostics import *
    from .document_projection import *
    from .semver_rules import valid_document_version
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from commonmark_blocks import _project_commonmark_blocks
    from commonmark_containers import _starts_leaf_block
    from commonmark_state import LIST_MARKER_RE
    from document_contract_types import *
    from document_path_binding import _normalized_repo_path, _posix_glob_match
    from frontmatter_parsing import parse_frontmatter
    from registry_loading import resolve_profile
    from repository_contracts import *
    from document_diagnostics import *
    from document_projection import *
    from semver_rules import valid_document_version


_valid_version = valid_document_version
_FORM_HEADING = re.compile(r"(?m)^ {0,3}(#{2,4})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")


def _form_markdown(
    body: str, *, root_setext_h2: list[str] | None = None, role_payload: bool = True
) -> str:
    if role_payload:
        try:
            from .common_document import role_view
        except ImportError:
            from common_document import role_view
        body = role_view(body)
    candidates: list[tuple[int, str]] | None = (
        [] if root_setext_h2 is not None else None
    )
    projected = _project_commonmark_blocks(
        body, for_sections=True, root_setext_h2=candidates
    )
    visible = _markdown_projection(projected, detect_fences=False)[0]
    if root_setext_h2 is not None and candidates:
        table_lines = [lines for _, lines in _table_shapes(visible)]
        root_setext_h2.extend(
            title
            for line, title in candidates
            if not any(line in span for span in table_lines)
        )
    return visible


def _section_map(
    body: str, *, projected: bool = False
) -> tuple[dict[str, str], list[str]]:
    if not projected:
        body = _form_markdown(body)
    sections: dict[str, str] = {}
    duplicates: list[str] = []
    matches = [match for match in _FORM_HEADING.finditer(body) if match[1] == "##"]
    for index, match in enumerate(matches):
        name = match[2].strip()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        content = body[match.end() : end].strip()
        if name in sections:
            duplicates.append(name)
        else:
            sections[name] = content
    return sections, duplicates


def _subsection_map(content: str) -> tuple[dict[str, str], list[str], list[str]]:
    """Map the H3s of one H2 body that `_section_map` already projected.

    Fenced code, comments and other non-rendered blocks are gone by then, so a
    heading inside a code example is never counted. Returns the H3 bodies,
    duplicate titles and the titles in document order.
    """

    subsections: dict[str, str] = {}
    duplicates: list[str] = []
    order: list[str] = []
    matches = [match for match in _FORM_HEADING.finditer(content) if match[1] == "###"]
    for index, match in enumerate(matches):
        name = match[2].strip()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        body = content[match.end() : end].strip()
        order.append(name)
        if name in subsections:
            duplicates.append(name)
        else:
            subsections[name] = body
    return subsections, duplicates, order


def h1_findings(projected_body: str, title: str, add) -> None:
    """Require one root H1 matching the title in the projected form body."""
    # ATX (`# Title`, or an empty `#`) and setext (`Title` over `===`) H1s.
    h1 = [
        (match.group(1) or match.group(2) or "").strip()
        for match in re.finditer(
            r"(?m)^ {0,3}#(?:[ \t]+(.+?))?(?:[ \t]+#+)?[ \t]*$"
            r"|(?:\A|\n\n) {0,3}([^\s|][^\n]*)\n {0,3}=+[ \t]*$",
            projected_body,
        )
    ]
    if h1 != [title]:
        add(
            "DOC_H1_TITLE_MISMATCH",
            actual=h1,
            expected=[title],
            fixable=False,
            message="The document needs exactly one H1, equal to its front matter title.",
        )


def form_heading_findings(
    projected_body: str,
    sections: dict[str, str],
    profile: DocumentProfile,
    add,
    *,
    root_setext_h2: list[str],
) -> None:
    """Check ordered H2 sections and ownership of root H3 and registered H4 titles."""
    if root_setext_h2:
        add(
            "DOC_UNKNOWN_SECTION",
            actual=root_setext_h2,
            expected="registered second-level headings using ##",
            fixable=False,
            message="Form readers require ## for second-level headings.",
        )
    if profile.section_rules.get("ordered"):
        required = set(profile.required_sections)
        actual_order = [name for name in sections if name in required]
        expected_order = [
            name for name in profile.required_sections if name in sections
        ]
        if actual_order != expected_order:
            add(
                "DOC_SECTION_ORDER",
                actual=actual_order,
                expected=expected_order,
                fixable=False,
                message="Required sections are not in registered order.",
            )
    extensions = (profile.template_definition or {}).get("extensions", [])
    h2 = h3 = None
    for marks, raw_title in _FORM_HEADING.findall(projected_body):
        title = raw_title.strip()
        if marks == "##":
            h2, h3 = title, None
        elif marks == "###":
            if h2 is None:
                add(
                    "DOC_UNKNOWN_SUBSECTION",
                    actual=title,
                    expected="H3 beneath a registered H2",
                    fixable=False,
                    message=f"H3 {title!r} is not under a registered H2.",
                )
            h3 = title
        else:
            locations = [
                extension["location"]
                for extension in extensions
                if extension["location"][-1] == title
            ]
            if locations and [h2, h3, title] not in locations:
                add(
                    "DOC_UNKNOWN_SUBSECTION",
                    actual=" > ".join(part for part in (h2, h3, title) if part),
                    expected=[" > ".join(location) for location in locations],
                    fixable=False,
                    message=f"H4 {title!r} is outside its registered section.",
                )


def condition_findings(
    sections: dict[str, str],
    form_sections: tuple,
    conditions: list,
    fields: dict,
    add,
) -> None:
    """Require a conditional section whose front-matter condition holds."""

    by_id = {section.section_id: section for section in form_sections}
    for condition in conditions:
        if condition["evaluation"] != "front-matter":
            continue
        status = fields.get("status")
        holds = any(fields.get(key) for key in condition["keys_any"]) or (
            status is not None and status.value in condition["statuses_any"]
        )
        section = by_id[condition["section_id"]]
        parent = by_id.get(section.parent_id)
        if parent is None:
            present = section.title in sections
        else:
            present = (
                section.title in _subsection_map(sections.get(parent.title, ""))[0]
            )
        if holds and not present:
            label = (
                section.title if parent is None else f"{parent.title} > {section.title}"
            )
            add(
                "DOC_CONDITIONAL_SECTION_MISSING",
                actual=sorted(sections),
                expected=label,
                fixable=False,
                message=f"Section {label!r} is required here: {condition['basis']}",
            )


def _placeholder_only(content: str) -> bool:
    """Treat a body that is only N/A, TODO, TBD or a dash as empty."""

    text = re.sub(r"[\s.():*_`>|-]+", " ", content).strip().lower()
    return text in {
        "n/a",
        "na",
        "not applicable",
        "todo",
        "tbd",
        "none",
        "없음",
        "해당 없음",
        "",
    }


def form_subsection_findings(
    sections: dict[str, str],
    form_sections: tuple,
    substantive: bool,
    add,
    *,
    require_conditional: bool = False,
) -> None:
    """Report each present H2's H3s that differ from its registered children.

    `add` takes a literal code with keyword `actual`, `expected`, `fixable` and
    `message`, so diagnostic discovery sees every code this rule can emit.
    """

    h2_by_id = {s.section_id: s for s in form_sections if s.level == 2}
    registered_h3s = {section.title for section in form_sections if section.level == 3}
    for parent in h2_by_id.values():
        if parent.title not in sections:
            continue
        children = sorted(
            (s for s in form_sections if s.parent_id == parent.section_id),
            key=lambda s: s.order,
        )
        found, duplicates, order = _subsection_map(sections[parent.title])
        names = {child.title for child in children}
        if not children:
            order = [name for name in order if name in registered_h3s]
            duplicates = []
        label = parent.title
        for child in children:
            if child.title not in found and (
                child.requiredness == "required" or require_conditional
            ):
                add(
                    "DOC_MISSING_SUBSECTION",
                    actual=sorted(found),
                    expected=f"{label} > {child.title}",
                    fixable=False,
                    message=f"Required H3 {child.title!r} is missing under {label!r}.",
                )
            elif (
                child.title in found
                and substantive
                and not _substantive_section(found[child.title])
            ):
                add(
                    "DOC_NONSUBSTANTIVE_SUBSECTION",
                    actual=f"{label} > {child.title}",
                    expected="visible authored content beyond Markdown scaffolding",
                    fixable=False,
                    message=f"H3 {child.title!r} under {label!r} has no substantive content.",
                )
        for name in sorted(set(order) - names):
            add(
                "DOC_UNKNOWN_SUBSECTION",
                actual=f"{label} > {name}",
                expected=sorted(names),
                fixable=False,
                message=f"H3 {name!r} is not registered under {label!r}.",
            )
        actual = tuple(name for name in order if name in names)
        expected = tuple(child.title for child in children if child.title in found)
        if tuple(dict.fromkeys(actual)) != expected:
            add(
                "DOC_SUBSECTION_ORDER",
                actual=list(actual),
                expected=list(expected),
                fixable=False,
                message=f"H3s under {label!r} are not in registered order.",
            )
        for name in sorted(set(duplicates)):
            add(
                "DOC_DUPLICATE_SUBSECTION",
                actual=f"{label} > {name}",
                expected="unique H3 under its H2",
                fixable=False,
                message=f"H3 {name!r} occurs more than once under {label!r}.",
            )


def _table_cells(line: str) -> list[str]:
    cells = re.split(r"(?<!\\)\|", line.strip().removeprefix("|"))
    if cells[-1] == "":
        cells.pop()
    return [cell.strip().replace(r"\|", "|") for cell in cells]


def _table_content_line(line: str) -> bool:
    line = line.lstrip()
    return (
        bool(line)
        and not line.startswith(">")
        and not LIST_MARKER_RE.match(line)
        and not _starts_leaf_block(line, ((), ()), allow_type7_html=True)
    )


def _table_shapes(content: str) -> list[tuple[list[str], range]]:
    """Return each table's header cells and the lines of the complete block."""

    lines = content.split("\n")
    tables: list[tuple[list[str], range]] = []
    index = 1
    while index < len(lines):
        if (
            "|" not in lines[index]
            or "|" not in lines[index - 1]
            or not _table_content_line(lines[index - 1])
        ):
            index += 1
            continue
        separator = _table_cells(lines[index])
        header = _table_cells(lines[index - 1])
        if (
            not separator
            or len(header) != len(separator)
            or not all(re.fullmatch(r":?-+:?", cell) for cell in separator)
        ):
            index += 1
            continue
        end = index + 1
        while end < len(lines) and _table_content_line(lines[end]):
            end += 1
        tables.append((header, range(index - 1, end)))
        index = end
    return tables


def form_table_findings(
    sections: dict[str, str],
    form_sections: tuple,
    tables: list,
    add,
    *,
    authored: bool = True,
) -> None:
    """Check declared columns and the minimum body rows of authored tables."""

    by_id = {s.section_id: s for s in form_sections}
    expected_by_section: dict[tuple[str, ...], list[dict]] = {}
    for table in tables:
        if "heading_path" in table:
            path = tuple(table["heading_path"])
        else:
            section = by_id[table["section_id"]]
            parent = by_id.get(section.parent_id) if section.parent_id else None
            path = (section.title,) if parent is None else (parent.title, section.title)
        expected_by_section.setdefault(path, []).append(table)
    for path, expected in expected_by_section.items():
        section_title = path[-1]
        if len(path) == 1:
            body = sections.get(path[0])
        else:
            body = _subsection_map(sections.get(path[0], ""))[0].get(path[1])
        if body is None:
            continue
        shapes = _table_shapes(body)
        if len(path) == 1:
            # An H2 body includes its H3s; a table registered to one of those
            # H3s is checked there and does not shift this H2's alignment.
            claimed = {
                tuple(table["columns"])
                for child, tables_at in expected_by_section.items()
                if len(child) == 2 and child[0] == path[0]
                for table in tables_at
            }
            shapes = [shape for shape in shapes if tuple(shape[0]) not in claimed]
        # Registered tables appear in order; one with a non-`always` condition
        # may be absent, but a present table must carry its columns.
        matched: list[tuple[dict, tuple[list[str], range]]] = []
        position = 0
        aligned = True
        for table in expected:
            columns = list(table["columns"])
            if position < len(shapes) and shapes[position][0] == columns:
                matched.append((table, shapes[position]))
                position += 1
                continue
            if table.get("condition", "always") == "always":
                aligned = False
                break
            # A conditional table may follow other tables; when present it
            # carries its columns, and a table that shares its row identity
            # column but not its columns is a malformed instance, not absence.
            later = next(
                (i for i in range(position, len(shapes)) if shapes[i][0] == columns),
                None,
            )
            if later is not None:
                matched.append((table, shapes[later]))
                position = later + 1
            elif any(shape[0][:1] == columns[:1] for shape in shapes[position:]):
                aligned = False
                break
        if not aligned:
            add(
                "DOC_TABLE_COLUMNS",
                actual=[columns for columns, _ in shapes[: len(expected)]],
                expected=[list(table["columns"]) for table in expected],
                fixable=False,
                message=f"Tables under {section_title!r} must carry the registered columns in order.",
            )
        elif authored:
            body_lines = body.split("\n")
            for table, (_, lines) in matched:
                row_count = len(lines) - 2
                minimum_rows = table["minimum_rows"]
                if row_count < minimum_rows:
                    add(
                        "DOC_TABLE_ROWS",
                        actual=row_count,
                        expected=minimum_rows,
                        fixable=False,
                        message=f"Table {table['name']!r} under {section_title!r} requires at least {minimum_rows} body rows.",
                    )
                if not table.get("require_cells", True):
                    continue
                required = [
                    (index, column["key"])
                    for index, column in enumerate(table["column_definitions"])
                    if column["required"]
                ]
                for row, line in enumerate(body_lines[lines.start + 2 : lines.stop], 1):
                    cells = _table_cells(line)
                    missing = [
                        key
                        for index, key in required
                        if index >= len(cells) or not cells[index]
                    ]
                    if missing:
                        add(
                            "DOC_TABLE_ROWS",
                            actual=row,
                            expected=missing,
                            fixable=False,
                            message=f"Row {row} of table {table['name']!r} has empty required cells: {', '.join(missing)}.",
                        )
                    outside = [
                        column["key"]
                        for index, column in enumerate(table["column_definitions"])
                        if "allowed_values" in column
                        and index < len(cells)
                        and cells[index]
                        and cells[index] not in column["allowed_values"]
                    ]
                    if outside:
                        add(
                            "DOC_TABLE_ROWS",
                            actual=row,
                            expected=outside,
                            fixable=False,
                            message=f"Row {row} of table {table['name']!r} has values outside the allowed list: {', '.join(outside)}.",
                        )


def _substantive_section(content: str) -> bool:
    """Find visible authored content beyond Markdown scaffolding.

    The section map has already removed non-rendered blocks. A heading, table
    header/separator, empty list item, or placeholder cannot satisfy a
    declared substantive-section rule by itself.
    """

    lines = content.splitlines()
    table_scaffolding: set[int] = set()
    for index, line in enumerate(lines):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if (
            "|" in line
            and cells
            and all(re.fullmatch(r":?-+:?", cell) for cell in cells)
        ):
            table_scaffolding.add(index)
            if index and "|" in lines[index - 1]:
                table_scaffolding.add(index - 1)
    for index, line in enumerate(lines):
        value = line.strip()
        if index in table_scaffolding or not value:
            continue
        if re.match(r"#{1,6}[ \t]+", value) or re.fullmatch(
            r"(?:`{3,}|~{3,})[^\n]*|[-*_]{3,}", value
        ):
            continue
        if re.match(r"\[[^]]+\]:[ \t]*\S+", value):
            continue
        value = re.sub(r"^(?:>[ \t]*)+", "", value)
        value = re.sub(r"^(?:[-*+]|[0-9]+[.)])[ \t]*", "", value)
        value = re.sub(r"^\[[ xX]\](?:[ \t]|$)", "", value)
        value = re.sub(r"\{\{[^}\n]+\}\}|__[A-Z][A-Z0-9_]*__", "", value)
        value = value.strip(" \t|*`_~-")
        if any(not _placeholder_only(cell) for cell in re.split(r"(?<!\\)\|", value)):
            return True
    return False


def _valid_date(value: str) -> bool:
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is None:
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _native_diagnostic(
    registry: DocumentRegistry,
    code: str,
    *,
    path: str,
    actual: object | None,
    expected: object | None,
    message: str,
    profile: DocumentProfile | None = None,
) -> Diagnostic:
    return Diagnostic(
        code=code,
        path=path,
        profile=profile.id if profile else None,
        actual=actual,
        expected=expected,
        contract=(
            registry.family_contracts.get(
                profile.document_type,
                registry.human_contract,
            )
            if profile
            else registry.human_contract
        ),
        template=profile.template if profile else None,
        fixable=False,
        message=message,
    )


def _native_header_obligations(profile: DocumentProfile) -> tuple[str, ...]:
    if profile.profile == "openapi":
        return ("openapi:", "info:", "paths:", "components:")
    if profile.profile == "graphql-schema":
        return ("GraphQL schema or type definition",)
    if profile.profile == "proto-service":
        return ('syntax = "proto3";', "package", "service", "message")
    if profile.profile == "claude-agent":
        return ("name:", "description:")
    if profile.profile == "codex-agent":
        return ('name = "', 'description = "')
    if profile.profile == "claude-skill":
        return ("name:", "description:", "disable-model-invocation: true")
    if profile.profile == "codex-skill":
        return ("policy.allow_implicit_invocation: false",)
    return ("registered native header",)


def _native_skill_headers(kind: str, text: str) -> list[str]:
    """Parse the narrow native skill adapter contract, without claiming loading."""

    if kind == "claude-skill":
        parts = re.split(r"(?m)^---[ \t]*$", text, maxsplit=2)
        if len(parts) != 3 or parts[0]:
            return ["opening YAML frontmatter"]
        header = parts[1]
    else:
        header = text
    try:
        value = yaml.safe_load(header)
        node = yaml.compose(header)
    except yaml.YAMLError:
        return ["valid YAML mapping"]
    if not isinstance(value, dict) or not isinstance(node, yaml.MappingNode):
        return ["YAML mapping"]
    keys = [key.value for key, _ in node.value]
    if len(keys) != len(set(keys)):
        return ["unique native keys"]
    if kind == "codex-skill":
        policy = value.get("policy")
        if set(value) != {"policy"} or not isinstance(policy, dict):
            return ["policy mapping only"]
        policy_node = node.value[0][1]
        if (
            not isinstance(policy_node, yaml.MappingNode)
            or len(policy_node.value) != 1
            or set(policy) != {"allow_implicit_invocation"}
            or policy["allow_implicit_invocation"] is not False
        ):
            return ["policy.allow_implicit_invocation: false"]
        return []
    if set(value) != {"name", "description", "disable-model-invocation"}:
        return ["name, description, disable-model-invocation only"]
    errors = []
    for key in ("name", "description"):
        if not isinstance(value[key], str) or not value[key].strip():
            errors.append(f"non-empty {key}")
    if value["disable-model-invocation"] is not True:
        errors.append("disable-model-invocation: true")
    return errors


def _missing_native_headers(
    profile: DocumentProfile,
    text: str,
    *,
    path: str,
    template: bool,
) -> list[str]:
    if profile.profile in {"claude-skill", "codex-skill"}:
        native_tokens = {
            "claude-skill": (
                "docs/99.templates/02.templates/92.runtime/claude-skill.template.md",
                "__CLAUDE_SKILL_INVOCATION__",
                "true",
            ),
            "codex-skill": (
                "docs/99.templates/02.templates/92.runtime/codex-skill.template.yaml",
                "__CODEX_SKILL_INVOCATION__",
                "false",
            ),
        }
        source, token, value = native_tokens[profile.profile]
        if template and path == source:
            if text.count(token) != 1:
                return [f"one registered {token} placeholder"]
            text = text.replace(token, value)
        return _native_skill_headers(profile.profile, text)
    if profile.profile == "openapi":
        checks = (
            ("openapi:", r"(?m)^openapi:\s*\S+"),
            ("info:", r"(?m)^info:\s*(?:$|\{)"),
            ("paths:", r"(?m)^paths:\s*(?:$|\{)"),
            ("components:", r"(?m)^components:\s*(?:$|\{)"),
        )
    elif profile.profile == "graphql-schema":
        checks = (
            (
                "GraphQL schema or type definition",
                r"(?m)^(?:"
                r"schema\s*\{|"
                r"(?:type|interface|enum|input)\s+[_A-Za-z][_0-9A-Za-z]*[^\n{]*\{|"
                r"scalar\s+[_A-Za-z][_0-9A-Za-z]*\b|"
                r"directive\s+@[_A-Za-z][_0-9A-Za-z]*\b|"
                r"union\s+[_A-Za-z][_0-9A-Za-z]*\s*="
                r")",
            ),
        )
    elif profile.profile == "proto-service":
        checks = (
            ('syntax = "proto3";', r'(?m)^syntax\s*=\s*["\']proto3["\'];'),
            ("package", r"(?m)^package\s+[A-Za-z_][\w.]*\s*;"),
            ("service", r"(?m)^service\s+[A-Za-z_]\w*\s*\{"),
            ("message", r"(?m)^message\s+[A-Za-z_]\w*\s*\{"),
        )
    elif profile.profile == "claude-agent":
        checks = (
            ("name:", r"(?m)^name:\s*\S"),
            ("description:", r"(?m)^description:\s*\S"),
        )
    elif profile.profile == "codex-agent":
        checks = (
            ('name = "', r'(?m)^name\s*=\s*"[^"]'),
            ('description = "', r'(?m)^description\s*=\s*"[^"]'),
        )
    else:
        checks = (("registered native header", r"\S"),)
    return [label for label, pattern in checks if re.search(pattern, text) is None]


def _native_forbidden_keys(profile: DocumentProfile, text: str) -> list[str]:
    """Report governed keys a native-format file declares in its own header.

    A native-format profile is exempt from the governed Frontmatter contract,
    so its forbidden keys used to be a declaration nothing read. A provider
    projection carries a real metadata header, and the workspace must be able
    to prove the guided keys stay out of it.
    """

    if not profile.forbidden_keys:
        return []
    header = text
    if text.startswith("---\n"):
        end = text.find("\n---", 3)
        header = text[4:end] if end != -1 else text
    found = [
        key
        for key in profile.forbidden_keys
        if re.search(rf"(?m)^{re.escape(key)}\s*[:=]", header) is not None
    ]
    return sorted(found)


def _validate_native_content(
    registry: DocumentRegistry,
    profile: DocumentProfile,
    *,
    path: str,
    text: str,
    template: bool,
) -> list[Diagnostic]:
    if not text.strip():
        return [
            _native_diagnostic(
                registry,
                "DOC_NATIVE_EMPTY",
                path=path,
                actual="empty content",
                expected="non-empty native contract",
                message="Native-format contract content must not be empty.",
                profile=profile,
            )
        ]
    diagnostics: list[Diagnostic] = []
    forbidden = _native_forbidden_keys(profile, text)
    if forbidden:
        diagnostics.append(
            _native_diagnostic(
                registry,
                "DOC_NATIVE_FORBIDDEN_KEY",
                path=path,
                actual=forbidden,
                expected="provider-owned metadata only",
                message=(
                    "Native-format content declares governed metadata keys the "
                    "profile forbids."
                ),
                profile=profile,
            )
        )
    missing_headers = _missing_native_headers(
        profile, text, path=path, template=template
    )
    if missing_headers:
        diagnostics.append(
            _native_diagnostic(
                registry,
                "DOC_NATIVE_HEADER",
                path=path,
                actual=missing_headers,
                expected=list(_native_header_obligations(profile)),
                message="Native-format contract is missing parser-safe header obligations.",
                profile=profile,
            )
        )
    return sorted(diagnostics, key=_document_sort_key)
