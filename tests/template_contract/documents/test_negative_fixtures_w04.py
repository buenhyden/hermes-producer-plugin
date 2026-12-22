"""W04 negative fixtures: stale authority, orphan Tasks and removed bodies."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
sys.path.insert(0, str(ROOT / "scripts/lib"))

import docs_relations  # noqa: E402
import spec_evidence  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ARCHIVED = "docs/98.archive/01.superseded/02.architecture/02.decisions"
SPEC = """---
type: "sdlc/spec"
status: "approved"
artifact_id: "SPEC-0001"
---
## Acceptance Criteria

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001-01 | One | {req} |

## References

### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0001 | {arch} | AC-0001-01 | V-0001-01 |
"""


class SupersededAuthorityTests(unittest.TestCase):
    def tree(self, *, req="REQ-0001-FR-0001", arch="AD-0001", normative="") -> Path:
        root = Path(self._tmp.name)
        (root / ARCHIVED).mkdir(parents=True)
        (root / ARCHIVED / "0025-x.md").write_text(
            '---\nartifact_id: "ADR-0025"\nstatus: "superseded"\n---\n',
            encoding="utf-8",
        )
        (root / "docs/03.specs/0001-x").mkdir(parents=True)
        (root / "docs/03.specs/0001-x/spec.md").write_text(
            SPEC.format(req=req, arch=arch), encoding="utf-8"
        )
        (root / "docs/01.requirements").mkdir(parents=True)
        (root / "docs/01.requirements/0001-r.md").write_text(
            f'---\nstatus: "approved"\n---\n## Constraints\n\n{normative}\n',
            encoding="utf-8",
        )
        (root / "docs/02.architecture").mkdir(parents=True)
        return root

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)

    def test_current_authority_passes(self) -> None:
        self.assertEqual([], docs_relations.superseded_reference_findings(self.tree()))

    def test_superseded_adr_in_a_spec_table_is_rejected(self) -> None:
        findings = docs_relations.superseded_reference_findings(
            self.tree(arch="ADR-0025")
        )
        self.assertEqual(1, len(findings), findings)
        self.assertIn("Normative and Evidence cites ADR-0025", findings[0])

    def test_superseded_adr_in_a_normative_section_is_rejected(self) -> None:
        root = self.tree()
        path = root / "docs/01.requirements/0001-r.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "## Constraints", "## Normative Links\n\n- ADR-0025\n\n## Constraints"
            ),
            encoding="utf-8",
        )
        findings = docs_relations.superseded_reference_findings(root)
        self.assertTrue(any("Normative section cites ADR-0025" in f for f in findings))

    def test_in_place_superseded_or_deprecated_adr_is_rejected(self) -> None:
        root = self.tree(arch="ADR-0030")
        decision = root / "docs/02.architecture/02.decisions/0030-x.md"
        decision.parent.mkdir()
        for metadata in (
            'artifact_id: "ADR-0030"\nstatus: "superseded"',
            'artifact_id: "ADR-0030"\nstatus: "deprecated"',
            "artifact_id: 'ADR-0030'\nstatus: superseded",
            "artifact_id: ADR-0030\nstatus : 'superseded'",
            'artifact_id: "ADR-0030"\nstatus\t: "deprecat\\u0065d"',
        ):
            with self.subTest(metadata=metadata):
                decision.write_text(
                    f"---\n{metadata}\n---\n",
                    encoding="utf-8",
                )
                findings = docs_relations.superseded_reference_findings(root)
                self.assertTrue(any("cites ADR-0030" in f for f in findings), findings)

    def test_body_text_cannot_supply_the_identity_of_a_superseded_document(
        self,
    ) -> None:
        root = self.tree(arch="ADR-0030")
        (root / ARCHIVED / "0025-x.md").write_text(
            '---\nartifact_id: "ADR-0025"\nstatus: "superseded"\n---\n'
            '\n```yaml\nartifact_id: "ADR-0030"\n```\n',
            encoding="utf-8",
        )
        self.assertEqual([], docs_relations.superseded_reference_findings(root))

    def test_readiness_runs_the_superseded_authority_check(self) -> None:
        readiness = (ROOT / "scripts/validation/readiness.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("superseded_reference_findings()", readiness)

    def test_lineage_prose_outside_authority_tables_is_allowed(self) -> None:
        root = self.tree(normative="ADR-0031 supersedes ADR-0025.")
        self.assertEqual([], docs_relations.superseded_reference_findings(root))


class ClonedTreeTests(unittest.TestCase):
    """A shared clone of this repository's HEAD, mutated in isolation."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.clone = Path(cls._tmp.name) / "clone"
        subprocess.run(
            ["git", "clone", "-q", "--shared", str(ROOT), str(cls.clone)],
            check=True,
            capture_output=True,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_orphan_task_named_by_no_work_unit_is_rejected(self) -> None:
        # Any approved single-Task package; none is named, so removing one is safe.
        package = next(
            (
                p.parent.parent
                for p in sorted(
                    (self.clone / "docs/03.specs").glob("*/01.tasks/tsk-0001-*.md")
                )
                if not list(p.parent.glob("tsk-0002-*.md"))
                and spec_evidence.current_execution_spec(
                    self.clone, p.parent.parent / "spec.md"
                )[0]
            ),
            None,
        )
        if package is None:
            self.skipTest("no live single-Task package to mutate")
        source = next((package / "01.tasks").glob("tsk-0001-*.md"))
        spec_id = f"SPEC-{package.name[:4]}"
        orphan = package / "01.tasks/tsk-0002-orphan.md"
        orphan.write_text(
            source.read_text(encoding="utf-8").replace(
                f"{spec_id}-TSK-0001", f"{spec_id}-TSK-0002"
            ),
            encoding="utf-8",
        )
        try:
            findings = spec_evidence.package_work_unit_findings(package / "spec.md")
        finally:
            orphan.unlink()
        self.assertTrue(
            any(
                f.endswith("tsk-0002-orphan.md: Task is named by no Work Unit")
                for f in findings
            ),
            findings,
        )

    def test_removed_body_breaks_its_inbound_reference(self) -> None:
        body = next((self.clone / "docs/01.requirements").glob("0001-*.md"))
        text = body.read_text(encoding="utf-8")
        body.unlink()
        try:
            result = subprocess.run(
                [sys.executable, "scripts/validation/documents.py", "cross-links"],
                cwd=self.clone,
                capture_output=True,
                text=True,
            )
        finally:
            body.write_text(text, encoding="utf-8")
        self.assertNotEqual(0, result.returncode)
        self.assertIn(body.name, result.stdout)


if __name__ == "__main__":
    unittest.main()
