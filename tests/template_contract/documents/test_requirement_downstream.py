"""DOC-09: the Requirement's Verification Links owners derive from the AD."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "scripts/validation") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts/validation"))

import docs_relations  # noqa: E402
import importlib.util  # noqa: E402
from tests.template_contract.support.derived_workspace import (  # noqa: E402
    absent_in_derived,
    needs_template_document,
)

TEMPLATE_REQ = "docs/01.requirements/0001-agentic-sdlc-template-governance.md"

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

_SPEC = importlib.util.spec_from_file_location(
    "derive_requirement_owners", ROOT / "scripts/docs/derive-requirement-owners.py"
)
derive_owners = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(derive_owners)

REQ = "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
AD = "docs/02.architecture/01.descriptions/0001-agentic-sdlc-documentation-architecture.md"


class RequirementDownstreamTests(unittest.TestCase):
    def copy(self, directory: str) -> Path:
        root = Path(directory)
        for relative in (REQ, AD, docs_relations.REGISTRY):
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, root / relative)
        decisions = root / "docs/02.architecture/02.decisions"
        decisions.mkdir(parents=True)
        for adr in (ROOT / "docs/02.architecture/02.decisions").glob("0*.md"):
            shutil.copy2(adr, decisions / adr.name)
        return root

    def test_live_tables_agree(self) -> None:
        self.assertEqual([], docs_relations.downstream_findings(ROOT))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_owner_drift_and_unknown_owner_are_reported_and_rewritten(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            req = root / REQ
            text = req.read_text(encoding="utf-8")
            drifted = text.replace(
                "| REQ-0001-FR-0020 | AD-0001, ADR-0003 |",
                "| REQ-0001-FR-0020 | AD-0001, ADR-0099 |",
            )
            self.assertNotEqual(text, drifted)
            req.write_text(drifted, encoding="utf-8")
            findings = docs_relations.downstream_findings(root)
            self.assertEqual(1, len(findings))
            self.assertIn("REQ-0001-FR-0020", findings[0])
            derive_owners.derive(root)
            self.assertEqual([], docs_relations.downstream_findings(root))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_retired_owner_in_the_ad_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            (
                root
                / "docs/02.architecture/02.decisions/0003-template-distribution-boundary.md"
            ).unlink()
            findings = docs_relations.downstream_findings(root)
            self.assertTrue(any("ADR-0003" in item for item in findings))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_missing_row_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            req = root / REQ
            lines = [
                line
                for line in req.read_text(encoding="utf-8").splitlines(keepends=True)
                if not line.startswith("| REQ-0001-IF-0004 |")
            ]
            req.write_text("".join(lines), encoding="utf-8")
            self.assertTrue(docs_relations.downstream_findings(root))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_the_pair_comes_from_the_registry_not_fixed_paths(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            moved = root / "docs/02.architecture/01.descriptions/0007-renamed.md"
            (root / AD).rename(moved)
            text = moved.read_text(encoding="utf-8")
            moved.write_text(
                text.replace('artifact_id: "AD-0001"', 'artifact_id: "AD-0007"', 1),
                encoding="utf-8",
            )
            pair = docs_relations.relation_pair(root)
            self.assertEqual((REQ, moved.relative_to(root).as_posix(), "AD-0007"), pair)
            self.assertIn("AD-0007", docs_relations.current_owners(root))
            self.assertNotIn("AD-0001", docs_relations.current_owners(root))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_a_second_requirement_is_checked_against_its_own_rows(self) -> None:
        template = (
            ROOT
            / "docs/99.templates/02.templates/01.requirements/requirement-package.template.md"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            second = root / "docs/01.requirements/0002-second.md"
            shutil.copy2(template, second)
            # The template declares no requirement, so it owns no Disposition rows
            # and REQ-0001 keeps all of them.
            self.assertEqual([], docs_relations.downstream_findings(root))
            path = root / REQ
            text = path.read_text(encoding="utf-8")
            drifted = text.replace(
                "| REQ-0001-FR-0002 | AD-0001, ADR-0001,",
                "| REQ-0001-FR-0002 | ADR-0001,",
                1,
            )
            self.assertNotEqual(text, drifted)
            path.write_text(drifted, encoding="utf-8")
            findings = docs_relations.downstream_findings(root)
            self.assertTrue(any("REQ-0001-FR-0002" in f for f in findings), findings)

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_two_architecture_descriptions_with_the_table_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            target = root / "docs/02.architecture/01.descriptions/0002-second.md"
            shutil.copy2(root / AD, target)
            text = target.read_text(encoding="utf-8")
            target.write_text(
                text.replace('artifact_id: "AD-0001"', 'artifact_id: "AD-0002"'),
                encoding="utf-8",
            )
            findings = docs_relations.downstream_findings(root)
            self.assertTrue(
                any("ambiguous: 2 current" in f for f in findings), findings
            )

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_a_fenced_heading_and_an_unquoted_identity_are_read_correctly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            second = root / "docs/02.architecture/01.descriptions/0002-fenced.md"
            second.write_text(
                "---\nartifact_id: AD-0002\n---\n\n```\n#### Requirement Disposition\n```\n",
                encoding="utf-8",
            )
            path = root / AD
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    'artifact_id: "AD-0001"', "artifact_id: AD-0001", 1
                ),
                encoding="utf-8",
            )
            pair = docs_relations.relation_pair(root)
            self.assertEqual((REQ, AD, "AD-0001"), pair)

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_a_requirement_without_an_ad_is_silent(self) -> None:
        # A new derived project carries a Requirement before any Architecture
        # Description (the bootstrap writes one); that is not drift.
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            (root / AD).unlink()
            self.assertEqual([], docs_relations.downstream_findings(root))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_disposition_rows_without_a_requirement_fail_closed(self) -> None:
        for name in ("deleted", "renamed off the target glob"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                root = self.copy(d)
                if name == "deleted":
                    (root / REQ).unlink()
                else:
                    (root / REQ).rename(root / "docs/01.requirements/requirement.md")
                findings = docs_relations.downstream_findings(root)
                self.assertTrue(
                    any("no current Requirement" in f for f in findings), findings
                )

    def test_absent_documents_agree_between_check_and_generator(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            registry = root / docs_relations.REGISTRY
            registry.parent.mkdir(parents=True)
            shutil.copy2(ROOT / docs_relations.REGISTRY, registry)
            self.assertEqual([], docs_relations.downstream_findings(root))
            derive_owners.derive(root)

    def test_spec_consumers_are_derived_and_never_written(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, requirement in (
                ("0001-a", "REQ-0001-FR-0012"),
                ("0002-b", "REQ-0001-FR-0002"),
                ("0003-c", "REQ-0001-FR-0001 to 0002"),
            ):
                spec = root / "docs/03.specs" / name / "spec.md"
                spec.parent.mkdir(parents=True)
                spec.write_text(
                    "## Acceptance Criteria\n\n### Criteria\n\n"
                    "| ID | Observable result | Requirement ID |\n"
                    f"| --- | --- | --- |\n| AC-{name[:4]}-01 | Seen | {requirement} |\n",
                    encoding="utf-8",
                )
            consumers = docs_relations.spec_consumers(root)
        self.assertEqual({"SPEC-0001"}, consumers["REQ-0001-FR-0012"])
        self.assertEqual({"SPEC-0002", "SPEC-0003"}, consumers["REQ-0001-FR-0002"])
        self.assertEqual({"SPEC-0003"}, consumers["REQ-0001-FR-0001"])
        cases = {
            "directory": "[SPEC-0064](../03.specs/0064-workspace-master-adoption/)",
            "plan": "[plan](../03.specs/0064-workspace-master-adoption/plan.md)",
            "spec": "[spec](../03.specs/0064-workspace-master-adoption/spec.md)",
            "bare ID": "SPEC-0064 verified it",
        }
        for name, citation in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as directory:
                if absent_in_derived(TEMPLATE_REQ):
                    self.skipTest(f"template document not held here: {TEMPLATE_REQ}")
                root = self.copy(directory)
                (root / "docs/03.specs/0064-workspace-master-adoption").mkdir(
                    parents=True
                )
                path = root / REQ
                text = path.read_text(encoding="utf-8")
                # The Verification Links row, not the core requirements index.
                start = text.index("### Verification Links")
                row = next(
                    line
                    for line in text[start:].splitlines()
                    if line.startswith("| REQ-0001-FR-0012")
                )
                path.write_text(
                    text[:start]
                    + text[start:].replace(row, row[:-2] + "; " + citation + " |", 1),
                    encoding="utf-8",
                )
                findings = docs_relations.downstream_findings(root)
                self.assertTrue(
                    any("names live SPEC-0064" in f for f in findings), findings
                )
        for evidence in (
            "[receipt](../03.specs/0064-workspace-master-adoption/tasks/x.md#r)",
            "SPEC-0064-TSK-0002",
            "SPEC-0064 Task 6 recorded verification",
            "SPEC-0064 task 6 and SPEC-0064 Tasks 7 and 8",
            "[SPEC-0064 Task 6 receipt](../03.specs/0064-a/tasks/tsk-0006.md)",
        ):
            with self.subTest(evidence=evidence):
                self.assertEqual(set(), docs_relations.named_specs(evidence))

    def test_every_citation_form_of_a_live_spec_is_seen(self) -> None:
        references = docs_relations.reference_definitions(
            "[s64]: ../03.specs/0064-workspace-master-adoption/spec.md\n"
        )
        for citation in (
            "SPEC-0064-PLAN-0001",
            "SPEC-0064 (Git history)",
            "[the adoption package][s64]",
            "[s64]",
            "<a href=../03.specs/0064-workspace-master-adoption/plan.md>plan</a>",
            "<../03.specs/0064-workspace-master-adoption/spec.md>",
            '<a href="../03.specs/0064-workspace-master-adoption/">package</a>',
            "[spec](../03.specs/0064-workspace-master-adoption/tasks/../spec.md)",
        ):
            with self.subTest(citation=citation):
                self.assertEqual(
                    {"0064"}, docs_relations.named_specs(citation, references)
                )

    def test_reverse_lookup_cli_rejects_unknown_or_missing_ids(self) -> None:
        script = ROOT / "scripts/validation/docs_relations.py"
        run = lambda *args: subprocess.run(  # noqa: E731
            [sys.executable, str(script), *args],
            capture_output=True,
            text=True,
            check=False,
        )
        # Read whichever packages are live, so removing one never fails this.
        derived = docs_relations.spec_consumers()
        requirement = sorted(derived)[0]
        found = run("--consumers", requirement)
        self.assertEqual(0, found.returncode, found.stdout)
        self.assertEqual(sorted(derived[requirement]), found.stdout.split())
        self.assertNotEqual(0, run("--propagation", "NOPE-1").returncode)
        self.assertNotEqual(0, run("--consumers").returncode)
        # A Spec is a relation node, not a requirement with Spec consumers.
        spec = sorted(derived[requirement])[0]
        self.assertNotEqual(0, run("--consumers", spec).returncode)
        self.assertEqual(0, run("--propagation", spec).returncode)

    def test_absent_documents_report_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual([], docs_relations.downstream_findings(Path(directory)))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_requirement_missing_from_both_tables_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            for relative in (REQ, AD):
                path = root / relative
                lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
                path.write_text(
                    "".join(
                        l for l in lines if not l.startswith("| REQ-0001-IF-0004 |")
                    ),
                    encoding="utf-8",
                )
            findings = docs_relations.downstream_findings(root)
            self.assertTrue(
                any("no row for REQ-0001-IF-0004" in item for item in findings)
            )

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_duplicate_owner_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            path = root / AD
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "| REQ-0001-IF-0004 | ADR-0014 |",
                    "| REQ-0001-IF-0004 | ADR-0014, ADR-0014 |",
                ),
                encoding="utf-8",
            )
            findings = docs_relations.downstream_findings(root)
            self.assertTrue(any("twice" in item for item in findings))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_requirement_in_two_rows_or_undeclared_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            for relative in (REQ, AD):
                path = root / relative
                text = path.read_text(encoding="utf-8")
                changed = text.replace(
                    "| REQ-0001-IF-0004 |", "| REQ-0001-IF-0004, REQ-0001-FR-0020 |"
                ).replace(
                    "| REQ-0001-FR-0020 |", "| REQ-0001-FR-0020, REQ-0001-FR-0099 |"
                )
                self.assertNotEqual(text, changed)
                path.write_text(changed, encoding="utf-8")
            findings = docs_relations.downstream_findings(root)
            self.assertTrue(any("REQ-0001-FR-0020 in two rows" in f for f in findings))
            self.assertTrue(any("REQ-0001-FR-0099" in f for f in findings))

    @needs_template_document(
        "docs/01.requirements/0001-agentic-sdlc-template-governance.md"
    )
    def test_missing_table_and_short_row_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            path = root / AD
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("#### Requirement Disposition", "#### Renamed"),
                encoding="utf-8",
            )
            self.assertIn("missing", docs_relations.downstream_findings(root)[0])
            path.write_text(
                text.replace("| REQ-0001-IF-0004 | ADR-0014 |", "| REQ-0001-IF-0004 |"),
                encoding="utf-8",
            )
            self.assertIn("three cells", docs_relations.downstream_findings(root)[0])

    def test_escaped_pipe_survives_a_rewrite(self) -> None:
        self.assertEqual(["a \\| b", "c"], docs_relations.split_row("| a \\| b | c |"))

    def test_readiness_runs_both_checks(self) -> None:
        source = (ROOT / "scripts/validation/readiness.py").read_text(encoding="utf-8")
        self.assertIn("docs_relations.downstream_findings()", source)
        self.assertIn("validate_spec_traceability_coherence", source)

    def test_fenced_heading_is_not_the_table(self) -> None:
        text = (
            "```markdown\n### Verification Links\n\n| A | B | C |\n| --- | --- | --- |\n"
            "| x | y | z |\n```\n\n### Verification Links\n\n| A | B | C |\n"
            "| --- | --- | --- |\n| real | owners | evidence |\n"
        )
        self.assertEqual(
            "real", docs_relations.table(text, "### Verification Links")[1][0][0]
        )


if __name__ == "__main__":
    unittest.main()
