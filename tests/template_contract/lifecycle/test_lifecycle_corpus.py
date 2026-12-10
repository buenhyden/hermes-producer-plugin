#!/usr/bin/env python3
"""The lifecycle checkers must see the working tree, not only fixtures."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tests.template_contract.support.document_contract_support import (  # noqa: E402
    REGISTRY_PATH,
    ROOT,
)

from scripts.lib import document_lifecycle as lifecycle  # noqa: E402

if str(ROOT / "scripts/validation") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts/validation"))

from scripts.validation import documents  # noqa: E402


class LifecycleCorpusReaderTests(unittest.TestCase):
    """A seeded violation proves the canonical lifecycle leaf can detect failure."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = documents.load_registry(
            Path(REGISTRY_PATH), repo_root=Path(ROOT)
        )
        if cls.registry is None or diagnostics:
            raise AssertionError(diagnostics)

    def _read_snapshot(self):
        return documents.lifecycle_snapshot(Path(ROOT), self.registry)

    def test_lifecycle_and_cross_links_resolve_the_same_requirement(self) -> None:
        requirement = "docs/01.requirements/0001-example.md"
        architecture = "docs/02.architecture/01.descriptions/0001-example.md"
        cases = (
            ("../../01.requirements/0001-example.md#context", True, ""),
            ("../../01.requirements/%30%30%30%31-example.md?view=1#context", True, ""),
            ("/docs/01.requirements/0001-example.md#context", True, ""),
            ("docs/01.requirements/0001-example.md", False, "BROKEN"),
            ("../../../../docs/01.requirements/0001-example.md", False, "ESCAPE"),
        )
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            registry = root / documents.DEFAULT_REGISTRY
            registry.parent.mkdir(parents=True)
            registry.write_text("{}\n", encoding="utf-8")
            for relative in (requirement, architecture):
                (root / relative).parent.mkdir(parents=True, exist_ok=True)

            def draft(kind: str, identity: str) -> str:
                return (
                    '---\ntitle: "Example"\nversion: "0.1.0"\n'
                    f'type: "sdlc/{kind}"\nstatus: "draft"\nowner: "Maintainer"\n'
                    f'updated: "{date.today()}"\nartifact_id: "{identity}"\n'
                    'scope: {"subject": "example", "layer": "product"}\n---\n'
                )

            (root / requirement).write_text(
                draft("requirement", "REQ-0001") + "# Example\n\n## Context\n",
                encoding="utf-8",
            )
            for link, expected, reason in cases:
                with self.subTest(link=link):
                    (root / architecture).write_text(
                        draft("architecture-description", "AD-0001")
                        + f"# Example\n\n[Owning Requirement]({link})\n\n"
                        + f"[Same target]({link})\n",
                        encoding="utf-8",
                    )
                    output = StringIO()
                    with (
                        patch.object(
                            documents, "load_registry", return_value=(self.registry, [])
                        ),
                        redirect_stdout(output),
                    ):
                        cross_links = documents._validate_cross_links(root)
                    self.assertEqual(
                        cross_links, 0 if expected else 1, output.getvalue()
                    )
                    if reason:
                        self.assertIn(f"ERROR: {reason}", output.getvalue())
                    snapshot = documents.lifecycle_snapshot(root, self.registry)
                    doc = next(doc for doc in snapshot if doc.path == architecture)
                    self.assertEqual(
                        doc.related_paths.count(requirement), int(expected)
                    )
                    findings = lifecycle.validate_lifecycle_snapshot(
                        self.registry, snapshot, as_of=date.today()
                    )
                    self.assertEqual(
                        any(
                            item.code == "LIFECYCLE_AMBIGUOUS_SCOPE"
                            for item in findings
                        ),
                        not expected,
                    )

    def test_a_seeded_violation_is_reported(self) -> None:
        """The negative case. Silence must mean conformance, not blindness."""
        snapshot = self._read_snapshot()
        requirement = lifecycle.LifecycleDocument(
            path="docs/01.requirements/0999-seeded.md",
            profile_id="sdlc:requirement",
            status="draft",
            owner="Governance Architect",
            last_updated=date.today(),
            related_paths=(),
            h2_sections=(),
            stable_identity="REQ-0999",
        )
        seeded = tuple(
            lifecycle.LifecycleDocument(
                path=f"docs/02.architecture/01.descriptions/099{number}-seeded.md",
                profile_id="sdlc:architecture-description",
                status="draft",
                owner="Governance Architect",
                last_updated=date.today(),
                related_paths=(requirement.path,),
                h2_sections=(),
                stable_identity=f"AD-099{number}",
            )
            for number in (1, 2)
        )
        diagnostics = lifecycle.validate_lifecycle_snapshot(
            self.registry, snapshot + (requirement,) + seeded, as_of=date.today()
        )
        self.assertIn("LIFECYCLE_WIP_LIMIT", [item.code for item in diagnostics])


if __name__ == "__main__":
    unittest.main()
