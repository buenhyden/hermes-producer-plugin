"""Surface, Archive catalog and Service README forms (W03 phase E5b)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib import registry_role_graphs  # noqa: E402
from scripts.lib.document_contracts import load_registry  # noqa: E402
from scripts.lib.document_validation import validate_document  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"
SURFACE_PROFILES = (
    "governance:readme-repository-surface",
    "governance:readme-scripts-surface",
    "governance:readme-github-surface",
    "governance:readme-workspace",
)


class ReadmeFormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        cls.profiles = {p.id: p for p in cls.registry.profiles}

    def found(self, check, registry) -> list[str]:
        codes: list[str] = []
        check(registry, lambda code, **kwargs: codes.append(code))
        return codes

    def test_surface_readmes_bind_the_local_form(self) -> None:
        for profile_id in SURFACE_PROFILES:
            with self.subTest(profile=profile_id):
                profile = self.profiles[profile_id]
                self.assertEqual(
                    registry_role_graphs.SURFACE_FORM, profile.form_contract
                )
                self.assertEqual("surface-readme", profile.form_role)
                self.assertEqual("Surface Responsibility", profile.required_sections[0])
        self.assertEqual(
            [], self.found(registry_role_graphs.validate_form_adoptions, self.registry)
        )

    def test_local_form_digest_and_double_adoption_are_rejected(self) -> None:
        records = self.registry.contract_adoptions
        surface = next(
            r for r in records if r["contract_id"] == "README-SURFACE-FORM-1"
        )
        tampered = replace(
            self.registry,
            contract_adoptions=tuple(
                {**r, "content_digest": "sha256:" + "0" * 64} if r is surface else r
                for r in records
            ),
        )
        self.assertIn(
            "REG_INVALID_FORM_ADOPTION",
            self.found(registry_role_graphs.validate_form_adoptions, tampered),
        )
        doubled = replace(
            self.registry,
            contract_adoptions=tuple(
                {**r, "scope": [*r["scope"], SURFACE_PROFILES[0]]}
                if r is surface
                else r
                for r in records
            ),
        )
        self.assertIn(
            "REG_INVALID_FORM_ADOPTION",
            self.found(registry_role_graphs.validate_form_adoptions, doubled),
        )

    def test_local_form_without_its_record_is_rejected(self) -> None:
        records = tuple(
            r
            for r in self.registry.contract_adoptions
            if r["contract_id"] != "README-SURFACE-FORM-1"
        )
        self.assertIn(
            "REG_INVALID_FORM_ADOPTION",
            self.found(
                registry_role_graphs.validate_form_adoptions,
                replace(self.registry, contract_adoptions=records),
            ),
        )

    def test_local_source_digest_is_its_section_pin(self) -> None:
        pins = {registry_role_graphs.FORM_PINS[p][2] for p in SURFACE_PROFILES}
        self.assertEqual(
            {registry_role_graphs.FORM_SOURCES[registry_role_graphs.SURFACE_FORM]}, pins
        )

    def test_a_surface_readme_with_stage_headings_is_rejected(self) -> None:
        path = "scripts/README.md"
        text = (ROOT / path).read_text(encoding="utf-8")
        self.assertEqual(
            [], [d.code for d in validate_document(self.registry, path=path, text=text)]
        )
        staged = text.replace(
            "\n#### Surface Responsibility\n", "\n#### Responsibility\n", 1
        )
        self.assertNotEqual(text, staged)
        codes = [
            d.code for d in validate_document(self.registry, path=path, text=staged)
        ]
        self.assertIn("DOC_MISSING_SECTION", codes)

    def test_archive_catalog_keeps_its_own_form(self) -> None:
        profile = self.profiles["archive:readme-catalog"]
        self.assertIsNone(profile.form_contract)
        self.assertEqual(
            ("Overview", "Scope", "Access and Recovery", "Related Documents"),
            profile.required_sections,
        )
        path = "docs/98.archive/README.md"
        text = (ROOT / path).read_text(encoding="utf-8")
        self.assertEqual(
            [], [d.code for d in validate_document(self.registry, path=path, text=text)]
        )
        staged = text.replace("\n#### Overview\n", "\n#### Responsibility\n", 1)
        self.assertNotEqual(text, staged)
        codes = [
            d.code for d in validate_document(self.registry, path=path, text=staged)
        ]
        self.assertIn("DOC_MISSING_SECTION", codes)

    def test_service_readme_is_registered_without_an_instance(self) -> None:
        profile = self.profiles["common:readme-service"]
        self.assertEqual(("services/*/README.md",), tuple(profile.targets))
        self.assertEqual("service-readme", profile.form_role)
        self.assertFalse(list(ROOT.glob("services/*/README.md")))
        self.assertIn(
            profile.id,
            next(
                r
                for r in self.registry.contract_adoptions
                if r["contract_id"] == "workspace-document-role-design"
            )["scope"],
        )


if __name__ == "__main__":
    unittest.main()
