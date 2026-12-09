"""DOC-07 and DOC-09: one Registry contract per relation kind and link class."""

from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.document_contracts import load_registry  # noqa: E402
from scripts.lib.registry_role_graphs import (  # noqa: E402
    validate_no_release_role,
    validate_relation_contracts,
)
from scripts.validation import docs_relations  # noqa: E402
from scripts.validation.docs_relations import superseded_reference_findings  # noqa: E402

REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"
KINDS = [
    "authority",
    "structural_ownership",
    "constraint",
    "traceability",
    "promotion",
    "supersession",
    "change_impact",
    "change_propagation",
]
CLASSES = ["normative", "evidence", "historical", "navigation"]


class DerivedRelationTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def write(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_decision_owner_uses_frontmatter_status_and_identity(self) -> None:
        self.write(
            "docs/02.architecture/02.decisions/0040-accepted.md",
            '---\nartifact_id : "ADR-00\\u00340"\nstatus : "accept\\u0065d"\n---\n',
        )
        self.write(
            "docs/02.architecture/02.decisions/0041-draft.md",
            '---\nartifact_id: "ADR-0041"\nstatus : "draft"\n---\n'
            '\n```yaml\nstatus: "accepted"\n```\n',
        )
        self.assertEqual({"ADR-0040"}, docs_relations.current_owners(self.root))

    def test_propagation_and_identity_use_only_parsed_metadata(self) -> None:
        self.write(
            "docs/03.specs/0001-example/spec.md",
            '---\nartifact_id : "SPEC-0001"\n---\n'
            '\n```yaml\nartifact_id: "SPEC-9999"\n```\n',
        )
        self.write(
            "docs/03.specs/0001-example/plan.md",
            '---\nartifact_id : "SPEC-0001-PLAN-0001"\n'
            'parent_ids : ["SPEC-000\\u0031"]\n---\n',
        )
        self.assertTrue(docs_relations.known_artifact("SPEC-0001", self.root))
        self.assertFalse(docs_relations.known_artifact("SPEC-9999", self.root))
        self.assertEqual(
            {"SPEC-0001-PLAN-0001"},
            docs_relations.change_propagation("SPEC-0001", self.root),
        )

    def test_reverse_criteria_uses_the_visible_section_and_named_column(self) -> None:
        self.write(
            "docs/03.specs/0001-example/spec.md",
            '---\nartifact_id: "SPEC-0001"\n---\n\n'
            "<!--\n### Criteria\n\n"
            "| ID | Requirement ID |\n| --- | --- |\n"
            "| AC-0001-01 | REQ-0001-FR-9999 |\n-->\n\n"
            "## Elsewhere\n\n### Criteria\n\n"
            "| ID | Requirement ID |\n| --- | --- |\n"
            "| AC-0001-01 | REQ-0001-FR-9998 |\n\n"
            "## Acceptance Criteria\n\n"
            "> ### Criteria\n>\n"
            "> | ID | Requirement ID |\n> | --- | --- |\n"
            "> | AC-0001-01 | REQ-0001-FR-9997 |\n\n"
            "  ### Criteria ###\n\n"
            "| ID | Requirement ID | Observable Result |\n"
            "| --- | --- | --- |\n"
            "| AC-0001-01 | REQ-0001-FR-0001 | Refers to REQ-0001-FR-9996 |\n",
        )
        self.assertEqual(
            {"REQ-0001-FR-0001": {"SPEC-0001"}},
            docs_relations.spec_consumers(self.root),
        )


class NormativeArchiveTargetTests(unittest.TestCase):
    archive = "docs/98.archive/01.superseded/02.architecture/02.decisions/0025-old.md"

    def findings(
        self, path: str, body: str, *, archive_exists: bool = False
    ) -> list[str]:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / path
            source.parent.mkdir(parents=True)
            source.write_text(body, encoding="utf-8")
            if archive_exists:
                archived = root / self.archive
                archived.parent.mkdir(parents=True)
                archived.write_text(
                    '---\nartifact_id: "ADR-0025"\n---\n', encoding="utf-8"
                )
            return superseded_reference_findings(root)

    def test_explicit_normative_link_rejects_existing_and_removed_archive_targets(
        self,
    ) -> None:
        source = "docs/02.architecture/02.decisions/0031-current.md"
        text = (
            "  ## Normative Links ##\n\n"
            "- [Current owner][owner]\n\n"
            "## Historical and Navigation\n\n"
            f"[owner]: <../../{self.archive.removeprefix('docs/').replace('98.archive', '98%2Earchive')}#old>\n"
        )
        for archive_exists in (True, False):
            with self.subTest(archive_exists=archive_exists):
                findings = self.findings(source, text, archive_exists=archive_exists)
                self.assertEqual(1, len(findings), findings)
                self.assertIn(self.archive, findings[0])

    def test_spec_rejects_archive_paths_only_in_authority_cells(self) -> None:
        source = "docs/03.specs/0001-check/spec.md"
        archived = f"[Former owner](/{self.archive})"
        evidence_only = f"[ADR-0025](/{self.archive})"
        template = (
            "## Acceptance Criteria\n\n"
            "### Criteria\n\n"
            "| ID | Observable result | Requirement ID |\n"
            "| --- | --- | --- |\n"
            "| AC-0001-01 | {result} | {requirement} |\n\n"
            "## References\n\n"
            "### Normative and Evidence\n\n"
            "| Requirement ID | Architecture ID | Acceptance ID | Verification ID |\n"
            "| --- | --- | --- | --- |\n"
            "| REQ-0001-FR-0001 | {architecture} | AC-0001-01 | {evidence} |\n"
        )
        findings = self.findings(
            source,
            template.format(
                result=archived,
                requirement=archived,
                architecture=archived,
                evidence=archived,
            ),
        )
        self.assertEqual(2, len(findings), findings)
        self.assertTrue(all(self.archive in item for item in findings))
        self.assertEqual(
            [],
            self.findings(
                source,
                template.format(
                    result=evidence_only,
                    requirement="REQ-0001-FR-0001",
                    architecture="AD-0001",
                    evidence=evidence_only,
                ),
                archive_exists=True,
            ),
        )

    def test_normative_scope_includes_child_sections_and_stops_at_peer(self) -> None:
        source = "docs/02.architecture/02.decisions/0031-current.md"
        text = (
            "## Normative Links\n\n"
            "### Authorization\n\n"
            "#### Current rule\n\n"
            f"[Former owner](/{self.archive})\n\n"
            "## Historical and Navigation\n\n"
            "### Older decisions\n\n"
            "[Former navigation](/docs/98.archive/02.retired/unrelated.md)\n"
        )
        findings = self.findings(source, text)
        self.assertEqual(1, len(findings), findings)
        self.assertIn(self.archive, findings[0])

    def test_spec_authority_table_under_h4_is_checked_within_its_h3(self) -> None:
        table = (
            "| Requirement ID | Architecture ID | Acceptance ID | Verification ID |\n"
            "| --- | --- | --- | --- |\n"
            "| REQ-0001-FR-0001 | [Former owner](/{target}) | AC-0001-01 | V-0001-01 |\n"
        )
        explicit = "docs/98.archive/02.retired/another-authority.md"
        history = "docs/98.archive/02.retired/historical-decision.md"
        text = (
            "## References\n\n"
            "### Normative and Evidence\n\n"
            "#### Authority matrix\n\n"
            f"{table.format(target=self.archive)}\n"
            "#### Normative Links\n\n"
            f"[Other authority](/{explicit})\n\n"
            "### Historical and Navigation\n\n"
            "#### Archive matrix\n\n"
            f"{table.format(target=history)}"
        )
        findings = self.findings("docs/03.specs/0001-check/spec.md", text)
        self.assertEqual(2, len(findings), findings)
        self.assertTrue(any(self.archive in finding for finding in findings), findings)
        self.assertTrue(any(explicit in finding for finding in findings), findings)

    def test_historical_sources_navigation_and_nonsemantic_examples_are_preserved(
        self,
    ) -> None:
        archived = f"[Former owner](/{self.archive})"
        text = (
            "## Traceability\n\n### Sources\n\n"
            f"{archived}\n\n### Historical and Navigation\n\n{archived}\n\n"
            "## Normative Links\n\n"
            "[Current owner](/docs/02.architecture/02.decisions/0031-current.md)\n\n"
            f"<!-- {archived} -->\n\n"
            f"- Example:\n  ```md\n  {archived}\n  ```\n"
            f"\n<pre>\n{archived}\n</pre>\n"
        )
        self.assertEqual(
            [], self.findings("docs/02.architecture/02.decisions/0031-current.md", text)
        )


class RelationContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry(REGISTRY_PATH, repo_root=ROOT)
        if cls.registry is None or diagnostics:
            raise AssertionError(diagnostics)

    def codes(self, registry) -> list[str]:
        found: list[str] = []
        validate_relation_contracts(registry, lambda code, **kwargs: found.append(code))
        return found

    def test_live_contracts_name_every_kind_and_class(self) -> None:
        self.assertEqual(KINDS, list(self.registry.relation_kinds))
        self.assertEqual(CLASSES, list(self.registry.link_classes))
        self.assertEqual([], self.codes(self.registry))

    def test_link_classes_name_the_w03_attributes(self) -> None:
        expected = {
            "normative": [
                "canonical owner ID",
                "applied edition: the current one unless the citing row states another",
                "applied scope: the citing row or section",
                "resolving target",
            ],
            "evidence": ["candidate revision", "input", "result", "location"],
            "historical": [
                "Git-history target as commit:path",
                "byte-for-byte recovery of the original",
                "no current authority",
            ],
            "navigation": [
                "existing target",
                "an existing anchor when the link names one",
            ],
        }
        for name, properties in expected.items():
            with self.subTest(link_class=name):
                self.assertEqual(
                    properties, self.registry.link_classes[name]["required_properties"]
                )

    def test_enforcers_exist(self) -> None:
        for table in (self.registry.relation_kinds, self.registry.link_classes):
            for name, entry in table.items():
                for path in entry["enforcement"]:
                    with self.subTest(name=name, path=path):
                        self.assertTrue((ROOT / path).is_file())

    def test_broken_contracts_are_rejected(self) -> None:
        def mutated(field, change):
            data = copy.deepcopy(getattr(self.registry, field))
            change(data)
            return replace(self.registry, **{field: data})

        cases = {
            "missing kind": ("relation_kinds", lambda d: d.pop("promotion")),
            "unknown reverse": (
                "relation_kinds",
                lambda d: d["supersession"].update(reverse="maybe"),
            ),
            "no enforcer": (
                "relation_kinds",
                lambda d: d["constraint"].update(enforcement=[]),
            ),
            "missing class": ("link_classes", lambda d: d.pop("historical")),
            "missing field": ("link_classes", lambda d: d["evidence"].pop("marker")),
        }
        for name, (field, change) in cases.items():
            with self.subTest(case=name):
                self.assertIn(
                    "REG_INVALID_RELATION_CONTRACT", self.codes(mutated(field, change))
                )

    def test_a_release_document_role_is_rejected_and_the_changelog_kept(self) -> None:
        def codes(registry) -> list[str]:
            found: list[str] = []
            validate_no_release_role(registry, lambda code, **_: found.append(code))
            return found

        self.assertEqual([], codes(self.registry))
        self.assertIn("common:changelog", [p.id for p in self.registry.profiles])
        first = self.registry.profiles[0]
        rejected = (
            "operation:release",
            "sdlc:release-note",
            "common:releases",
            "operation:release_notes",
            "operation:Release",
            "operation:product-release",
            "operation:version-release",
        )
        for identifier in rejected:
            with self.subTest(identifier=identifier):
                profiles = (*self.registry.profiles, replace(first, id=identifier))
                self.assertEqual(
                    ["REG_RELEASE_DOCUMENT_ROLE"],
                    codes(replace(self.registry, profiles=profiles)),
                )
        for identifier in ("sdlc:prerelease", "operation:releasing-guide-notes"):
            with self.subTest(kept=identifier):
                profiles = (*self.registry.profiles, replace(first, id=identifier))
                self.assertEqual([], codes(replace(self.registry, profiles=profiles)))
        for role in (
            "Release",
            "Release Notes",
            "release-note",
            "Release/Notes",
            "Operations/Release",
            "Release.",
        ):
            with self.subTest(role=role):
                definition = {**(first.template_definition or {}), "role": role}
                neutral = replace(
                    first, id="operation:neutral", template_definition=definition
                )
                profiles = (*self.registry.profiles, neutral)
                self.assertEqual(
                    ["REG_RELEASE_DOCUMENT_ROLE"],
                    codes(replace(self.registry, profiles=profiles)),
                )

    def test_change_propagation_is_derived_from_written_relations(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts/validation"))
        import docs_relations

        entry = self.registry.relation_kinds["change_propagation"]
        self.assertEqual("derived", entry["reverse"])
        with TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "docs/03.specs/0990-sample"
            package.mkdir(parents=True)
            (package / "spec.md").write_text(
                '---\nartifact_id: "SPEC-0990"\n---\n\n# Sample\n\n'
                "## Acceptance Criteria\n\n### Criteria\n\n"
                "| ID | Observable result | Requirement ID |\n"
                "| --- | --- | --- |\n"
                "| AC-0990-01 | Sample | REQ-0001-FR-0002 |\n",
                encoding="utf-8",
            )
            (package / "plan.md").write_text(
                '---\nartifact_id: "SPEC-0990-PLAN-0001"\n'
                'parent_ids: ["SPEC-0990"]\n---\n\n# Sample Plan\n',
                encoding="utf-8",
            )
            affected = docs_relations.change_propagation("SPEC-0990", root)
            self.assertIn("SPEC-0990-PLAN-0001", affected)
            self.assertIn(
                "SPEC-0990",
                docs_relations.change_propagation("REQ-0001-FR-0002", root),
            )
            self.assertEqual(
                set(), docs_relations.change_propagation("SPEC-9999", root)
            )


if __name__ == "__main__":
    unittest.main()
