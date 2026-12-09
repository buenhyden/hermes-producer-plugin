#!/usr/bin/env python3
"""Validate exact root-router roles without turning routers into policy stores."""

from __future__ import annotations

import os
import re
import stat
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from commonmark_blocks import _parse_commonmark_blocks  # noqa: E402
from commonmark_inline import _inline_context_index, _normalize_link  # noqa: E402
from commonmark_projection import (  # noqa: E402
    _atx_heading,
    _body_without_frontmatter,
    _first_h1,
    _headings,
    _markdown_projection,
    _semantic_projection,
    _without_inline_code,
    _without_raw_html_code,
)
from commonmark_references import _commonmark_lines  # noqa: E402
from document_content import _section_map, form_subsection_findings  # noqa: E402
from markdown_links import section_destinations  # noqa: E402
from registry_parsing import load_registry_structure  # noqa: E402
from document_scope import _tracked_paths  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class RouterDiagnostic:
    path: str
    code: str
    message: str


from root_router_specs import ROUTER_SPECS  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROLE_MARKERS = tuple(spec["role"] for spec in ROUTER_SPECS.values())

PROVIDER_DELTA_MARKERS = {
    "CLAUDE.md": "remains the common policy authority",
}


def _diagnostic(path: str, code: str, message: str) -> RouterDiagnostic:
    return RouterDiagnostic(path=path, code=code, message=message)


def _read_text(
    root: Path, path: str, diagnostics: list[RouterDiagnostic]
) -> str | None:
    candidate = root / path
    if candidate.is_symlink():
        diagnostics.append(
            _diagnostic(path, "ROUTER_SYMLINK", "router surfaces must be regular files")
        )
        return None
    try:
        return candidate.read_text(encoding="utf-8")
    except FileNotFoundError:
        diagnostics.append(
            _diagnostic(path, "ROUTER_MISSING", "required router surface is missing")
        )
    except UnicodeError:
        diagnostics.append(
            _diagnostic(path, "ROUTER_ENCODING", "router must be valid UTF-8")
        )
    except OSError as exc:
        diagnostics.append(
            _diagnostic(path, "ROUTER_UNREADABLE", f"router is unreadable: {exc}")
        )
    return None


def _markdown_targets(
    text: str,
    definitions: dict[str, str],
) -> tuple[str, ...]:
    """Resolve rendered anchors from the shared inline context index."""

    return _inline_context_index(text, definitions).targets


def _links(path: str, text: str) -> set[str]:
    links: set[str] = set()
    parsed = _parse_commonmark_blocks(_body_without_frontmatter(text))
    definitions = dict(parsed.definitions)
    for segment in parsed.inline_segments:
        projected = _without_raw_html_code(
            segment.text,
            definitions=definitions,
        )
        for raw_target in _markdown_targets(projected, definitions):
            target = _normalize_link(path, raw_target)
            if target is not None:
                links.add(target)
    return links


def _section_text(text: str, section: str) -> str:
    lines: list[str] = []
    active = False
    semantic_lines = _commonmark_lines(_semantic_projection(text))
    block_lines = _commonmark_lines(_markdown_projection(text))
    for index, line in enumerate(semantic_lines):
        heading = _atx_heading(line)
        if heading and heading[0] == 2:
            active = heading[1] == section
            continue
        if active:
            lines.append(block_lines[index])
    return "\n".join(lines).strip()


def _subsection_text(text: str, title: str) -> str:
    """Return one H3's rendered lines; headings inside code are not headings."""

    lines: list[str] = []
    active = False
    semantic_lines = _commonmark_lines(_semantic_projection(text))
    block_lines = _commonmark_lines(_markdown_projection(text))
    for index, line in enumerate(semantic_lines):
        heading = _atx_heading(line)
        if heading and heading[0] <= 3:
            active = heading == (3, title)
            continue
        if active:
            lines.append(block_lines[index])
    return "\n".join(lines).strip()


def _nonempty_section_lines(text: str, section: str) -> list[str]:
    return [line for line in _section_text(text, section).splitlines() if line.strip()]


def _section_line_counts(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    section: str | None = None
    for line in _semantic_projection(text).splitlines():
        heading = _atx_heading(line)
        if heading and heading[0] == 2:
            section = heading[1]
            counts[section] = 0
            continue
        if heading and heading[0] == 1:
            continue
        if section is not None and line.strip():
            counts[section] += 1
    return counts


def _registered_sections(root: Path, profile_id: str):
    """Return the Registry profile's required H2s and form sections, or None."""

    registry, _ = load_registry_structure(root / "docs/99.templates/registry.json")
    for profile in registry.profiles if registry else ():
        if profile.id == profile_id and profile.form_sections:
            return profile.required_sections, profile.form_sections
    return None


def _validate_form_subsections(
    path: str,
    text: str,
    form_sections: tuple,
    prefix: str,
    diagnostics: list[RouterDiagnostic],
) -> None:
    """Enforce the registered H3s through the shared form-section checker."""

    def add(code, *, message, **_):
        # Literal codes keep diagnostic-code discovery able to see each one.
        router_code = (
            "ROUTER_SUBSECTION_MISSING"
            if code == "DOC_MISSING_SUBSECTION"
            else "ROUTER_SUBSECTION_EMPTY"
            if code == "DOC_NONSUBSTANTIVE_SUBSECTION"
            else "ROUTER_SUBSECTION_UNKNOWN"
            if code == "DOC_UNKNOWN_SUBSECTION"
            else "ROUTER_SUBSECTION_ORDER"
            if code == "DOC_SUBSECTION_ORDER"
            else "ROUTER_SUBSECTION_DUPLICATE"
        )
        folder_code = (
            "FOLDER_ROUTER_SUBSECTION_MISSING"
            if code == "DOC_MISSING_SUBSECTION"
            else "FOLDER_ROUTER_SUBSECTION_EMPTY"
            if code == "DOC_NONSUBSTANTIVE_SUBSECTION"
            else "FOLDER_ROUTER_SUBSECTION_UNKNOWN"
            if code == "DOC_UNKNOWN_SUBSECTION"
            else "FOLDER_ROUTER_SUBSECTION_ORDER"
            if code == "DOC_SUBSECTION_ORDER"
            else "FOLDER_ROUTER_SUBSECTION_DUPLICATE"
        )
        diagnostics.append(
            _diagnostic(
                path,
                folder_code if prefix == "FOLDER_ROUTER_" else router_code,
                message,
            )
        )

    # `form_subsection_findings` only sees H3s under a present registered H2;
    # an H3 ahead of the first H2 belongs to no registered parent.
    for line in _semantic_projection(text).splitlines():
        heading = _atx_heading(line)
        if heading and heading[0] == 2:
            break
        if heading and heading[0] == 3:
            diagnostics.append(
                _diagnostic(
                    path,
                    "FOLDER_ROUTER_SUBSECTION_UNKNOWN"
                    if prefix == "FOLDER_ROUTER_"
                    else "ROUTER_SUBSECTION_UNKNOWN",
                    f"H3 {heading[1]!r} is not under a registered H2.",
                )
            )

    sections, _dups = _section_map(text)
    form_subsection_findings(sections, form_sections, True, add)


def _validate_router(
    path: str,
    text: str,
    spec: dict[str, object],
    diagnostics: list[RouterDiagnostic],
    registered=None,
) -> None:
    form_sections: tuple = ()
    if "profile" in spec:
        if registered is None:
            diagnostics.append(
                _diagnostic(
                    path,
                    "ROUTER_REGISTRY_PROFILE",
                    f"Registry profile `{spec['profile']}` is not loadable",
                )
            )
            registered = ((), ())
        spec = {**spec, "sections": registered[0]}
        form_sections = registered[1]

    if text.startswith("---\n"):
        diagnostics.append(
            _diagnostic(
                path, "ROUTER_FRONTMATTER", "native routers must not use Frontmatter"
            )
        )

    h1s = _headings(text, 1)
    if h1s != (spec["h1"],):
        diagnostics.append(
            _diagnostic(
                path,
                "ROUTER_H1",
                f"expected exactly one H1 `{spec['h1']}`; found {h1s!r}",
            )
        )

    role_line = f"> {spec['role']}"
    prose = _without_inline_code(_semantic_projection(text))
    if prose.splitlines().count(role_line) != 1:
        diagnostics.append(
            _diagnostic(
                path, "ROUTER_ROLE", f"expected exactly one role marker `{role_line}`"
            )
        )

    sections = _headings(text, 2)
    if sections != spec["sections"]:
        diagnostics.append(
            _diagnostic(
                path,
                "ROUTER_SECTIONS",
                f"expected H2 sequence {spec['sections']!r}; found {sections!r}",
            )
        )

    _validate_form_subsections(path, text, form_sections, "ROUTER_", diagnostics)

    actual_links = _links(path, text)
    if "imports" in spec:
        imports = tuple(
            line.strip()[1:]
            for line in _semantic_projection(text).splitlines()
            if line.strip().startswith("@")
        )
        if imports != spec["imports"]:
            diagnostics.append(
                _diagnostic(
                    path,
                    "ROUTER_IMPORTS",
                    "expected only the ordered common entry, bootstrap and approval imports",
                )
            )
    found_tokens = [
        token for token in spec.get("forbidden_tokens", ()) if token in text
    ]
    if found_tokens:
        diagnostics.append(
            _diagnostic(
                path,
                "ROUTER_PROVIDER_SYNTAX",
                f"provider-specific syntax belongs in its native surface: {found_tokens}",
            )
        )
    missing_links = sorted(set(spec["links"]) - actual_links)
    if missing_links:
        diagnostics.append(
            _diagnostic(
                path, "ROUTER_LINK", f"missing semantic Markdown links: {missing_links}"
            )
        )
    if spec.get("exact_links"):
        unexpected_links = sorted(actual_links - set(spec["links"]))
        if unexpected_links:
            diagnostics.append(
                _diagnostic(
                    path,
                    "ROUTER_LINK_UNEXPECTED",
                    f"unexpected semantic Markdown links: {unexpected_links}",
                )
            )

    # A router routes to the Stage 99 Registry, but the Documentation Protocol
    # forbids a link from outside `docs/` into a numbered stage. The route is
    # therefore required as a repository-relative path in a code span, so the
    # router still names it and the reader still finds it.
    for section, required_paths in dict(spec.get("section_path_routes", {})).items():
        section_text = _section_text(text, section)
        missing_paths = sorted(
            route for route in required_paths if f"`{route}`" not in section_text
        )
        if missing_paths:
            diagnostics.append(
                _diagnostic(
                    path,
                    "ROUTER_SECTION_PATH_ROUTE",
                    f"section `{section}` is missing path routes: {missing_paths}",
                )
            )

    for section, required_links in dict(spec.get("section_links", {})).items():
        section_links = _links(path, _section_text(text, section))
        missing_section_links = sorted(set(required_links) - section_links)
        if missing_section_links:
            diagnostics.append(
                _diagnostic(
                    path,
                    "ROUTER_SECTION_LINK",
                    f"section `{section}` is missing routes: {missing_section_links}",
                )
            )

    line_count = len(text.splitlines())
    if line_count > int(spec["max_lines"]):
        diagnostics.append(
            _diagnostic(
                path,
                "ROUTER_SIZE",
                f"{line_count} lines exceeds limit {spec['max_lines']}",
            )
        )

    for section, count in _section_line_counts(text).items():
        if count > int(spec["max_section_lines"]):
            diagnostics.append(
                _diagnostic(
                    path,
                    "ROUTER_SECTION_SIZE",
                    f"section `{section}` has {count} non-empty lines; limit is {spec['max_section_lines']}",
                )
            )


def _validate_unique_roles(root: Path, diagnostics: list[RouterDiagnostic]) -> None:
    occurrences: dict[str, list[str]] = {marker: [] for marker in ROLE_MARKERS}
    expected_h1s = {spec["h1"]: path for path, spec in ROUTER_SPECS.items()}
    h1_occurrences: dict[str, list[str]] = {heading: [] for heading in expected_h1s}

    for candidate in sorted(root.glob("*.md")):
        if candidate.name.startswith(".") or not candidate.is_file():
            continue
        try:
            text = candidate.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        projected = _without_inline_code(_semantic_projection(text))
        for marker in ROLE_MARKERS:
            if projected.splitlines().count(f"> {marker}"):
                occurrences[marker].append(candidate.name)
        h1 = _first_h1(text)
        if h1 in h1_occurrences:
            h1_occurrences[h1].append(candidate.name)

    for marker, paths in occurrences.items():
        if len(paths) != 1:
            diagnostics.append(
                _diagnostic(
                    ".", "ROUTER_ROLE_DUPLICATE", f"role `{marker}` occurs in {paths!r}"
                )
            )
    for heading, paths in h1_occurrences.items():
        if paths != [expected_h1s[heading]]:
            diagnostics.append(
                _diagnostic(
                    ".", "ROUTER_H1_DUPLICATE", f"H1 `{heading}` occurs in {paths!r}"
                )
            )


def _validate_current_authority_files(
    root: Path, diagnostics: list[RouterDiagnostic]
) -> None:
    """Check physical boundaries and UTF-8 readability of current authority."""

    stage00 = root / ".agents"
    files = [root / "AGENTS.md", root / "CLAUDE.md"]
    pending = [stage00]
    while pending:
        candidate = pending.pop()
        relative = candidate.relative_to(root).as_posix()
        try:
            mode = candidate.lstat().st_mode
            if stat.S_ISLNK(mode):
                diagnostics.append(
                    _diagnostic(
                        relative,
                        "ROUTER_SYMLINK",
                        "common authority must not use symlinks",
                    )
                )
                continue
            if candidate.is_mount():
                diagnostics.append(
                    _diagnostic(
                        relative,
                        "ROUTER_UNREADABLE",
                        "common authority must not traverse mounts",
                    )
                )
                continue
            if stat.S_ISDIR(mode):
                pending.extend(candidate.iterdir())
            elif stat.S_ISREG(mode) and candidate.suffix == ".md":
                files.append(candidate)
        except FileNotFoundError:
            continue
        except OSError as exc:
            diagnostics.append(
                _diagnostic(
                    relative,
                    "ROUTER_UNREADABLE",
                    f"cannot inspect common authority: {exc}",
                )
            )
    for path in sorted({candidate for candidate in files if candidate.is_file()}):
        relative_path = path.relative_to(root).as_posix()
        if path.is_symlink() or path.is_mount():
            continue
        try:
            path.read_text(encoding="utf-8")
        except UnicodeError:
            diagnostics.append(
                _diagnostic(
                    relative_path,
                    "ROUTER_AUTHORITY_ENCODING",
                    "current authority must be valid UTF-8",
                )
            )
            continue
        except OSError as exc:
            diagnostics.append(
                _diagnostic(
                    relative_path,
                    "ROUTER_AUTHORITY_UNREADABLE",
                    f"unable to inspect current authority: {exc}",
                )
            )


def validate_current_authority_files(
    root: Path = ROOT,
) -> tuple[RouterDiagnostic, ...]:
    """Return diagnostics for current authority file boundaries and readability."""

    diagnostics: list[RouterDiagnostic] = []
    _validate_current_authority_files(root, diagnostics)
    return tuple(diagnostics)


def validate_root_router_contracts(
    root: Path = ROOT,
) -> tuple[RouterDiagnostic, ...]:
    """Return fail-closed diagnostics for the stable root-router surfaces."""

    diagnostics: list[RouterDiagnostic] = []
    texts: dict[str, str] = {}
    for path, spec in ROUTER_SPECS.items():
        text = _read_text(root, path, diagnostics)
        if text is None:
            continue
        texts[path] = text
        registered = (
            _registered_sections(root, spec["profile"]) if "profile" in spec else None
        )
        _validate_router(path, text, spec, diagnostics, registered)

    _validate_unique_roles(root, diagnostics)
    diagnostics.extend(validate_current_authority_files(root))

    for path, marker in PROVIDER_DELTA_MARKERS.items():
        text = texts.get(path)
        if (
            text is not None
            and _without_inline_code(_semantic_projection(text)).count(marker) != 1
        ):
            diagnostics.append(
                _diagnostic(
                    path,
                    "ROUTER_PROVIDER_DELTA_BOUNDARY",
                    "missing exact provider-delta boundary",
                )
            )

    governance = root / "GOVERNANCE.md"
    if governance.exists() or governance.is_symlink():
        diagnostics.append(
            _diagnostic(
                "GOVERNANCE.md",
                "ROUTER_DUPLICATE_GOVERNANCE",
                "duplicate root governance surface must be absent",
            )
        )

    return tuple(diagnostics)


# A folder AGENTS.md serves agents; its sibling README.md serves people. It
# exists only where an assigned role works (ADR-0015) and links its owners
# instead of restating them.
FOLDER_ROUTER_ROUTES = (".agents/roles/", ".claude/", ".codex/")
FOLDER_ROUTER_MAX_LINES = 90
_HARD_STOPS_TARGET = re.compile(r"[^\s#]*\.agents/roles/[\w-]+\.md#hard-stops")
_FOLDER_ROUTER_SKIP = {".git", "node_modules", "graphify-out", ".venv"}
# A script path a router names, such as a Checks command (ADR-0021).
# ponytail: paths only; flags, profiles and module names stay unchecked.
_CHECK_SCRIPT = re.compile(r"(?<![\w./-])((?:scripts|tests)/[\w./-]+\.(?:py|sh))\b")


def folder_router_paths(root: Path) -> tuple[str, ...]:
    """Return every AGENTS.md below the root, as root-relative paths."""

    listed = _tracked_paths(root)
    if listed is not None:
        return tuple(
            sorted(
                path
                for path in listed
                if path.endswith("/AGENTS.md")
                and not (set(Path(path).parts) & _FOLDER_ROUTER_SKIP)
            )
        )
    found: list[str] = []
    for directory, names, files in os.walk(root):
        names[:] = sorted(
            name
            for name in names
            if name not in _FOLDER_ROUTER_SKIP
            and not os.path.islink(os.path.join(directory, name))
        )
        if "AGENTS.md" in files and Path(directory) != root:
            found.append((Path(directory) / "AGENTS.md").relative_to(root).as_posix())
    return tuple(found)


def _route_name(link: str) -> str:
    """Return the role or Skill a projection link names."""

    target = PurePosixPath(link)
    return target.parent.name if target.name == "SKILL.md" else target.stem


def _validate_route_owners(
    root: Path,
    path: str,
    text: str,
    links: set[str],
    diagnostics: list[RouterDiagnostic],
) -> None:
    """Every role, agent and Skill projection link names an Instruction Precedence source (ADR-0021)."""

    canonical = _links(path, _subsection_text(text, "Instruction Precedence"))
    owners = {
        prefix: {_route_name(link) for link in canonical if link.startswith(source)}
        for prefix, source in (
            (".agents/roles/", ".agents/roles/"),
            (".claude/agents/", ".agents/roles/"),
            (".codex/agents/", ".agents/roles/"),
            (".claude/skills/", ".agents/skills/"),
        )
    }
    for link in sorted(links):
        prefix = next((p for p in owners if link.startswith(p)), None)
        if (
            prefix is not None
            and (root / link).exists()
            and _route_name(link) not in owners[prefix]
        ):
            diagnostics.append(
                _diagnostic(
                    path,
                    "FOLDER_ROUTER_ROLE_MISMATCH",
                    f"`{link}` names no role or Skill linked under Instruction Precedence",
                )
            )


def validate_folder_routers(root: Path = ROOT) -> tuple[RouterDiagnostic, ...]:
    """Check each folder AGENTS.md against the folder-router contract."""

    diagnostics: list[RouterDiagnostic] = []
    paths = folder_router_paths(root)
    registered = _registered_sections(root, "governance:agents-folder")
    if registered is None:
        diagnostics.append(
            _diagnostic(
                ".",
                "FOLDER_ROUTER_REGISTRY_PROFILE",
                "Registry profile `governance:agents-folder` is not loadable",
            )
        )
        registered = ((), ())
    folder_sections, folder_form = registered
    folders = {str(Path(path).parent) for path in paths}
    for path in paths:
        # A subfolder, such as a Spec Package, inherits its parent's route.
        if any(str(parent) in folders for parent in Path(path).parent.parents):
            diagnostics.append(
                _diagnostic(
                    path,
                    "FOLDER_ROUTER_NESTED",
                    "a folder below another folder AGENTS.md inherits that route",
                )
            )
        text = _read_text(root, path, diagnostics)
        if text is None:
            continue
        if not (root / path).with_name("README.md").is_file():
            diagnostics.append(
                _diagnostic(path, "FOLDER_ROUTER_README", "needs a sibling README.md")
            )
        if _first_h1(text) != "AGENTS.md":
            diagnostics.append(
                _diagnostic(path, "FOLDER_ROUTER_H1", "H1 must be `AGENTS.md`")
            )
        if _headings(text, 2) != folder_sections:
            diagnostics.append(
                _diagnostic(
                    path,
                    "FOLDER_ROUTER_SECTIONS",
                    f"sections must be {folder_sections!r}",
                )
            )
        _validate_form_subsections(
            path, text, folder_form, "FOLDER_ROUTER_", diagnostics
        )
        if len(text.splitlines()) > FOLDER_ROUTER_MAX_LINES:
            diagnostics.append(
                _diagnostic(
                    path,
                    "FOLDER_ROUTER_LENGTH",
                    f"exceeds {FOLDER_ROUTER_MAX_LINES} lines",
                )
            )
        links = _links(path, text)
        for prefix in FOLDER_ROUTER_ROUTES:
            if not any(link.startswith(prefix) for link in links):
                diagnostics.append(
                    _diagnostic(
                        path, "FOLDER_ROUTER_ROUTES", f"needs a link into `{prefix}`"
                    )
                )
        if not any(
            _HARD_STOPS_TARGET.fullmatch(destination)
            for destination in section_destinations(
                _subsection_text(text, "Authority"), text
            )
        ):
            diagnostics.append(
                _diagnostic(
                    path,
                    "FOLDER_ROUTER_HARD_STOPS",
                    "`Authority` must link the owning role's `#hard-stops`",
                )
            )
        for link in sorted(links):
            if not (root / link).exists():
                diagnostics.append(
                    _diagnostic(
                        path, "FOLDER_ROUTER_LINK", f"`{link}` does not resolve"
                    )
                )
        for script in sorted(set(_CHECK_SCRIPT.findall(text))):
            if not (root / script).is_file():
                diagnostics.append(
                    _diagnostic(
                        path,
                        "FOLDER_ROUTER_CHECK_SCRIPT",
                        f"check script `{script}` does not exist",
                    )
                )
        _validate_route_owners(root, path, text, links, diagnostics)
    return tuple(diagnostics)


def validate_doc_governance() -> int:
    """Expose root-router semantics through the public runtime command."""

    diagnostics = validate_root_router_contracts() + validate_folder_routers()
    if diagnostics:
        print("Root-router contract validation failed:")
        for diagnostic in diagnostics:
            print(f"[{diagnostic.code}] {diagnostic.path}: {diagnostic.message}")
        return 1
    print("Root-router contract validation passed.")
    return 0
