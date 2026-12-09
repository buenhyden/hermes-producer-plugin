"""P04: local criteria and interface references keep one meaning owner."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from scripts.lib import document_contracts  # noqa: F401
from scripts.lib.document_identity import (
    check_requirement_identity,
    declared_requirement_ids,
    requirement_interface_data,
    scoped_acceptance_findings,
)
from scripts.lib.lifecycle_types import acceptance_identity
from scripts.lib.task_generation7_rows import CRITERION_ID

SOURCE_TREES = ()


def envelope(payload: str) -> str:
    return (
        "# Synthetic requirement\n\n"
        "## 문서 개요\n\n### 목적과 독자\n\nScope for a synthetic consumer.\n\n"
        "### 책임과 적용 범위\n\nThe owning Requirement states the need.\n\n"
        "## 내용 계약\n\n### 입력과 전제\n\nReviewed bounded input.\n\n"
        "### 본문과 규칙\n\n" + payload + "\n"
        "## 적용과 확인\n\n### 적용 방법\n\nUse the declared consumer.\n\n"
        "### 확인 기준\n\nCheck the bounded input.\n\n"
        "## 관계와 출처\n\n### 관련 문서\n\nNo additional authority.\n\n"
        "### 외부 근거\n\nSynthetic fixture; no external source.\n"
    )


class CommonIdentifierSemanticsTests(unittest.TestCase):
    def test_local_four_digit_criterion_is_valid_without_renumbering_legacy(self):
        self.assertIsNotNone(CRITERION_ID.fullmatch("AC-0001"))
        self.assertIsNotNone(CRITERION_ID.fullmatch("AC-0126-01"))
        for value in ("AC-1", "AC-001", "AC-00001", "AC-0001-1", "AC-0001\n"):
            with self.subTest(value=value):
                self.assertIsNone(CRITERION_ID.fullmatch(value))

    def test_new_common_requirement_rejects_if_as_an_independent_definition(self):
        identity = SimpleNamespace(
            profile_id="sdlc:requirement", stable_value="REQ-0001", path="fixture.md"
        )
        body = envelope(
            "#### Requirements\n\n##### Functional Requirements\n\n"
            "- **REQ-0001-IF-0001**: An independent interface requirement.\n"
        )
        findings = check_requirement_identity(identity, body)
        self.assertTrue(
            any("interface_refs" in item.message for item in findings), findings
        )

    def interface_source(self, rows=None):
        rows = (
            rows
            if rows is not None
            else "| REQ-0001-FR-0001 | agent-entry | Read the current governed entry. | REQ-0001-IF-0001 |\n"
        )
        return envelope(
            "#### Requirements\n\n##### Functional Requirements\n\n"
            "| Requirement ID | Statement | Rationale | Acceptance | Priority |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| REQ-0001-FR-0001 | Use the current entry. | One source. | AC-0001 | must |\n\n"
            "###### Interface References\n\n"
            "| Requirement ID | interface_refs | Interface contract | Legacy reference |\n"
            "| --- | --- | --- | --- |\n" + rows
        )

    def test_interfaces_have_one_functional_owner_and_retained_reference(self):
        source = self.interface_source()
        self.assertEqual(
            ({"REQ-0001-IF-0001": "REQ-0001-FR-0001"}, ()),
            requirement_interface_data(source),
        )
        self.assertEqual(
            {"REQ-0001-FR-0001", "REQ-0001-IF-0001"}, declared_requirement_ids(source)
        )
        identity = SimpleNamespace(
            profile_id="sdlc:requirement", stable_value="REQ-0001", path="fixture.md"
        )
        self.assertEqual((), check_requirement_identity(identity, source))

    def test_interface_references_preserve_native_symbol_or_path_spelling(self):
        for reference in ("grpc.Service/Call", "/v1/items", "SDK.Client.read"):
            with self.subTest(reference=reference):
                source = self.interface_source().replace("agent-entry", reference)
                self.assertEqual(
                    ({"REQ-0001-IF-0001": "REQ-0001-FR-0001"}, ()),
                    requirement_interface_data(source),
                )

    def test_invalid_interface_ownership_and_definitions_fail(self):
        good = "| REQ-0001-FR-0001 | agent-entry | Current entry contract. | REQ-0001-IF-0001 |\n"
        variants = (
            good.replace("FR-0001", "FR-0002"),
            good.replace("REQ-0001-IF", "REQ-0002-IF"),
            good + good,
            good + good.replace("agent-entry", "another-entry"),
            good.replace("Current entry contract.", "{{CONTRACT}}"),
            good.replace("FR-0001", "IF-0001"),
        )
        for rows in variants:
            with self.subTest(rows=rows):
                aliases, issues = requirement_interface_data(
                    self.interface_source(rows)
                )
                self.assertEqual({}, aliases)
                self.assertTrue(issues)

    def test_an_unknown_interface_reference_is_not_silently_declared(self):
        identity = SimpleNamespace(
            profile_id="sdlc:requirement", stable_value="REQ-0001", path="fixture.md"
        )
        source = self.interface_source().replace("Current entry", "Current entry")
        source = source.replace(
            "Read the current governed entry.", "Read REQ-0001-IF-0009."
        )
        findings = check_requirement_identity(identity, source)
        self.assertTrue(
            any(
                "no explicit interface_refs owner" in finding.message
                for finding in findings
            ),
            findings,
        )
        self.assertNotIn("REQ-0001-IF-0009", declared_requirement_ids(source))

    def test_scoped_criterion_identity_preserves_display_and_rejects_foreign_scope(
        self,
    ):
        expected = ("SPEC-0126", "AC-0001")
        self.assertEqual(expected, acceptance_identity("SPEC-0126", "AC-0001"))
        self.assertEqual(expected, acceptance_identity("SPEC-0126", "AC-0126-01"))
        self.assertNotEqual(expected, acceptance_identity("SPEC-0127", "AC-0001"))
        for value in ("AC-0097-01", "AC-001", "AC-0000", "AC-0001\n"):
            with self.subTest(value=value):
                self.assertIsNone(acceptance_identity("SPEC-0126", value))

    def test_actual_spec_metadata_binds_local_criteria_and_detects_display_collisions(
        self,
    ):
        source = '---\nartifact_id: "SPEC-0126"\n---\n\n' + envelope("A bounded Spec.")
        self.assertEqual((), scoped_acceptance_findings(source, ["AC-0001", "AC-0002"]))
        for identifiers in (["AC-0001", "AC-0126-01"], ["AC-0127-01"], ["AC-0000"]):
            with self.subTest(identifiers=identifiers):
                self.assertTrue(scoped_acceptance_findings(source, identifiers))
        foreign = source.replace("SPEC-0126", "SPEC-0127")
        self.assertEqual((), scoped_acceptance_findings(foreign, ["AC-0001"]))
        self.assertTrue(scoped_acceptance_findings(foreign, ["AC-0126-01"]))


if __name__ == "__main__":
    unittest.main()
