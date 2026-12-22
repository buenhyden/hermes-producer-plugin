"""Generation-seven Task contributions keep peer proofs scoped to active work."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.template_contract.lifecycle.test_generation_seven_task_rows import TASK
from tests.template_contract.support.revision_checkers import close_revision_checkers  # noqa: E402


class GenerationSevenTaskContributionTests(unittest.TestCase):
    def test_qualified_peer_contributes_proof_but_cancelled_peer_cannot(self) -> None:
        from scripts.lib.task_evidence import effective_task
        from scripts.lib.task_generation7 import package_criterion_issues_v7

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "docs/03.specs/0180-fixture"
            tasks = package / "01.tasks"
            tasks.mkdir(parents=True)
            spec_source = (
                '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0180"\nstatus: "approved"\n---\n'
                "## Acceptance Criteria\n| ID | Observable result | Requirement ID |\n"
                "| --- | --- | --- |\n| AC-0180-04 | Shared proof is accepted | REQ-0001-FR-0015 |\n"
            )
            (package / "spec.md").write_text(spec_source, encoding="utf-8")
            (package / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\n'
                'parent_ids: ["SPEC-0180"]\nstatus: "approved"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | Shared proof | none | Task 4 | unit check |\n",
                encoding="utf-8",
            )
            owner = tasks / "tsk-0004-proof.md"
            peer = tasks / "tsk-0005-contributor.md"
            owner_source = (
                TASK.replace('status: "draft"', 'status: "completed"')
                .replace("| FAIL | frozen run 1 |", "| PASS | frozen run 1 |", 1)
                .replace(
                    "| EVD-0002 | AC-0180-04 | WU4 | Unit verification | `python3 -m unittest` | PASS | frozen run 2 | true | EVD-0001 |\n",
                    "",
                )
                .replace(
                    "| EVD-0003 | AC-0180-04 | WU4 | Independent review | review of same input and guarantee | PASS | reviewer receipt | true | EVD-0001 |\n",
                    "",
                )
                .replace(
                    "SPEC-0180-TSK-0004::EVD-0002; SPEC-0180-TSK-0004::EVD-0003",
                    "EVD-0001; SPEC-0180-TSK-0005::EVD-0001",
                )
            )
            peer_source = (
                TASK.replace("SPEC-0180-TSK-0004", "SPEC-0180-TSK-0005")
                .replace('status: "draft"', 'status: "in-progress"')
                .replace("| FAIL | frozen run 1 |", "| PASS | peer result |", 1)
                .replace(
                    "| EVD-0002 | AC-0180-04 | WU4 | Unit verification | `python3 -m unittest` | PASS | frozen run 2 | true | EVD-0001 |\n",
                    "",
                )
                .replace(
                    "| EVD-0003 | AC-0180-04 | WU4 | Independent review | review of same input and guarantee | PASS | reviewer receipt | true | EVD-0001 |\n",
                    "",
                )
                .replace(
                    "| AC-0180-04 | accepted | SPEC-0180-TSK-0005::EVD-0002; SPEC-0180-TSK-0005::EVD-0003 | Later pass and independent review cover the retained failure | Platform Engineer |\n",
                    "",
                )
            )
            owner.write_text(owner_source, encoding="utf-8")
            peer.write_text(peer_source, encoding="utf-8")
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
            accepted = effective_task(
                owner_source, generation="7.0.0", root=root, path=owner
            )
            self.assertTrue(accepted.complete, accepted.issues)
            contributor = effective_task(
                peer_source, generation="7.0.0", root=root, path=peer
            )
            self.assertTrue(contributor.valid, contributor.issues)
            self.assertEqual(
                (), package_criterion_issues_v7(spec_source, [accepted, contributor])
            )
            self.assertTrue(package_criterion_issues_v7(spec_source, [contributor]))
            self.assertTrue(
                package_criterion_issues_v7(spec_source, [accepted, accepted])
            )

            peer.write_text(
                peer_source.replace('status: "in-progress"', 'status: "cancelled"'),
                encoding="utf-8",
            )
            self.assertFalse(
                effective_task(
                    owner_source, generation="7.0.0", root=root, path=owner
                ).complete
            )
            peer.write_text(
                peer_source.replace(
                    "| EVD-0001 | AC-0180-04 |", "| EVD-0001 | AC-0180-05 |"
                ),
                encoding="utf-8",
            )
            self.assertFalse(
                effective_task(
                    owner_source, generation="7.0.0", root=root, path=owner
                ).complete
            )

    def test_tdd_accepts_explicit_qualified_red_green_peer_proof(self) -> None:
        from scripts.lib.task_evidence import effective_task
        from scripts.lib.task_effective import effective_package
        from scripts.validation import spec_evidence

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tasks = root / "docs/03.specs/0180-fixture/01.tasks"
            tasks.mkdir(parents=True)
            owner = tasks / "tsk-0004-owner.md"
            peer = tasks / "tsk-0006-test.md"
            owner_source = (
                '---\ntype: "sdlc/task"\nartifact_id: "SPEC-0180-TSK-0004"\n'
                'parent_ids: ["SPEC-0180-PLAN-0001"]\nstatus: "completed"\n---\n'
                "## Inputs and Authorization\n"
                "| Input | Required state | Source |\n| --- | --- | --- |\n"
                "| Change kind | behavior | approved Spec |\n"
                "## Work Log\nImplemented owner work.\n"
                "## Evidence\n| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| EVD-0001 | AC-0180-04 | WU4 | Owner implementation | local source | PASS | source receipt | true | none |\n"
                "## Criterion Acceptance\n| Criterion | Acceptance | Evidence | Decision | Current Owner |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| AC-0180-04 | accepted | EVD-0001; SPEC-0180-TSK-0006::EVD-0002 | Peer GREEN resolves retained RED for the same AC and WU; owner reviewed it | Platform Engineer |\n"
                "## Review and Completion\nREFACTOR review completed against the verified behavior.\n"
            )
            peer_source = (
                '---\ntype: "sdlc/task"\nartifact_id: "SPEC-0180-TSK-0006"\n'
                'parent_ids: ["SPEC-0180-PLAN-0001"]\nstatus: "completed"\n---\n'
                "## Work Log\nVerified shared behavior.\n"
                "## Evidence\n| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                "| EVD-0001 | AC-0180-04 | WU6 | RED behavior test | focused test | FAIL | red receipt | true | none |\n"
                "| EVD-0002 | AC-0180-04 | WU6 | GREEN behavior test | focused test | PASS | green receipt | true | EVD-0001 |\n"
                "| EVD-0003 | AC-0180-04 | WU6 | Independent review | same input and guarantee | PASS | review receipt | true | none |\n"
                "## Criterion Acceptance\nPeer supplies evidence; owner Task records the verdict.\n"
                "## Review and Completion\nIndependent review of EVD-0001 through EVD-0002 confirms the same guarantee.\n"
            )
            owner.write_text(owner_source, encoding="utf-8")
            peer.write_text(peer_source, encoding="utf-8")
            (tasks.parent / "spec.md").write_text(
                '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0180"\nstatus: "approved"\n---\n'
                "## Acceptance Criteria\n| ID | Observable result | Requirement ID |\n"
                "| --- | --- | --- |\n| AC-0180-04 | Shared test receipt | REQ-0001-FR-0015 |\n",
                encoding="utf-8",
            )
            (tasks.parent / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0180-PLAN-0001"\n'
                'parent_ids: ["SPEC-0180"]\nstatus: "approved"\n---\n'
                "## Work Breakdown\n### Work Units\n"
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| WU4 | AC-0180-04 | Implementation | none | Task 4 | check |\n"
                "| WU6 | AC-0180-04 | QA | none | Task 6 | check |\n",
                encoding="utf-8",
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
                    "issued package",
                ],
                cwd=root,
                check=True,
            )

            def selected_task(
                text: str, *, root: Path | None = None, path: Path | None = None
            ):
                return effective_task(text, generation="7.0.0", root=root, path=path)

            peer_task = effective_task(
                peer_source, generation="7.0.0", root=root, path=peer
            )
            self.assertTrue(peer_task.complete, peer_task.issues)
            owner_task = effective_task(
                owner_source, generation="7.0.0", root=root, path=owner
            )
            self.assertTrue(owner_task.complete, owner_task.issues)
            package_complete, package_issues = effective_package(
                root, tasks.parent, promotion_valid=True, generation="7.0.0"
            )
            self.assertTrue(package_complete, package_issues)
            with (
                patch.object(spec_evidence, "ROOT", root),
                patch.object(
                    spec_evidence, "effective_task", side_effect=selected_task
                ),
            ):
                result = spec_evidence.evaluate_task_tdd_evidence(
                    owner.relative_to(root).as_posix(), owner_source, path=owner
                )
            self.assertEqual(1, len(result))
            self.assertTrue(result[0].has_evidence, result[0].issues)
            unlisted = owner_source.replace("; SPEC-0180-TSK-0006::EVD-0002", "")
            with (
                patch.object(spec_evidence, "ROOT", root),
                patch.object(
                    spec_evidence, "effective_task", side_effect=selected_task
                ),
            ):
                omitted = spec_evidence.evaluate_task_tdd_evidence(
                    owner.relative_to(root).as_posix(), unlisted, path=owner
                )
            self.assertFalse(omitted[0].has_evidence)
            self.assertTrue(any("GREEN" in issue for issue in omitted[0].issues))
            peer.write_text(
                peer_source.replace("| AC-0180-04 | WU6 |", "| AC-0180-05 | WU6 |"),
                encoding="utf-8",
            )
            with (
                patch.object(spec_evidence, "ROOT", root),
                patch.object(
                    spec_evidence, "effective_task", side_effect=selected_task
                ),
            ):
                wrong_criterion = spec_evidence.evaluate_task_tdd_evidence(
                    owner.relative_to(root).as_posix(), owner_source, path=owner
                )
            self.assertFalse(wrong_criterion[0].has_evidence)

            from scripts.lib.task_generation7_contributions import qualified_tdd_pair

            plan_path = tasks.parent / "plan.md"
            plan_path.write_text(
                plan_path.read_text(encoding="utf-8")
                + "| WU7 | AC-0180-05 | Separate item | none | Task 6 | check |\n",
                encoding="utf-8",
            )
            receipt = (
                'cancellation: {"reason":"scope changed",'
                '"authorization_ref":"SPEC-0180-TSK-0001",'
                '"criteria_disposition":"AC-0180-04 and AC-0180-05 reassigned"}\n'
            )
            statusless = peer_source.replace('status: "completed"\n', receipt).replace(
                "## Work Log\nVerified shared behavior.\n",
                "## Work Log\n### Execution Items\n"
                "| Item | Work Unit | Owner | Status | Blocker |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| ITEM-0001 | WU6 | QA Inspector | cancelled | none |\n"
                "| ITEM-0002 | WU6 | Platform Engineer | cancelled | none |\n",
            )
            peer.write_text(statusless, encoding="utf-8")
            ref = "SPEC-0180-TSK-0006::EVD-0002"
            self.assertIsNone(qualified_tdd_pair(ref, "AC-0180-04", root, owner))
            mixed = statusless.replace(
                "| ITEM-0002 | WU6 | Platform Engineer | cancelled | none |",
                "| ITEM-0002 | WU7 | Platform Engineer | in-progress | none |",
            )
            peer.write_text(mixed, encoding="utf-8")
            self.assertIsNone(qualified_tdd_pair(ref, "AC-0180-04", root, owner))
            independent = mixed.replace(
                "| ITEM-0001 | WU6 | QA Inspector | cancelled | none |",
                "| ITEM-0001 | WU6 | QA Inspector | in-progress | none |",
            ).replace(
                "| ITEM-0002 | WU7 | Platform Engineer | in-progress | none |",
                "| ITEM-0002 | WU7 | Platform Engineer | cancelled | none |",
            )
            peer.write_text(independent, encoding="utf-8")
            self.assertIsNotNone(qualified_tdd_pair(ref, "AC-0180-04", root, owner))

            from scripts.lib.task_generation7_items import _peer_decisions

            partial_verdicts = mixed.replace(
                "| EVD-0003 | AC-0180-04 | WU6 | Independent review | same input and guarantee | PASS | review receipt | true | none |\n",
                "| EVD-0003 | AC-0180-04 | WU6 | Independent review | same input and guarantee | PASS | review receipt | true | none |\n"
                "| EVD-0004 | AC-0180-05 | WU7 | Independent other check | separate input | PASS | other receipt | true | none |\n",
            ).replace(
                "## Criterion Acceptance\nPeer supplies evidence; owner Task records the verdict.\n",
                "## Criterion Acceptance\n"
                "| Criterion | Acceptance | Evidence | Decision | Current Owner |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| AC-0180-04 | accepted | EVD-0002 | Cancelled WU6 has no current owner proof | QA Inspector |\n"
                "| AC-0180-05 | accepted | EVD-0004 | Unrelated WU7 keeps its own decision | Platform Engineer |\n",
            )
            peer.write_text(partial_verdicts, encoding="utf-8")
            decisions = _peer_decisions(root, owner, None)
            self.assertIsNotNone(decisions)
            assert decisions is not None
            self.assertEqual(["AC-0180-05"], [row.criterion for row in decisions])
            close_revision_checkers(root)


if __name__ == "__main__":
    unittest.main()
