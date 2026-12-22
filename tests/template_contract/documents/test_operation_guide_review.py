"""An active operation guide states when it is reviewed again (SDLC-06)."""

from __future__ import annotations

from pathlib import Path
import unittest

from scripts.lib.document_contracts import load_registry
from scripts.lib.document_validation import validate_document
from tests.template_contract.support.derived_workspace import needs_template_document  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GUIDE = ROOT / "docs/05.operations/01.guides/0001-workspace-onboarding.md"
PATH = "docs/05.operations/01.guides/0001-workspace-onboarding.md"


@needs_template_document("docs/05.operations/01.guides/0001-workspace-onboarding.md")
class OperationGuideReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        assert cls.registry is not None and not diagnostics, diagnostics
        cls.text = GUIDE.read_text(encoding="utf-8")

    def codes(self, text: str) -> list[str]:
        return [d.code for d in validate_document(self.registry, path=PATH, text=text)]

    def test_the_live_active_guide_passes(self) -> None:
        self.assertEqual([], self.codes(self.text))

    def test_an_active_guide_without_a_review_trigger_fails(self) -> None:
        stripped = "\n".join(
            line
            for line in self.text.splitlines()
            if not line.startswith("review_trigger:")
        )
        self.assertTrue(self.codes(stripped + "\n"))

    def test_a_draft_guide_needs_no_review_trigger(self) -> None:
        draft = "\n".join(
            line
            for line in self.text.splitlines()
            if not line.startswith("review_trigger:")
        ).replace('status: "active"', 'status: "draft"', 1)
        self.assertNotIn("DOC_MISSING_KEY", " ".join(self.codes(draft + "\n")))


if __name__ == "__main__":
    unittest.main()
