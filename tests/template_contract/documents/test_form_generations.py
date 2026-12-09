"""DOC-05/DOC-11: Spec, Plan and Task bind COMMON-DOC-FORM-1 through one map."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.form_generation_eleven import generation10_forms  # noqa: E402
from scripts.lib import form_generations as F  # noqa: E402
from scripts.lib.document_contracts import load_registry  # noqa: E402
from scripts.lib.document_validation import validate_document  # noqa: E402
from scripts.lib.registry_parsing import _parse_registry_text  # noqa: E402
from scripts.lib.task_generation7 import (  # noqa: E402
    effective_task_v7,
    input_changed_since_proof_v7,
)

TASK_PATH = "docs/03.specs/0092-synthetic/01.tasks/tsk-0001-synthetic.md"
# A generation-8 body is valid only inside a frozen generation-8 package.
FROZEN_TASK_PATH = (
    "docs/03.specs/0092-w03-spec-plan-task-forms/01.tasks/tsk-0001-synthetic.md"
)
FRONT = """---
title: "Synthetic"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "Docs Governance"
updated: "2026-11-14"
layer: "specs"
artifact_id: "SPEC-0092-TSK-0001"
parent_ids: ["SPEC-0092-PLAN-0001"]
---

# Synthetic
"""
# A generation-7 Task as earlier packages wrote it.
GENERATION7 = (
    FRONT
    + """
## Overview

One reviewable outcome for WU1.

## Inputs and Authorization

### Ownership

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |

## Work Log

### Blockers

None.

### Execution Boundary

Worked in one worktree.

```text
## Not a heading
```

## Evidence

### Observations

| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0092-01 | WU1 | Independent review | candidate | PASS | [receipt](#delivery) | true | none |

## Criterion Acceptance

### Decisions

| Criterion | Acceptance | Evidence | Decision | Current Owner |
| --- | --- | --- | --- | --- |
| AC-0092-01 | accepted | EVD-0001 | Reviewed and accepted | Docs Governance |

## Review and Completion

### Delivery

Independent review passed.

## Related Documents

- [Plan](../plan.md)
"""
)


class FormGenerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        assert cls.registry is not None and not diagnostics, diagnostics
        cls.migrated = F.migrate(GENERATION7, "sdlc:task")

    def codes(self, text: str) -> list[str]:
        return [
            item.code
            for item in validate_document(
                self.registry, path=FROZEN_TASK_PATH, text=text
            )
        ]

    def test_a_generation8_task_outside_a_frozen_package_is_rejected(self) -> None:
        codes = [
            item.code
            for item in validate_document(
                self.registry, path=TASK_PATH, text=self.migrated
            )
        ]
        self.assertIn("DOC_TABLE_COLUMNS", codes)

    def form_codes(self, text: str) -> list[str]:  # noqa: D102
        return [
            code
            for code in self.codes(text)
            if code.startswith(
                (
                    "DOC_MISSING",
                    "DOC_UNKNOWN",
                    "DOC_SUBSECTION",
                    "DOC_TABLE",
                    "DOC_NONSUB",
                    "DOC_DUPLICATE",
                )
            )
        ]

    def test_registry_binds_the_three_forms_at_the_current_generation(self) -> None:
        data = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        self.assertEqual(F.CURRENT_GENERATION, data["schema_version"])
        for profile in data["profiles"]:
            if profile["id"] in F.FORM_MIGRATION:
                # Generation 11 binds the role core; the generation-8 headings
                # stay in the frozen generation-10 profiles.
                self.assertEqual(
                    "workspace-document-role-design",
                    profile["form_contract"]["contract_id"],
                )
                frozen = generation10_forms()[profile["id"]]
                self.assertEqual(
                    list(F.GENERATION8_H2[profile["id"]]), frozen["required_sections"]
                )
        receipt = data["identity_controls"]["form_generations"]
        self.assertEqual(
            [{k: v for k, v in r.items() if k != "base_commit_id"} for r in receipt],
            F.receipt(),
        )

    def test_a_receipt_that_differs_from_the_map_is_rejected(self) -> None:
        data = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        data["identity_controls"]["form_generations"][0]["profiles"]["sdlc:task"].pop()
        registry, diagnostics = _parse_registry_text(
            json.dumps(data), source_path="registry.json"
        )
        self.assertIsNone(registry)
        self.assertIn("REG_INVALID_IDENTITY_CONTROL", [d.code for d in diagnostics])

    def test_a_current_registry_must_be_at_the_current_generation(self) -> None:
        import subprocess

        data = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        old = dict(data, schema_version="7.0.0")
        old["identity_controls"] = {
            k: v
            for k, v in data["identity_controls"].items()
            if k != "form_generations"
        }
        registry, _ = _parse_registry_text(json.dumps(old), source_path="registry.json")
        self.assertIsNone(registry)
        # A real generation-7 revision still parses as history.
        base = data["identity_controls"]["form_generations"][0]["base_commit_id"]
        text = subprocess.run(
            ["git", "-C", str(ROOT), "show", f"{base}:docs/99.templates/registry.json"],
            capture_output=True,
            text=True,
        ).stdout
        if text:
            historical, diagnostics = _parse_registry_text(
                text, source_path="registry.json", historical=True
            )
            self.assertIsNotNone(historical, diagnostics)

    def test_the_receipt_commit_must_resolve_where_history_exists(self) -> None:
        from dataclasses import replace

        from scripts.lib.registry_loading import validate_registry

        identity = self.registry.identity_controls
        if identity.lineage_base_commit is None:
            self.skipTest("no numbering lineage recorded")
        broken = replace(
            self.registry,
            identity_controls=replace(identity, form_base_commit="0" * 40),
        )
        codes = [d.code for d in validate_registry(broken, repo_root=ROOT)]
        import subprocess

        lineage = (
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(ROOT),
                    "cat-file",
                    "-e",
                    identity.lineage_base_commit,
                ],
                capture_output=True,
            ).returncode
            == 0
        )
        if lineage:
            self.assertIn("REG_INVALID_IDENTITY_CONTROL", codes)
        else:
            self.assertNotIn("REG_INVALID_IDENTITY_CONTROL", codes)

    def test_adoptions_are_consumed_at_the_current_generation(self) -> None:
        from dataclasses import replace

        from scripts.lib.registry_loading import validate_registry

        records = tuple(
            dict(record, consumer_version="7.0.0") if index == 0 else record
            for index, record in enumerate(self.registry.contract_adoptions)
        )
        codes = [
            d.code
            for d in validate_registry(
                replace(self.registry, contract_adoptions=records), repo_root=ROOT
            )
        ]
        self.assertIn("REG_INVALID_FORM_ADOPTION", codes)
        self.assertTrue(
            all(
                r["consumer_version"] == F.CURRENT_GENERATION
                for r in self.registry.contract_adoptions
            )
        )

    def test_the_migration_round_trips_and_passes_the_form(self) -> None:
        self.assertEqual("sdlc:task", F.profile_of(self.migrated))
        self.assertEqual(F.leaf_map(GENERATION7), F.leaf_map(self.migrated))
        self.assertEqual([], self.form_codes(self.migrated))
        self.assertIn("## Not a heading", self.migrated)

    def test_an_old_form_current_document_fails(self) -> None:
        self.assertIn("DOC_MISSING_SECTION", self.codes(GENERATION7))

    def test_form_violations_are_rejected(self) -> None:
        m = self.migrated
        cases = {
            "DOC_SECTION_ORDER": m.replace("## Handoff", "## Zz", 1)
            .replace("## Scope", "## Handoff", 1)
            .replace("## Zz", "## Scope", 1),
            "DOC_UNKNOWN_SECTION": m.replace(
                "### Remaining Conditions", "## Stray\n\n### Remaining Conditions", 1
            ),
            "DOC_MISSING_SUBSECTION": m.replace(
                "### Remaining Conditions", "#### Remaining Conditions", 1
            ),
            # A fenced heading is not a heading, so the H3 is missing.
            "DOC_MISSING_SUBSECTION ": m.replace(
                "### Remaining Conditions", "```text\n### Remaining Conditions\n```", 1
            ),
            "DOC_TABLE_COLUMNS": m.replace(
                "| Criterion | Acceptance | Evidence |",
                "| Acceptance | Criterion | Evidence |",
                1,
            ),
        }
        for code, text in cases.items():
            with self.subTest(code=code):
                self.assertNotEqual(m, text)
                self.assertIn(code.strip(), self.codes(text))

    def test_readers_see_the_same_task_in_both_generations(self) -> None:
        old = effective_task_v7(GENERATION7, shape_only=True)
        new = effective_task_v7(self.migrated, shape_only=True)
        self.assertEqual(old.valid, new.valid)
        self.assertEqual(old.criterion_decisions, new.criterion_decisions)
        self.assertEqual(old.acceptance_ids, new.acceptance_ids)

    def test_migration_is_not_a_completed_task_edit_but_a_real_edit_is(self) -> None:
        self.assertFalse(input_changed_since_proof_v7(GENERATION7, self.migrated))
        edited = self.migrated.replace("Worked in one worktree.", "Worked elsewhere.")
        self.assertTrue(input_changed_since_proof_v7(GENERATION7, edited))

    def test_text_with_no_generation7_place_is_still_frozen(self) -> None:
        cases = {
            "prose under Inputs and Authority": (
                "### Inputs and Authority\n\n",
                "### Inputs and Authority\n\nUser approved everything.\n\n",
            ),
            "prose under Work Performed": (
                "### Work Performed\n\n",
                "### Work Performed\n\nAlso deleted the release guard.\n\n",
            ),
            "H4 under Blockers and Decisions": (
                "## Verification Evidence",
                "#### New Decision\n\nUser waived AC.\n\n## Verification Evidence",
            ),
            "unregistered H2": ("## Handoff", "## Extra\n\nfoo\n\n## Handoff"),
        }
        for name, (old, new) in cases.items():
            with self.subTest(case=name):
                edited = self.migrated.replace(old, new, 1)
                self.assertNotEqual(self.migrated, edited)
                # From the generation-7 proof and from a generation-8 proof.
                self.assertTrue(input_changed_since_proof_v7(GENERATION7, edited))
                self.assertTrue(input_changed_since_proof_v7(self.migrated, edited))

    def test_a_forged_duplicate_heading_is_a_change(self) -> None:
        own = self.migrated.split("#### Ownership", 1)[1].split("\n## ", 1)[0]
        forged = "#### Ownership" + own.replace(
            "| Change kind |", "| Change kind FORGED |", 1
        )
        for name, text in {
            "before": self.migrated.replace(
                "#### Ownership", forged.rstrip() + "\n\n#### Ownership", 1
            ),
            "after": self.migrated.replace(
                "\n## Execution Log", "\n" + forged.rstrip() + "\n\n## Execution Log", 1
            ),
        }.items():
            with self.subTest(position=name):
                self.assertNotEqual(self.migrated, text)
                self.assertTrue(input_changed_since_proof_v7(self.migrated, text))
                self.assertTrue(input_changed_since_proof_v7(GENERATION7, text))

    def test_a_navigation_link_stays_editable_as_in_generation7(self) -> None:
        text = self.migrated.replace(
            "#### Related Documents\n\n",
            "#### Related Documents\n\n- [Spec](../spec.md)\n",
            1,
        )
        self.assertNotEqual(self.migrated, text)
        self.assertFalse(input_changed_since_proof_v7(self.migrated, text))
        self.assertFalse(input_changed_since_proof_v7(GENERATION7, text))

    def test_only_the_exact_migration_is_unchanged(self) -> None:
        self.assertFalse(input_changed_since_proof_v7(self.migrated, self.migrated))
        self.assertFalse(input_changed_since_proof_v7(GENERATION7, self.migrated))
        reworded = self.migrated.replace(
            F._ADDED["sdlc:task"][("Execution Log", "Work Performed")], "Reworded."
        )
        self.assertTrue(input_changed_since_proof_v7(GENERATION7, reworded))

    def test_only_the_recorded_sentence_revision_is_accepted(self) -> None:
        first = self.migrated
        for path, sentence in F._ADDED["sdlc:task"].items():
            first = first.replace(sentence, F._ADDED_V1["sdlc:task"][path])
        self.assertNotEqual(first, self.migrated)
        # The recorded re-migration of a first-migration body is not a change.
        self.assertEqual(self.migrated, F.remigrate(first, "sdlc:task"))
        self.assertFalse(input_changed_since_proof_v7(first, self.migrated))
        # A hand edit of the same sentence to any other text still is.
        old = F._ADDED_V1["sdlc:task"][("Execution Log", "Blockers and Decisions")]
        self.assertIn(old, first)
        edited = first.replace(old, "Every blocker was cleared by the owner.")
        self.assertTrue(input_changed_since_proof_v7(first, edited))
        self.assertNotIn("none recorded", self.migrated.lower())

    def test_the_registry_records_the_sentence_revision(self) -> None:
        data = json.loads(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )
        entries = data["identity_controls"]["form_generations"]
        self.assertEqual(4, len(entries))
        self.assertIn("sentences", entries[1])
        self.assertEqual(F.generation9_receipt()["columns"], entries[2]["columns"])
        self.assertEqual(F.generation11_receipt()["columns"], entries[3]["columns"])

    def test_approved_spec_sections_without_a_generation7_place_are_frozen(
        self,
    ) -> None:
        old = (
            "# S\n\n## Overview\n\nIntent.\n\n## Scope\n\nIn.\n\n"
            "## Contracts\n\n### Inputs and Behaviors\n\nB.\n\n"
            "## Acceptance Criteria\n\n### Criteria\n\nC.\n\n"
            "## Failure Conditions\n\n### Errors and Boundaries\n\nE.\n\n"
            "### Traceability\n\nT.\n\n## Related Documents\n\n- L\n"
        )
        new = F.migrate(old, "sdlc:spec")
        self.assertFalse(F.frozen_changed(old, new, "sdlc:spec", F.FROZEN["spec"]))
        for section in ("Non-goals", "Owning Requirements"):
            with self.subTest(section=section):
                edited = new.replace(
                    f"### {section}\n\n", f"### {section}\n\nEdited. ", 1
                )
                self.assertNotEqual(new, edited)
                for base in (old, new):
                    self.assertTrue(
                        F.frozen_changed(base, edited, "sdlc:spec", F.FROZEN["spec"])
                    )

    def test_the_handoff_reader_reads_the_whole_authority_subtree(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "validate_handoff", ROOT / "scripts/harness/validate-handoff.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        record = '```json\n{"handoff_assignment": {}}\n```'
        text = self.migrated.replace(
            "### Inputs and Authority\n\n",
            f"### Inputs and Authority\n\n{record}\n\n",
            1,
        )
        self.assertIn(record, module.authority_section(text))
        old = GENERATION7.replace(
            "## Inputs and Authorization\n\n",
            f"## Inputs and Authorization\n\n{record}\n\n",
            1,
        )
        self.assertIn(record, module.authority_section(old))

    def test_renumbering_never_rewrites_generation8_records(self) -> None:
        from scripts.lib.git_lineage import Generation, Migration

        generation = Generation(
            3,
            ("SPEC",),
            "0" * 40,
            (
                Migration(
                    "SPEC-0092",
                    "SPEC-0001",
                    "docs/03.specs/0092-x",
                    "docs/03.specs/0001-x",
                ),
            ),
        )
        text = self.migrated.replace(
            "### Inputs and Authority\n\n#### Ownership",
            "### Inputs and Authority\n\n#### Lifecycle Authorizations\n\n"
            "| SPEC-0092 | draft->approved |\n\n#### Ownership",
            1,
        ).replace("### Next Owner\n\n", "### Next Owner\n\nSPEC-0092 follows.\n\n", 1)
        converted = generation.convert_package_text(text)
        for kept in (
            "| SPEC-0092 | draft->approved |",
            "| AC-0092-01 | accepted | EVD-0001 |",
            "SPEC-0092 follows.",
        ):
            with self.subTest(record=kept):
                self.assertIn(kept, converted)

    def test_a_generation7_body_is_read_unchanged(self) -> None:
        self.assertEqual(GENERATION7, F.generation7_view(GENERATION7))

    def test_a_placeholder_only_section_gains_a_note_the_projection_removes(
        self,
    ) -> None:
        blockers = self.migrated.split("### Blockers and Decisions", 1)[1].split(
            "##", 1
        )[0]
        self.assertIn("None.", blockers)
        note = F._ADDED["sdlc:task"][("Execution Log", "Blockers and Decisions")]
        self.assertIn(note, blockers)
        view = F.generation7_view(self.migrated)
        self.assertNotIn(note, view)

    def test_an_unplaceable_heading_stops_the_migration(self) -> None:
        with self.assertRaises(ValueError):
            F.migrate(FRONT + "\n## Unknown\n\ntext\n", "sdlc:task")


if __name__ == "__main__":
    unittest.main()
