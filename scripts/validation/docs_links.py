#!/usr/bin/env python3
"""Validate document link targets, path labels, and import routes."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import unquote_to_bytes
import json
import tomllib

import yaml
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from markdown_links import markdown_link_destinations  # noqa: E402
from policy_paths import current_path  # noqa: E402
from workspace_constants import WORKSPACE_PREFIX  # noqa: E402
from docs_scan import (  # noqa: E402
    ROOT,
    git_ignored_paths,
    iter_text_files,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

CANONICAL_STAGE_DIRS = [
    "01.requirements",
    "02.architecture/01.descriptions",
    "02.architecture/02.decisions",
    "03.specs",
    "05.operations/01.guides",
    "05.operations/02.policies",
    "05.operations/03.runbooks",
    "05.operations/04.incidents",
    "90.references",
]


PROJECT_CONTENT_DOC_ROOTS = (
    "docs/01.requirements/",
    "docs/02.architecture/",
    "docs/03.specs/",
    "docs/05.operations/",
    "docs/90.references/",
)


AT_IMPORT_SCAN_PATHS = [
    ROOT / "AGENTS.md",
    ROOT / "CLAUDE.md",
    ROOT / ".agents",
]


PATH_LABEL_SUFFIXES = (
    ".md",
    ".yaml",
    ".yml",
    ".graphql",
    ".proto",
    ".sh",
    ".py",
    ".toml",
    ".json",
)


def resolve_doc_link(source: Path, link: str) -> str | None:
    link = link.strip()
    if link.startswith("<") and link.endswith(">"):
        link = link[1:-1].strip()
    if (
        not link
        or link.startswith(("#", "//"))
        or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", link)
    ):
        return None
    encoded = link.split("#", 1)[0].split("?", 1)[0].strip()
    try:
        path_part = unquote_to_bytes(encoded).decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        raise ValueError("link path contains invalid percent-encoded UTF-8") from error
    if any(ord(character) < 0x20 or ord(character) == 0x7F for character in path_part):
        raise ValueError("link path contains a percent-encoded control character")
    if not path_part:
        return None
    resolved = (
        ROOT / path_part.lstrip("/")
        if path_part.startswith("/")
        else (source.parent / path_part)
    ).resolve()
    try:
        return resolved.relative_to(ROOT).as_posix()
    except ValueError:
        return None


def markdown_paths_for_path_label_validation() -> list[Path]:
    tracked_readmes = subprocess.run(
        ["git", "ls-files", "-z", "--", "README.md", "**/README.md"],
        cwd=ROOT,
        check=False,
        capture_output=True,
    ).stdout.decode("utf-8", errors="replace")
    paths = {ROOT / name for name in tracked_readmes.split("\0") if name}
    paths.update((ROOT / "docs").rglob("*.md"))
    paths.update((ROOT / ".agents").rglob("*.md"))
    return sorted(path for path in paths if path.exists())


def strip_code_fences(text: str) -> str:
    lines: list[str] = []
    fence_character: str | None = None
    fence_length = 0
    for line in text.splitlines():
        if fence_character is None:
            opening = re.match(r"^[ ]{0,3}(`{3,}|~{3,})", line)
            if opening is not None:
                marker = opening.group(1)
                fence_character = marker[0]
                fence_length = len(marker)
                lines.append("")
                continue
            lines.append(line)
            continue
        closing = re.match(
            rf"^[ ]{{0,3}}{re.escape(fence_character)}{{{fence_length},}}[ \t]*$",
            line,
        )
        if closing is not None:
            fence_character = None
            fence_length = 0
            lines.append("")
            continue
        lines.append("")
    return "\n".join(lines)


def is_relative_href(href: str) -> bool:
    if not href or href.startswith("#"):
        return False
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", href):
        return False
    return True


def link_label_looks_like_relative_path(label: str) -> bool:
    label = label.strip().strip("`")
    if any(marker in label for marker in ("<", ">", "*", "{", "}")):
        return False
    if label.startswith(("./", "../", "docs/")):
        return True
    return "/" in label and label.endswith(PATH_LABEL_SUFFIXES)


def normalized_markdown_link_target(value: str) -> str:
    value = value.strip().strip("`").split("#", 1)[0].rstrip("/")
    return value.removeprefix("./")


def validate_path_label_href_alignment() -> list[str]:
    """Validate only links whose visible label is itself a relative path."""
    errors: list[str] = []
    link_pattern = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    for path in markdown_paths_for_path_label_validation():
        text = strip_code_fences(path.read_text(encoding="utf-8", errors="ignore"))
        for line_number, line in enumerate(text.splitlines(), start=1):
            for match in link_pattern.finditer(line):
                label = match.group(1).strip()
                href = match.group(2).strip()
                if not is_relative_href(href):
                    continue
                if not link_label_looks_like_relative_path(label):
                    continue
                if any(marker in href for marker in ("<", ">", "*", "{", "}")):
                    continue
                if normalized_markdown_link_target(
                    label
                ) != normalized_markdown_link_target(href):
                    errors.append(
                        f"{path.relative_to(ROOT)}:{line_number}: visible path label "
                        f"`{label}` disagrees with href `{href}`"
                    )
    return errors


def validate_generated_doc_pseudo_links() -> list[str]:
    """Reject code-span pseudo-links in link-bearing sections, old and common-form."""
    errors: list[str] = []
    section_pattern = re.compile(
        r"^## (?P<section>Inputs|Related Documents|Traceability|Decisions)\n(?P<body>.*?)(?=^## |\Z)",
        re.M | re.S,
    )
    # COMMON-DOC-FORM-1 Spec, Plan and Task keep these links in an H3 or H4.
    form_pattern = re.compile(
        r"^#{3,4} (?P<section>Related Documents|Historical and Navigation|Normative and Evidence)\n(?P<body>.*?)(?=^#{2,4} |\Z)",
        re.M | re.S,
    )
    pseudo_link_pattern = re.compile(
        r"`(?P<path>(?:(?:\.\.?/)|docs/|[^`/\s]+/)[^`]*\.md(?:#[^`]*)?)`"
    )
    explicit_absence_markers = (
        "not yet created",
        "not present",
        "planned downstream artifact",
        "spec not yet created",
        "archive purged",
        "purged",
        "historical context",
    )
    for stage in CANONICAL_STAGE_DIRS:
        stage_dir = ROOT / "docs" / stage
        if not stage_dir.exists():
            continue
        for path in sorted(stage_dir.rglob("*.md")):
            if path.name == "README.md":
                continue
            rel = path.relative_to(ROOT).as_posix()
            text = strip_code_fences(path.read_text(encoding="utf-8", errors="ignore"))
            matches = [*section_pattern.finditer(text)]
            matches += [*form_pattern.finditer(text)]
            for section_match in matches:
                section_start_line = text[: section_match.start("body")].count("\n") + 1
                for offset, line in enumerate(
                    section_match.group("body").splitlines(), start=0
                ):
                    if line.lstrip().startswith(">") or not pseudo_link_pattern.search(
                        line
                    ):
                        continue
                    if any(
                        marker in line.lower() for marker in explicit_absence_markers
                    ):
                        continue
                    errors.append(
                        f"{rel}:{section_start_line + offset}: "
                        f"`{section_match.group('section')}` contains a code-span "
                        "pseudo-link; use a live Markdown link or an explicit absence note"
                    )
    return errors


def should_validate_hardcoded_doc_path(path_text: str) -> bool:
    if not path_text.startswith(("docs/", ".agents/")):
        return False
    if any(
        marker in path_text
        for marker in ("<", ">", "[", "]", "*", "~", "$", "{", "}", "YYYY", "0N", "...")
    ):
        return False
    if path_text.endswith("/**"):
        return False
    return True


def is_project_content_doc_path(path_text: str) -> bool:
    return path_text.startswith(PROJECT_CONTENT_DOC_ROOTS)


SKELETON_FILE_NAMES = frozenset({"README.md", "AGENTS.md", "CLAUDE.md"})
CANONICAL_STAGE_PATHS = frozenset(f"docs/{folder}" for folder in CANONICAL_STAGE_DIRS)


def is_release_template_skeleton() -> bool:
    roots = [
        ROOT / "docs/01.requirements",
        ROOT / "docs/02.architecture",
        ROOT / "docs/03.specs",
        ROOT / "docs/03.specs",
        ROOT / "docs/05.operations",
        ROOT / "docs/90.references",
    ]
    if not all(root.exists() for root in roots):
        return False
    for root in roots:
        for path in root.rglob("*"):
            # The skeleton keeps each stage README and its folder routers.
            if path.is_file() and path.name not in SKELETON_FILE_NAMES:
                return False
    return True


def validate_hardcoded_doc_paths() -> list[str]:
    errors: list[str] = []
    target_roots = [
        ROOT / "AGENTS.md",
        ROOT / "CLAUDE.md",
        ROOT / ".claude",
        ROOT / ".agents",
        ROOT / "docs/00.workspace",
    ]
    pattern = re.compile(r"`((?:docs/|\.agents/)[^`\s)]+)`")
    release_skeleton = is_release_template_skeleton()
    for root in target_roots:
        for path in iter_text_files(root):
            text = path.read_text(encoding="utf-8", errors="ignore")
            for match in pattern.finditer(text):
                candidate = match.group(1).rstrip(".,;:")
                if not should_validate_hardcoded_doc_path(candidate):
                    continue
                # Git keeps no empty folder, so a stage collection with no
                # document yet is absent from a fresh clone; naming it is right.
                if candidate.rstrip("/") in CANONICAL_STAGE_PATHS:
                    continue
                if (
                    release_skeleton
                    and path.relative_to(ROOT)
                    .as_posix()
                    .startswith((".agents/", "docs/00.workspace/"))
                    and is_project_content_doc_path(candidate)
                ):
                    continue
                # A frozen evaluation record keeps a moved policy's former path
                # (ADR-0028); every other source must name the current path.
                frozen = (
                    path.relative_to(ROOT).as_posix().startswith(".agents/evaluations/")
                )
                resolved = current_path(candidate, ROOT) if frozen else candidate
                if not (ROOT / resolved).exists():
                    errors.append(
                        f"{path.relative_to(ROOT)}: hardcoded doc path does not exist `{candidate}`"
                    )
    return errors


OPERATIONS_SPAN_TOKEN = re.compile(r"[^\s\"'`,;:()]+")


def operations_path_span_findings(root: Path = ROOT) -> list[str]:
    """DOC-07: a repository path in an operations procedure's code span exists.

    A token counts when its first segment is a top-level repository entry. Stage 98
    paths name Git-history bodies and fenced blocks hold examples, so both are skipped.
    """

    findings: list[str] = []
    listed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=False
    )
    tracked = [entry for entry in listed.stdout.decode().split("\0") if entry]
    # A tracked head is a repository path; untracked local entries are not. A tree
    # outside Git, such as a test fixture, falls back to its top-level entries.
    tops = (
        {entry.split("/", 1)[0] for entry in tracked}
        if listed.returncode == 0 and tracked
        else {entry.name for entry in root.iterdir()}
    ) - {WORKSPACE_PREFIX}
    for path in sorted((root / "docs/05.operations").rglob("*.md")):
        if path.name == "AGENTS.md":
            continue
        text = re.sub(
            r"(?ms)^ {0,3}(```|~~~).*?^ {0,3}\1", "", path.read_text(encoding="utf-8")
        )
        for span in re.findall(r"`([^`\n]+)`", text):
            for token in OPERATIONS_SPAN_TOKEN.findall(span):
                token = token.rstrip(".|")
                head = token.split("/", 1)[0]
                if (
                    head not in tops
                    or token == head
                    or any(mark in token for mark in "*<>{}$[]")
                    or token.startswith("docs/98.archive/")
                ):
                    continue
                if not (root / token.split("#", 1)[0]).exists():
                    findings.append(
                        f"{path.relative_to(root).as_posix()}: operations path "
                        f"`{token}` does not exist"
                    )
    return findings


def validate_at_imports() -> list[str]:
    """Validate root/provider @ imports that local agent runtimes expand."""
    errors: list[str] = []
    for root in AT_IMPORT_SCAN_PATHS:
        for path in iter_text_files(root):
            if path.suffix != ".md":
                continue
            rel = path.relative_to(ROOT).as_posix()
            for line_number, line in enumerate(
                path.read_text(encoding="utf-8", errors="ignore").splitlines(),
                start=1,
            ):
                stripped = line.strip()
                if not stripped.startswith("@"):
                    continue
                target = stripped[1:].strip().split()[0].rstrip(".,;:")
                if not target or "*" in target:
                    continue
                if target.startswith("/"):
                    errors.append(
                        f"{rel}:{line_number}: @ import must be repository-relative, not absolute `{target}`"
                    )
                    continue
                if target.startswith(("./", "../")):
                    resolved = (path.parent / target).resolve()
                else:
                    resolved = (ROOT / target).resolve()
                try:
                    resolved.relative_to(ROOT)
                except ValueError:
                    errors.append(
                        f"{rel}:{line_number}: @ import escapes repository root `{target}`"
                    )
                    continue
                if not resolved.exists():
                    errors.append(
                        f"{rel}:{line_number}: @ import target does not exist `{target}`"
                    )
    return errors


# --- Runtime document authority --------------------------------------------
# Navigation is permitted; individual numbered-stage documents cannot become
# runtime authority outside docs/. Plain prose/ID substitutions require review.
# The workspace policy plane `docs/00.workspace/` is current policy, not a
# stage document, so runtime surfaces may cite its policies (ADR-0028).
DOCS_STAGE_PATH = re.compile(r"^docs/(?!00\.workspace/)[0-9]{2}\.", re.I)
LINK_DIRECTION_SCAN_ROOTS: tuple[str, ...] = (
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "DESIGN.md",
    "README.md",
    ".agents",
    "docs/00.workspace",
    ".claude",
    ".codex",
    ".github",
    "scripts",
    "tests",
    "docs/99.templates/02.templates/92.runtime",
)
DIRECTION_SUFFIXES = frozenset({".md", ".yaml", ".yml", ".toml", ".json"})
RUNTIME_TEMPLATES = {
    (
        "claude",
        "role",
    ): "docs/99.templates/02.templates/92.runtime/claude-agent.template.md",
    (
        "codex",
        "role",
    ): "docs/99.templates/02.templates/92.runtime/codex-agent.template.toml",
    (
        "claude",
        "skill",
    ): "docs/99.templates/02.templates/92.runtime/claude-skill.template.md",
    (
        "codex",
        "skill",
    ): "docs/99.templates/02.templates/92.runtime/codex-skill.template.yaml",
}
MANIFEST_INPUTS = {
    ".agents/roles/role-projections.json": {
        (
            "$schema",
        ): "docs/99.templates/01.contracts/provider-role-projections.schema.json",
    },
    **{
        f".{provider}/role-projections.json": {
            (
                "$schema",
            ): f"docs/99.templates/01.contracts/{provider}-role-projections.schema.json",
            **{
                ("templates", kind): destination
                for (owner, kind), destination in RUNTIME_TEMPLATES.items()
                if owner == provider
            },
        }
        for provider in ("claude", "codex")
    },
}
SAME_REPO_BLOB = re.compile(
    r"^https?://(?:www\.)?github\.com/(?P<slug>[^/]+/[^/]+)"
    r"/(?:blob|tree|raw)/.+?/(?P<path>docs/[0-9]{2}\..+)$",
    re.I,
)
SAME_REPO_RAW = re.compile(
    r"^https?://raw\.githubusercontent\.com/(?P<slug>[^/]+/[^/]+)"
    r"/.+?/(?P<path>docs/[0-9]{2}\..+)$",
    re.I,
)
DEFAULT_REPOSITORY_SLUGS = frozenset({"buenhyden/project-template"})
STRUCTURED_TARGET = re.compile(
    r"https?://[^\s\"')]+|(?:(?:\.\.?[/\\])+|[/\\])?docs[/\\][^\s\"'<>`),]+",
    re.I,
)


def repository_slugs(root: Path) -> frozenset[str]:
    """Read repository identity without exposing a credential-bearing URL."""
    result = subprocess.run(
        ["git", "-C", str(root), "config", "--get", "remote.origin.url"],
        check=False,
        capture_output=True,
    )
    match = re.search(
        r"(?:[/:])([^/:]+/[^/]+?)(?:\.git)?/?$",
        result.stdout.decode("utf-8", errors="replace").strip(),
    )
    return DEFAULT_REPOSITORY_SLUGS | ({match.group(1).casefold()} if match else set())


def _stage_relative_target(
    source: Path, destination: str, *, root: Path, slugs: frozenset[str]
) -> str | None:
    """Normalize link spelling before checking the current authority boundary."""
    destination = destination.removeprefix("<").removesuffix(">")
    try:
        destination = unquote_to_bytes(destination).decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        raise ValueError("invalid percent-encoded UTF-8") from error
    if any(ord(c) < 32 or ord(c) == 127 for c in destination):
        raise ValueError("control character in document target")
    destination = destination.replace("\\", "/")
    root_relative = False
    for pattern in (SAME_REPO_BLOB, SAME_REPO_RAW):
        forge = pattern.match(destination)
        if forge:
            if forge.group("slug").casefold() not in slugs | {"<org>/<repo>"}:
                return None
            destination = forge.group("path")
            root_relative = True
            break
    else:
        if re.match(r"^[a-z][a-z0-9+.-]*:", destination, re.I):
            return None
    candidate = destination.split("#", 1)[0].split("?", 1)[0]
    if not candidate:
        return None
    resolved = (
        (root / candidate.lstrip("/"))
        if root_relative or candidate.startswith("/")
        else source.parent / candidate
    ).resolve()
    try:
        relative = resolved.relative_to(root.resolve()).as_posix()
    except ValueError:
        return None
    if not DOCS_STAGE_PATH.match(relative):
        return None
    # An existing folder is navigation, not an individual authority document.
    if (
        resolved.is_dir()
        or candidate.endswith("/")
        or resolved.name.casefold() == "readme.md"
    ):
        return None
    return relative


def _line_of(text: str, needle: str) -> int | None:
    return next(
        (n for n, line in enumerate(text.splitlines(), 1) if needle in line), None
    )


def _structured_strings(path: Path, text: str):
    """Yield scalar locations; cycle-safe for YAML aliases, with no code execution."""
    if path.suffix.lower() == ".md":
        if not text.startswith("---\n"):
            return
        parts = text.split("---", 2)
        if len(parts) != 3:
            raise ValueError("unterminated frontmatter")
        value = yaml.safe_load(parts[1])
    elif path.suffix.lower() == ".json":
        value = json.loads(text)
    elif path.suffix.lower() == ".toml":
        value = tomllib.loads(text)
    else:
        value = yaml.safe_load(text)
    pending = [((), value)]
    seen = set()
    while pending:
        keys, value = pending.pop()
        if isinstance(value, str):
            yield keys, value
        elif isinstance(value, (dict, list)) and id(value) not in seen:
            seen.add(id(value))
            items = value.items() if isinstance(value, dict) else enumerate(value)
            pending.extend((keys + (str(key),), item) for key, item in items)


def _machine_input_allowed(
    root: Path, relative: str, keys: tuple[str, ...], target: str
) -> bool:
    """Admit the renderer's exact manifest fields, never a sibling or prose link."""
    if MANIFEST_INPUTS.get(relative, {}).get(keys) != target:
        return False
    for name in ("scripts/harness/render-provider-projections.py", target):
        path = root / name
        if not path.is_file() or not path.resolve().is_relative_to(root):
            return False
    return True


def _structured_targets(text: str):
    # Normalize before extracting paths embedded in prose, as for whole links.
    try:
        normalized = unquote_to_bytes(text).decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        raise ValueError("invalid percent-encoded UTF-8") from error
    normalized = normalized.replace("\\", "/")
    for match in STRUCTURED_TARGET.finditer(normalized):
        destination = match.group().rstrip(".;:")
        if destination.casefold().startswith("docs/"):
            destination = "/" + destination
        # The common destination parser decodes once; preserve literal percent signs.
        yield destination.replace("%", "%25")


def _direction_destinations(path: Path, text: str, relative: str):
    for destination in markdown_link_destinations(text, include_code=True):
        yield (), destination
    # Template tokens are not valid TOML/YAML until the existing renderer runs.
    # Inspect their literal routes now; actual generated outputs are parsed too.
    if relative in RUNTIME_TEMPLATES.values():
        yield from (((), target) for target in _structured_targets(text))
        return
    for keys, value in _structured_strings(path, text):
        if relative == ".github/labeler.yml" and keys[-1:] == ("any-glob-to-any-file",):
            consumer = path.parents[0] / "workflows/labeler.yml"
            if (
                value == "docs/99.templates/**"
                and consumer.is_file()
                and consumer.resolve().is_relative_to(path.parents[1])
                and "uses: actions/labeler@" in consumer.read_text(encoding="utf-8")
            ):
                continue  # A changed-file classification glob reads no document authority.
        yield from ((keys, target) for target in _structured_targets(value))


def docs_stage_link_findings(
    *,
    root: Path | None = None,
    scan_roots: tuple[str, ...] = LINK_DIRECTION_SCAN_ROOTS,
) -> list[str]:
    """Report individual-document authority routes, including generated fields."""
    base = (root or ROOT).resolve()
    slugs = repository_slugs(base)
    ignored = git_ignored_paths() if root is None else frozenset()
    findings: set[str] = set()
    for entry in scan_roots:
        start = base / entry
        candidates = [start] if start.is_file() else sorted(start.rglob("*"))
        for path in candidates:
            if (
                path in ignored
                or path.suffix.lower() not in DIRECTION_SUFFIXES
                or not path.is_file()
            ):
                continue
            relative = path.relative_to(base).as_posix()
            if Path("tests/template_contract/fixtures") in Path(relative).parents:
                continue  # Contract fixtures are input samples, not runtime authority.
            if (
                relative.startswith("docs/")
                and not relative.startswith("docs/00.workspace/")
                and relative not in RUNTIME_TEMPLATES.values()
            ):
                continue
            try:
                if not path.resolve().is_relative_to(base):
                    raise ValueError("source escapes repository root")
                text = path.read_text(encoding="utf-8")
                for keys, destination in _direction_destinations(path, text, relative):
                    target = _stage_relative_target(
                        path, destination, root=base, slugs=slugs
                    )
                    if target is None or _machine_input_allowed(
                        base, relative, keys, target
                    ):
                        continue
                    line = _line_of(text, destination)
                    location = f"{relative}:{line}" if line else relative
                    findings.add(
                        f"{location}: individual Stage document `{target}` cannot be "
                        "runtime authority; use current policy or README navigation"
                    )
            except (OSError, UnicodeError, ValueError, yaml.YAMLError) as error:
                findings.add(
                    f"{relative}: document authority input cannot be inspected "
                    f"({type(error).__name__})"
                )
    return sorted(findings)
