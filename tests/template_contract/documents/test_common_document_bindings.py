"""P04 definition coverage and one outer form for real registered assets."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))
from markdown_links import visible_markdown  # noqa: E402

SOURCE_TREES = ("scripts/lib", "scripts/docs")


class CommonDocumentBindingsTests(unittest.TestCase):
    def test_registered_profiles_have_explicit_meaning_bindings(self):
        contract = ROOT / "docs/99.templates/01.contracts/common-document-contract.json"
        bindings = ROOT / "docs/99.templates/01.contracts/common-document-bindings.json"
        self.assertTrue(
            contract.is_file(), "the common contract must be an actual consumer input"
        )
        self.assertTrue(
            bindings.is_file(), "profile meanings need explicit local bindings"
        )
        core = json.loads(contract.read_text())
        local = json.loads(bindings.read_text())
        registry = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        self.assertEqual(core["contract_id"], local["contract_id"])
        self.assertEqual(core["version"], local["version"])
        self.assertEqual(
            {p["id"] for p in registry["profiles"]}, set(local["profiles"])
        )
        for profile in registry["profiles"]:
            with self.subTest(profile=profile["id"]):
                binding = local["profiles"][profile["id"]]
                self.assertIn(binding["kind"], core["payload_profiles"])
                self.assertIsInstance(binding["native_payload"], bool)
                self.assertLessEqual(
                    set(binding["target_overrides"]), set(profile["targets"])
                )
                for override in binding["target_overrides"].values():
                    self.assertIn(
                        override.get("kind", binding["kind"]), core["payload_profiles"]
                    )

    def test_markdown_forms_share_outer_and_authoring_instructions(self):
        registry = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        core_path = (
            ROOT / "docs/99.templates/01.contracts/common-document-contract.json"
        )
        self.assertTrue(core_path.is_file())
        core = json.loads(core_path.read_text())
        expected_h2 = list(core["headings"])
        expected_h3 = [
            child for children in core["headings"].values() for child in children
        ]
        for relative in sorted(
            {
                p["template"]
                for p in registry["profiles"]
                if p["template"].endswith(".md")
            }
        ):
            with self.subTest(template=relative):
                text = (ROOT / relative).read_text()
                visible = visible_markdown(text)
                self.assertEqual(expected_h2, re.findall(r"^## (.+)$", visible, re.M))
                self.assertEqual(expected_h3, re.findall(r"^### (.+)$", visible, re.M))
                self.assertIn("<!-- 작성 규칙:", text)


if __name__ == "__main__":
    unittest.main()
