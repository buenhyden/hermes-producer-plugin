"""DOC-09: a Spec's Traceability table restates its own criteria and evidence."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
for path in (ROOT / "scripts/validation", ROOT / "scripts/lib"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import spec_evidence  # noqa: E402

SPEC = """## Acceptance Criteria

### Planned Evidence

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0001-01 | AC-0001-01 | x | automated-test | y |

## Failure Conditions

### Traceability

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0002 | ADR-0025 | AC-0001-01 | V-0001-01 |
"""
CRITERIA = {"AC-0001-01": "REQ-0001-FR-0002"}
DECLARED = {"REQ-0001-FR-0002", "ADR-0025", "AD-0001"}


class SpecTraceabilityTableTests(unittest.TestCase):
    def findings(self, text: str) -> list[str]:
        return spec_evidence.traceability_table_findings(
            "spec.md", text, CRITERIA, DECLARED
        )

    def test_coherent_table_passes(self) -> None:
        self.assertEqual([], self.findings(SPEC))

    def test_each_broken_cell_is_reported(self) -> None:
        cases = {
            "undeclared architecture": ("| ADR-0025 |", "| ADR-9999 |"),
            "unknown criterion": (
                "| AC-0001-01 | V-0001-01 |",
                "| AC-0001-09 | V-0001-01 |",
            ),
            "requirement not on the criterion": (
                "| REQ-0001-FR-0002 | ADR",
                "| REQ-0001-FR-0003 | ADR",
            ),
            "unknown verification": (
                "| AC-0001-01 | V-0001-01 |\n",
                "| AC-0001-01 | V-0001-09 |\n",
            ),
            "empty requirement": ("| REQ-0001-FR-0002 | ADR", "|  | ADR"),
            "truncated requirement": (
                "| REQ-0001-FR-0002 | ADR",
                "| REQ-0001-FR-000 | ADR",
            ),
            "requirement as architecture": ("| ADR-0025 |", "| REQ-0001-FR-0002 |"),
        }
        for name, (old, new) in cases.items():
            with self.subTest(case=name):
                text = SPEC.replace(old, new)
                self.assertNotEqual(SPEC, text)
                # An unknown criterion also orphans the verification and the
                # real criterion, so it reports three findings.
                expected = 3 if name == "unknown criterion" else 1
                self.assertEqual(expected, len(self.findings(text)))

    def test_criterion_without_row_and_foreign_verification_are_reported(
        self,
    ) -> None:
        two = SPEC.replace(
            "| V-0001-01 | AC-0001-01 | x | automated-test | y |\n",
            "| V-0001-01 | AC-0001-01 | x | automated-test | y |\n"
            "| V-0001-02 | AC-0001-02 | x | automated-test | y |\n",
        )
        criteria = {**CRITERIA, "AC-0001-02": "REQ-0001-FR-0002"}
        findings = spec_evidence.traceability_table_findings(
            "spec.md", two, criteria, DECLARED
        )
        self.assertEqual(["spec.md: Traceability has no row for AC-0001-02"], findings)
        foreign = (
            two.replace("| AC-0001-01 | V-0001-01 |\n", "| AC-0001-01 | V-0001-02 |\n")
            + "| REQ-0001-FR-0002 | ADR-0025 | AC-0001-02 | V-0001-02 |\n"
        )
        findings = spec_evidence.traceability_table_findings(
            "spec.md", foreign, criteria, DECLARED
        )
        self.assertEqual(1, len(findings))
        self.assertIn("V-0001-02 is not planned evidence for AC-0001-01", findings[0])

    def test_every_requirement_of_the_criterion_is_needed(self) -> None:
        criteria = {"AC-0001-01": "REQ-0001-FR-0002, REQ-0001-FR-0003"}
        findings = spec_evidence.traceability_table_findings(
            "spec.md", SPEC, criteria, DECLARED
        )
        self.assertEqual(1, len(findings))

    def test_architecture_must_be_a_disposition_owner_of_the_requirement(self) -> None:
        def findings(owners: dict[str, set[str]]) -> list[str]:
            return spec_evidence.traceability_table_findings(
                "spec.md", SPEC, CRITERIA, DECLARED, owners=owners
            )

        self.assertEqual([], findings({"REQ-0001-FR-0002": {"ADR-0025", "AD-0001"}}))
        # ADR-0025 is declared, but it is another Requirement's owner.
        wrong = findings(
            {"REQ-0001-FR-0002": {"AD-0001"}, "REQ-0001-FR-0003": {"ADR-0025"}}
        )
        self.assertEqual(1, len(wrong))
        self.assertIn("not a Disposition owner of REQ-0001-FR-0002", wrong[0])

    def test_blank_acceptance_cell_still_pairs(self) -> None:
        blank = SPEC.replace("| V-0001-01 | AC-0001-01 | x |", "| V-0001-01 |  | x |")
        self.assertEqual(1, len(self.findings(blank)))

    def test_older_planned_evidence_needs_only_the_id(self) -> None:
        older = SPEC.replace(
            "| Verification ID | Acceptance ID | Observable evidence |",
            "| Verification ID | Observable evidence | Extra |",
        ).replace("| V-0001-01 | AC-0001-01 | x |", "| V-0001-01 | x | x |")
        self.assertEqual([], self.findings(older))

    def test_short_planned_evidence_row_needs_only_the_id(self) -> None:
        short = SPEC.replace(
            "| V-0001-01 | AC-0001-01 | x | automated-test | y |",
            "| V-0001-01 | x | automated-test | y |",
        )
        self.assertEqual([], self.findings(short))

    def test_fenced_table_is_ignored(self) -> None:
        fenced = SPEC.replace("### Traceability", "```md\n### Traceability\n```", 1)
        self.assertEqual(1, len(self.findings(fenced)))

    def test_missing_table_is_reported(self) -> None:
        self.assertEqual(1, len(self.findings(SPEC.split("### Traceability")[0])))


if __name__ == "__main__":
    unittest.main()
