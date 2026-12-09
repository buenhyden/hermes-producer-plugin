"""Read the working-tree Registry text for synthetic fixture repositories."""

from __future__ import annotations

from pathlib import Path


def current_registry(root: Path) -> str:
    return (root / "docs/99.templates/registry.json").read_text(encoding="utf-8")
