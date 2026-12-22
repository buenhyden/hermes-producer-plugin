"""An Incident reopens to investigating only while keeping its closure record."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.lib.document_contracts import load_registry_structure, validate_document
from scripts.lib.lifecycle_transitions import _evaluate_movement
from tests.template_contract.support.derived_workspace import needs_template_document  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PATH = "docs/05.operations/04.incidents/2026/inc-2026-0001-outage/incident.md"
CLOSED = (
    '---\nstatus: "resolved"\n'
    'resolved_at: "2026-08-23T12:30:00+09:00"\n'
    'resolution_evidence: "Service health checks passed."\n---\n# Outage\n'
)


class IncidentReopenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry_structure(
            ROOT / "docs/99.templates/registry.json"
        )
        if cls.registry is None or diagnostics:
            raise AssertionError(diagnostics)
        cls.profile = next(
            item for item in cls.registry.profiles if item.id == "operation:incident"
        )

    def movement(self, current: str, status: str):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / PATH
            target.parent.mkdir(parents=True)
            target.write_text(CLOSED, encoding="utf-8")
            for command in (
                ["git", "init", "-q"],
                ["git", "add", "."],
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "resolved",
                ],
            ):
                subprocess.run(command, cwd=root, check=True, capture_output=True)
            target.write_text(current, encoding="utf-8")
            return _evaluate_movement(
                self.registry, root, self.profile, PATH, "resolved", status
            )

    def test_reopen_keeps_closure_and_other_returns_fail(self) -> None:
        reopened = CLOSED.replace('status: "resolved"', 'status: "investigating"')
        self.assertIsNone(self.movement(reopened, "investigating"))
        erased = reopened.replace('resolved_at: "2026-08-23T12:30:00+09:00"\n', "")
        self.assertIsNotNone(self.movement(erased, "investigating"))
        # Only frontmatter counts: a body line that names a closure key is prose.
        noted = reopened + "resolution_evidence: noted again in the body.\n"
        self.assertIsNone(self.movement(noted, "investigating"))
        reopened_open = CLOSED.replace('status: "resolved"', 'status: "open"')
        self.assertIsNotNone(self.movement(reopened_open, "open"))

    @needs_template_document(
        "docs/05.operations/04.incidents/2026/inc-0001-pr-runner-isolation/incident.md"
    )
    def test_resolved_and_closed_incident_require_both_closure_fields(self) -> None:
        relative = "docs/05.operations/04.incidents/2026/inc-0001-pr-runner-isolation/incident.md"
        source = (ROOT / relative).read_text(encoding="utf-8")
        self.assertIn('status: "mitigated"', source)
        for status in ("resolved", "closed"):
            with self.subTest(status=status):
                candidate = source.replace(
                    'status: "mitigated"',
                    f'status: "{status}"\nresolved_at: "2026-10-16T12:30:00+09:00"\n'
                    'resolution_evidence: "Verified service recovery receipt"',
                    1,
                )
                valid = validate_document(
                    self.registry, path=relative, text=candidate, root=ROOT
                )
                self.assertFalse(
                    {finding.code for finding in valid}
                    & {"DOC_MISSING_KEY", "DOC_INVALID_SCALAR"},
                    valid,
                )
                missing = candidate.replace(
                    'resolved_at: "2026-10-16T12:30:00+09:00"\n', ""
                ).replace(
                    'resolution_evidence: "Verified service recovery receipt"\n', ""
                )
                findings = validate_document(
                    self.registry, path=relative, text=missing, root=ROOT
                )
                self.assertEqual(
                    {"resolved_at", "resolution_evidence"},
                    {
                        finding.expected
                        for finding in findings
                        if finding.code == "DOC_MISSING_KEY"
                    },
                )


if __name__ == "__main__":
    unittest.main()
