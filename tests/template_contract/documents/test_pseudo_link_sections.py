#!/usr/bin/env python3
"""Code-span pseudo-links are rejected in common-form link sections too."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))

import docs_links  # noqa: E402


class PseudoLinkSectionTests(unittest.TestCase):
    def _findings(self, body: str) -> list[str]:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            path = root / "docs/02.architecture/02.decisions/0001-x.md"
            path.parent.mkdir(parents=True)
            path.write_text(f"# X\n\n{body}", encoding="utf-8")
            with mock.patch.object(docs_links, "ROOT", root):
                return docs_links.validate_generated_doc_pseudo_links()

    def test_traceability_and_decisions_are_scanned(self) -> None:
        for heading in ("Traceability", "Decisions", "Related Documents"):
            findings = self._findings(f"## {heading}\n\n### Sources\n\n- `docs/a.md`\n")
            self.assertEqual(len(findings), 1, (heading, findings))

    def test_live_link_and_other_sections_pass(self) -> None:
        self.assertEqual(self._findings("## Traceability\n\n- [Doc A](../a.md)\n"), [])
        self.assertEqual(self._findings("## Context\n\n- `docs/a.md`\n"), [])
        # A quoted source statement is not the document's own link.
        self.assertEqual(self._findings("## Traceability\n\n> see `docs/a.md`\n"), [])


if __name__ == "__main__":
    unittest.main()
