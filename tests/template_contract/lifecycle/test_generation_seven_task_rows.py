"""Generation-seven Task rows keep evidence identities and decisions distinct."""

from __future__ import annotations

import unittest
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch


EVIDENCE = """## Evidence
| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0180-04 | WU4 | Unit verification | `python3 -m unittest` | FAIL | frozen run 1 | true | none |
| EVD-0002 | AC-0180-04 | WU4 | Unit verification | `python3 -m unittest` | PASS | frozen run 2 | true | EVD-0001 |
| EVD-0003 | AC-0180-04 | WU4 | Independent review | review of same input and guarantee | PASS | reviewer receipt | true | EVD-0001 |

## Criterion Acceptance
| Criterion | Acceptance | Evidence | Decision | Current Owner |
| --- | --- | --- | --- | --- |
| AC-0180-04 | accepted | SPEC-0180-TSK-0004::EVD-0002; SPEC-0180-TSK-0004::EVD-0003 | Later pass and independent review cover the retained failure | Platform Engineer |
"""

TASK = (
    """---
type: "sdlc/task"
artifact_id: "SPEC-0180-TSK-0004"
parent_ids: ["SPEC-0180-PLAN-0001"]
status: "draft"
---
## Work Log
Planned work.
"""
    + EVIDENCE
    + """
## Review and Completion
Independent review will resolve EVD-0001 through EVD-0002 for the same guarantee.
"""
)

COMPLETED = (
    TASK.replace('status: "draft"', 'status: "completed"')
    .replace(
        "| EVD-0003 | AC-0180-04 | WU4 | Independent review | review of same input and guarantee | PASS | reviewer receipt | true | EVD-0001 |",
        "| EVD-0003 | AC-0180-04 | WU4 | Independent review | review of same input and guarantee | PASS | reviewer receipt | true | none |",
    )
    .replace(
        "SPEC-0180-TSK-0004::EVD-0002; SPEC-0180-TSK-0004::EVD-0003",
        "EVD-0002; EVD-0003",
    )
    .replace(
        "Later pass and independent review cover the retained failure",
        "EVD-0001 is resolved by EVD-0002 for the same guarantee; EVD-0003 independently reviewed it",
    )
)


class GenerationSevenTaskRowTests(unittest.TestCase):
    def test_h3_receipt_stops_at_adjacent_sibling_and_rejects_wrong_parent(
        self,
    ) -> None:
        from scripts.lib.task_generation7_rows import section_h3

        body = (
            "## Inputs and Authorization\n"
            "### Lifecycle Authorizations\n"
            "| Artifact | Path | Approving instruction | Authority | Evidence |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| SPEC-0180 | draft -> approved | actual user reply | boundary | Task 1 |\n"
            "### Archive Authorization\n"
            "| Field | Value |\n"
            "| --- | --- |\n"
            "| Unit | retained root |\n"
            "## Work Log\n### Lifecycle Authorizations\nwrong parent\n"
        )
        receipt = section_h3(
            body, "Inputs and Authorization", "Lifecycle Authorizations"
        )
        self.assertIsNotNone(receipt)
        assert receipt is not None
        self.assertIn("SPEC-0180", receipt)
        self.assertNotIn("Archive Authorization", receipt)
        self.assertNotIn("| Unit |", receipt)
        self.assertIsNone(
            section_h3(body, "Review and Completion", "Lifecycle Authorizations")
        )

    def test_exact_evidence_and_acceptance_rows_preserve_local_and_qualified_ids(
        self,
    ) -> None:
        from scripts.lib.task_generation7 import criterion_rows_v7, evidence_rows_v7

        observations, evidence_valid = evidence_rows_v7(EVIDENCE)
        decisions, criteria_valid = criterion_rows_v7(EVIDENCE)
        self.assertTrue(evidence_valid)
        self.assertTrue(criteria_valid)
        self.assertEqual(
            ["EVD-0001", "EVD-0002", "EVD-0003"], [row.evidence for row in observations]
        )
        self.assertEqual(["true"] * 3, [row.required for row in observations])
        self.assertEqual("EVD-0001", observations[1].resolves)
        self.assertEqual("AC-0180-04", decisions[0].criterion)
        self.assertEqual("accepted", decisions[0].acceptance)
        self.assertIn("SPEC-0180-TSK-0004::EVD-0002", decisions[0].evidence)

    def test_required_boolean_and_evidence_header_are_exact(self) -> None:
        from scripts.lib.task_evidence import effective_task
        from scripts.lib.task_generation7 import evidence_rows_v7

        self.assertFalse(
            evidence_rows_v7(EVIDENCE.replace("| Required |", "| Mandatory |", 1))[1]
        )
        for source in (
            EVIDENCE.replace("| true | none |", "| yes | none |", 1),
            EVIDENCE.replace(
                "| FAIL | frozen run 1 |", "| UNKNOWN | frozen run 1 |", 1
            ),
        ):
            with self.subTest(source=source.splitlines()[1:4]):
                self.assertFalse(
                    effective_task(
                        TASK.replace(EVIDENCE, source), generation="7.0.0"
                    ).valid
                )

    def test_evidence_location_resolves_same_document_fragment_and_revision(
        self,
    ) -> None:
        from scripts.lib.task_evidence import effective_task

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "docs/03.specs/0180-fixture"
            path = package / "01.tasks/tsk-0004-proof.md"
            path.parent.mkdir(parents=True)
            (package / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | Verify proof | none | Task 4 | unit check |\n",
                encoding="utf-8",
            )
            source = (
                COMPLETED.replace(
                    "frozen run 1", "[Observation details](#observation-details)"
                )
                + "\n### Observation details\nThe exact local proof is retained.\n"
            )
            path.write_text(source, encoding="utf-8")
            current = effective_task(source, generation="7.0.0", root=root, path=path)
            self.assertTrue(current.valid, current.issues)
            for target in ("#missing-anchor", "../outside.md", "file:///etc/passwd"):
                with self.subTest(target=target):
                    invalid = source.replace("#observation-details", target)
                    self.assertFalse(
                        effective_task(
                            invalid, generation="7.0.0", root=root, path=path
                        ).valid
                    )
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "issued fragment proof",
                ],
                cwd=root,
                check=True,
            )
            path.write_text(
                source.replace("### Observation details", "### Renamed details"),
                encoding="utf-8",
            )
            retained = effective_task(
                source, generation="7.0.0", root=root, path=path, revision="HEAD"
            )
            self.assertTrue(retained.valid, retained.issues)
            sibling = path.parent / "observation.md"
            sibling.write_text(
                "# Retained proof\nArchived test details.\n", encoding="utf-8"
            )
            sibling_source = source.replace(
                "#observation-details", "observation.md#retained-proof"
            )
            path.write_text(sibling_source, encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "issued sibling proof",
                ],
                cwd=root,
                check=True,
            )
            sibling.rename(path.parent / "renamed.md")
            historical = effective_task(
                sibling_source,
                generation="7.0.0",
                root=root,
                path=path,
                revision="HEAD",
            )
            self.assertTrue(historical.valid, historical.issues)
            missing_historical = sibling_source.replace(
                "#retained-proof", "#missing-proof"
            )
            self.assertFalse(
                effective_task(
                    missing_historical,
                    generation="7.0.0",
                    root=root,
                    path=path,
                    revision="HEAD",
                ).valid
            )

    def test_acceptance_header_and_full_spec_criterion_are_exact(self) -> None:
        from scripts.lib.task_evidence import effective_task
        from scripts.lib.task_generation7 import criterion_rows_v7

        self.assertFalse(
            criterion_rows_v7(EVIDENCE.replace("| Current Owner |", "| Owner |", 1))[1]
        )
        short_id = TASK.replace("| AC-0180-04 | accepted |", "| AC-4 | accepted |", 1)
        self.assertFalse(effective_task(short_id, generation="7.0.0").valid)

    def test_required_failure_needs_later_same_work_unit_pass_and_independent_review(
        self,
    ) -> None:
        from scripts.lib.task_evidence import effective_task

        resolved = effective_task(COMPLETED, generation="7.0.0")
        self.assertTrue(resolved.valid, resolved.issues)
        self.assertTrue(resolved.complete, resolved.issues)

        missing_review = COMPLETED.replace(
            "Independent review will resolve EVD-0001 through EVD-0002 for the same guarantee.",
            "The author resolved EVD-0001 through EVD-0002.",
        )
        self.assertFalse(effective_task(missing_review, generation="7.0.0").complete)

        changed_unit = COMPLETED.replace(
            "| EVD-0002 | AC-0180-04 | WU4 |", "| EVD-0002 | AC-0180-04 | WU5 |"
        )
        self.assertFalse(effective_task(changed_unit, generation="7.0.0").complete)

        unresolved = COMPLETED.replace(
            "| EVD-0002 | AC-0180-04 | WU4 | Unit verification | `python3 -m unittest` | PASS |",
            "| EVD-0002 | AC-0180-04 | WU4 | Unit verification | `python3 -m unittest` | ERROR |",
        )
        self.assertFalse(effective_task(unresolved, generation="7.0.0").complete)

    def test_redundant_mis_scoped_resolution_is_ignored_only_beside_a_valid_one(
        self,
    ) -> None:
        from scripts.lib.task_evidence import effective_task

        extra = "| EVD-0004 | AC-0180-04 | WU5 | Unit verification | `python3 -m unittest` | PASS | frozen run 3 | true | EVD-0001 |"
        anchor = "\n## Criterion Acceptance"
        redundant = COMPLETED.replace(anchor, extra + "\n" + anchor, 1)
        task = effective_task(redundant, generation="7.0.0")
        self.assertTrue(task.complete, task.issues)

        lone = COMPLETED.replace(
            "| EVD-0002 | AC-0180-04 | WU4 |", "| EVD-0002 | AC-0180-04 | WU5 |"
        )
        task = effective_task(lone, generation="7.0.0")
        self.assertFalse(task.complete)
        self.assertIn(
            "EVD-0002 changes the resolved criterion or Work Unit", task.issues
        )

    def test_optional_evidence_cannot_waive_accepted_criterion(self) -> None:
        from scripts.lib.task_evidence import effective_task

        optional = COMPLETED.replace("| true |", "| false |")
        self.assertFalse(effective_task(optional, generation="7.0.0").complete)

    def test_not_applicable_successor_needs_scoped_authority_to_resolve_failure(
        self,
    ) -> None:
        from scripts.lib.task_evidence import effective_task

        source = (
            COMPLETED.replace(
                "| PASS | frozen run 2 | true | EVD-0001 |",
                "| NOT_APPLICABLE | frozen run 2 | false | EVD-0001 |",
            )
            .replace("EVD-0002; EVD-0003", "EVD-0003")
            .replace(
                "EVD-0001 is resolved by EVD-0002 for the same guarantee; EVD-0003 independently reviewed it",
                "EVD-0001 is not applicable per EVD-0002; EVD-0003 independently reviewed it",
            )
        )
        parsed = effective_task(source, generation="7.0.0")
        self.assertTrue(parsed.valid, parsed.issues)
        self.assertFalse(parsed.complete, parsed.issues)

    def test_not_applicable_scope_must_bind_the_same_criterion(self) -> None:
        from scripts.lib.task_evidence import effective_task

        source = (
            COMPLETED.replace(
                "| AC-0180-04 | accepted | EVD-0002; EVD-0003 |",
                "| AC-0180-04 | not-required | EVD-0001 |",
            )
            .replace(
                "EVD-0001 is resolved by EVD-0002 for the same guarantee; EVD-0003 independently reviewed it",
                "spec.md Scope says AC-0180-04 is not applicable",
            )
            .replace("| FAIL | frozen run 1 |", "| NOT_APPLICABLE | frozen run 1 |")
        )
        source = (
            "\n".join(
                line
                for line in source.splitlines()
                if not line.startswith("| EVD-0002 |")
                and not line.startswith("| EVD-0003 |")
            )
            + "\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "docs/03.specs/0180-fixture"
            path = package / "01.tasks/tsk-0004-proof.md"
            path.parent.mkdir(parents=True)
            (package / "spec.md").write_text(
                '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0180"\nstatus: "approved"\n---\n'
                "## Scope\nAC-0180-04 mandatory. AC-0180-05 not applicable.\n",
                encoding="utf-8",
            )
            (package / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\nstatus: "approved"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | Verify proof | none | Task 4 | unit check |\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(
                [
                    "git",
                    "add",
                    "docs/03.specs/0180-fixture/spec.md",
                    "docs/03.specs/0180-fixture/plan.md",
                ],
                cwd=root,
                check=True,
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "approved parents",
                ],
                cwd=root,
                check=True,
            )
            path.write_text(source, encoding="utf-8")
            parsed = effective_task(source, generation="7.0.0", root=root, path=path)
            self.assertTrue(parsed.valid, parsed.issues)
            self.assertFalse(parsed.complete, parsed.issues)
            (package / "spec.md").write_text(
                '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0180"\nstatus: "approved"\n---\n'
                "## Scope\nAC-0180-04 is not applicable to this package.\n",
                encoding="utf-8",
            )
            scoped = effective_task(source, generation="7.0.0", root=root, path=path)
            self.assertTrue(scoped.complete, scoped.issues)

    def test_scoped_check_nonapplicability_needs_alternate_pass_and_review(
        self,
    ) -> None:
        from scripts.lib.task_evidence import effective_task

        source = (
            COMPLETED.replace(
                "| PASS | frozen run 2 | true | EVD-0001 |",
                "| NOT_APPLICABLE | frozen run 2 | true | EVD-0001 |",
            )
            .replace(
                "| AC-0180-04 | accepted | EVD-0002; EVD-0003 | EVD-0001 is resolved by EVD-0002 for the same guarantee; EVD-0003 independently reviewed it | Platform Engineer |",
                "| AC-0180-04 | accepted | EVD-0003; EVD-0004 | plan.md WU4 marks Unit verification not applicable; EVD-0001 resolves through EVD-0002, and EVD-0004 is the alternate PASS independently reviewed | Platform Engineer |",
            )
            .replace(
                "| EVD-0003 | AC-0180-04 | WU4 | Independent review | review of same input and guarantee | PASS | reviewer receipt | true | none |\n",
                "| EVD-0003 | AC-0180-04 | WU4 | Independent review | review of same input and guarantee | PASS | reviewer receipt | true | none |\n"
                "| EVD-0004 | AC-0180-04 | WU4 | Replacement integration check | focused run | PASS | alternate receipt | true | none |\n",
            )
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "docs/03.specs/0180-fixture"
            path = package / "01.tasks/tsk-0004-proof.md"
            path.parent.mkdir(parents=True)
            plan = package / "plan.md"
            plan_source = (
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\nstatus: "approved"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | Verify proof | none | Task 4 | Unit verification is not applicable; replacement integration check covers the same guarantee |\n"
            )
            plan.write_text(plan_source, encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(
                ["git", "add", "docs/03.specs/0180-fixture/plan.md"],
                cwd=root,
                check=True,
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "approved plan",
                ],
                cwd=root,
                check=True,
            )
            path.write_text(source, encoding="utf-8")
            scoped = effective_task(source, generation="7.0.0", root=root, path=path)
            self.assertTrue(scoped.complete, scoped.issues)
            plan.write_text(
                plan_source.replace(
                    "Unit verification is not applicable",
                    "Unrelated check is not applicable",
                ),
                encoding="utf-8",
            )
            unrelated = effective_task(source, generation="7.0.0", root=root, path=path)
            self.assertFalse(unrelated.complete, unrelated.issues)
            plan.write_text(
                plan_source.replace(
                    "Unit verification is not applicable; replacement integration check covers the same guarantee",
                    "Unit verification is mandatory; optional lint is not applicable",
                ),
                encoding="utf-8",
            )
            other_check = effective_task(
                source, generation="7.0.0", root=root, path=path
            )
            self.assertFalse(other_check.complete, other_check.issues)
            plan.write_text(plan_source, encoding="utf-8")
            without_alternate = (
                "\n".join(
                    line
                    for line in source.splitlines()
                    if not line.startswith("| EVD-0004 |")
                )
                + "\n"
            )
            path.write_text(without_alternate, encoding="utf-8")
            missing = effective_task(
                without_alternate, generation="7.0.0", root=root, path=path
            )
            self.assertFalse(missing.complete, missing.issues)

    def test_completed_item_cannot_claim_a_pending_criterion(self) -> None:
        from scripts.lib.task_evidence import effective_task

        source = (
            TASK.replace('status: "draft"\n', "")
            .replace(
                "## Work Log\nPlanned work.\n",
                "## Work Log\n### Execution Items\n"
                "| Item | Work Unit | Owner | Status | Blocker |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| ITEM-0001 | WU4 | QA Inspector | completed | none |\n"
                "| ITEM-0002 | WU5 | Platform Engineer | in-progress | none |\n",
            )
            .replace("| FAIL | frozen run 1 |", "| PASS | frozen run 1 |")
            .replace("| AC-0180-04 | accepted |", "| AC-0180-04 | pending |")
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "docs/03.specs/0180-fixture"
            path = package / "01.tasks/tsk-0004-proof.md"
            path.parent.mkdir(parents=True)
            (package / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | First item | none | Task 4 | unit check |\n"
                "| WU5 | AC-0180-05 | Second item | none | Task 4 | unit check |\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(
                ["git", "add", "docs/03.specs/0180-fixture/plan.md"],
                cwd=root,
                check=True,
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "approved plan",
                ],
                cwd=root,
                check=True,
            )
            path.write_text(source, encoding="utf-8")
            parsed = effective_task(source, generation="7.0.0", root=root, path=path)
            self.assertEqual("in-progress", parsed.state, parsed.issues)
            self.assertFalse(parsed.valid, parsed.issues)
            accepted_source = source.replace(
                "| AC-0180-04 | pending |", "| AC-0180-04 | accepted |"
            )
            accepted_source = accepted_source.replace(
                "| AC-0180-04 | accepted | SPEC-0180-TSK-0004::EVD-0002; SPEC-0180-TSK-0004::EVD-0003 | Later pass and independent review cover the retained failure | Platform Engineer |",
                "| AC-0180-04 | accepted | EVD-0001 | Owner accepted the successful proof | Platform Engineer |",
            )
            accepted_source = (
                "\n".join(
                    line
                    for line in accepted_source.splitlines()
                    if not line.startswith("| EVD-0002 |")
                    and not line.startswith("| EVD-0003 |")
                )
                + "\n"
            )
            path.write_text(accepted_source, encoding="utf-8")
            accepted = effective_task(
                accepted_source, generation="7.0.0", root=root, path=path
            )
            self.assertTrue(accepted.valid, accepted.issues)

    def test_completed_item_needs_cited_proof_even_when_criterion_says_accepted(
        self,
    ) -> None:
        from scripts.lib.task_evidence import effective_task

        source = (
            TASK.replace('status: "draft"\n', "")
            .replace(
                "## Work Log\nPlanned work.\n",
                "## Work Log\n### Execution Items\n"
                "| Item | Work Unit | Owner | Status | Blocker |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| ITEM-0001 | WU4 | QA Inspector | completed | none |\n"
                "| ITEM-0002 | WU5 | Platform Engineer | in-progress | none |\n",
            )
            .replace("| FAIL | frozen run 1 |", "| PASS | frozen run 1 |")
            .replace(
                "| AC-0180-04 | accepted | SPEC-0180-TSK-0004::EVD-0002; SPEC-0180-TSK-0004::EVD-0003 | Later pass and independent review cover the retained failure | Platform Engineer |",
                "| AC-0180-04 | accepted | none | Owner claimed acceptance without cited proof | Platform Engineer |",
            )
        )
        parsed = effective_task(source, generation="7.0.0")
        self.assertEqual("in-progress", parsed.state, parsed.issues)
        self.assertFalse(parsed.valid, parsed.issues)

    def test_duplicate_full_criterion_owner_is_invalid(self) -> None:
        from scripts.lib.task_evidence import effective_task

        decision = (
            "| AC-0180-04 | accepted | EVD-0002; EVD-0003 | "
            "EVD-0001 is resolved by EVD-0002 for the same guarantee; "
            "EVD-0003 independently reviewed it | Platform Engineer |"
        )
        self.assertIn(decision, COMPLETED)
        duplicate = COMPLETED.replace(decision, decision + "\n" + decision)
        self.assertFalse(effective_task(duplicate, generation="7.0.0").valid)

    def test_six_results_are_closed_and_two_nonterminal_items_can_coexist(self) -> None:
        from scripts.lib.task_evidence import effective_task

        for result in (
            "PASS",
            "FAIL",
            "ERROR",
            "NOT_RUN",
            "CANCELLED",
            "NOT_APPLICABLE",
        ):
            with self.subTest(result=result):
                source = TASK.replace(
                    "| FAIL | frozen run 1 |", f"| {result} | frozen run 1 |", 1
                )
                self.assertTrue(effective_task(source, generation="7.0.0").valid)
        self.assertFalse(
            effective_task(
                TASK.replace(
                    "| FAIL | frozen run 1 |", "| UNKNOWN | frozen run 1 |", 1
                ),
                generation="7.0.0",
            ).valid
        )
        multi = TASK.replace('status: "draft"\n', "").replace(
            "## Work Log\nPlanned work.\n",
            "## Work Log\n### Execution Items\n"
            "| Item | Work Unit | Owner | Status | Blocker |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| ITEM-0001 | WU4 | QA Inspector | blocked | waiting on proof |\n"
            "| ITEM-0002 | WU4 | Platform Engineer | in-progress | none |\n",
        )
        parsed = effective_task(multi, generation="7.0.0")
        self.assertTrue(parsed.valid, parsed.issues)
        self.assertEqual("blocked", parsed.state)

    def test_cancellation_requires_scoped_disposition(self) -> None:
        from scripts.lib.task_evidence import effective_task

        cancelled = TASK.replace('status: "draft"', 'status: "cancelled"')
        self.assertFalse(effective_task(cancelled, generation="7.0.0").valid)
        receipt = (
            'cancellation: {"reason":"scope ended","authorization_ref":"SPEC-0180-TSK-0001",'
            '"criteria_disposition":"AC-0180-04 reassigned to SPEC-0180-TSK-0005"}\n'
        )
        cancelled = cancelled.replace(
            'status: "cancelled"\n', 'status: "cancelled"\n' + receipt
        )
        self.assertTrue(effective_task(cancelled, generation="7.0.0").valid)

    def test_cancelled_former_owner_can_be_reassigned_without_a_duplicate_owner(
        self,
    ) -> None:
        from scripts.lib.task_evidence import effective_task
        from scripts.lib.task_generation7 import package_criterion_issues_v7

        receipt = (
            'cancellation: {"reason":"scope changed","authorization_ref":"SPEC-0180-TSK-0001",'
            '"criteria_disposition":"AC-0180-04 reassigned to SPEC-0180-TSK-0005"}\n'
        )
        cancelled_source = TASK.replace(
            'status: "draft"\n', 'status: "cancelled"\n' + receipt
        )
        cancelled = effective_task(cancelled_source, generation="7.0.0")
        self.assertTrue(cancelled.valid, cancelled.issues)
        successor_source = COMPLETED.replace("SPEC-0180-TSK-0004", "SPEC-0180-TSK-0005")
        successor = effective_task(successor_source, generation="7.0.0")
        self.assertTrue(successor.complete, successor.issues)
        spec_source = (
            '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0180"\nstatus: "approved"\n---\n'
            "## Acceptance Criteria\n| ID | Observable result | Requirement ID |\n"
            "| --- | --- | --- |\n| AC-0180-04 | Ownership moves | REQ-0001-FR-0015 |\n"
        )
        self.assertEqual(
            (), package_criterion_issues_v7(spec_source, [cancelled, successor])
        )
        planned_evidence = (
            "\n### Planned Evidence\n\n"
            "| Verification ID | Acceptance ID | Observable evidence | Method "
            "| Test or evidence location |\n| --- | --- | --- | --- | --- |\n"
            "| V-0180-04 | AC-0180-04 | check | contract-test | tests/x.py |\n"
        )
        self.assertEqual(
            (),
            package_criterion_issues_v7(
                spec_source + planned_evidence, [cancelled, successor]
            ),
        )

    def test_committed_failure_observation_must_remain_byte_exact(self) -> None:
        from scripts.lib.task_evidence import effective_task

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/03.specs/0180-fixture/01.tasks/tsk-0004-proof.md"
            path.parent.mkdir(parents=True)
            plan = path.parent.parent / "plan.md"
            plan.write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\nstatus: "approved"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | Verify proof | none | Task 4 | unit check |\n",
                encoding="utf-8",
            )
            first = COMPLETED.replace('status: "completed"', 'status: "in-progress"')
            first = (
                "\n".join(
                    line
                    for line in first.splitlines()
                    if not line.startswith("| EVD-0002 |")
                    and not line.startswith("| EVD-0003 |")
                )
                + "\n"
            )
            path.write_text(first, encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "retain failing observation",
                ],
                cwd=root,
                check=True,
            )
            path.write_text(COMPLETED, encoding="utf-8")
            valid = effective_task(COMPLETED, generation="7.0.0", root=root, path=path)
            self.assertTrue(valid.complete, valid.issues)
            changed = COMPLETED.replace("frozen run 1", "rewritten run 1")
            path.write_text(changed, encoding="utf-8")
            altered = effective_task(changed, generation="7.0.0", root=root, path=path)
            self.assertFalse(altered.complete)

    def test_committed_observations_must_remain_a_prefix(self) -> None:
        from scripts.lib.task_evidence import effective_task

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/03.specs/0180-fixture/01.tasks/tsk-0004-proof.md"
            path.parent.mkdir(parents=True)
            (path.parent.parent / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | Verify proof | none | Task 4 | unit check |\n",
                encoding="utf-8",
            )
            path.write_text(COMPLETED, encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "observations A B C",
                ],
                cwd=root,
                check=True,
            )
            inserted = COMPLETED.replace(
                "| EVD-0001 |",
                "| EVD-0004 | AC-0180-04 | WU4 | Optional note | same input | PASS | extra receipt | false | none |\n| EVD-0001 |",
                1,
            )
            path.write_text(inserted, encoding="utf-8")
            parsed = effective_task(inserted, generation="7.0.0", root=root, path=path)
            self.assertTrue(parsed.valid, parsed.issues)
            self.assertFalse(parsed.complete, parsed.issues)


if __name__ == "__main__":
    unittest.main()
