#!/usr/bin/env python3
"""A form bound to the adopted role core must render its core role exactly."""

from __future__ import annotations

import copy
from dataclasses import replace
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib import role_core  # noqa: E402
from scripts.lib.document_content import form_table_findings  # noqa: E402
from scripts.lib.document_contracts import load_registry  # noqa: E402
from scripts.lib.registry_role_graphs import validate_core_conformance  # noqa: E402

REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"


class RoleCoreConformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        cls.bound = [
            p for p in cls.registry.profiles if p.form_contract == role_core.CORE_FORM
        ]
        cls.guide = next(p for p in cls.bound if p.id == "operation:guide")
        cls.runbook = next(p for p in cls.bound if p.id == "operation:runbook")

    def findings(self, profile) -> list[str]:
        return role_core.conformance_findings(
            profile.form_role,
            profile.form_sections,
            list(profile.template_definition["tables"]),
        )

    def check(self, profiles) -> list[str]:
        found: list[str] = []
        validate_core_conformance(
            replace(self.registry, profiles=tuple(profiles)),
            lambda code, **kwargs: found.append(code),
        )
        return found

    def test_snapshot_digest_is_pinned(self) -> None:
        digest = hashlib.sha256(role_core.CORE_PATH.read_bytes()).hexdigest()
        self.assertEqual(role_core.CORE_DIGEST, "sha256:" + digest)
        self.assertIsNotNone(role_core.core_roles())

    def test_every_bound_profile_conforms(self) -> None:
        self.assertTrue(self.bound)
        for profile in self.bound:
            with self.subTest(profile=profile.id):
                self.assertEqual([], self.findings(profile))
        self.assertEqual([], self.check(self.registry.profiles))

    def test_title_only_match_with_changed_columns_is_rejected(self) -> None:
        definition = copy.deepcopy(self.runbook.template_definition)
        table = next(t for t in definition["tables"] if t["name"] == "runbook.steps")
        table["columns"] = ["Step", "Action", "Result", "On Failure"]
        table["column_definitions"][2]["key"] = "Result"
        drifted = replace(self.runbook, template_definition=definition)
        self.assertEqual(
            [s.title for s in drifted.form_sections],
            [s.title for s in self.runbook.form_sections],
        )
        self.assertTrue(self.findings(drifted))
        self.assertEqual(
            ["REG_INVALID_ROLE_SECTIONS"],
            self.check(
                drifted if p.id == drifted.id else p for p in self.registry.profiles
            ),
        )

    def test_registry_validation_runs_the_check(self) -> None:
        from scripts.lib.registry_role_graphs import validate_generation7_roles

        definition = copy.deepcopy(self.runbook.template_definition)
        definition["tables"] = []
        drifted = replace(self.runbook, template_definition=definition)
        found: list[tuple[str, object]] = []
        validate_generation7_roles(
            replace(
                self.registry,
                profiles=tuple(
                    drifted if p.id == drifted.id else p for p in self.registry.profiles
                ),
            ),
            lambda code, **kwargs: found.append((code, kwargs["actual"])),
        )
        self.assertIn(("REG_INVALID_ROLE_SECTIONS", "operation:runbook"), found)

    def test_condition_is_allowed_only_on_core_bound_tables(self) -> None:
        from scripts.lib.form_generation_eleven import generation10_forms
        from scripts.lib.registry_profile_parsing import Rejection, profile_from_data

        # The frozen generation-10 Spec binds COMMON-DOC-FORM-1 and has tables.
        spec = copy.deepcopy(generation10_forms()["sdlc:spec"])
        self.assertNotEqual(
            role_core.CORE_FORM[0], spec["form_contract"]["contract_id"]
        )
        self.assertNotIsInstance(profile_from_data(copy.deepcopy(spec)), Rejection)
        conditional = copy.deepcopy(spec)
        conditional["template_definition"]["tables"][0]["condition"] = "multiple_items"
        self.assertIsInstance(profile_from_data(conditional), Rejection)

    def test_changed_type_requiredness_or_condition_is_rejected(self) -> None:
        for label, mutate in (
            ("type", lambda t: t["column_definitions"][0].update(data_type="string")),
            ("required", lambda t: t["column_definitions"][1].update(required=False)),
            ("condition", lambda t: t.pop("condition")),
            ("section", lambda t: t.update(section_id="guide.purpose")),
        ):
            definition = copy.deepcopy(self.guide.template_definition)
            mutate(next(t for t in definition["tables"] if t["name"] == "guide.steps"))
            with self.subTest(drift=label):
                self.assertTrue(
                    self.findings(replace(self.guide, template_definition=definition))
                )

    def test_missing_core_table_is_rejected(self) -> None:
        definition = copy.deepcopy(self.runbook.template_definition)
        definition["tables"] = []
        self.assertIn(
            "core table runbook.steps is missing",
            self.findings(replace(self.runbook, template_definition=definition)),
        )

    def test_section_id_title_or_order_drift_is_rejected(self) -> None:
        sections = list(self.guide.form_sections)
        renamed = [
            replace(s, title="Results") if s.title == "Expected Results" else s
            for s in sections
        ]
        reidentified = [replace(sections[0], section_id="guide-purpose")] + sections[1:]
        swapped = sections[:1] + [sections[2], sections[1]] + sections[3:]
        for label, candidate in (
            ("title", renamed),
            ("id", reidentified),
            ("order", swapped),
        ):
            with self.subTest(drift=label):
                self.assertTrue(
                    self.findings(replace(self.guide, form_sections=tuple(candidate)))
                )

    def test_every_profile_without_a_core_role_is_classified(self) -> None:
        ids = {p.id for p in self.registry.profiles}
        self.assertLessEqual(set(role_core.LOCAL_DOMAIN_ROLES), ids)
        role = next(p for p in self.registry.profiles if p.id == "governance:role")
        unclassified = replace(role, id="governance:unclassified")
        self.assertEqual(
            ["REG_INVALID_ROLE_SECTIONS"],
            self.check([*self.registry.profiles, unclassified]),
        )

    def test_unknown_role_and_changed_snapshot_are_rejected(self) -> None:
        self.assertTrue(self.findings(replace(self.guide, form_role="handbook")))
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "core.json"
            changed.write_bytes(role_core.CORE_PATH.read_bytes() + b" ")
            role_core.core_roles.cache_clear()
            try:
                self.assertIsNone(role_core.core_roles(changed))
            finally:
                role_core.core_roles.cache_clear()
        self.assertIsNotNone(role_core.core_roles())


class CoreAllowedValueTests(unittest.TestCase):
    """A core enum column carries its allowed values into the Registry and cells."""

    ROW = "| REQ-0001-FR-0001 | Do it. | Stated. | AC-001 | {} |\n"
    HEADER = (
        "| Requirement ID | Statement | Rationale | Acceptance | Priority |\n"
        "| --- | --- | --- | --- | --- |\n"
    )

    @classmethod
    def setUpClass(cls) -> None:
        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        cls.requirement = next(
            p for p in registry.profiles if p.id == "sdlc:requirement"
        )

    def priority(self, definition) -> dict:
        table = next(
            t for t in definition["tables"] if t["name"] == "requirement.requirements"
        )
        return next(c for c in table["column_definitions"] if c["key"] == "Priority")

    def test_registry_carries_the_core_values(self) -> None:
        self.assertEqual(
            ["must", "should", "could"],
            self.priority(self.requirement.template_definition)["allowed_values"],
        )

    def test_changed_or_missing_values_are_not_conformant(self) -> None:
        for label, mutate in (
            ("changed", lambda c: c.update(allowed_values=["must", "should"])),
            ("missing", lambda c: c.pop("allowed_values")),
        ):
            definition = copy.deepcopy(self.requirement.template_definition)
            mutate(self.priority(definition))
            with self.subTest(drift=label):
                self.assertTrue(
                    role_core.conformance_findings(
                        "requirement",
                        self.requirement.form_sections,
                        definition["tables"],
                    )
                )

    def test_a_cell_outside_the_values_is_rejected(self) -> None:
        def codes(value: str) -> list[str]:
            found: list[str] = []
            form_table_findings(
                {
                    "Requirements": "### Functional Requirements\n\n"
                    + self.HEADER
                    + self.ROW.format(value)
                },
                self.requirement.form_sections,
                list(self.requirement.template_definition["tables"]),
                lambda code, **kwargs: found.append(code),
            )
            return found

        self.assertEqual([], codes("must"))
        self.assertEqual(["DOC_TABLE_ROWS"], codes("Must"))

    def test_registry_rejects_a_non_string_value(self) -> None:
        import json

        from scripts.lib.registry_profile_parsing import Rejection, profile_from_data

        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        profile = next(p for p in data["profiles"] if p["id"] == "sdlc:requirement")
        self.assertNotIsInstance(profile_from_data(copy.deepcopy(profile)), Rejection)
        broken = copy.deepcopy(profile)
        self.priority(broken["template_definition"])["allowed_values"] = [True]
        self.assertIsInstance(profile_from_data(broken), Rejection)


class CoreTableAlignmentTests(unittest.TestCase):
    """Conditional core tables, and tables an H3 registers inside its H2."""

    STEPS = "| Step | Action | Expected Result | On Failure |\n| --- | --- | --- | --- |\n| 1 | Run | Passes | Stop |\n"
    OTHER = "| Item | Note |\n| --- | --- |\n| a | b |\n"

    @classmethod
    def setUpClass(cls) -> None:
        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        profiles = {p.id: p for p in registry.profiles}
        cls.guide = profiles["operation:guide"]
        cls.incident = profiles["operation:incident"]

    def codes(self, profile, sections: dict[str, str]) -> list[str]:
        found: list[str] = []
        form_table_findings(
            sections,
            profile.form_sections,
            list(profile.template_definition["tables"]),
            lambda code, **kwargs: found.append(code),
        )
        return found

    def test_absent_conditional_table_passes(self) -> None:
        self.assertEqual(
            [], self.codes(self.guide, {"Procedure": "### Steps\n\nRun.\n"})
        )

    def test_conditional_table_after_another_table_is_checked(self) -> None:
        body = f"### Steps\n\n{self.OTHER}\n{self.STEPS}"
        self.assertEqual([], self.codes(self.guide, {"Procedure": body}))
        empty_cell = body.replace(
            "| 1 | Run | Passes | Stop |", "| 1 | Run |  | Stop |"
        )
        self.assertEqual(
            ["DOC_TABLE_ROWS"], self.codes(self.guide, {"Procedure": empty_cell})
        )

    def test_present_malformed_conditional_table_is_rejected(self) -> None:
        malformed = self.STEPS.replace("| Expected Result |", "| Result |")
        self.assertEqual(
            ["DOC_TABLE_COLUMNS"],
            self.codes(self.guide, {"Procedure": f"### Steps\n\n{malformed}"}),
        )

    def test_h3_registered_table_does_not_shift_its_h2(self) -> None:
        timeline = "| 시각 | 확인된 사실 | 출처 |\n| --- | --- | --- |\n| 12:00 | Fact | Log |\n"
        actions = "| Action | Owner | Condition | Evidence |\n| --- | --- | --- | --- |\n| Isolate | ops | On alert | none |\n"
        body = f"### Timeline\n\n{timeline}\n### Actions\n\n{actions}"
        self.assertEqual([], self.codes(self.incident, {"Response": body}))
        missing = f"### Timeline\n\n{timeline}\n### Actions\n\nNone.\n"
        self.assertEqual(
            ["DOC_TABLE_COLUMNS"], self.codes(self.incident, {"Response": missing})
        )


if __name__ == "__main__":
    unittest.main()
