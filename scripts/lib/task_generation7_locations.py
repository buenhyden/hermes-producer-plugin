"""Resolve generation-seven Evidence links in current or retained Task input."""

from __future__ import annotations

import posixpath
from pathlib import Path
from urllib.parse import urlsplit

try:
    from .archive_history import revision_regular_text
    from .markdown_links import (
        anchor_present as _anchor_present,
        local_markdown_links,
        markdown_link_destinations,
    )
except ImportError:
    from archive_history import revision_regular_text
    from markdown_links import (
        anchor_present as _anchor_present,
        local_markdown_links,
        markdown_link_destinations,
    )


def _current_target(root: Path, path: Path, link: str) -> tuple[Path, str] | None:
    if link.startswith("/") or "\\" in link:
        return None
    bases = (
        (root,)
        if link.startswith(("docs/", "scripts/", "tests/", ".agents/"))
        else (path.parent, root)
    )
    canonical_root = root.resolve()
    for base in bases:
        candidate = base / link if link else path
        try:
            relative = candidate.relative_to(root)
            resolved = candidate.resolve(strict=False)
        except (OSError, ValueError):
            continue
        if not resolved.is_relative_to(canonical_root):
            continue
        if any(
            (root / prefix).is_symlink() for prefix in [relative, *relative.parents]
        ):
            continue
        if candidate.is_file() and not candidate.is_symlink():
            return candidate, relative.as_posix()
    return None


def _retained_target(
    root: Path, path: Path, link: str, revision: str
) -> tuple[str, str] | None:
    if link.startswith("/") or "\\" in link:
        return None
    base = path.relative_to(root).parent.as_posix()
    candidates = (
        (link,)
        if link.startswith(("docs/", "scripts/", "tests/", ".agents/"))
        else (posixpath.join(base, link), link)
    )
    for candidate in candidates:
        relative = (
            posixpath.normpath(candidate)
            if candidate
            else path.relative_to(root).as_posix()
        )
        if relative in {"", ".", ".."} or relative.startswith("../"):
            continue
        source = revision_regular_text(root, revision, relative)
        if source is not None:
            return source, relative
    return None


def location_links_valid_v7(
    value: str,
    root: Path | None,
    path: Path | None,
    revision: str | None,
    source: str,
) -> bool:
    """Keep local links root-bound and check anchors at the selected source revision."""
    if root is None or path is None:
        return True
    if not path.is_relative_to(root):
        return False
    try:
        destinations = markdown_link_destinations(value)
        links = local_markdown_links(value)
    except ValueError:
        return False
    for destination in destinations:
        target = (
            destination[1:-1]
            if destination.startswith("<") and destination.endswith(">")
            else destination
        )
        try:
            parsed = urlsplit(target)
        except ValueError:
            return False
        if parsed.scheme in {"http", "https"} and parsed.netloc:
            continue
        if parsed.scheme or parsed.netloc:
            return False
    for link, fragment in links:
        if not link and not fragment:
            return False
        if revision:
            target = _retained_target(root, path, link, revision)
            if target is None:
                return False
            target_source, relative = target
        else:
            target = _current_target(root, path, link)
            if target is None:
                return False
            target_path, relative = target
            try:
                target_source = (
                    source
                    if target_path == path
                    else target_path.read_text(encoding="utf-8")
                )
            except (OSError, UnicodeError):
                return False
        if fragment and (
            not relative.endswith(".md") or not _anchor_present(target_source, fragment)
        ):
            return False
    return True
