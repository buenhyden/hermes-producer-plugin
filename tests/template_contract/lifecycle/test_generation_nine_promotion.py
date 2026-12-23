"""Generation 9: the Plan writes the promotion plan and the Task its receipt."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tests.template_contract.support import generation_nine_fixture as f

import plan_promotion  # noqa: E402

TARGET = "`docs/00.workspace/03.process/0006-sdlc.md`"


def plan(rows: str) -> str:
    return f"""---
type: "sdlc/plan"
---
## Promotion Map

### Durable Meaning

The rule.

### Owner and Receipt

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
{rows}"""


def receipt(rows: str) -> str:
    return f"""---
type: "sdlc/task"
---
## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
{rows}
### Next Owner

None.
"""


def common_receipt(rows: str) -> str:
    """The same receipt in the common outer form of a current Task."""

    front, body = receipt(rows).split("---\n## Handoff", 1)
    return (
        front
        + "---\n## 내용 계약\n\n### 본문과 규칙\n\n#### Handoff"
        + body.replace("\n### ", "\n##### ")
    )


PLAN_ROW = (
    f"| PRM-0097-01 | AC-0097-01 | Governance Architect | {TARGET} | none "
    "| contracts pass | SPEC-0097-TSK-0001 |\n"
)


def receipt_row(commit: str, *, target=TARGET, ident="PRM-0097-01") -> str:
    return (
        f"| {ident} | The rule | {target} | SDLC Stages | {commit} | yes "
        "| PASS | Docs Governance | none |\n"
    )


PLAN_PATH = "docs/03.specs/0097-synthetic/plan.md"
LINK = "[SDLC](../../00.workspace/03.process/0006-sdlc.md)"
TASK_LINK = "[SPEC-0097-TSK-0001](01.tasks/tsk-0001-synthetic.md)"
CURRENT_ROW = (
    f"| PRM-0097-01 | AC-0001 | Governance Architect | {LINK} | none "
    f"| V-001 | {TASK_LINK} |\n"
)


class GenerationNinePromotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name)
        _base, cls.final, cls.unrelated = f.git_repo(cls.root)
        target = cls.root / TARGET.strip("`")
        target.parent.mkdir(parents=True)
        target.write_text("# SDLC\n", encoding="utf-8")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def findings(self, plan_rows: str, receipt_rows: str, completed=True):
        return plan_promotion.receipt_findings(
            plan(plan_rows),
            receipt(receipt_rows),
            completed=completed,
            root=self.root,
            task_id="SPEC-0097-TSK-0001",
            final=self.final,
        )

    def test_matching_receipt_passes(self) -> None:
        self.assertEqual([], self.findings(PLAN_ROW, receipt_row(self.final)))

    def test_plan_row_without_target_document_is_rejected(self) -> None:
        row = PLAN_ROW.replace(TARGET, "none")
        findings = self.findings(row, receipt_row(self.final))
        self.assertIn("Plan promotion PRM-0097-01 names no target document", findings)

    def test_plan_origin_must_be_an_ac_spec_or_plan_id(self) -> None:
        row = PLAN_ROW.replace("| AC-0097-01 |", "| somewhere |")
        self.assertTrue(
            any("origin" in i for i in self.findings(row, receipt_row(self.final)))
        )

    def test_receipt_without_plan_row_is_rejected(self) -> None:
        findings = self.findings(PLAN_ROW, receipt_row(self.final, ident="PRM-0097-09"))
        self.assertIn("receipt PRM-0097-09 matches no Plan promotion row", findings)

    def test_receipt_target_mismatch_is_rejected(self) -> None:
        row = receipt_row(
            self.final, target="`docs/00.workspace/03.process/0007-sdlc-gates.md`"
        )
        self.assertIn(
            "receipt PRM-0097-01 target differs from the Plan row",
            self.findings(PLAN_ROW, row),
        )

    def test_nonexistent_target_commit_is_rejected(self) -> None:
        findings = self.findings(PLAN_ROW, receipt_row("b" * 40))
        self.assertTrue(any("not reachable" in i for i in findings), findings)
        unrelated = self.findings(PLAN_ROW, receipt_row(self.unrelated))
        self.assertTrue(any("not reachable" in i for i in unrelated), unrelated)

    def test_duplicate_plan_ids_are_rejected(self) -> None:
        findings = self.findings(PLAN_ROW + PLAN_ROW, receipt_row(self.final))
        self.assertIn("Plan promotion PRM-0097-01 is listed twice", findings)

    def test_a_missing_target_document_is_rejected(self) -> None:
        row = PLAN_ROW.replace(TARGET, "`.agents/governance/no-such-policy.md`")
        receipt = receipt_row(
            self.final, target="`.agents/governance/no-such-policy.md`"
        )
        findings = self.findings(row, receipt)
        self.assertTrue(any("does not exist" in i for i in findings), findings)

    def test_a_completed_task_needs_a_plan_promotion_row(self) -> None:
        findings = self.findings(
            "", "| none | none | none | none | none | none | none | none | none |\n"
        )
        self.assertTrue(any("no promotion row" in i for i in findings), findings)
        self.assertEqual(
            [],
            [
                i
                for i in self.findings(
                    "",
                    "| none | none | none | none | none | none | none | none | none |\n",
                    completed=False,
                )
                if "no promotion row" in i
            ],
        )

    def test_duplicate_receipt_rows_are_rejected(self) -> None:
        row = receipt_row(self.final)
        findings = self.findings(PLAN_ROW, row + row)
        self.assertIn("receipt PRM-0097-01 is recorded more than once", findings)

    def test_receipt_task_must_be_the_owning_task(self) -> None:
        row = PLAN_ROW.replace("SPEC-0097-TSK-0001", "SPEC-0097-TSK-0002")
        findings = self.findings(row, receipt_row(self.final))
        self.assertTrue(any("as its receipt Task" in i for i in findings), findings)

    def test_none_receipt_id_with_a_real_contract_is_rejected(self) -> None:
        row = receipt_row(self.final, ident="none")
        findings = self.findings(PLAN_ROW, row, completed=False)
        self.assertTrue(any("records a real contract" in i for i in findings), findings)

    def test_completed_receipt_must_verify_with_pass(self) -> None:
        row = receipt_row(self.final).replace("| PASS |", "| NOT_RUN |")
        self.assertIn(
            "receipt PRM-0097-01 of a completed Task must verify with PASS",
            self.findings(PLAN_ROW, row),
        )
        self.assertNotIn(
            "receipt PRM-0097-01 of a completed Task must verify with PASS",
            self.findings(PLAN_ROW, row, completed=False),
        )

    def test_plan_row_without_receipt_is_incomplete_only_at_completion(self) -> None:
        empty = "| none | none | none | none | none | none | none | none | none |\n"
        self.assertEqual(
            ["Plan promotion PRM-0097-01 has no Task receipt"],
            self.findings(PLAN_ROW, empty),
        )
        self.assertNotIn(
            "Plan promotion PRM-0097-01 has no Task receipt",
            self.findings(PLAN_ROW, empty, completed=False),
        )

    def test_generation_eight_plan_is_left_alone(self) -> None:
        eight = plan(PLAN_ROW).replace(
            "| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |",
            "| Promotion ID | Target Owner | Acceptance | Evidence |",
        )
        self.assertEqual(
            [], plan_promotion.receipt_findings(eight, "", completed=True, root=None)
        )

    def package_findings(self, plan_row: str, receipt_rows: str) -> list[str]:
        import task_promotion

        package = self.root / "docs/03.specs/0097-synthetic"
        (package / "01.tasks").mkdir(parents=True, exist_ok=True)
        (package / "plan.md").write_text(
            plan(plan_row).replace(
                'type: "sdlc/plan"',
                'type: "sdlc/plan"\nartifact_id: "SPEC-0097-PLAN-0001"',
            ),
            encoding="utf-8",
        )
        task = f.task(
            f.result("EVD-0001", self.final), f.decision(), final=self.final
        ).replace(
            "This Task promotes nothing.",
            "| Promotion ID | Durable contract | Promoted to | Where | Target Commit "
            "| Consumer Updated | Verification Result | Accepted By | Residual |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n" + receipt_rows,
        )
        (package / "01.tasks/tsk-0001-synthetic.md").write_text(task, encoding="utf-8")
        return task_promotion.promotion_findings(self.root, package)

    def test_task_promotion_runs_the_generation9_cross_check(self) -> None:
        findings = self.package_findings(
            PLAN_ROW,
            receipt_row(
                self.final, target="`docs/00.workspace/03.process/0007-sdlc-gates.md`"
            ),
        )
        self.assertTrue(
            any("target differs from the Plan row" in i for i in findings), findings
        )

    # A common Plan links its target and Task and uses a Spec-local AC ID.
    def current(self, row: str) -> list[str]:
        return plan_promotion.receipt_findings(
            plan(row),
            receipt(receipt_row(self.final)),
            completed=True,
            root=self.root,
            task_id="SPEC-0097-TSK-0001",
            final=self.final,
            plan_path=PLAN_PATH,
        )

    def test_current_form_passes(self) -> None:
        self.assertEqual([], self.current(CURRENT_ROW))

    def test_a_link_needs_the_path_of_its_plan(self) -> None:
        findings = self.findings(CURRENT_ROW, receipt_row(self.final))
        self.assertIn("Plan promotion PRM-0097-01 names no target document", findings)

    def test_bad_links_are_rejected(self) -> None:
        for link, expected in (
            ("[SDLC](../../00.workspace/03.process/none.md)", "does not exist"),
            ("[SDLC](../../../../outside.md)", "names no target document"),
            ("[SDLC](https://example.com/0006-sdlc.md)", "names no target document"),
            ("[SDLC](/docs/00.workspace/x.md)", "names no target document"),
            (LINK + " and more", "names no target document"),
        ):
            with self.subTest(link=link):
                findings = self.current(CURRENT_ROW.replace(LINK, link))
                self.assertTrue(any(expected in i for i in findings), findings)

    def test_a_receipt_task_link_must_name_its_own_file(self) -> None:
        for link in (
            "[SPEC-0097-TSK-0001](01.tasks/tsk-0002-synthetic.md)",
            "[SPEC-0097-TSK-0002](01.tasks/tsk-0002-synthetic.md)",
            "[SPEC-0097-TSK-0001](../0098-other/01.tasks/tsk-0001-synthetic.md)",
        ):
            with self.subTest(link=link):
                findings = self.current(CURRENT_ROW.replace(TASK_LINK, link))
                self.assertTrue(
                    any("as its receipt Task" in i for i in findings), findings
                )

    def test_a_common_task_tests_its_commit_against_head(self) -> None:
        for commit, reachable in ((self.final, True), (self.unrelated, False)):
            with self.subTest(reachable=reachable):
                findings = plan_promotion.receipt_findings(
                    plan(CURRENT_ROW),
                    common_receipt(receipt_row(commit)),
                    completed=True,
                    root=self.root,
                    task_id="SPEC-0097-TSK-0001",
                    plan_path=PLAN_PATH,
                )
                self.assertEqual(
                    []
                    if reachable
                    else [
                        f"receipt PRM-0097-01 target commit {commit} is not "
                        "reachable from the Final candidate"
                    ],
                    findings,
                )

    def test_only_a_common_task_may_omit_its_final_candidate(self) -> None:
        findings = plan_promotion.receipt_findings(
            plan(PLAN_ROW),
            receipt(receipt_row(self.final)),
            completed=True,
            root=self.root,
            task_id="SPEC-0097-TSK-0001",
        )
        self.assertTrue(any("not reachable" in i for i in findings), findings)

    def test_task_promotion_reads_the_current_plan_form(self) -> None:
        findings = self.package_findings(CURRENT_ROW, receipt_row(self.final))
        self.assertEqual(
            [], [i for i in findings if "Plan promotion" in i or "receipt PRM" in i]
        )


if __name__ == "__main__":
    unittest.main()
