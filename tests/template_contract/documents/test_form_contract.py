#!/usr/bin/env python3
"""Prove the COMMON-DOC-FORM-1 H3, table and adoption contracts accept and reject."""

from __future__ import annotations

import copy
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.common_document import (  # noqa: E402
    is_enveloped,
    profile_binding,
    wrap_document,
)
from scripts.lib.document_content import (  # noqa: E402
    form_subsection_findings,
    form_table_findings,
)
from scripts.lib.document_contracts import (  # noqa: E402
    load_registry,
    validate_template_asset,
)
from scripts.lib.document_validation import validate_document  # noqa: E402
from scripts.lib.registry_profile_parsing import (  # noqa: E402
    Rejection,
    profile_from_data,
)
from scripts.lib.registry_role_graphs import validate_form_adoptions  # noqa: E402
from tests.template_contract.documents.test_operations_contracts import (  # noqa: E402
    INCIDENT_DIRECTORY,
    postmortem_text,
)
from tests.template_contract.support.derived_workspace import needs_template_document  # noqa: E402
from tests.template_contract.support.diagnostic_emission_support import (  # noqa: E402
    insert_after_payload,
)

REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"
PATH = f"{INCIDENT_DIRECTORY}/postmortem.md"


def current_document(text: str, profile_id: str, path: str) -> str:
    if is_enveloped(text):
        return text
    binding = profile_binding(ROOT, profile_id, path)
    return wrap_document(
        text,
        kind=binding["kind"],
        scope={
            "subject": "Bounded synthetic form consumer",
            "layer": binding["scope_layer"],
        },
        lifecycle="draft" if not binding["status_mapping"] else None,
    )


def append_payload(text: str, additional: str) -> str:
    return insert_after_payload(text, "\n" + additional)


def codes(text: str, registry) -> list[str]:
    return [item.code for item in validate_document(registry, path=PATH, text=text)]


class FormSubsectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        cls.text = current_document(
            postmortem_text(status="published"), "operation:postmortem", PATH
        )
        cls.profiles = {item.id: item for item in cls.registry.profiles}

    def test_registered_form_passes(self) -> None:
        self.assertEqual([], codes(self.text, self.registry))

    def test_h2_allows_commonmark_indentation_and_preserves_literal_hashes(
        self,
    ) -> None:
        indented = self.text.replace("#### Causes\n", "  #### Causes ##\n", 1)
        self.assertEqual([], codes(indented, self.registry))

        literal_hash = self.text.replace("#### Causes\n", "#### Causes#\n", 1)
        self.assertIn("DOC_UNKNOWN_SECTION", codes(literal_hash, self.registry))

    def test_indented_duplicate_h2_is_rejected(self) -> None:
        text = append_payload(self.text, "\n  #### Causes\n\nOther cause.\n")
        self.assertIn("DOC_DUPLICATE_SECTION", codes(text, self.registry))

    @needs_template_document("docs/90.references/02.audits/0001-cr-judgment/README.md")
    def test_flat_h2_cannot_claim_a_registered_h3_from_another_section(self) -> None:
        path = "docs/90.references/02.audits/0001-cr-judgment/README.md"
        text = current_document(
            (ROOT / path).read_text(encoding="utf-8"),
            "reference:audit-pack",
            path,
        )
        mutated = text.replace(
            "#### Scope\n", "#### Scope\n\n##### Limitations\n\nWrong parent.\n", 1
        )
        self.assertNotEqual(text, mutated)
        findings = validate_document(self.registry, path=path, text=mutated)
        self.assertIn("DOC_UNKNOWN_SUBSECTION", {d.code for d in findings})
        local = mutated.replace("##### Limitations", "##### Sampling details", 1)
        self.assertEqual([], validate_document(self.registry, path=path, text=local))

        asset = self.profiles["reference:audit-pack"].template
        copied = (
            (ROOT / asset)
            .read_text(encoding="utf-8")
            .replace("#### Scope\n", "#### Scope\n\n##### Limitations\n", 1)
        )
        findings = validate_template_asset(self.registry, path=asset, text=copied)
        self.assertIn("DOC_TEMPLATE_UNADMITTED_SECTION", {d.code for d in findings})

    def test_setext_h2_cannot_hide_a_second_root_section(self) -> None:
        duplicate = "Impact\n------\n\nOther impact.\n"
        self.assertIn(
            "DOC_UNKNOWN_SECTION",
            codes(append_payload(self.text, "\n" + duplicate), self.registry),
        )
        example = append_payload(self.text, "\n```md\n" + duplicate + "```\n")
        self.assertEqual([], codes(example, self.registry))

    def test_horizontal_rule_after_gfm_table_is_not_a_setext_heading(self) -> None:
        for header, row in (
            ("| X | Y |", "| A | B |"),
            ("| X | Y |", "A"),
            (r"| X \| separator | Y |", "| A | B |"),
        ):
            with self.subTest(header=header, row=row):
                body = append_payload(
                    self.text, f"\n{header}\n| --- | --- |\n{row}\n---\n"
                )
                self.assertEqual([], codes(body, self.registry))

    def test_headings_in_list_items_do_not_satisfy_root_requirements(self) -> None:
        for heading, diagnostic in (
            ("#### Causes", "DOC_MISSING_SECTION"),
            ("##### Contributing Factors", "DOC_MISSING_SUBSECTION"),
        ):
            with self.subTest(heading=heading):
                text = self.text.replace(heading, f"- Example:\n  {heading}", 1)
                self.assertIn(diagnostic, codes(text, self.registry))

    def test_root_sections_ignore_container_headings_and_code(self) -> None:
        for example in (
            "- Example:\n  # Postmortem\n  ## Impact\n  ### Review Decision\n",
            "- Example:\n\n  Postmortem\n  ===\n",
            "> # Postmortem\n> ## Impact\n> ### Review Decision\n",
            "<pre>\n## Example heading\n</pre>\n",
        ):
            with self.subTest(example=example):
                self.assertEqual(
                    [], codes(append_payload(self.text, "\n" + example), self.registry)
                )
        for example in (
            "- Example:\n  ```md\n  ## Fake",
            "```info`text",
        ):
            with self.subTest(example=example):
                text = self.text.replace(
                    "#### Actions\n",
                    f"{example}\n\n#### Actions\n",
                    1,
                )
                self.assertNotEqual(self.text, text)
                self.assertEqual([], codes(text, self.registry))

    def test_root_setext_h1_still_matches_front_matter(self) -> None:
        text = self.text.replace("# Postmortem\n", "Postmortem\n==========\n", 1)
        self.assertNotEqual(self.text, text)
        self.assertEqual([], codes(text, self.registry))

    def test_fenced_code_remains_substantive_without_counting_its_headings(
        self,
    ) -> None:
        for example in (
            "```sh\nprintf '%s\\n' '# Evidence'\n```",
            "> ```sh\n> printf '%s\\n' '# Evidence'\n> ```",
            "    printf '%s\\n' '# Evidence'",
        ):
            with self.subTest(example=example):
                text = self.text.replace("Contributing factors.", example, 1)
                self.assertEqual([], codes(text, self.registry))

    def test_visible_html_and_link_only_remain_substantive(self) -> None:
        for example in (
            "<p>Contributing factors.</p>",
            "<pre>Observed command output\n## Example heading\n</pre>",
            "<https://example.com/evidence>",
            "`observed command output`",
        ):
            with self.subTest(example=example):
                text = self.text.replace("Contributing factors.", example, 1)
                self.assertEqual([], codes(text, self.registry))
        comment = self.text.replace("Contributing factors.", "<!-- comment only -->", 1)
        self.assertIn("DOC_NONSUBSTANTIVE_SUBSECTION", codes(comment, self.registry))

    def test_placeholder_only_h2_is_rejected(self) -> None:
        start = self.text.index("#### Causes\n")
        end = self.text.index("#### Actions\n")
        for placeholder in ("N/A", "(N/A)", "Not applicable", "해당 없음"):
            with self.subTest(placeholder=placeholder):
                text = (
                    self.text[:start]
                    + f"#### Causes\n\n{placeholder}\n\n"
                    + self.text[end:]
                )
                self.assertIn("DOC_NONSUBSTANTIVE_SECTION", codes(text, self.registry))

    @needs_template_document("docs/90.references/02.audits/0001-cr-judgment/README.md")
    def test_profile_local_pack_h3s_are_enforced(self) -> None:
        path = "docs/90.references/02.audits/0001-cr-judgment/README.md"
        text = current_document(
            (ROOT / path).read_text(encoding="utf-8"),
            "reference:audit-pack",
            path,
        )

        def pack_codes(body: str) -> list[str]:
            return [
                item.code
                for item in validate_document(self.registry, path=path, text=body)
            ]

        self.assertEqual([], pack_codes(text))
        start = text.index("##### Limitations")
        end = text.index("##### Consumers")
        self.assertIn("DOC_MISSING_SUBSECTION", pack_codes(text[:start] + text[end:]))
        moved = text[:start] + text[end:]
        moved = moved.replace(
            "#### Findings\n", "#### Findings\n\n" + text[start:end], 1
        )
        self.assertTrue(pack_codes(moved))

    @needs_template_document(
        "docs/90.references/03.data/0001-workspace-facts/m0001-template-workspace-facts.md"
    )
    def test_profile_local_reference_requires_explained_purpose(self) -> None:
        path = (
            "docs/90.references/03.data/0001-workspace-facts/"
            "m0001-template-workspace-facts.md"
        )
        text = current_document(
            (ROOT / path).read_text(encoding="utf-8"),
            "reference:data",
            path,
        )
        self.assertEqual([], validate_document(self.registry, path=path, text=text))

        start = text.index("##### Consumers\n")
        end = text.index("##### Boundaries\n")
        for evidence, substantive in (
            ("N/A", False),
            ("| Claim | Evidence |\n| - | - |\n| TODO | N/A |", False),
            ("| Claim | Evidence |\n| - | - |\n| Workspace facts | N/A |", True),
        ):
            with self.subTest(evidence=evidence):
                body = text[:start] + f"##### Consumers\n\n{evidence}\n\n" + text[end:]
                diagnostics = validate_document(self.registry, path=path, text=body)
                self.assertEqual(
                    not substantive,
                    any(d.code == "DOC_NONSUBSTANTIVE_SUBSECTION" for d in diagnostics),
                )

    def test_missing_required_h3_is_rejected(self) -> None:
        text = self.text.replace(
            "##### Contributing Factors\n\nContributing factors.\n\n", ""
        )
        self.assertIn("DOC_MISSING_SUBSECTION", codes(text, self.registry))

    def test_h3_under_the_wrong_h2_is_rejected(self) -> None:
        text = self.text.replace(
            "##### Contributing Factors\n\nContributing factors.\n\n", ""
        ).replace(
            "##### Impact\n",
            "##### Contributing Factors\n\nContributing factors.\n\n##### Impact\n",
        )
        found = codes(text, self.registry)
        self.assertIn("DOC_MISSING_SUBSECTION", found)
        self.assertIn("DOC_UNKNOWN_SUBSECTION", found)

    def test_reordered_h3_is_rejected(self) -> None:
        text = self.text.replace(
            "##### Contributing Factors\n\nContributing factors.\n\n##### Uncertainty\n\nRoot cause.\n",
            "##### Uncertainty\n\nRoot cause.\n\n##### Contributing Factors\n\nContributing factors.\n",
        )
        self.assertIn("DOC_SUBSECTION_ORDER", codes(text, self.registry))

    def test_duplicate_h3_is_rejected(self) -> None:
        text = self.text.replace(
            "##### Contributing Factors\n\nContributing factors.\n",
            "##### Contributing Factors\n\nContributing factors.\n\n"
            "##### Contributing Factors\n\nAgain.\n",
        )
        self.assertIn("DOC_DUPLICATE_SUBSECTION", codes(text, self.registry))

    def test_unregistered_h3_is_rejected(self) -> None:
        text = self.text.replace(
            "##### Owners and Checks\n",
            "##### Lessons\n\nLessons.\n\n##### Owners and Checks\n",
        )
        self.assertIn("DOC_UNKNOWN_SUBSECTION", codes(text, self.registry))

    def test_root_h3_before_first_h2_is_rejected(self) -> None:
        text = self.text.replace("#### Facts", "##### Event\n\nProof.\n\n#### Facts", 1)
        self.assertIn("DOC_UNKNOWN_SUBSECTION", codes(text, self.registry))

    def test_registered_h4_requires_its_declared_parent(self) -> None:
        path = ".agents/skills/agent-eval/SKILL.md"
        text = (ROOT / path).read_text(encoding="utf-8")
        start = text.index("#### Related Documents")
        end = text.index("### Failure Handling", start)
        misplaced = text[:start] + text[end:].replace(
            "### Artifacts\n", "### Artifacts\n\n" + text[start:end], 1
        )
        diagnostics = validate_document(self.registry, path=path, text=misplaced)
        self.assertIn("DOC_UNKNOWN_SUBSECTION", {d.code for d in diagnostics})

    def test_heading_inside_a_code_fence_does_not_count(self) -> None:
        text = self.text.replace(
            "##### Contributing Factors\n\nContributing factors.\n",
            "```markdown\n##### Contributing Factors\n```\n",
        )
        self.assertIn("DOC_MISSING_SUBSECTION", codes(text, self.registry))

    def test_scaffold_only_h3_is_rejected(self) -> None:
        for body in ("- [ ]", "| Cause | Evidence |\n| - | - |"):
            with self.subTest(body=body):
                text = self.text.replace("Contributing factors.\n", f"{body}\n")
                self.assertIn(
                    "DOC_NONSUBSTANTIVE_SUBSECTION", codes(text, self.registry)
                )

    def test_placeholder_only_h3_is_rejected(self) -> None:
        for body in ("N/A", "- [ ] N/A", "###### Notes\n\nN/A"):
            with self.subTest(body=body):
                text = self.text.replace("Contributing factors.\n", f"{body}\n")
                self.assertIn(
                    "DOC_NONSUBSTANTIVE_SUBSECTION", codes(text, self.registry)
                )

    def test_explained_exclusion_is_substantive(self) -> None:
        text = self.text.replace(
            "Contributing factors.\n",
            "The external service was outside the review scope.\n",
        )
        self.assertEqual([], codes(text, self.registry))

    def test_indented_unregistered_h3_is_rejected(self) -> None:
        text = self.text.replace(
            "##### Owners and Checks\n",
            "  ##### Lessons\n\nLessons.\n\n##### Owners and Checks\n",
        )
        self.assertIn("DOC_UNKNOWN_SUBSECTION", codes(text, self.registry))

    def conditional_runbook(self) -> tuple:
        """The runbook form with its last H3 made conditional, as a synthetic form.

        The adopted role core declares no conditional H3, so the reader rule is
        exercised on a copy instead of a live profile.
        """
        return tuple(
            replace(s, requiredness="conditional", condition="forward_repair")
            if s.title == "Recovery or Forward Repair"
            else s
            for s in self.profiles["operation:runbook"].form_sections
        )

    def test_form_requires_conditional_h3(self) -> None:
        found: list[str] = []
        form_subsection_findings(
            {"Escalation": "### Next Owner\n\nCall the operator."},
            self.conditional_runbook(),
            False,
            lambda code, **kwargs: found.append(code),
            require_conditional=True,
        )
        self.assertEqual(["DOC_MISSING_SUBSECTION"], found)

    def test_absent_conditional_h3_is_allowed(self) -> None:
        sections = {"Escalation": "### Next Owner\n\nCall the operator."}
        found: list[str] = []
        form_subsection_findings(
            sections,
            self.conditional_runbook(),
            True,
            lambda code, **kwargs: found.append(code),
        )
        self.assertEqual([], found)


class FormTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        cls.incident = next(
            item for item in cls.registry.profiles if item.id == "operation:incident"
        )
        # The incident timeline extension table, registered to H3 Timeline.
        cls.tables = [
            table
            for table in cls.incident.template_definition["tables"]
            if table["name"] == "Incident timeline"
        ]

    def findings(self, header: str, separator: str = "| --- | --- | --- |") -> list:
        sections = {
            "Response": f"### Timeline\n\n{header}\n{separator}\n| t | f | s |\n"
        }
        found: list[str] = []
        form_table_findings(
            sections,
            self.incident.form_sections,
            self.tables,
            lambda code, **kwargs: found.append(code),
        )
        return found

    def test_registered_columns_pass(self) -> None:
        self.assertEqual([], self.findings("| 시각 | 확인된 사실 | 출처 |"))

    def test_pipeless_table_with_short_separator_passes(self) -> None:
        sections = {
            "Response": "### Timeline\n\n시각 | 확인된 사실 | 출처\n-|-|-\nt | f | s\n"
        }
        found: list[str] = []
        form_table_findings(
            sections,
            self.incident.form_sections,
            self.tables[:1],
            lambda code, **kwargs: found.append(code),
        )
        self.assertEqual([], found)

    def test_optional_incident_source_cell_can_be_omitted(self) -> None:
        sections = {
            "Response": "### Timeline\n\n| 시각 | 확인된 사실 | 출처 |\n| --- | --- | --- |\n| 12:00 | Service recovered |\n"
        }
        found: list[str] = []
        form_table_findings(
            sections,
            self.incident.form_sections,
            self.tables[:1],
            lambda code, **kwargs: found.append(code),
        )
        self.assertEqual([], found)

    def test_dash_only_body_row_is_not_a_second_table(self) -> None:
        sections = {
            "Response": "### Timeline\n\n| 시각 | 확인된 사실 | 출처 |\n"
            "| --- | --- | --- |\n| - | - | - |\n"
        }
        found: list[str] = []
        form_table_findings(
            sections,
            self.incident.form_sections,
            self.tables[:1],
            lambda code, **kwargs: found.append(code),
        )
        self.assertEqual([], found)

    def test_reordered_columns_are_rejected(self) -> None:
        found = self.findings("| 확인된 사실 | 시각 | 출처 |")
        self.assertEqual(["DOC_TABLE_COLUMNS"], found)

    def test_delimiter_must_match_the_header_width(self) -> None:
        header = "| 시각 | 확인된 사실 | 출처 |"
        for title, delimiter in (
            (header, "| --- | --- |"),
            (header, "| --- | --- | --- ||"),
            (header + "|", "| --- | --- | --- |"),
        ):
            with self.subTest(title=title, delimiter=delimiter):
                self.assertEqual(["DOC_TABLE_COLUMNS"], self.findings(title, delimiter))

    def test_separate_block_with_a_pipe_is_not_a_table_row(self) -> None:
        for block in ("#### Example | explanation", "> Note | quote", "- Note | list"):
            with self.subTest(block=block):
                sections = {
                    "Response": "### Timeline\n\n| 시각 | 확인된 사실 | 출처 |\n"
                    f"| --- | --- | --- |\n{block}\n"
                }
                found: list[str] = []
                form_table_findings(
                    sections,
                    self.incident.form_sections,
                    self.tables[:1],
                    lambda code, **kwargs: found.append(code),
                )
                self.assertEqual(["DOC_TABLE_ROWS"], found)

    @needs_template_document(
        "docs/90.references/03.data/0001-workspace-facts/m0001-template-workspace-facts.md"
    )
    def test_authored_table_requires_registered_minimum_rows(self) -> None:
        path = (
            "docs/90.references/03.data/0001-workspace-facts/"
            "m0001-template-workspace-facts.md"
        )
        text = current_document(
            (ROOT / path).read_text(encoding="utf-8"), "reference:data", path
        )
        start = text.index("| Fact | string | none |")
        end = text.index("##### Schema and Units", start)
        for rows in (
            "",
            "| Fact | | |\n",
            "Fact\n",
            "| | An observation | A source |\n",
        ):
            with self.subTest(rows=rows):
                candidate = text[:start] + rows + "\nAdditional prose.\n\n" + text[end:]
                found = validate_document(self.registry, path=path, text=candidate)
                self.assertIn("DOC_TABLE_ROWS", {d.code for d in found})


class CopyTemplateStructureTests(unittest.TestCase):
    def test_spec_copy_retains_heading_title_order_and_parent(self) -> None:
        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        path = "docs/99.templates/02.templates/03.specs/spec.template.md"
        text = (ROOT / path).read_text(encoding="utf-8")
        first = text.index("#### Overview")
        second = text.index("#### Scope")
        end = text.index("#### Behavior Contract")
        for body, expected in (
            (text.replace("# {{TITLE}}", "# Other title"), "DOC_H1_TITLE_MISMATCH"),
            (
                text[:first] + text[second:end] + text[first:second] + text[end:],
                "DOC_SECTION_ORDER",
            ),
            (
                text.replace("#### Overview\n", "##### Intent\n\n#### Overview\n"),
                "DOC_TEMPLATE_UNADMITTED_SECTION",
            ),
        ):
            with self.subTest(expected=expected):
                found = validate_template_asset(registry, path=path, text=body)
                self.assertIn(expected, {d.code for d in found})


class FormRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        cls.guide = next(
            item for item in cls.data["profiles"] if item["id"] == "operation:guide"
        )

    def parse(self, mutate) -> object:
        profile = copy.deepcopy(self.guide)
        mutate(profile)
        return profile_from_data(profile)

    def test_bound_profile_parses(self) -> None:
        parsed = self.parse(lambda profile: None)
        self.assertNotIsInstance(parsed, Rejection)
        self.assertEqual(
            ("workspace-document-role-design", "4.0.0"), parsed.form_contract
        )

    def test_out_of_order_child_is_rejected(self) -> None:
        def mutate(profile):
            children = profile["form_contract"]["sections"][0]["children"]
            children[0]["order"], children[1]["order"] = 2, 1

        self.assertIsInstance(self.parse(mutate), Rejection)

    def test_h2_list_must_match_section_lists(self) -> None:
        self.assertIsInstance(
            self.parse(
                lambda p: p.update(required_sections=p["required_sections"][:-1])
            ),
            Rejection,
        )

    def test_template_definition_needs_every_field(self) -> None:
        self.assertIsInstance(
            self.parse(lambda p: p["template_definition"].pop("consumer_paths")),
            Rejection,
        )

    def test_table_must_name_a_bound_section(self) -> None:
        def mutate(profile):
            profile["template_definition"]["tables"] = [
                {"section_id": "guide-missing", "columns": ["a", "b"]}
            ]

        self.assertIsInstance(self.parse(mutate), Rejection)

    def test_adopted_profile_needs_its_template_definition(self) -> None:
        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        profiles = tuple(
            replace(item, template_definition=None)
            if item.id == "operation:incident"
            else item
            for item in registry.profiles
        )
        found: list[str] = []
        validate_form_adoptions(
            replace(registry, profiles=profiles),
            lambda code, **kwargs: found.append(code),
        )
        self.assertEqual(["REG_INVALID_FORM_ADOPTION"], found)

    def test_every_profile_needs_its_template_definition(self) -> None:
        """DOC-11: a profile without a common form still declares its definition."""

        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        self.assertTrue(all(p.template_definition for p in registry.profiles))
        profiles = tuple(
            replace(item, template_definition=None)
            if item.id == "archive:tombstone"
            else item
            for item in registry.profiles
        )
        found: list[str] = []
        validate_form_adoptions(
            replace(registry, profiles=profiles),
            lambda code, **kwargs: found.append(code),
        )
        self.assertEqual(["REG_INVALID_FORM_ADOPTION"], found)

    def test_template_definition_paths_exist(self) -> None:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        for profile in data["profiles"]:
            definition = profile["template_definition"]
            for path in (
                definition["consumer_paths"]
                + definition["policy_refs"]
                + definition["vocabulary_refs"]
            ):
                with self.subTest(profile=profile["id"], path=path):
                    self.assertTrue((ROOT / path).exists())

    def test_profile_without_a_form_declares_numeric_edition(self) -> None:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        tombstone = next(p for p in data["profiles"] if p["id"] == "archive:tombstone")
        self.assertNotIsInstance(profile_from_data(copy.deepcopy(tombstone)), Rejection)
        for version in ("profile-local", "1.0.0-rc.1"):
            with self.subTest(version=version):
                definition = {
                    **tombstone["template_definition"],
                    "contract_version": version,
                }
                rejected = profile_from_data(
                    {**tombstone, "template_definition": definition}
                )
                self.assertIsInstance(rejected, Rejection)
                self.assertEqual("template_definition.contract_version", rejected.field)

    def test_changed_bound_section_or_digest_is_rejected(self) -> None:
        from scripts.lib.registry_role_graphs import validate_generation7_roles

        data = copy.deepcopy(self.guide)
        data["form_contract"]["sections"][0]["children"][0]["title"] = "Goal"
        data["template_definition"] = copy.deepcopy(self.guide["template_definition"])
        renamed = profile_from_data(data)
        self.assertNotIsInstance(renamed, Rejection)
        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        swapped = replace(
            registry,
            profiles=tuple(
                renamed if item.id == "operation:guide" else item
                for item in registry.profiles
            ),
        )
        found: list[str] = []
        validate_generation7_roles(swapped, lambda code, **kwargs: found.append(code))
        self.assertIn("REG_INVALID_ROLE_SECTIONS", found)
        zeroed = replace(
            registry,
            contract_adoptions=(
                {
                    **registry.contract_adoptions[0],
                    "content_digest": "sha256:" + "0" * 64,
                },
            ),
        )
        adoption: list[str] = []
        validate_form_adoptions(zeroed, lambda code, **kwargs: adoption.append(code))
        self.assertIn("REG_INVALID_FORM_ADOPTION", adoption)

    def test_form_without_a_pin_is_rejected(self) -> None:
        from unittest import mock

        from scripts.lib import registry_role_graphs

        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        found: list[str] = []
        with mock.patch.dict(registry_role_graphs.FORM_PINS):
            del registry_role_graphs.FORM_PINS["sdlc:architecture-decision"]
            registry_role_graphs.validate_generation7_roles(
                registry, lambda code, **kwargs: found.append(code)
            )
        self.assertIn("REG_INVALID_ROLE_SECTIONS", found)

    def test_form_without_adoption_is_rejected(self) -> None:
        registry = load_registry(REGISTRY_PATH, repo_root=ROOT)[0]
        found: list[str] = []
        validate_form_adoptions(
            replace(registry, contract_adoptions=()),
            lambda code, **kwargs: found.append(code),
        )
        self.assertIn("REG_INVALID_FORM_ADOPTION", found)
        clean: list[str] = []
        validate_form_adoptions(registry, lambda code, **kwargs: clean.append(code))
        self.assertEqual([], clean)


class RegistrySchemaClosureTests(unittest.TestCase):
    """The closed Profile schema must declare every field the live Registry uses."""

    def test_schema_requires_definitions_and_matches_live_versions(self) -> None:
        import jsonschema

        contracts = ROOT / "docs/99.templates/01.contracts"

        schema = json.loads(
            (contracts / "document-profile.schema.json").read_text(encoding="utf-8")
        )
        frontmatter = json.loads(
            (contracts / "document-frontmatter.schema.json").read_text(encoding="utf-8")
        )
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        profile = schema["$defs"]["profile"]
        self.assertIn("key_definitions", schema["required"])
        self.assertIn("template_definition", profile["required"])
        resolver = jsonschema.RefResolver.from_schema(
            schema, store={frontmatter["$id"]: frontmatter}
        )
        validator = jsonschema.Draft202012Validator(schema, resolver=resolver)
        self.assertEqual([], list(validator.iter_errors(data)))
        keys = set(frontmatter["$defs"]["frontmatter_key"]["enum"])
        self.assertLessEqual(set(data["key_definitions"]), keys)
        data["contract_adoptions"][0]["version"] += "\n"
        self.assertFalse(validator.is_valid(data))

    def test_live_registry_fields_are_declared(self) -> None:
        schema = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/document-profile.schema.json"
            ).read_text(encoding="utf-8")
        )
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        profile = schema["$defs"]["profile"]["properties"]
        section = schema["$defs"]["form_section"]["properties"]
        self.assertLessEqual(set(data), set(schema["properties"]))
        for record in data.get("contract_adoptions", []):
            self.assertEqual(
                set(record),
                set(schema["properties"]["contract_adoptions"]["items"]["properties"]),
            )
        for item in data["profiles"]:
            with self.subTest(profile=item["id"]):
                self.assertLessEqual(set(item), set(profile))
                if "form_contract" in item:
                    self.assertEqual(
                        set(item["form_contract"]),
                        set(profile["form_contract"]["properties"]),
                    )
                    for h2 in item["form_contract"]["sections"]:
                        for entry in [h2, *h2["children"]]:
                            self.assertEqual(set(entry), set(section))
                if "template_definition" in item:
                    self.assertEqual(
                        set(item["template_definition"]),
                        set(profile["template_definition"]["properties"]),
                    )


if __name__ == "__main__":
    unittest.main()
