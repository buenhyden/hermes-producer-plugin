"""A Plan's Work Unit dependencies name known Work Units and form no cycle."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
sys.path.insert(0, str(ROOT / "scripts/lib"))

from spec_evidence_rows import work_unit_dependency_findings  # noqa: E402

PLAN = Path("plan.md")


def rows(*pairs: tuple[str, str]) -> list[list[str]]:
    """Six-column generation-10 Work Unit rows: only the ID and Dependencies matter."""
    return [
        [unit, "AC-0001-01", "work", deps, "task", "V-0001-01"] for unit, deps in pairs
    ]


class WorkUnitDependencyTests(unittest.TestCase):
    def test_a_known_acyclic_graph_passes(self) -> None:
        graph = rows(("WU1", "none"), ("WU2", "WU1"), ("WU3", "WU1, WU2; SPEC-0098"))
        self.assertEqual(work_unit_dependency_findings(PLAN, graph), [])

    def test_work_of_another_spec_is_not_a_local_work_unit(self) -> None:
        graph = rows(("`WU1`", "SPEC-0098 WU7; SPEC-0098-WU2"), ("WU2", "WU1"))
        self.assertEqual(work_unit_dependency_findings(PLAN, graph), [])

    def test_an_unknown_work_unit_is_rejected(self) -> None:
        self.assertEqual(
            work_unit_dependency_findings(PLAN, rows(("WU1", "none"), ("WU2", "WU9"))),
            ["plan.md: WU2 depends on unknown Work Unit WU9"],
        )

    def test_a_cycle_is_rejected(self) -> None:
        graph = rows(("WU1", "WU3"), ("WU2", "WU1"), ("WU3", "WU2"))
        findings = work_unit_dependency_findings(PLAN, graph)
        self.assertEqual(len(findings), 1, findings)
        self.assertIn("plan.md: Work Unit dependencies form a cycle", findings[0])

    def test_a_self_dependency_is_rejected(self) -> None:
        findings = work_unit_dependency_findings(PLAN, rows(("WU1", "WU1")))
        self.assertEqual(
            findings, ["plan.md: Work Unit dependencies form a cycle: WU1 -> WU1"]
        )


if __name__ == "__main__":
    unittest.main()
