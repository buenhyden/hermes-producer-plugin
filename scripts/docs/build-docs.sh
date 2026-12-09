#!/usr/bin/env bash
# SOURCE_TREES: scripts tests
# Build or serve registered documentation through an isolated MkDocs source tree.
set -euo pipefail

REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
COMMAND="${1:-build}"
case "$COMMAND" in
  build|serve) ;;
  *) echo "Usage: $0 {build|serve}" >&2; exit 1 ;;
esac
cd -- "$REPO_ROOT"
if [[ ! -f mkdocs.yml && ! -f mkdocs.yaml ]]; then
  echo "N/A: Docs site not configured; repository Markdown remains available."
  exit 0
fi
if ! command -v mkdocs > /dev/null 2>&1; then
  echo "NOT_RUN: Docs site configured, but mkdocs is not installed."
  exit 2
fi
if ! command -v python3 > /dev/null 2>&1; then
  echo "NOT_RUN: Docs source preparation requires python3."
  exit 2
fi

python3 - "$REPO_ROOT" "$COMMAND" <<'PY'
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

root = Path(sys.argv[1])
command = sys.argv[2]
sys.path.insert(0, str(root))
from scripts.lib.document_contracts import load_registry_structure, validate_document, validate_template_asset
from scripts.lib.document_path_binding import _posix_glob_match


def regular(path):
    current = root
    for part in path.relative_to(root).parts:
        if part == "..":
            raise ValueError("Documentation paths must stay inside the repository")
        current /= part
        if current.is_symlink() or current.is_mount():
            raise ValueError(f"Documentation path crosses a symlink or mount: {current.relative_to(root)}")
    if path.exists() and not (path.is_file() or path.is_dir()):
        raise ValueError(f"Documentation path is not a regular file or directory: {path.relative_to(root)}")
    return path


def build():
    config_path = regular(root / ("mkdocs.yml" if (root / "mkdocs.yml").is_file() else "mkdocs.yaml"))
    config = yaml.safe_load(config_path.read_text())
    if not isinstance(config, dict):
        raise ValueError("MkDocs configuration must be a mapping")
    extra = config.get("extra", {})
    root_layout = isinstance(extra, dict) and extra.get("project_template_root_sources") is True
    if "docs_dir" in config or not root_layout:
        source = Path(config.get("docs_dir", "docs"))
        source = regular(source if source.is_absolute() else root / source)
        for directory, names, files in os.walk(source, followlinks=False):
            for name in names + files:
                regular(Path(directory) / name)
        output = Path(config.get("site_dir", "site"))
        regular(output if output.is_absolute() else root / output)
        print("Using configured MkDocs source layout.", flush=True)
        return subprocess.run(["mkdocs", command, "--config-file", str(config_path)], cwd=root).returncode

    registry_path = regular(root / "docs/99.templates/registry.json")
    registry, diagnostics = load_registry_structure(registry_path)
    if registry is None or diagnostics:
        raise ValueError("Documentation Registry cannot be loaded")
    forms = {profile.template for profile in registry.profiles if profile.template}
    native_documents = {
        "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "DESIGN.md",
        ".claude/README.md", ".codex/README.md",
        ".github/PULL_REQUEST_TEMPLATE.md", ".github/SECURITY.md",
    }
    # The Archive root is read from the Registry rather than listed here, so
    # selection keeps depending on Registry classification alone.
    archive_catalog = next(
        (target for profile in registry.profiles if profile.id == "archive:readme-catalog" for target in profile.targets),
        "",
    )
    archive_prefix = archive_catalog.rsplit("/", 1)[0] + "/" if "/" in archive_catalog else ""
    tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=root).split(b"\0"))
    paths = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=root)
    selected = []
    for raw in sorted(set(paths.split(b"\0")) - {b""}):
        relative = os.fsdecode(raw)
        document_candidate = relative.endswith(".md") or relative.startswith(("docs/", ".agents/"))
        matches = [profile for profile in registry.profiles if document_candidate and any(_posix_glob_match(pattern, relative) for pattern in profile.targets)]
        # A retained Archive body is not current documentation. Only the
        # archive:* profiles target the catalog and the route dispositions, so a
        # document under the Archive matched by any other profile is a frozen
        # body and is not a site source.
        if (
            archive_prefix
            and matches
            and relative.startswith(archive_prefix)
            and not any(profile.id.startswith("archive:") for profile in matches)
        ):
            continue
        machine = relative in {"docs/99.templates/registry.json", ".agents/roles/role-projections.json", ".agents/governance/example-admissions.json", ".claude/role-projections.json", ".codex/role-projections.json"} or (raw in tracked and relative.startswith("docs/99.templates/01.contracts/") and relative.endswith(".json"))
        native_asset = raw in tracked and (
            relative in {".github/CODEOWNERS", ".github/zizmor.yml", ".claude/settings.json"}
            or (Path(relative).parent == Path(".github/workflows") and Path(relative).suffix in {".yml", ".yaml"})
        )
        if not (matches or relative in forms or machine or native_asset or (raw in tracked and relative in native_documents)):
            continue
        source = regular(root / relative)
        if not source.is_file():
            continue
        text = source.read_text(encoding="utf-8")
        if relative in forms:
            errors = validate_template_asset(registry, path=relative, text=text)
        elif matches:
            errors = validate_document(registry, path=relative, text=text, root=root)
        elif machine:
            json.loads(text)
            errors = []
        else:
            errors = []
        if errors:
            raise ValueError(f"Documentation contract failed: {relative}: {errors[0].code}")
        selected.append(relative)

    def nav_paths(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, list):
            for item in value:
                yield from nav_paths(item)
        elif isinstance(value, dict):
            for item in value.values():
                yield from nav_paths(item)

    missing = [path for path in nav_paths(config.get("nav", [])) if "://" not in path and path not in selected]
    if missing:
        raise ValueError(f"MkDocs navigation is outside selected document sources: {missing}")

    # DOC-07: a published page's link must resolve on the site. A tracked file
    # it links is copied as an asset; a linked directory without a README gets
    # a generated index of its tracked members; an ignored target, valid only
    # on this machine, fails the build. Stage 98 bodies are Git-history
    # references, a missing target is the cross-link check's BROKEN finding,
    # and an untracked unignored file exists only before its commit.
    published = set(selected)
    assets = []
    generated_indexes = {}
    unpublished = []
    tracked_text = {os.fsdecode(raw) for raw in tracked if raw}
    visible = {os.fsdecode(raw) for raw in paths.split(b"\0") if raw}
    for relative in [path for path in selected if path.endswith(".md")]:
        page = (root / relative).read_text(encoding="utf-8")
        page = re.sub(r"(?ms)^ {0,3}(```|~~~).*?^ {0,3}\1[^\n]*$", "", page)
        for link in re.findall(r"\]\(([^)\s#]+)(?:#[^)\s]*)?\)", page):
            if "://" in link or link.startswith(("mailto:", "/")):
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(relative), link))
            if (
                target.startswith("..")
                or not (root / target).exists()
                or (archive_prefix and (target + "/").startswith(archive_prefix) and target + "/" != archive_prefix)
            ):
                continue
            if (root / target).is_dir():
                prefix = "" if target == "." else target + "/"
                if prefix + "README.md" in published or prefix + "index.md" in published:
                    continue
                members = sorted(path for path in tracked_text if path.startswith(prefix))
                if members:
                    generated_indexes[prefix] = members
                elif not any(path.startswith(prefix) for path in visible):
                    unpublished.append(f"{relative} -> {link}")
            elif target in published:
                continue
            elif target in tracked_text:
                assets.append(target)
                published.add(target)
            elif target not in visible:
                unpublished.append(f"{relative} -> {link}")
    if unpublished:
        raise ValueError("Documentation link not published: " + "; ".join(sorted(set(unpublished))))
    for prefix, members in generated_indexes.items():
        for member in members:
            if member not in published:
                assets.append(member)
                published.add(member)
    output = Path(config.get("site_dir", "site"))
    if not output.is_absolute():
        output = root / output
    preview = root / "_workspace/repo-support/previews/docs-site"
    if not output.is_relative_to(preview):
        raise ValueError("Documentation output must remain within the registered docs-site preview subtree")
    regular(output)
    if any((root / os.fsdecode(raw)).is_relative_to(output) for raw in paths.split(b"\0") if raw):
        raise ValueError("Documentation output overlaps repository sources")
    with tempfile.TemporaryDirectory(prefix="project-template-docs-") as temporary:
        temporary = Path(temporary)
        source_root = temporary / "source"
        source_root.mkdir()
        for relative in [*selected, *assets]:
            target = source_root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(regular(root / relative), target)
        for prefix, members in generated_indexes.items():
            index = source_root / prefix / "index.md"
            index.parent.mkdir(parents=True, exist_ok=True)
            title = prefix.rstrip("/") or "Repository"
            lines = [f"# {title}", ""] + [
                f"- [{member[len(prefix):]}](./{member[len(prefix):]})" for member in members
            ]
            index.write_text("\n".join(lines) + "\n", encoding="utf-8")
        config["docs_dir"] = str(source_root)
        config["site_dir"] = str(output)
        # MkDocs excludes dot-named files and directories at any depth; each
        # published dot-named path, and every dot-named directory above a
        # published file, is re-included by an anchored pattern.
        reincluded = set()
        for relative in [*selected, *assets]:
            parts = Path(relative).parts
            for depth, part in enumerate(parts, 1):
                if part.startswith("."):
                    # Git-style patterns: escape glob characters so the path matches only itself.
                    escaped = [re.sub(r"([\\*?\[\]])", r"\\\1", item) for item in parts[:depth]]
                    reincluded.add("/" + "/".join(escaped) + ("/" if depth < len(parts) else ""))
        config["exclude_docs"] = str(config.get("exclude_docs", "")) + "\n" + "".join(f"!{pattern}\n" for pattern in sorted(reincluded))
        staged_config = temporary / "mkdocs.yml"
        staged_config.write_text(yaml.safe_dump(config, sort_keys=False))
        print(f"Prepared {len(selected)} registered documentation sources; output: {output}", flush=True)
        if command == "serve":
            print("Serving an isolated source snapshot; restart this command after editing documents.", flush=True)
        result = subprocess.run(["mkdocs", command, "--config-file", str(staged_config)], cwd=root)
        if result.returncode == 0 and command == "build":
            print(f"Documentation built at {output}")
        return result.returncode


try:
    sys.exit(build())
except (OSError, ValueError, yaml.YAMLError, subprocess.CalledProcessError) as error:
    print(f"Documentation build failed: {error}", file=sys.stderr)
    sys.exit(1)
PY
