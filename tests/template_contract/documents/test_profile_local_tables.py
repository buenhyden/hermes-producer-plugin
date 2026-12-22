"""R45-10: a profile without a common form declares its tables by heading path."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.document_contracts import load_registry  # noqa: E402
from scripts.lib.document_validation import validate_document  # noqa: E402
from scripts.lib.registry_profile_parsing import Rejection, profile_from_data  # noqa: E402
from tests.template_contract.support.derived_workspace import needs_template_document  # noqa: E402

REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"


class ProfileLocalTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        cls.registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]

    def profile(self, profile_id: str) -> dict:
        return copy.deepcopy(
            next(p for p in self.data["profiles"] if p["id"] == profile_id)
        )

    def test_formless_profile_declares_its_tables_by_heading_path(self) -> None:
        profile = self.profile("governance:knowledge")
        self.assertNotIn("form_contract", profile)
        tables = profile["template_definition"]["tables"]
        self.assertTrue(tables)
        self.assertTrue(all("heading_path" in table for table in tables))

    def test_reference_profiles_bind_the_core_tables(self) -> None:
        for profile_id in ("reference:audit", "reference:research", "reference:data"):
            with self.subTest(profile=profile_id):
                profile = self.profile(profile_id)
                self.assertIn("form_contract", profile)
                tables = profile["template_definition"]["tables"]
                self.assertTrue(tables)
                self.assertTrue(all("section_id" in table for table in tables))

    def test_heading_path_must_name_a_registered_section(self) -> None:
        data = self.profile("governance:knowledge")
        data["template_definition"]["tables"] = [
            {"heading_path": ["Unregistered"], "columns": ["A", "B"]}
        ]
        self.assertIsInstance(profile_from_data(data), Rejection)

    def test_two_title_heading_path_must_name_a_declared_h3(self) -> None:
        data = self.profile("governance:knowledge")
        h2 = data["template_definition"]["headings"][0]
        h3 = {**copy.deepcopy(h2), "section_id": "knowledge-h3", "level": 3}
        h3.update(title="Declared", parent_id=h2["section_id"], order=1)
        h2["children"] = [h3]
        table = copy.deepcopy(data["template_definition"]["tables"][0])
        table.pop("heading_path")
        for title, accepted in (("Declared", True), ("Mistyped", False)):
            with self.subTest(title=title):
                declared = copy.deepcopy(data)
                declared["template_definition"]["tables"] = [
                    {**table, "heading_path": [h2["title"], title]}
                ]
                result = profile_from_data(declared)
                self.assertEqual(accepted, not isinstance(result, Rejection))

    def test_malformed_table_declarations_are_rejected(self) -> None:
        cases = {
            "unhashable section_id": (
                "operation:incident",
                {"section_id": ["x"], "columns": ["A", "B"]},
            ),
            "heading_path with a form": (
                "operation:incident",
                {"heading_path": ["Overview"], "columns": ["A", "B"]},
            ),
            "three titles": (
                "reference:audit",
                {"heading_path": ["a", "b", "c"], "columns": ["A", "B"]},
            ),
        }
        for name, (profile_id, table) in cases.items():
            with self.subTest(case=name):
                data = self.profile(profile_id)
                data["template_definition"]["tables"] = [table]
                self.assertIsInstance(profile_from_data(data), Rejection)

    @needs_template_document(
        "docs/90.references/02.audits/0002-artifact-traceability/m0001-artifact-traceability.md"
    )
    def test_live_audit_record_passes_and_a_changed_column_fails(self) -> None:
        path = "docs/90.references/02.audits/0002-artifact-traceability/m0001-artifact-traceability.md"
        # The core findings table is the first table under Findings.
        text = (ROOT / path).read_text(encoding="utf-8")
        codes = {d.code for d in validate_document(self.registry, path=path, text=text)}
        self.assertNotIn("DOC_TABLE_COLUMNS", codes)
        broken = text.replace(
            "| Finding ID | Requirement | Evidence | Classification |",
            "| Finding | Requirement | Evidence | Classification |",
            1,
        )
        self.assertNotEqual(text, broken)
        codes = {
            d.code for d in validate_document(self.registry, path=path, text=broken)
        }
        self.assertIn("DOC_TABLE_COLUMNS", codes)


if __name__ == "__main__":
    unittest.main()
