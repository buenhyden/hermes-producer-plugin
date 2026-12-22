"""Tests bound to documents that only the template repository holds."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def is_derived() -> bool:
    marker = json.loads((ROOT / ".project-template.json").read_text(encoding="utf-8"))
    return marker["workspace_mode"] == "derived"


def absent_in_derived(relative: str) -> bool:
    """The template repository still fails on a missing document."""
    return is_derived() and not (ROOT / relative).exists()


template_workspace_only = unittest.skipIf(
    is_derived(),
    "exercises release preparation or bootstrap, which refuse a derived workspace",
)


def needs_template_document(relative: str):
    return unittest.skipIf(
        absent_in_derived(relative), f"template document not held here: {relative}"
    )
