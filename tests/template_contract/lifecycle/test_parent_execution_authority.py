"""New Task execution needs current parent authority, not an old receipt."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.lib.common_document import wrap_document
from scripts.lib.document_contracts import load_registry
from scripts.lib.frontmatter_parsing import parse_frontmatter
from scripts.lib.lifecycle_events import transition_receipt_reason
from scripts.lib.lifecycle_task_transitions import task_has_approved_parents
from scripts.lib.lifecycle_transitions import _evaluate_new_document
from scripts.lib.spec_plan_authority import package_execution_view
from scripts.lib.task_evidence import effective_task
from tests.template_contract.lifecycle.test_generation_nine_package import (
    SPEC,
    TASK,
    commit,
    documents,
    transitions,
)
from tests.template_contract.support import generation_nine_package as package
from tests.template_contract.support.workspace_support import copy_workspace

SOURCE_TREES = ()


class ParentExecutionAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        copy_workspace(self.root)
        self.final = package.git(self.root, "rev-parse", "HEAD")
        registry = self.root / "docs/99.templates/registry.json"
        data = json.loads(registry.read_text())
        data["identity_controls"]["issued_high_water"]["SPEC"] = 990
        registry.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        package.build(self.root, review=False, status="draft", final=self.final)
        self.spec = self.root / SPEC
        self.plan = self.spec.with_name("plan.md")
        self.task = self.root / TASK
        self.parents = {p: p.read_text() for p in (self.spec, self.plan)}
        self.task_source = self.task.read_text()
        registry, errors = load_registry(
            self.root / "docs/99.templates/registry.json", repo_root=self.root
        )
        self.assertFalse(errors)
        self.registry = registry
        self.profile = next(p for p in registry.profiles if p.id == "sdlc:task")

    def source(self, state, *, common=False):
        value = self.task_source.replace('status: "draft"', f'status: "{state}"', 1)
        return (
            wrap_document(
                value,
                kind="task",
                lifecycle="draft",
                scope={"subject": "Authority fixture", "layer": "product"},
            )
            if common
            else value
        )

    def parents_at(self, spec="approved", plan="approved", *, common=False):
        for path, status, kind in (
            (self.spec, spec, "spec"),
            (self.plan, plan, "plan"),
        ):
            value = self.parents[path].replace(
                'status: "approved"', f'status: "{status}"', 1
            )
            if common:
                value = wrap_document(
                    value,
                    kind=kind,
                    scope={"subject": "Authority fixture", "layer": "product"},
                )
            path.write_text(value)

    def test_new_ready_and_execution_require_each_current_parent(self):
        for common in (False, True):
            for before, after in (("draft", "ready"), ("ready", "in-progress")):
                for spec, plan in (("draft", "approved"), ("approved", "in-review")):
                    with self.subTest(
                        common=common, edge=(before, after), parents=(spec, plan)
                    ):
                        self.parents_at(spec, plan, common=common)
                        self.task.write_text(self.source(before, common=common))
                        commit(self.root, "unapproved parent boundary fixture")
                        self.task.write_text(self.source(after, common=common))
                        result = transitions(self.root)
                        self.assertNotEqual(0, result.returncode, result.stdout)
                        self.assertIn("requires approved Spec and Plan", result.stdout)

    def test_approved_execution_and_draft_review_remain_valid(self):
        for before, after in (("draft", "ready"), ("ready", "in-progress")):
            with self.subTest(edge=(before, after)):
                self.parents_at(common=True)
                self.task.write_text(self.source(before, common=True))
                commit(self.root, "approved parent boundary fixture")
                self.task.write_text(self.source(after, common=True))
                result = transitions(self.root)
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.parents_at("draft", "in-review", common=True)
        self.task.write_text(self.source("draft", common=True))
        commit(self.root, "draft authoring fixture")
        self.task.write_text(
            self.source("draft", common=True)
            .replace('version: "0.1.0"', 'version: "0.1.1"', 1)
            .replace("The fixture work.", "The reviewed draft work.", 1)
        )
        result = transitions(self.root)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        view = package_execution_view(self.root, self.spec.parent)
        self.assertFalse(view.complete)
        self.assertFalse(view.diagnostics)
        query = documents(self.root, "execution", "--spec", SPEC)
        self.assertEqual(0, query.returncode, query.stdout + query.stderr)

    def test_new_item_execution_uses_current_parent_authority(self):
        self.parents_at("in-review", "approved", common=True)
        before = self.source("draft", common=True).replace('status: "draft"\n', "", 1)
        before = before.replace(
            "The fixture work.",
            "###### Execution Items\n\n"
            "| Item | Work Unit | Owner | Status | Blocker |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| ITEM-0001 | WU1 | Governance Architect | ready | none |\n"
            "| ITEM-0002 | WU1 | Governance Architect | draft | none |",
        )
        after = before.replace("| ready | none |", "| in-progress | none |", 1).replace(
            'version: "0.1.0"', 'version: "0.1.1"', 1
        )
        self.assertTrue(effective_task(before, root=self.root, path=self.task).valid)
        self.assertTrue(effective_task(after, root=self.root, path=self.task).valid)
        self.task.write_text(before)
        commit(self.root, "item authority boundary fixture")
        self.task.write_text(after)
        reason = transition_receipt_reason(
            self.registry,
            self.profile,
            before,
            after,
            root=self.root,
            path=TASK,
        )
        self.assertIsNotNone(reason)
        self.assertIn("requires approved Spec and Plan", reason)
        result = transitions(self.root)
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("requires approved Spec and Plan", result.stdout)

    def test_retained_start_cannot_supply_current_execution_authority(self):
        self.parents_at(common=True)
        self.task.write_text(self.source("in-progress", common=True))
        commit(self.root, "retained execution fact")
        self.parents_at("in-review", "approved", common=True)
        retained = self.source("ready", common=True)
        self.task.write_text(retained)
        view = package_execution_view(self.root, self.spec.parent)
        self.assertIsNone(view.execution_state)
        self.assertFalse(view.complete)
        self.assertIn(
            "approved Spec and Plan required for Task execution", view.diagnostics
        )
        self.assertEqual(retained, self.task.read_text())
        query = documents(self.root, "execution", "--spec", SPEC)
        self.assertEqual(1, query.returncode, query.stdout)

    def test_nondefault_initial_task_receipt_needs_current_parents(self):
        parsed, errors = parse_frontmatter(self.task_source, path=TASK)
        self.assertFalse(errors)
        for target, path in (
            ("ready", "draft->ready"),
            ("in-progress", "draft->ready->in-progress"),
        ):
            self.task.write_text(
                self.source(target, common=True).replace(
                    "draft->ready->in-progress->completed", path, 1
                )
            )
            for status in ("draft", "approved"):
                with self.subTest(target=target, spec=status):
                    self.parents_at(status, "approved", common=True)
                    finding = _evaluate_new_document(
                        self.registry,
                        self.profile,
                        TASK,
                        target,
                        root=self.root,
                        artifact_id=parsed.fields["artifact_id"].value,
                        initial_authorization=parsed.fields[
                            "initial_authorization"
                        ].value,
                    )
                    if status == "approved":
                        self.assertIsNone(finding)
                    else:
                        self.assertIsNotNone(finding)
                        self.assertIn(
                            "requires approved Spec and Plan", finding.message
                        )

    def test_unreadable_parent_authority_fails_closed(self):
        self.parents_at(common=True)
        self.task.write_text(self.source("ready", common=True))
        self.assertTrue(task_has_approved_parents(self.root, TASK))
        self.plan.write_bytes(b"\xffunreadable parent")
        self.assertFalse(task_has_approved_parents(self.root, TASK))


if __name__ == "__main__":
    unittest.main()
