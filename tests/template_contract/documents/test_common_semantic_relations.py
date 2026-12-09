"""P04: explicit relation purposes drive actual graph validation and export."""

from __future__ import annotations

from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from tests.template_contract.documents.test_common_identifier_semantics import envelope
from tests.template_contract.documents import (
    test_common_identifier_semantics as identifier_fixture,
)
from scripts.validation import docs_relations
from scripts.lib.common_document import envelope_findings

ROOT = Path(__file__).resolve().parents[3]
SOURCE_TREES = ()


class CommonSemanticRelationTests(unittest.TestCase):
    def fixture(self, directory, rows):
        root = Path(directory)
        contract = "docs/99.templates/01.contracts/common-document-contract.json"
        (root / contract).parent.mkdir(parents=True)
        shutil.copy2(ROOT / contract, root / contract)
        (root / "target.md").write_text(
            '---\ntitle: "Target"\nversion: "1.0.0"\ntype: "sdlc/requirement"\n'
            'status: "approved"\nowner: "Product Manager"\nupdated: "2026-11-20"\n'
            'artifact_id: "REQ-0001"\n---\n\n# Target\n\n'
            "- **REQ-0001-FR-0001**: A bounded need.\n",
            encoding="utf-8",
        )
        source = envelope("#### Fixture payload\n\nBounded source.\n")
        table = "| Relation | Target | Purpose |\n| --- | --- | --- |\n" + rows
        source = source.replace("No additional authority.", table)
        (root / "source.md").write_text(source, encoding="utf-8")
        return root

    def test_existing_relation_leaf_rejects_an_unknown_semantic_kind(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(
                directory, "| invented | [target](target.md) | A bounded purpose. |\n"
            )
            issues = docs_relations.downstream_findings(root)
            self.assertTrue(
                any("COMMON_RELATION_KIND" in issue for issue in issues), issues
            )

    def test_commonmark_outer_heading_variants_keep_their_actual_relation_edges(self):
        for heading in ("### 관련 문서 ###", "  ### 관련 문서"):
            with (
                self.subTest(heading=heading),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = self.fixture(
                    directory, "| requires | REQ-0001 | The owning need. |\n"
                )
                path = root / "source.md"
                source = path.read_text(encoding="utf-8").replace(
                    "### 관련 문서\n", heading + "\n"
                )
                self.assertEqual([], envelope_findings(source, root=root))
                path.write_text(source, encoding="utf-8")
                edges, issues = docs_relations.semantic_relations(root)
                self.assertEqual([], issues)
                self.assertEqual(
                    [("requires", "REQ-0001", "The owning need.")],
                    [(edge["kind"], edge["target"], edge["purpose"]) for edge in edges],
                )

    def test_canonical_kinds_export_actual_purposes_and_targets_without_http(self):
        rows = (
            "".join(
                f"| {kind} | [target](target.md#target) | Purpose for {kind}. |\n"
                for kind in (
                    "requires",
                    "designs",
                    "implements",
                    "verifies",
                    "operates",
                    "defines",
                )
            )
            + "| cites | [source](https://example.invalid/source) | An external primary source. |\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, rows)
            with patch("urllib.request.urlopen", side_effect=AssertionError("No HTTP")):
                edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], issues)
            self.assertEqual(7, len(edges))
            self.assertEqual("target.md#target", edges[0]["target"])
            self.assertEqual("Purpose for requires.", edges[0]["purpose"])
            self.assertEqual("https://example.invalid/source", edges[-1]["target"])

    def test_unsafe_missing_and_unbound_targets_fail(self):
        for target in (
            "[target](missing.md)",
            "[target](target.md#missing)",
            "[target](../outside.md)",
            "[target](/etc/passwd)",
            "[target](%2e%2e/outside.md)",
            "[target](file:///etc/passwd)",
            "[target](javascript:alert)",
            "[target](https://example.invalid/source)",
            "REQ-9999",
            "target.md",
            "AC-0001",
            "{{TARGET}}",
            "",
        ):
            with (
                self.subTest(target=target),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = self.fixture(
                    directory, f"| requires | {target} | A bounded purpose. |\n"
                )
                _edges, issues = docs_relations.semantic_relations(root)
                self.assertTrue(
                    any("COMMON_RELATION_TARGET" in issue for issue in issues), issues
                )

    def test_known_artifact_and_reference_link_resolve(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(
                directory,
                "| defines | REQ-0001-FR-0001 | The owning need. |\n"
                "| requires | [target][owned] | The concrete owner. |\n",
            )
            with (root / "source.md").open("a", encoding="utf-8") as stream:
                stream.write("\n[owned]: target.md#target\n")
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], issues)
            self.assertEqual(
                ["REQ-0001-FR-0001", "target.md#target"],
                [edge["target"] for edge in edges],
            )

    def test_retained_interface_target_and_existing_reverse_lookup_share_one_owner(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(
                directory,
                "| requires | REQ-0001-IF-0001 | The retained interface reference. |\n",
            )
            docs = root / "docs/01.requirements"
            docs.mkdir(parents=True)
            source = (
                identifier_fixture.CommonIdentifierSemanticsTests().interface_source()
            )
            (docs / "requirement.md").write_text(source, encoding="utf-8")
            (root / "target.md").unlink()
            self.assertTrue(
                docs_relations.known_artifact(
                    "REQ-0001-IF-0001", root, requirement_only=True
                )
            )
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], issues)
            self.assertEqual("REQ-0001-FR-0001", edges[0]["target"])

    def test_empty_purpose_and_duplicate_edge_fail(self):
        for rows, code in (
            ("| requires | REQ-0001 | |\n", "COMMON_RELATION_PURPOSE"),
            ("| requires | REQ-0001 | TODO |\n", "COMMON_RELATION_PURPOSE"),
            ("| requires | REQ-0001 | One. |\n" * 2, "duplicate relation edge"),
        ):
            with self.subTest(rows=rows), tempfile.TemporaryDirectory() as directory:
                root = self.fixture(directory, rows)
                _edges, issues = docs_relations.semantic_relations(root)
                self.assertTrue(any(code in issue for issue in issues), issues)

    def test_declared_relation_table_cannot_omit_its_purpose_column(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, "| requires | REQ-0001 | A need. |\n")
            path = root / "source.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "| Relation | Target | Purpose |\n| --- | --- | --- |\n| requires | REQ-0001 | A need. |",
                    "| Relation | Target |\n| --- | --- |\n| requires | REQ-0001 |",
                ),
                encoding="utf-8",
            )
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], edges)
            self.assertTrue(
                any("COMMON_RELATION_COLUMNS" in issue for issue in issues), issues
            )

    def test_target_symlink_is_rejected_before_following_its_contents(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryDirectory() as outside,
        ):
            root = self.fixture(
                directory, "| requires | [target](linked.bin) | A bounded need. |\n"
            )
            secret = Path(outside) / "outside.bin"
            secret.write_text("outside bytes", encoding="utf-8")
            (root / "linked.bin").symlink_to(secret)
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], edges)
            self.assertTrue(any("symlink" in issue for issue in issues), issues)

    def test_navigation_and_payload_tables_do_not_acquire_relation_meaning(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, "")
            path = root / "source.md"
            source = path.read_text(encoding="utf-8").replace(
                "Bounded source.",
                "| Relation | Target | Purpose |\n| --- | --- | --- |\n"
                "| invented | [bad](missing.md) | Payload example. |\n\n[Navigation](target.md)",
            )
            path.write_text(source, encoding="utf-8")
            self.assertEqual(([], []), docs_relations.semantic_relations(root))

    def test_scoped_local_acceptance_targets_use_the_actual_owning_spec(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(
                directory, "| verifies | AC-0001 | The owning acceptance. |\n"
            )
            for number in (1, 2):
                (root / f"spec{number}.md").write_text(
                    f'---\nartifact_id: "SPEC-{number:04d}"\n---\n\n# Spec\n\n'
                    "## Acceptance Criteria\n\n| Criterion | Meaning |\n| --- | --- |\n"
                    "| AC-0001 | Its own criterion. |\n",
                    encoding="utf-8",
                )
            path = root / "source.md"
            source = '---\nartifact_id: "SPEC-0001-TSK-0001"\n---\n\n' + path.read_text(
                encoding="utf-8"
            )
            path.write_text(source, encoding="utf-8")
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], issues)
            self.assertEqual("SPEC-0001::AC-0001", edges[0]["target"])
            path.write_text(
                source.replace("| AC-0001 |", "| SPEC-0002::AC-0001 |"),
                encoding="utf-8",
            )
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], issues)
            self.assertEqual("SPEC-0002::AC-0001", edges[0]["target"])
            (root / "spec1.md").unlink()
            path.write_text(source, encoding="utf-8")
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], edges)
            self.assertTrue(any("owning Spec" in issue for issue in issues), issues)

    def test_retained_display_criterion_resolves_through_its_explicit_spec(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(
                directory,
                "| verifies | SPEC-0002::AC-0002-01 | Retained criterion meaning. |\n",
            )
            (root / "spec2.md").write_text(
                '---\nartifact_id: "SPEC-0002"\n---\n\n# Spec\n\n'
                "## Acceptance Criteria\n\n| ID | Meaning |\n| --- | --- |\n"
                "| AC-0002-01 | Its retained criterion. |\n",
                encoding="utf-8",
            )
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], issues)
            self.assertEqual("SPEC-0002::AC-0001", edges[0]["target"])

    def test_fenced_acceptance_example_cannot_declare_a_real_criterion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(
                directory,
                "| verifies | SPEC-0001::AC-9999 | A declared acceptance only. |\n",
            )
            (root / "spec.md").write_text(
                '---\nartifact_id: "SPEC-0001"\n---\n\n# Spec\n\n'
                "```md\n## Acceptance Criteria\n\n| ID | Meaning |\n| --- | --- |\n"
                "| AC-9999 | Example only. |\n```\n\n"
                "## Acceptance Criteria\n\n| ID | Meaning |\n| --- | --- |\n"
                "| AC-0001 | Actual criterion. |\n",
                encoding="utf-8",
            )
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], edges)
            self.assertTrue(any("owning Spec" in issue for issue in issues), issues)
            path = root / "source.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "SPEC-0001::AC-9999", "SPEC-0001::AC-0001"
                ),
                encoding="utf-8",
            )
            edges, issues = docs_relations.semantic_relations(root)
            self.assertEqual([], issues)
            self.assertEqual("SPEC-0001::AC-0001", edges[0]["target"])


if __name__ == "__main__":
    unittest.main()
