#!/usr/bin/env python3
"""Generation 11: core Spec, Plan and Task forms read through generation 10."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib import form_generation_eleven as eleven  # noqa: E402
from scripts.lib import form_generations as F  # noqa: E402
from scripts.lib.document_contracts import load_registry  # noqa: E402
from scripts.lib.document_validation import validate_document  # noqa: E402
from scripts.lib.form_generation_nine import generation_of_body  # noqa: E402
from scripts.lib.form_generations import _leaves, generation7_view  # noqa: E402
from scripts.lib.task_generation7_rows import (  # noqa: E402
    PLAN_COLUMNS,
    spec_criteria_rows_v7,
)

TEMPLATES = ROOT / "docs/99.templates/02.templates/03.specs"
PACKAGE = "docs/03.specs/0990-example"
PATHS = {
    "spec": f"{PACKAGE}/spec.md",
    "plan": f"{PACKAGE}/plan.md",
    "task": f"{PACKAGE}/01.tasks/tsk-0001-example.md",
}
IDS = {"spec": "SPEC-0990", "plan": "SPEC-0990-PLAN-0001", "task": "SPEC-0990-TSK-0001"}
PARENTS = {"plan": "SPEC-0990", "task": "SPEC-0990-PLAN-0001"}
FILL = {
    "{{TITLE}}": "Example",
    "{{OWNER}}": "Docs Governance",
    "{{UPDATED}}": "2026-11-17",
    "{{WORK_UNIT}}": "WU1",
    "{{TASK_ID}}": "[SPEC-0990-TSK-0001](01.tasks/tsk-0001-example.md)",
    "{{ACCEPTANCE_ID}}": "AC-0990-01",
    "{{REQUIREMENT_ID}}": "REQ-0001-FR-0001",
    "{{ARCHITECTURE_ID}}": "AD-0001",
    "{{VERIFICATION_ID}}": "V-0990-01",
    "{{VERIFICATION_METHOD}}": "behavior-test",
    "{{REQUIRED_WHEN}}": "always",
    "{{WORK}}": "Change the form",
    "{{TARGET_OWNER}}": "Docs Governance",
    "{{WRITE_SCOPE}}": "docs/",
    "{{VERIFICATION}}": "unit tests",
    "{{CHANGE_KIND}}": "documentation",
    "{{EVIDENCE_ID}}": "EVD-0001",
    "{{CANDIDATE}}": "none",
    "{{TOOL}}": "unittest",
    "{{COMMAND}}": "`python3 -m unittest`",
    "{{EXIT}}": "n/a",
    "{{LOCATION}}": "none",
}
SHA = "a" * 40


def filled(name: str) -> str:
    """A generation-11 document written from the live template."""

    text = (TEMPLATES / f"{name}.template.md").read_text(encoding="utf-8")
    text = re.sub(r"(?s)<!--.*?-->", "Synthetic evidence text.", text)
    text = text.replace("{{ARTIFACT_ID}}", IDS[name])
    text = text.replace("{{PARENT_ID}}", PARENTS.get(name, ""))
    for token, value in FILL.items():
        text = text.replace(token, value)
    text = text.replace(
        "| Full commit SHA every automated PASS row descends from |", f"| {SHA} |"
    )
    return re.sub(r"\{\{[A-Z_]+\}\}", "value", text)


def leaf(body: str, path: tuple[str, ...]) -> str | None:
    return next((text for p, text in _leaves(body)[1] if p == path), None)


def section(body: str, title: str) -> str:
    match = re.search(rf"(?ms)^## {re.escape(title)}\n(.*?)(?=^## |\Z)", body)
    return match.group(1) if match else ""


class GenerationElevenViewTests(unittest.TestCase):
    def test_templates_are_generation_eleven(self) -> None:
        for name in ("spec", "plan", "task"):
            with self.subTest(template=name):
                self.assertEqual(
                    f"sdlc:{name}", eleven.generation11_profile(filled(name))
                )

    def test_the_view_is_idempotent_and_leaves_older_bodies_alone(self) -> None:
        for name in ("spec", "plan", "task"):
            with self.subTest(template=name):
                ten = eleven.generation10_view(filled(name))
                self.assertIsNone(eleven.generation11_profile(ten))
                self.assertEqual(ten, eleven.generation10_view(ten))
        seven = "## Overview\n\nx\n\n## Work Breakdown\n\n### Work Units\n\nx\n"
        self.assertIsNone(eleven.generation11_profile(seven))

    def test_plan_view_joins_work_units_with_owner_scope_and_task(self) -> None:
        view = eleven.generation10_view(filled("plan"))
        table = leaf(view, ("Implementation Strategy", "Work Breakdown")) or ""
        self.assertIn("| " + " | ".join(eleven.PLAN_GENERATION10) + " |", table)
        self.assertIn(
            "| WU1 | AC-0990-01 | Change the form (owner: Docs Governance; "
            "write scope: docs/) | none | "
            "[SPEC-0990-TSK-0001](01.tasks/tsk-0001-example.md) | unit tests |",
            table,
        )
        for path in (
            ("Risks", "Risks and Mitigations"),
            ("Risks", "Escalation"),
            ("Implementation Strategy", "Change and Rollback"),
            ("Promotion Map", "Durable Meaning"),
            ("Promotion Map", "Owner and Receipt"),
        ):
            with self.subTest(path=path):
                self.assertIsNotNone(leaf(view, path))

    def test_older_readers_see_the_generation7_work_units(self) -> None:
        table = leaf(generation7_view(filled("plan")), ("Work Breakdown", "Work Units"))
        self.assertIn("| " + " | ".join(PLAN_COLUMNS) + " |", table or "")

    def test_spec_criteria_and_references_read_as_generation_ten(self) -> None:
        view = eleven.generation10_view(filled("spec"))
        self.assertIsNotNone(leaf(view, ("Overview", "Owning Requirements")))
        self.assertIn(
            "| REQ-0001-FR-0001 | AD-0001 | AC-0990-01 |",
            leaf(view, ("References", "Normative and Evidence")) or "",
        )
        self.assertIn(
            "| Check ID |",
            leaf(view, ("Acceptance Criteria", "Evidence Requirements", "Checks"))
            or "",
        )
        rows, valid = spec_criteria_rows_v7(
            section(generation7_view(filled("spec")), "Acceptance Criteria")
        )
        self.assertTrue(valid)
        self.assertEqual([["AC-0990-01", "value", "REQ-0001-FR-0001"]], rows)

    def test_task_view_renames_columns_and_homes_h2_bound_tables(self) -> None:
        body = filled("task")
        results = leaf(eleven.generation10_view(body), eleven.TASK_EVIDENCE_PATH)
        self.assertIn(
            "| Evidence | Criteria | Work Unit | Method | Candidate |", results or ""
        )
        self.assertEqual("9.0.0", generation_of_body("sdlc:task", body))
        # The core binds these tables to their H2; a body may place them there.
        evidence = re.search(r"(?m)^\| Evidence ID \|.*\n(?:\|.*\n)+", body).group(0)
        items = (
            "| Item | Work Unit | Owner | Status | Blocker |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| ITEM-0001 | WU1 | Docs Governance | draft | none |\n"
        )
        moved = (
            body.replace(evidence, "")
            .replace(
                "## Verification Evidence\n", f"## Verification Evidence\n\n{evidence}"
            )
            .replace("## Execution Log\n", f"## Execution Log\n\n{items}")
        )
        self.assertEqual("sdlc:task", eleven.generation11_profile(moved))
        view = eleven.generation10_view(moved)
        self.assertIn(
            "| Evidence | Criteria |", leaf(view, eleven.TASK_EVIDENCE_PATH) or ""
        )
        self.assertIn(
            "| Item | Work Unit |",
            leaf(view, ("Execution Log", "Work Performed", "Execution Items")) or "",
        )

    def test_frozen_sections_compare_through_the_projection(self) -> None:
        spec = filled("spec")
        owning = spec.replace(
            "#### Owning Requirements\n\nSynthetic evidence text.",
            "#### Owning Requirements\n\nREQ-0001-FR-0009.",
        )
        navigation = spec.replace(
            "#### Historical and Navigation\n\nSynthetic evidence text.",
            "#### Historical and Navigation\n\nAnother link.",
        )
        self.assertNotEqual(spec, owning)
        self.assertNotEqual(spec, navigation)
        self.assertTrue(F.frozen_changed(spec, owning, "sdlc:spec", F.FROZEN["spec"]))
        self.assertFalse(
            F.frozen_changed(spec, navigation, "sdlc:spec", F.FROZEN["spec"])
        )

    def test_snapshot_is_pinned_and_verified(self) -> None:
        source = ROOT / eleven.GENERATION10_FORMS
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        self.assertEqual(eleven.GENERATION10_DIGEST, "sha256:" + digest)
        self.assertEqual(
            {"sdlc:spec", "sdlc:plan", "sdlc:task"}, set(eleven.generation10_forms())
        )
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "forms.json"
            changed.write_bytes(source.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                eleven.generation10_forms.__wrapped__(str(changed))


class GenerationElevenValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )[0]
        cls.profiles = {p.id: p for p in cls.registry.profiles}

    def codes(self, name: str, text: str) -> list[str]:
        return [
            item.code
            for item in validate_document(self.registry, path=PATHS[name], text=text)
        ]

    def test_generation11_documents_validate(self) -> None:
        for name in ("spec", "plan", "task"):
            with self.subTest(template=name):
                self.assertEqual([], self.codes(name, filled(name)))

    def test_a_missing_required_extension_is_reported(self) -> None:
        plan = filled("plan").replace(
            "#### Risks and Mitigations\n\nSynthetic evidence text.\n\n", ""
        )
        self.assertIn("DOC_MISSING_SUBSECTION", self.codes("plan", plan))
        spec = filled("spec").replace(
            "#### Owning Requirements\n\nSynthetic evidence text.\n\n", ""
        )
        self.assertIn("DOC_MISSING_SUBSECTION", self.codes("spec", spec))

    def test_required_extensions_are_registered_as_always(self) -> None:
        for profile_id, paths in eleven.REQUIRED_EXTENSIONS.items():
            extensions = {
                tuple(e["location"]): e["condition"]
                for e in self.profiles[profile_id].template_definition["extensions"]
            }
            for path in paths:
                with self.subTest(path=path):
                    self.assertTrue(extensions[path].startswith("always"))

    def test_a_multi_item_task_with_h2_bound_items_validates(self) -> None:
        items = (
            "| Item | Work Unit | Owner | Status | Blocker |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| ITEM-0001 | WU1 | Docs Governance | draft | none |\n"
            "| ITEM-0002 | WU1 | Docs Governance | draft | none |\n"
        )
        task = re.sub(r'(?m)^status: "[^"]*"\n', "", filled("task"))
        task = task.replace("## Execution Log\n", f"## Execution Log\n\n{items}")
        self.assertEqual([], self.codes("task", task))

    def test_a_generation10_body_uses_the_frozen_form(self) -> None:
        body = eleven.generation10_view(filled("plan"))
        profile = eleven.form_profile(self.profiles["sdlc:plan"], body)
        self.assertIn("Implementation Strategy", profile.required_sections)
        self.assertEqual("COMMON-DOC-FORM-1", profile.form_contract[0])

    def test_a_generation11_body_uses_the_core_form(self) -> None:
        for name in ("spec", "plan", "task"):
            with self.subTest(template=name):
                profile = self.profiles[f"sdlc:{name}"]
                self.assertIs(profile, eleven.form_profile(profile, filled(name)))
                self.assertEqual(
                    "workspace-document-role-design", profile.form_contract[0]
                )

    def test_other_profiles_are_untouched(self) -> None:
        profile = self.profiles["operation:guide"]
        self.assertIs(profile, eleven.form_profile(profile, filled("plan")))


if __name__ == "__main__":
    unittest.main()
