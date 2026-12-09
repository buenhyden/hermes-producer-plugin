"""A policy may name a stage folder a fresh clone or the release skeleton lacks."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
for path in (ROOT / "scripts/validation", ROOT / "scripts/lib"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import docs_links  # noqa: E402

STAGES = (
    "01.requirements",
    "02.architecture",
    "03.specs",
    "05.operations",
    "90.references",
)


class HardcodedDocPathTests(unittest.TestCase):
    def findings(self, policy: str, *, content: bool) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for stage in STAGES:
                for name in ("README.md", "AGENTS.md", "CLAUDE.md"):
                    (root / "docs" / stage).mkdir(parents=True, exist_ok=True)
                    (root / "docs" / stage / name).write_text("x\n", encoding="utf-8")
            if content:
                (root / "docs/01.requirements/0001-intake.md").write_text(
                    "x\n", encoding="utf-8"
                )
            (root / ".agents").mkdir()
            (root / ".agents/policy.md").write_text(policy, encoding="utf-8")
            with mock.patch.object(docs_links, "ROOT", root):
                return docs_links.validate_hardcoded_doc_paths()

    def test_skeleton_with_folder_routers_exempts_project_content(self) -> None:
        policy = "See `docs/02.architecture/02.decisions/0001-sample.md`.\n"
        self.assertEqual([], self.findings(policy, content=False))

    def test_absent_canonical_stage_folder_passes_in_a_project(self) -> None:
        policy = "ADRs live in `docs/02.architecture/02.decisions/`.\n"
        self.assertEqual([], self.findings(policy, content=True))

    def test_absent_other_path_still_fails_in_a_project(self) -> None:
        policy = "See `docs/02.architecture/nowhere/`.\n"
        findings = self.findings(policy, content=True)
        self.assertEqual(1, len(findings))
        self.assertIn("docs/02.architecture/nowhere/", findings[0])


if __name__ == "__main__":
    unittest.main()
