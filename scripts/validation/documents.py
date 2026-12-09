#!/usr/bin/env python3
"""Registered document structure, identity, links, and lifecycle CLI."""

from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys


SCRIPT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPT_ROOT / "scripts/lib"))

from document_contracts import (  # noqa: E402
    Diagnostic,
    DocumentRegistry,
    _posix_glob_match,
    load_registry,
    load_registry_for_paths,
    load_registry_structure,
    validate_issued_identity_history,
    validate_template_asset,
)
import document_lifecycle  # noqa: E402
from document_scope import (
    current_scope,
    is_link_source,
    is_archive_payload as _is_archive_payload,
    read_text,
    registry_for_scope,
    _tracked_paths,
    parse_registered_frontmatter as _parse_registered_frontmatter,
)  # noqa: E402
from lifecycle_types import LifecycleDocument, TaskCancellationObservation  # noqa: E402
from markdown_links import local_markdown_link_paths, local_markdown_link_occurrences  # noqa: E402
from policy_paths import relocated_link_target  # noqa: E402
from markdown_links import anchor_present as _anchor_present  # noqa: E402
from registry_loading import resolve_profile  # noqa: E402
from document_validation import read_diagnostic as _read_diagnostic  # noqa: E402
from document_invocation import validated_document_and_parse  # noqa: E402
from task_effective import effective_task  # noqa: E402
from task_status_sync import run_sync_status  # noqa: E402
from spec_plan_authority import (  # noqa: E402
    select_contract_generation,
    ContractSelectionError,
)
from execution_cli import run_execution  # noqa: E402
from document_projection import (
    lifecycle_text as _lifecycle_text,
    lifecycle_relation as _lifecycle_relation,
    lifecycle_date as _lifecycle_date,
)  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


DEFAULT_REGISTRY = "docs/99.templates/registry.json"
CLI_AUTHORITY = "document-contract-validator"
GOVERNANCE_CONSUMER_STAGE00_ROOT = ".agents"
SDLC_CONSUMER_STAGE_CONSUMER_ROOTS = frozenset(
    {
        "docs/01.requirements",
        "docs/02.architecture",
        "docs/03.specs",
        "docs/05.operations",
    }
)
SDLC_CONSUMER_EMPTY_STAGE_ROOTS = frozenset()


class CliUsageError(ValueError):
    """Raised for deterministic CLI parsing and selector failures."""


class DocumentArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise CliUsageError(message)


def _parser() -> DocumentArgumentParser:
    parser = DocumentArgumentParser(
        description="Validate the document contract registry, templates, or outputs."
    )
    parser.add_argument("--root", default=str(SCRIPT_ROOT))
    parser.add_argument("--registry", default=DEFAULT_REGISTRY)
    parser.add_argument(
        "--mode",
        required=True,
        choices=("registry", "templates", "paths", "all"),
    )
    parser.add_argument("--path", action="append", default=[])
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def _safe_selector(root: Path, selector: str) -> tuple[Path | None, str | None]:
    if not selector or "\\" in selector or selector.startswith("/") or "//" in selector:
        return None, "selector must be a normalized repository-relative POSIX path"
    relative = PurePosixPath(selector)
    if selector != "." and (
        relative.as_posix() != selector
        or any(part in {"", ".", ".."} for part in relative.parts)
    ):
        return None, "selector must not contain traversal or redundant segments"

    candidate = root
    if selector != ".":
        for part in relative.parts:
            candidate /= part
            if candidate.is_symlink():
                return None, "selector must not contain a symlink component"
    try:
        candidate.resolve(strict=False).relative_to(root.resolve())
    except ValueError:
        return None, "selector escapes the repository root"
    if not candidate.exists():
        return None, "selector does not exist"
    return candidate, None


def _matches_governed_path(registry: DocumentRegistry, path: str) -> bool:
    return any(
        _posix_glob_match(target, path)
        for profile in registry.profiles
        for target in profile.targets
    )


def _walk_files(root: Path, directory: Path) -> list[str]:
    paths: list[str] = []
    for current, directory_names, file_names in os.walk(
        directory, topdown=True, followlinks=False
    ):
        current_path = Path(current)
        directory_names[:] = sorted(
            name
            for name in directory_names
            if name != ".git" and not (current_path / name).is_symlink()
        )
        for name in sorted(file_names):
            candidate = current_path / name
            if candidate.is_symlink() or not candidate.is_file():
                continue
            paths.append(candidate.relative_to(root).as_posix())
    return paths


def _expand_template_selectors(
    parser: argparse.ArgumentParser,
    root: Path,
    registry: DocumentRegistry,
    selectors: list[str],
) -> list[str]:
    registered = sorted({profile.template for profile in registry.profiles})
    if not selectors:
        return registered
    selected: set[str] = set()
    for selector in selectors:
        candidate, error = _safe_selector(root, selector)
        if error or candidate is None:
            parser.error(f"unsafe --path {selector!r}: {error}")
        relative = candidate.relative_to(root).as_posix()
        if candidate.is_file():
            if relative not in registered:
                parser.error(f"template --path is not registered: {selector}")
            selected.add(relative)
            continue
        prefix = "" if relative == "." else relative + "/"
        matches = [path for path in registered if path.startswith(prefix)]
        if not matches:
            parser.error(f"template directory selects no registered assets: {selector}")
        selected.update(matches)
    return sorted(selected)


def _expand_path_selectors(
    parser: argparse.ArgumentParser,
    root: Path,
    registry: DocumentRegistry,
    selectors: list[str],
) -> list[str]:
    selected: set[str] = set()
    for selector in selectors:
        candidate, error = _safe_selector(root, selector)
        if error or candidate is None:
            parser.error(f"unsafe --path {selector!r}: {error}")
        relative = candidate.relative_to(root).as_posix()
        if candidate.is_file():
            if not _matches_governed_path(registry, relative):
                parser.error(
                    f"paths --path is not a registered generated target: {selector}"
                )
            selected.add(relative)
            continue
        matches = [
            path
            for path in _walk_files(root, candidate)
            if _matches_governed_path(registry, path)
        ]
        if not matches and relative not in SDLC_CONSUMER_EMPTY_STAGE_ROOTS:
            parser.error(
                f"paths directory selects no registered generated targets: {selector}"
            )
        selected.update(matches)
    return sorted(selected)


def _discover_governed_paths(root: Path, registry: DocumentRegistry) -> list[str]:
    scope = current_scope(root)
    listed = scope.sources if scope else _tracked_paths(root)
    return sorted(
        path
        for path in (listed if listed is not None else _walk_files(root, root))
        if (root / path).is_file() and not (root / path).is_symlink()
        if _matches_governed_path(registry, path)
    )


def _diagnostic_payload(diagnostic: Diagnostic) -> dict[str, object | None]:
    return {
        "code": diagnostic.code,
        "path": diagnostic.path,
        "resolved_profile": diagnostic.profile,
        "actual": diagnostic.actual,
        "expected": diagnostic.expected,
        "authority": diagnostic.contract,
        "template": diagnostic.template,
        "fixability": diagnostic.fixable,
        "message": diagnostic.message,
    }


def _emit(
    output_format: str,
    *,
    mode: str,
    validated: int,
    diagnostics: list[Diagnostic],
) -> None:
    diagnostics = sorted(
        diagnostics,
        key=lambda item: (item.path, item.code, item.profile or "", item.message),
    )
    payload = {
        "mode": mode,
        "validated": validated,
        "diagnostics": [_diagnostic_payload(item) for item in diagnostics],
    }
    if output_format == "json":
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2))
        return
    print(f"mode={mode} validated={validated} diagnostics={len(diagnostics)}")
    for diagnostic in payload["diagnostics"]:
        fields = " ".join(
            # A diagnostic's `actual` can carry a registry control object, which
            # is not JSON-serializable. Reporting a failure must not itself fail:
            # fall back to its repr rather than raising over the report.
            f"{name}={json.dumps(value, ensure_ascii=False, sort_keys=True, default=repr)}"
            for name, value in diagnostic.items()
        )
        print(fields)


def _json_requested(arguments: list[str]) -> bool:
    if "--format=json" in arguments:
        return True
    return any(
        arguments[index] == "--format" and arguments[index + 1] == "json"
        for index in range(len(arguments) - 1)
    )


def _usage_diagnostic(message: str) -> Diagnostic:
    return Diagnostic(
        code="CLI_USAGE_ERROR",
        path="<cli>",
        profile=None,
        actual=message,
        expected="valid document-contract validator arguments",
        contract=CLI_AUTHORITY,
        template=None,
        fixable=False,
        message="Document-contract validator arguments are invalid.",
    )


def _execute(
    parser: DocumentArgumentParser,
    arguments: argparse.Namespace,
) -> int:
    root = Path(arguments.root).absolute()
    if root.is_symlink() or not root.is_dir():
        parser.error("--root must be an existing non-symlink directory")
    if Path(arguments.registry).is_absolute():
        parser.error("--registry must be repository-relative")
    registry_selector, registry_error = _safe_selector(root, arguments.registry)
    if registry_error or registry_selector is None or not registry_selector.is_file():
        parser.error(f"invalid --registry: {registry_error or 'not a regular file'}")

    if arguments.mode in {"registry", "all"} and arguments.path:
        parser.error(f"--path is not accepted with --mode {arguments.mode}")
    if arguments.mode == "paths" and not arguments.path:
        parser.error("--mode paths requires at least one --path")

    if arguments.mode == "paths":
        registry, diagnostics = load_registry_structure(registry_selector)
    else:
        registry, diagnostics = (
            registry_for_scope(root)
            if current_scope(root) and registry_selector == root / DEFAULT_REGISTRY
            else load_registry(registry_selector, repo_root=root)
        )
    if registry is None:
        _emit(
            arguments.format,
            mode=arguments.mode,
            validated=1,
            diagnostics=diagnostics,
        )
        return 1

    if arguments.mode == "registry":
        _emit(arguments.format, mode=arguments.mode, validated=1, diagnostics=[])
        return 0

    selected_templates: list[str] = []
    selected_documents: list[str] = []
    if arguments.mode == "templates":
        selected_templates = _expand_template_selectors(
            parser, root, registry, arguments.path
        )
    elif arguments.mode == "paths":
        selected_documents = _expand_path_selectors(
            parser, root, registry, arguments.path
        )
        registry, diagnostics = load_registry_for_paths(
            registry_selector,
            repo_root=root,
            paths=selected_documents,
        )
        if registry is None:
            _emit(
                arguments.format,
                mode=arguments.mode,
                validated=len(selected_documents),
                diagnostics=diagnostics,
            )
            return 1
    else:
        selected_templates = _expand_template_selectors(parser, root, registry, [])
        selected_documents = _discover_governed_paths(root, registry)
        scope = current_scope(root)
        if scope is not None and scope.paths is not None:
            selected_templates = []
            selected_documents = [p for p in selected_documents if scope.includes(p)]

    all_diagnostics: list[Diagnostic] = []
    parsed_documents = []
    for path in selected_templates:
        try:
            text = read_text(root, path)
        except (OSError, UnicodeError) as error:
            all_diagnostics.append(_read_diagnostic(path, registry, error))
            continue
        all_diagnostics.extend(validate_template_asset(registry, path=path, text=text))
    for path in selected_documents:
        try:
            text = read_text(root, path)
        except (OSError, UnicodeError) as error:
            all_diagnostics.append(_read_diagnostic(path, registry, error))
            continue
        if _is_archive_payload(path):
            # Frontmatter still feeds identity reuse; the body is not checked.
            parsed, _ = _parse_registered_frontmatter(registry, path, text)
            if parsed is not None:
                parsed_documents.append(parsed)
            continue
        findings, parsed = validated_document_and_parse(
            registry,
            path=path,
            text=text,
            root=root,
            parse_current=_parse_registered_frontmatter,
        )
        all_diagnostics.extend(findings)
        if parsed is not None:
            parsed_documents.append(parsed)

    if arguments.mode == "all":
        scope = current_scope(root)
        if scope is not None and scope.paths is not None:
            parsed_documents = [
                parsed
                for path in _discover_governed_paths(root, registry)
                if (
                    parsed := _parse_registered_frontmatter(
                        registry, path, scope.text(path)
                    )[0]
                )
                is not None
            ]
        all_diagnostics.extend(
            validate_issued_identity_history(
                registry,
                tuple(parsed_documents),
                root=root,
            )
        )

    validated = len(selected_templates) + len(selected_documents)
    _emit(
        arguments.format,
        mode=arguments.mode,
        validated=validated,
        diagnostics=all_diagnostics,
    )
    return 1 if all_diagnostics else 0


CROSS_LINK_SOURCE_ROOTS = (".agents", ".claude", ".codex", "docs")
CROSS_LINK_ROUTER_FILES = ("scripts/AGENTS.md", "tests/AGENTS.md")


def _link_repository_root() -> Path:
    """Resolve the tree to validate the same way every entrypoint resolves it."""

    override = os.environ.get("PROJECT_TEMPLATE_ROOT")
    if override:
        return Path(os.path.realpath(override))
    return Path(os.path.realpath(SCRIPT_ROOT))


def _link_sources(root: Path, registry: DocumentRegistry) -> list[Path]:
    """Enumerate confined Markdown authorities, excluding historical outbound links."""

    def fail(error: OSError) -> None:
        raise error

    scope = current_scope(root)
    if scope is not None:
        return [
            root / p
            for p in sorted(scope.sources)
            if is_link_source(p) and scope.includes(p) and not _is_archive_payload(p)
        ]
    sources: list[Path] = []

    def safe_source(candidate: Path) -> None:
        """Reject source links and nonregular entries before reading bytes."""
        current = root
        for segment in candidate.relative_to(root).parts:
            current /= segment
            mode = current.lstat().st_mode
            if stat.S_ISLNK(mode) or current.is_mount():
                raise OSError("Common link source must remain inside repository")
        if not stat.S_ISREG(candidate.lstat().st_mode):
            raise OSError("Common link source must be a regular file")

    for entry in sorted(root.iterdir()):
        if entry.suffix == ".md":
            safe_source(entry)
            sources.append(entry)
    for name in CROSS_LINK_SOURCE_ROOTS:
        top = root / name
        if name == ".agents":
            try:
                top.lstat()
            except FileNotFoundError:
                continue
            pending = [top]
            while pending:
                candidate = pending.pop()
                mode = candidate.lstat().st_mode
                if stat.S_ISLNK(mode) or candidate.is_mount():
                    raise OSError(
                        "Common link sources must not traverse links or mounts"
                    )
                if stat.S_ISDIR(mode):
                    pending.extend(sorted(candidate.iterdir(), reverse=True))
                elif stat.S_ISREG(mode) and candidate != top:
                    if candidate.suffix == ".md":
                        safe_source(candidate)
                        sources.append(candidate)
                else:
                    raise OSError(
                        "Common link sources require regular files and directories"
                    )
            continue
        if top.is_symlink() or (top.exists() and top.is_mount()):
            raise OSError("Common link source root is unsafe")
        if not top.is_dir():
            continue
        for current, directories, files in os.walk(top, onerror=fail):
            for directory in directories:
                child = Path(current) / directory
                if child.is_symlink() or child.is_mount():
                    raise OSError("Common link source directory is unsafe")
            for file_name in sorted(files):
                if not file_name.endswith(".md"):
                    continue
                candidate = Path(current) / file_name
                safe_source(candidate)
                relative = candidate.relative_to(root).as_posix()
                if _is_archive_payload(relative):
                    continue
                sources.append(candidate)
    # Folder routers outside source roots carry routes; their fixtures are excluded.
    for relative in CROSS_LINK_ROUTER_FILES:
        candidate = root / relative
        if candidate.is_file():
            safe_source(candidate)
            sources.append(candidate)
    return sources


def _validate_cross_links(root: Path | None = None) -> int:
    root = _link_repository_root() if root is None else root
    print("=== Cross-Link Validation ===")
    registry_path = root / DEFAULT_REGISTRY
    try:
        current = root
        parts = Path(DEFAULT_REGISTRY).parts
        for index, segment in enumerate(parts):
            current /= segment
            mode = current.lstat().st_mode
            if stat.S_ISLNK(mode) or current.is_mount():
                raise OSError("Registry path traverses a link or mount")
            expected = stat.S_ISREG if index == len(parts) - 1 else stat.S_ISDIR
            if not expected(mode):
                raise OSError("Registry path has an unsafe file type")
    except OSError:
        print("  ERROR: REGISTRY_SOURCE: Repository Registry path is unsafe")
        return 1
    registry, diagnostics = (
        registry_for_scope(root)
        if current_scope(root)
        else load_registry(registry_path, repo_root=root)
    )
    if registry is None:
        for item in diagnostics:
            print(f"  ERROR: {item.code}: {item.path}")
        return 1
    try:
        sources = _link_sources(root, registry)
    except OSError:
        print("  ERROR: SOURCE: Markdown source enumeration failed")
        return 1
    broken = 0
    template_tokens: dict[str, set[str]] = {}
    for profile in registry.profiles:
        if profile.template is not None:
            template_tokens.setdefault(profile.template, set()).update(
                profile.placeholders["tokens"]
            )
    root_text = str(root)
    tracked = _tracked_paths(root)
    for source in sources:
        relative = source.relative_to(root).as_posix()
        try:
            source_text = read_text(root, relative)
            links = local_markdown_link_occurrences(source_text)
        except (OSError, UnicodeError, ValueError):
            print(f"  ERROR: PARSER: {relative}")
            print("         -> Markdown link extraction failed")
            broken += 1
            continue
        for offset, link, fragment in links:
            if not link and not fragment:
                continue
            if not link:
                target = str(source)
            elif link.startswith("/"):
                target = root_text + link
            else:
                target = f"{source.parent}/{link}"
            canonical = os.path.realpath(target)
            if canonical != root_text and not canonical.startswith(root_text + os.sep):
                print(f"  ERROR: ESCAPE: {relative}")
                print(f"         -> {link} (escapes repository)")
                broken += 1
                continue
            if any(token in link for token in template_tokens.get(relative, ())):
                # Copy tokens name future targets; literal links still resolve here.
                continue
            if _is_archive_payload(Path(canonical).relative_to(root).as_posix()):
                # Stage 98 bodies live in Git history; such a link is a reference.
                continue
            canonical = relocated_link_target(root, relative, canonical)
            if not os.path.exists(canonical):
                print(f"  ERROR: BROKEN: {relative}")
                print(f"         -> {link}")
                broken += 1
                continue
            target_path = Path(canonical).relative_to(root).as_posix()
            if tracked is not None and not (
                target_path in tracked
                or target_path == "."
                or any(path.startswith(target_path + "/") for path in tracked)
            ):
                # DOC-07: an ignored or case-mismatched target is valid only on
                # this machine and is never published.
                print(f"  ERROR: UNTRACKED: {relative}")
                print(
                    f"         -> {link} (not a tracked path; private or case-mismatched)"
                )
                broken += 1
                continue
            if (
                fragment
                and Path(canonical).is_file()
                and Path(canonical).suffix == ".md"
            ):
                try:
                    target_text = read_text(root, target_path)
                except (OSError, UnicodeError):
                    target_text = ""
                if not _anchor_present(target_text, fragment):
                    print(f"  ERROR: ANCHOR: {relative}")
                    print(f"         -> {link}#{fragment}")
                    broken += 1
    print("")
    if broken:
        print(f"ERROR: {broken} broken link(s) found.")
        return 1
    print("All internal links are valid.")
    return 0


LIFECYCLE_RELATIONSHIP_KEYS = ("supersedes", "superseded_by")


def lifecycle_snapshot(
    root: Path, registry: DocumentRegistry
) -> tuple[LifecycleDocument, ...]:
    """Read lifecycle-bearing working-tree documents into one snapshot."""

    documents: list[LifecycleDocument] = []
    for relative_path in _discover_governed_paths(root, registry):
        try:
            text = read_text(root, relative_path)
        except (OSError, UnicodeError):
            continue
        parsed, _ = _parse_registered_frontmatter(registry, relative_path, text)
        if parsed is None:
            continue
        fields = parsed.fields
        profile, _ = resolve_profile(registry, path=relative_path, fields=fields)
        if profile is None:
            continue
        cancellation = None
        scope = current_scope(root)
        if (
            profile.id == "sdlc:task"
            and not _is_archive_payload(relative_path)
            and (
                scope is None or scope.includes(relative_path) or "status" not in fields
            )
        ):
            generation = select_contract_generation(root, root / relative_path)
            task = effective_task(
                text,
                generation=generation,
                root=root,
                path=root / relative_path,
                task_targets=profile.targets,
            )
            status = task.state
            cancellation = TaskCancellationObservation(
                text, any(state == "cancelled" for _, state in task.item_states)
            )
        else:
            status = _lifecycle_text(fields.get("status"))
        if status is None:
            continue
        updated = _lifecycle_date(fields.get("updated"))
        if updated is None:
            continue
        owner = _lifecycle_text(fields.get("owner"))
        identity_keys = profile.stable_identity.keys
        stable_identity = (
            _lifecycle_text(fields.get(identity_keys[0])) if identity_keys else None
        )
        documents.append(
            LifecycleDocument(
                path=relative_path,
                profile_id=profile.id,
                status=status,
                owner=owner or "",
                last_updated=updated,
                related_paths=tuple(local_markdown_link_paths(text)),
                h2_sections=(),
                stable_identity=stable_identity,
                relationship_values=tuple(
                    (key, value)
                    for key in LIFECYCLE_RELATIONSHIP_KEYS
                    if (value := _lifecycle_relation(fields.get(key))) is not None
                ),
                component=_lifecycle_text(fields.get("component")),
                conditional_values=tuple(
                    (key, _lifecycle_text(value) or "")
                    for key, value in fields.items()
                    if key in sum(profile.required_keys_by_status.values(), ())
                ),
                body=text.split("---", 2)[-1],
                task_cancellation=cancellation,
            )
        )
    return tuple(documents)


def _validate_lifecycle(root: Path | None = None) -> int:
    """Run the Registry lifecycle controls against the working tree."""

    root = (
        root
        if root is not None
        else Path(os.environ.get("PROJECT_TEMPLATE_ROOT", SCRIPT_ROOT)).resolve()
    )
    registry, diagnostics = registry_for_scope(root)
    print("=== Lifecycle Corpus Validation ===")
    if registry is None:
        for item in diagnostics:
            print(f"  ERROR: {item.code}: {item.path}")
        return 1
    try:
        snapshot = lifecycle_snapshot(root, registry)
    except ContractSelectionError as error:
        print(f"  ERROR: {error}")
        return 1
    if not snapshot:
        print("  ERROR: the reader found no lifecycle-bearing document")
        return 1
    findings = document_lifecycle.validate_lifecycle_snapshot(
        registry,
        snapshot,
        as_of=date.today(),
        root=root,
        paths=(current_scope(root).paths if current_scope(root) else None),
    )
    for item in sorted(findings, key=lambda entry: (entry.path, entry.code)):
        print(f"  ERROR: {item.code}: {item.path}: {item.message}")
    print(f"documents={len(snapshot)} diagnostics={len(findings)}")
    return 1 if findings else 0


def main(argv: list[str] | None = None) -> int:
    return _main(argv)


def _main(argv: list[str] | None = None) -> int:
    raw_arguments = list(sys.argv[1:] if argv is None else argv)
    command = raw_arguments[0] if raw_arguments else ""
    if command == "cross-links":
        return _validate_cross_links()
    if command == "lifecycle":
        return _validate_lifecycle()
    if command == "sync-status":
        return run_sync_status(
            raw_arguments[1:], script_root=SCRIPT_ROOT, registry_path=DEFAULT_REGISTRY
        )
    if command == "execution":
        return run_execution(
            raw_arguments[1:],
            script_root=SCRIPT_ROOT,
            safe_selector=_safe_selector,
            parser_type=DocumentArgumentParser,
        )
    if command != "contracts":
        sys.stderr.write(
            "usage: documents.py {contracts,cross-links,lifecycle,sync-status,execution} [options]\n"
        )
        return 2
    raw_arguments = raw_arguments[1:]
    parser = _parser()
    try:
        arguments = parser.parse_args(raw_arguments)
        return _execute(parser, arguments)
    except CliUsageError as error:
        if _json_requested(raw_arguments):
            _emit(
                "json",
                mode="usage",
                validated=0,
                diagnostics=[_usage_diagnostic(str(error))],
            )
            return 2
        parser.print_usage(sys.stderr)
        parser._print_message(f"{parser.prog}: error: {error}\n", sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
