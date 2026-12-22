"""Boundary regressions for the Registry/form/consumer contract slice."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))
sys.path.insert(0, str(ROOT / "scripts/validation"))
from document_contracts import load_registry, validate_template_asset
import docs_inventory
import spec_evidence
from tests.template_contract.support.current_registry import current_registry


class ContractConvergenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, diagnostics = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        assert cls.registry is not None and not diagnostics
        cls.path = "docs/99.templates/02.templates/03.specs/spec.template.md"
        cls.form = (ROOT / cls.path).read_text()

    def test_optional_supersession_is_not_required_in_copy_source(self):
        form = re.sub(r"^supersede(?:s|d_by):.*\n", "", self.form, flags=re.M)
        self.assertEqual(
            [], validate_template_asset(self.registry, path=self.path, text=form)
        )

    def test_malformed_tokens_in_table_and_code_are_rejected(self):
        for body in ("\n| {{lower_case}} |\n", "\n```text\n{{NOT-A-TOKEN}}\n```\n"):
            with self.subTest(body=body):
                self.assertTrue(
                    validate_template_asset(
                        self.registry, path=self.path, text=self.form + body
                    )
                )

    def test_actual_identity_and_title_do_not_become_copy_defaults(self):
        for before, after in (
            ("{{ARTIFACT_ID}}", "SPEC-0042"),
            ("{{TITLE}}", "A repository-specific title"),
        ):
            with self.subTest(field=before):
                self.assertTrue(
                    validate_template_asset(
                        self.registry,
                        path=self.path,
                        text=self.form.replace(before, after),
                    )
                )

    def test_orphan_form_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for profile in self.registry.profiles:
                target = root / profile.template
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("form")
            orphan = root / "docs/99.templates/02.templates/03.specs/orphan.template.md"
            orphan.write_text("unregistered")
            with (
                patch.object(docs_inventory, "ROOT", root),
                patch.object(
                    docs_inventory, "load_registry", return_value=(self.registry, [])
                ),
            ):
                self.assertTrue(
                    any(
                        "orphan" in error
                        for error in docs_inventory.validate_template_inventory()
                    )
                )

    def test_formatter_excludes_frozen_bodies_but_keeps_live_catalogs(self):
        import yaml

        config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
        script = (ROOT / "scripts/qa/format-code-style.sh").read_text()
        hooks = (
            re.search(r"^STYLE_HOOKS=\(\n(.*?)^\)", script, re.M | re.S)
            .group(1)
            .split()
        )
        declarations = {h["id"]: h for repo in config["repos"] for h in repo["hooks"]}
        for hook in hooks:
            exclusion = declarations[hook].get("exclude", "(?!)")
            with self.subTest(hook=hook):
                for disposition in (
                    "01.superseded",
                    "02.retired",
                    "03.resolved",
                ):
                    self.assertTrue(
                        re.search(
                            exclusion, f"docs/98.archive/{disposition}/payload.md"
                        )
                    )
                self.assertFalse(re.search(exclusion, "docs/98.archive/README.md"))
                self.assertFalse(
                    re.search(
                        exclusion, "docs/98.archive/04.tombstones/tomb-ADR-0001.md"
                    )
                )

    def test_schema_filename_has_one_responsibility(self):
        schema = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/document-frontmatter.schema.json"
            ).read_text()
        )
        self.assertTrue(schema["$id"].endswith("/document-frontmatter.schema.json"))
        self.assertFalse(
            (ROOT / "docs/99.templates/01.contracts/frontmatter.schema.json").exists()
        )
        self.assertNotIn("required", schema)
        self.assertNotIn("enum", schema["properties"]["component"])
        # Generic ID syntax is legal to the value grammar; the profile must
        # still reject an identifier that does not belong to its bound path.
        self.assertTrue(
            re.fullmatch(schema["properties"]["artifact_id"]["pattern"], "OTHER-0001")
        )
        from document_contracts import validate_document
        from tests.template_contract.support.diagnostic_emission_support import (
            document,
            governed_spec_document,
        )

        path = governed_spec_document()
        original = document(path).replace(
            'status: "in-progress"', 'status: "approved"', 1
        )
        self.assertEqual([], validate_document(self.registry, path=path, text=original))
        text = re.sub(
            r"^artifact_id:.*$",
            'artifact_id: "OTHER-0001"',
            original,
            count=1,
            flags=re.M,
        )
        self.assertTrue(validate_document(self.registry, path=path, text=text))

    def test_native_envelope_exemption_is_explicit(self):
        data = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        for profile in data["profiles"]:
            if profile["exception_class"] == "native-format":
                self.assertEqual({"mode": "absent"}, profile["frontmatter"])

    @staticmethod
    def coverage_package(root: Path, number: str, criterion: str) -> tuple[Path, Path]:
        from tests.template_contract.profiles.test_readiness_commands import (
            TddCoverageSummaryTests,
        )

        package = root / f"docs/03.specs/{number}-fixture"
        task = package / "01.tasks/tsk-0001-fixture.md"
        TddCoverageSummaryTests.write_task(
            task, task_id="TSK-0001", kind="documentation", red="NOT_APPLICABLE"
        )
        spec = package / "spec.md"
        spec.write_text(
            f'---\ntype: "sdlc/spec"\nartifact_id: "SPEC-{number}"\nstatus: "completed"\n---\n## Acceptance Criteria\n{criterion}\n'
        )
        (package / "plan.md").write_text(
            f'---\ntype: "sdlc/plan"\nartifact_id: "SPEC-{number}-PLAN-0001"\nparent_ids: ["SPEC-{number}"]\nstatus: "completed"\n---\n'
            "## Work Units\n| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n| --- | --- | --- | --- | --- | --- |\n"
            f"| WU-1 | {criterion} | Implement | none | [TSK-0001](01.tasks/tsk-0001-fixture.md) | proof; Task acceptance: AC-1 |\n"
            "## Promotion\n| Durable contract | Target | Evidence |\n| --- | --- | --- |\n| none | fixture only | no durable contract |\n"
        )
        task.write_text(
            task.read_text().replace(
                "\n\n## Review and Completion",
                "\n| Independent review | fixture reviewer | PASS | fixture verdict only |\n\n## Review and Completion",
            )
        )
        return spec, task

    @staticmethod
    def retain_fixture(root: Path) -> None:
        registry = root / "docs/99.templates/registry.json"
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text(current_registry(ROOT), encoding="utf-8")
        for args in (
            ("init", "-q"),
            ("add", "."),
            (
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.test",
                "commit",
                "-qm",
                "fixture proof",
            ),
        ):
            subprocess.run(["git", *args], cwd=root, capture_output=True, check=True)

    def test_generation_seven_reads_criteria_before_planned_evidence(self):
        criteria = (
            "### Criteria\n\n"
            "| ID | Observable result | Requirement ID |\n"
            "| --- | --- | --- |\n"
            "| AC-0001-01 | Result | REQ-0001-FR-0007 |\n"
        )
        evidence = (
            "### Planned Evidence\n\n"
            "| Verification ID | Acceptance ID | Observable evidence | Method "
            "| Test or evidence location |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| V-0001-01 | AC-0001-01 | check | contract-test | tests/x.py |\n"
        )
        trace = (
            "## Failure Conditions\n\n### Traceability\n\n"
            "| Requirement ID | Architecture ID | Acceptance ID | Verification ID |\n"
            "| --- | --- | --- | --- |\n"
            "| REQ-0001-FR-0007 | AD-0001 | AC-0001-01 | V-0001-01 |\n"
        )
        extra = "\n| A | B |\n| --- | --- |\n| x | y |\n"
        cases = {
            "template-form-planned-evidence-table": (criteria + "\n" + evidence, False),
            "second-table-inside-criteria": (criteria + extra + "\n" + evidence, True),
        }
        for name, (section, malformed) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                spec = root / "docs/03.specs/0001-fixture/spec.md"
                spec.parent.mkdir(parents=True)
                spec.write_text("## Acceptance Criteria\n\n" + section + "\n" + trace)
                with patch.object(
                    spec_evidence, "select_contract_generation", return_value="7.0.0"
                ):
                    findings = spec_evidence.spec_traceability_findings(
                        spec, set(), root=root
                    )
                self.assertEqual(
                    malformed,
                    any(
                        "Acceptance Criteria table is malformed" in x for x in findings
                    ),
                    findings,
                )

    def test_index_generator_reads_type_not_retired_classifier(self):
        script = (ROOT / "scripts/docs/update-doc-readme-index.sh").read_text()
        function = script[
            script.index("def doc_type(") : script.index("def normalize_link_target(")
        ]
        namespace = {"Path": Path}
        exec(compile(function, "readme-index-doc-type", "exec"), namespace)
        self.assertEqual(
            "sdlc/plan",
            namespace["doc_type"](ROOT / "AGENTS.md", {"type": "sdlc/plan"}),
        )


class DocumentVersionGrammarTests(unittest.TestCase):
    def test_numeric_document_version_matches_schema_and_reader(self):
        from document_content import _valid_version
        from jsonschema import Draft202012Validator

        schema = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/document-frontmatter.schema.json"
            ).read_text()
        )
        validator = Draft202012Validator(schema)
        for value, valid in [
            ("0.0.0", True),
            ("1.2.3", True),
            ("12.10.4", True),
            ("1.2.3-rc.1", False),
            ("1.2.3+build.7", False),
            ("01.2.3", False),
            ("1.2", False),
            ("v1.2.3", False),
            ("1.2.3\n", False),
            ("1.2.3\r", False),
            ("1.2.3 ", False),
            (" 1.2.3", False),
            ("１.２.３", False),
            (1.2, False),
            (123, False),
            (None, False),
        ]:
            with self.subTest(value=value, consumer="schema"):
                self.assertEqual(valid, validator.is_valid({"version": value}))
            with self.subTest(value=value, consumer="reader"):
                self.assertEqual(valid, _valid_version(value))
