#!/usr/bin/env python3
"""Share the repository scan primitives the readiness checks build on."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from pathlib import PurePosixPath
import fnmatch
import functools
import re
import subprocess

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[2]


DOCUMENT_CONTRACT_REGISTRY = ROOT / "docs/99.templates/registry.json"


@functools.lru_cache(maxsize=1)
def git_ignored_paths() -> frozenset[Path]:
    """Paths this repository deliberately ignores are not repository content.

    The scan roots include `.claude`, where a developer's local-only files sit
    beside tracked ones. Reading those as repository content makes the local
    check fail for reasons CI cannot reproduce, and diagnostics that name real
    tracked defects get lost in the noise. Untracked-but-not-ignored files are
    kept: those are new documents an author has not staged yet, and they are
    exactly what this check should still see.
    """
    result = subprocess.run(
        [
            "git",
            "-C",
            str(ROOT),
            "ls-files",
            "-z",
            "--others",
            "--ignored",
            "--exclude-standard",
        ],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        return frozenset()
    return frozenset(
        ROOT / entry
        for entry in result.stdout.decode("utf-8", errors="replace").split("\0")
        if entry
    )


def vendored_readmes(
    root: Path, paths: frozenset[str], governed: Iterable[str]
) -> frozenset[str]:
    """Return the READMEs the project marks `linguist-vendored` in Git.

    A vendored README is third-party content kept as received, so the checks
    for the project's own READMEs skip it. A README a Registry target governs is
    never vendored, whatever its marking. Any assigned value but `false` marks
    a path, and a failed query raises for the calling check to report.
    """

    patterns = tuple(governed)
    candidates = sorted(
        path
        for path in paths
        if PurePosixPath(path).name == "README.md"
        # ponytail: fnmatch lets `*` cross `/`, so a glob target protects a
        # little more than it binds; that errs toward checking.
        and not any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)
    )
    if not candidates:
        return frozenset()
    result = subprocess.run(
        ["git", "-C", str(root), "check-attr", "-z", "--stdin", "linguist-vendored"],
        input="".join(f"{path}\0" for path in candidates).encode("utf-8"),
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git check-attr failed: {detail}")
    fields = result.stdout.decode("utf-8", errors="replace").split("\0")
    return frozenset(
        path
        for path, value in zip(fields[0::3], fields[2::3])
        if value not in {"unset", "unspecified", "false"}
    )


def iter_text_files(path: Path, *, any_suffix: bool = False):
    """Yield the text files under `path`; `any_suffix` also yields files whose
    suffix is not a known text type, such as `CODEOWNERS` or a Skill resource."""

    ignored = git_ignored_paths()
    if path.is_file():
        if path not in ignored:
            yield path
        return
    if not path.exists():
        return
    for child in path.rglob("*"):
        if child in ignored:
            continue
        if child.is_file() and any_suffix:
            yield child
        elif child.is_file() and child.suffix.lower() in {
            ".md",
            ".toml",
            ".json",
            ".yaml",
            ".yml",
            ".sh",
            ".py",
        }:
            yield child


def frontmatter_fields(text: str) -> tuple[dict[str, str], str | None]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return {}, "missing YAML frontmatter"
    try:
        end = lines[1:].index("---") + 1
    except ValueError:
        return {}, "unterminated YAML frontmatter"
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip("'\"")
    return fields, None


def split_markdown_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


MARKDOWN_LINK_TEXT = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def readme_owner_issues(readme_path: str, text: str, root: Path) -> list[str]:
    """DOC-10: an index Owner cell must equal its member's `owner`."""

    lines = [line.strip() for line in text.splitlines()]
    if "| Path | Purpose | Owner |" not in lines:
        return []
    issues: list[str] = []
    parent = (root / readme_path).parent
    for line in lines[lines.index("| Path | Purpose | Owner |") + 2 :]:
        if not line.startswith("|"):
            break
        cells = split_markdown_row(line.replace("\\|", ""))
        target = re.search(r"\]\(([^)#\s]+)", cells[0])
        member = parent / target.group(1) if target else None
        folder = member if member is not None and member.is_dir() else None
        if folder is not None:
            member = folder / "README.md"
        if len(cells) < 3 or member is None:
            continue
        if member.is_file():
            owner = frontmatter_fields(
                member.read_text(encoding="utf-8", errors="ignore")
            )
            expected = owner[0].get("owner")
        elif folder is not None:
            # A folder without a README copies the owner its documents share;
            # mixed owners have no single cell value to compare, and a file
            # without front matter states no owner.
            owners = {
                frontmatter_fields(child.read_text(encoding="utf-8", errors="ignore"))[
                    0
                ].get("owner")
                for child in folder.glob("*.md")
                if child.name not in {"AGENTS.md", "CLAUDE.md"}
            } - {None}
            expected = owners.pop() if len(owners) == 1 else None
        else:
            continue
        shown = MARKDOWN_LINK_TEXT.sub(r"\1", cells[2]).strip()
        if expected and shown != expected:
            issues.append(
                f"{readme_path}: DOC_README_OWNER_DRIFT Owner cell {shown!r} "
                f"differs from {target.group(1)} owner {expected!r}"
            )
    return issues
