"""COMMON-DOC-FORM-1: the H1 is the title, and conditional sections are judged."""

from __future__ import annotations

import copy
import re
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dataclasses import replace  # noqa: E402

from scripts.lib.document_contracts import load_registry  # noqa: E402
from tests.template_contract.documents.test_form_contract import current_document  # noqa: E402
from scripts.lib.document_validation import validate_document  # noqa: E402
from scripts.lib.registry_profile_parsing import Rejection, profile_from_data  # noqa: E402
from tests.template_contract.support.derived_workspace import needs_template_document  # noqa: E402

REGISTRY = ROOT / "docs/99.templates/registry.json"
ADR = "docs/02.architecture/02.decisions/0022-form-generation-8-and-generation-7-projection.md"
FOLLOW_UP = "##### Follow-up\n"
CONDITION = {
    "section_id": "decision.consequences.2",
    "evaluation": "front-matter",
    "basis": "Synthetic: a superseding decision records its lineage.",
    "keys_any": ["supersedes", "superseded_by"],
    "statuses_any": ["superseded"],
}


def conditional_decision(data: dict) -> dict:
    """The Decision profile with its Follow-up H3 made conditional.

    The adopted role core declares no conditional section, so the condition
    rules are exercised on this synthetic copy rather than a live profile.
    """
    profile = copy.deepcopy(
        next(p for p in data["profiles"] if p["id"] == "sdlc:architecture-decision")
    )
    for h2 in profile["form_contract"]["sections"]:
        for h3 in h2["children"]:
            if h3["section_id"] == CONDITION["section_id"]:
                h3["requiredness"] = "conditional"
                h3["condition"] = "supersession"
    profile["template_definition"]["conditions"] = [dict(CONDITION)]
    return profile


@needs_template_document(
    "docs/02.architecture/02.decisions/0022-form-generation-8-and-generation-7-projection.md"
)
class FormConditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        live = load_registry(REGISTRY, repo_root=ROOT)[0]
        cls.data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        synthetic = profile_from_data(conditional_decision(cls.data))
        assert not isinstance(synthetic, Rejection), synthetic
        cls.registry = replace(
            live,
            profiles=tuple(
                synthetic if p.id == synthetic.id else p for p in live.profiles
            ),
        )
        cls.adr = current_document(
            (ROOT / ADR).read_text(encoding="utf-8"), "sdlc:architecture-decision", ADR
        )

    def codes(self, text: str, path: str = ADR) -> list[str]:
        return [d.code for d in validate_document(self.registry, path=path, text=text)]

    def test_supersession_follows_front_matter(self) -> None:
        self.assertEqual([], self.codes(self.adr))
        dropped = self.adr.replace(FOLLOW_UP, "###### Follow-up\n", 1)
        self.assertEqual(["DOC_CONDITIONAL_SECTION_MISSING"], self.codes(dropped))
        unkeyed = re.sub(r"(?m)^supersedes: .*\n", "", dropped, count=1)
        self.assertNotIn("DOC_CONDITIONAL_SECTION_MISSING", self.codes(unkeyed))

    def test_supersession_keys_must_be_a_single_item_array(self) -> None:
        self.assertIn('supersedes: ["ADR-0016"]\n', self.adr)
        for name, value in {
            "scalar": 'supersedes: "ADR-0016"\n',
            "two items": 'supersedes: ["ADR-0016", "ADR-0015"]\n',
        }.items():
            with self.subTest(name):
                text = self.adr.replace('supersedes: ["ADR-0016"]\n', value, 1)
                self.assertIn("DOC_INVALID_RELATION_ARRAY", self.codes(text))

    def test_h1_must_be_the_title(self) -> None:
        for name, text in {
            "renamed": self.adr.replace("\n# ", "\n# Renamed ", 1),
            "missing": self.adr.replace("\n# ", "\n## Gone ", 1),
            "second": self.adr + "\n# Another\n",
            "setext second": self.adr + "\nAnother\n=======\n",
            "empty": self.adr + "\n#\n",
        }.items():
            with self.subTest(case=name):
                self.assertIn("DOC_H1_TITLE_MISMATCH", self.codes(text))
        for text in ("| a | b |\n=====\n",):
            with self.subTest(case=text):
                self.assertNotIn(
                    "DOC_H1_TITLE_MISMATCH", self.codes(self.adr + "\n" + text)
                )
        fenced = self.adr + "\n```sh\n# a shell comment\n```\n"
        self.assertNotIn("DOC_H1_TITLE_MISMATCH", self.codes(fenced))

    def test_every_conditional_section_names_its_judgement(self) -> None:
        profile = conditional_decision(self.data)
        self.assertNotIsInstance(profile_from_data(copy.deepcopy(profile)), Rejection)
        cases = {
            "missing": [],
            "unknown section": [
                {"section_id": "adr-x", "evaluation": "content-review", "basis": "b"}
            ],
            "no keys": [
                {
                    "section_id": "decision.consequences.2",
                    "evaluation": "front-matter",
                    "basis": "b",
                    "keys_any": [],
                    "statuses_any": [],
                }
            ],
            "unknown key": [
                {
                    "section_id": "decision.consequences.2",
                    "evaluation": "front-matter",
                    "basis": "b",
                    "keys_any": ["supersede"],
                    "statuses_any": [],
                }
            ],
            "unknown status": [
                {
                    "section_id": "decision.consequences.2",
                    "evaluation": "front-matter",
                    "basis": "b",
                    "keys_any": [],
                    "statuses_any": ["replaced"],
                }
            ],
            "empty basis": [
                {
                    "section_id": "decision.consequences.2",
                    "evaluation": "content-review",
                    "basis": " ",
                }
            ],
        }
        for name, conditions in cases.items():
            with self.subTest(case=name):
                data = copy.deepcopy(profile)
                data["template_definition"]["conditions"] = conditions
                self.assertIsInstance(profile_from_data(data), Rejection)


class HistoricalRegistryTests(unittest.TestCase):
    def test_pre_conformance_fields_are_filled_only_for_history(self) -> None:
        from scripts.lib.registry_parsing import _parse_registry_text

        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        for profile in data["profiles"]:
            (profile.get("form_contract") or {}).pop("h1", None)
            profile["template_definition"].pop("conditions")
            definition = profile["template_definition"]
            definition.pop("headings")
            definition.pop("relationships")
            definition["validation"] = "Normal: x. Violation: y."
            definition["migration"] = "None."
            for table in definition["tables"]:
                for key in (
                    "name",
                    "column_definitions",
                    "minimum_rows",
                    "row_identity",
                ):
                    table.pop(key)
        for record in data["contract_adoptions"]:
            for key in ("approved_by", "approved_at", "state"):
                record.pop(key)
        text = json.dumps(data)
        self.assertIsNotNone(
            _parse_registry_text(text, source_path="r", historical=True)[0]
        )
        self.assertIsNone(_parse_registry_text(text, source_path="r")[0])


class RegisteredExtensionTests(unittest.TestCase):
    def test_enforced_h4_sections_are_registered_where_their_checks_look(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts/validation"))
        import skill_quality

        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        for profile in data["profiles"]:
            extensions = {
                e["extension_id"]: e
                for e in profile["template_definition"]["extensions"]
            }
            readme = profile.get("readme") or {}
            with self.subTest(profile=profile["id"]):
                if readme.get("documents_table") and profile.get("form_contract"):
                    self.assertEqual(
                        [
                            readme["documents_parent"],
                            readme["documents_heading"],
                            "Documents",
                        ],
                        extensions["readme-documents-index"]["location"],
                    )
                self.assertEqual(
                    len(extensions), len(profile["template_definition"]["extensions"])
                )
                if profile["id"] == "governance:skill":
                    title = extensions["skill-related-documents"]["location"][-1]
                    self.assertEqual(
                        skill_quality.RELATED_DOCUMENTS_HEADING, f"#### {title}"
                    )


if __name__ == "__main__":
    unittest.main()
