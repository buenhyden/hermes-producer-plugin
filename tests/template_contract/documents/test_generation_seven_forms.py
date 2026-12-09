"""The current Registry and copy forms declare the exact Spec, Plan and Task forms."""

from __future__ import annotations

import json
import os
import re
import unittest
from pathlib import Path

from scripts.lib.form_generations import CURRENT_GENERATION
from scripts.lib.common_document import role_view


ROOT = Path(
    os.environ.get("PROJECT_TEMPLATE_ROOT", Path(__file__).resolve().parents[3])
)


class GenerationSevenFormTests(unittest.TestCase):
    def test_current_spec_plan_task_h2_order_is_exact(self) -> None:
        registry = json.loads(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )
        self.assertEqual(CURRENT_GENERATION, registry["schema_version"])
        expected = {
            "sdlc:spec": [
                "Overview",
                "Scope",
                "Behavior Contract",
                "Acceptance Criteria",
            ],
            "sdlc:plan": [
                "Overview",
                "Dependencies",
                "Work Breakdown",
                "Verification Plan",
                "Promotion Map",
            ],
            "sdlc:task": [
                "Scope",
                "Execution Log",
                "Verification Evidence",
                "Acceptance Decision",
                "Handoff",
            ],
        }
        profiles = {profile["id"]: profile for profile in registry["profiles"]}
        for profile_id, headings in expected.items():
            with self.subTest(profile=profile_id):
                self.assertEqual(headings, profiles[profile_id]["required_sections"])
                form = (
                    ROOT
                    / "docs/99.templates/02.templates/03.specs"
                    / f"{profile_id[5:]}.template.md"
                ).read_text(encoding="utf-8")
                self.assertEqual(
                    headings,
                    re.findall(r"^## (.+)$", role_view(form), flags=re.MULTILINE),
                )

    def test_task_tables_and_promotion_have_exact_columns_and_owner(self) -> None:
        form = (
            ROOT / "docs/99.templates/02.templates/03.specs/task.template.md"
        ).read_text(encoding="utf-8")
        form = role_view(form)
        for heading in (
            "| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config"
            " | Command | Exit | Result | Location | Required | Resolves |",
            "| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By"
            " | Current Owner | Reassigned To |",
            "| Item | Work Unit | Owner | Status | Blocker |",
            "| Promotion ID | Durable contract | Promoted to | Where |",
        ):
            with self.subTest(heading=heading):
                self.assertTrue(
                    heading in form, f"missing exact table header: {heading}"
                )
        self.assertEqual(
            1, len(re.findall(r"^### Promotion Receipt$", form, flags=re.MULTILINE))
        )
        self.assertLess(form.index("## Handoff"), form.index("### Promotion Receipt"))
        self.assertLess(
            form.index("### Promotion Receipt"),
            form.index("| Promotion ID | Durable contract | Promoted to | Where |"),
        )


if __name__ == "__main__":
    unittest.main()
