"""G7 README indices stay inside their role section; legacy H2 remains readable."""

from __future__ import annotations

import os
import sys
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(
    os.environ.get("PROJECT_TEMPLATE_ROOT", Path(__file__).resolve().parents[3])
)


class GenerationSevenReadmeIndexTests(unittest.TestCase):
    def test_root_responsibility_table_is_explanatory_but_index_header_is_required(
        self,
    ) -> None:
        from scripts.lib.document_contracts import load_registry, validate_document

        registry, diagnostics = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        self.assertIsNotNone(registry, diagnostics)
        assert registry is not None
        root_path = ROOT / "README.md"
        root_source = root_path.read_text(encoding="utf-8")
        self.assertIn("| Path | Purpose |", root_source)
        root_findings = validate_document(
            registry, path="README.md", text=root_source, root=ROOT
        )
        self.assertNotIn(
            "DOC_README_DOCUMENTS_TABLE", {item.code for item in root_findings}
        )

        index_path = ROOT / "docs/README.md"
        index_source = index_path.read_text(encoding="utf-8")
        self.assertIn("| Path | Purpose |", index_source)
        malformed = index_source.replace(
            "| Path | Purpose |", "| Path | Responsibility |", 1
        )
        index_findings = validate_document(
            registry, path="docs/README.md", text=malformed, root=ROOT
        )
        self.assertIn(
            "DOC_README_DOCUMENTS_TABLE", {item.code for item in index_findings}
        )

    def test_renderer_emits_one_nested_documents_heading(self) -> None:
        from scripts.validation.readme_index import render_documents_section

        rows = ["| [spec.md](./spec.md) | Current Spec |"]
        rendered = render_documents_section(rows)
        self.assertTrue(rendered.startswith("#### Documents\n\n"))
        self.assertEqual(1, rendered.count("#### Documents"))
        self.assertNotIn("\n## Documents", rendered)

    def test_nested_document_anchor_rejects_misplaced_or_duplicate_heading(
        self,
    ) -> None:
        from scripts.validation.readme_index import document_table_span

        current = (
            "## Contents\n### Current Items\n#### Documents\n"
            "| Path | Purpose |\n| --- | --- |\n| spec.md | Current Spec |\n"
            "## Usage\n"
        )
        span = document_table_span(current, parent="Contents", heading="Current Items")
        self.assertIsNotNone(span)
        assert span is not None
        self.assertTrue(current[span[0] : span[1]].startswith("#### Documents"))
        self.assertIsNone(
            document_table_span(
                current.replace("## Contents", "## Scope"),
                parent="Contents",
                heading="Current Items",
            )
        )
        self.assertIsNone(
            document_table_span(
                current + "#### Documents\n", parent="Contents", heading="Current Items"
            )
        )

    def test_common_outer_keeps_the_physical_documents_span(self) -> None:
        from scripts.validation.readme_index import document_table_span

        text = (
            "# Navigation\n\n"
            "## 문서 개요\n### 목적과 독자\nReaders.\n"
            "### 책임과 적용 범위\nThis path.\n"
            "## 내용 계약\n### 입력과 전제\nCurrent members.\n"
            "### 본문과 규칙\n"
            "#### Contents\n##### Current Items\n###### Documents\n"
            "| Path | Purpose |\n| --- | --- |\n| [one.md](./one.md) | One |\n"
            "##### Owners\nCurrent owners.\n"
            "## 적용과 확인\n### 적용 방법\nUse the index.\n"
            "### 확인 기준\nCheck direct members.\n"
            "## 관계와 출처\n### 관련 문서\nLocal owners.\n"
            "### 외부 근거\nNone required for this index.\n"
        )
        span = document_table_span(text, parent="Contents", heading="Current Items")
        self.assertIsNotNone(span)
        assert span is not None
        self.assertEqual(
            "###### Documents\n"
            "| Path | Purpose |\n| --- | --- |\n| [one.md](./one.md) | One |\n",
            text[span[0] : span[1]],
        )
        self.assertIsNone(
            document_table_span(
                text.replace("#### Contents", "#### Elsewhere"),
                parent="Contents",
                heading="Current Items",
            )
        )

    def test_common_outer_renderer_retains_nested_documents_level(self) -> None:
        from scripts.validation.readme_index import render_documents_section

        rendered = render_documents_section([], level=6)
        self.assertTrue(rendered.startswith("###### Documents\n\n"))
        self.assertIn("| None |", rendered)

    def test_index_writer_preserves_common_outer_and_rejects_duplicate_anchor(
        self,
    ) -> None:
        from scripts.lib.common_document import is_enveloped, wrap_document
        from tests.template_contract.support.workspace_support import (
            copy_workspace,
            run,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_workspace(root)
            relative = "docs/00.workspace/06.maintenance/README.md"
            path = root / relative
            path.write_text(
                wrap_document(
                    path.read_text(),
                    kind="readme",
                    scope={"subject": "Fixture maintenance", "layer": "workspace"},
                )
            )
            command = [
                "bash",
                "scripts/docs/update-doc-readme-index.sh",
                "00.workspace/06.maintenance",
            ]
            result = run(command, cwd=root)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            updated = path.read_text()
            self.assertTrue(is_enveloped(updated))
            self.assertIn("###### Documents\n", updated)
            self.assertIn(
                "[0001-workspace-maintenance.md](./0001-workspace-maintenance.md)",
                updated,
            )
            path.write_text(
                updated.replace(
                    "###### Documents\n", "###### Documents\n\n###### Documents\n", 1
                )
            )
            before = path.read_bytes()
            rejected = run(command, cwd=root)
            self.assertNotEqual(0, rejected.returncode)
            self.assertEqual(before, path.read_bytes())

    def test_registry_selects_role_h3_instead_of_generic_documents(self) -> None:
        from scripts.lib import document_contracts
        from scripts.lib.document_contracts import load_registry
        from scripts.validation.readme_index import readme_index_shape

        registry, diagnostics = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        self.assertIsNotNone(registry, diagnostics)
        assert registry is not None
        with patch.dict(sys.modules, {"document_contracts": document_contracts}):
            for path, expected in (
                ("docs/README.md", ("Current Contents", "Paths")),
                (".codex/README.md", ("Contents", "Current Items")),
                (".agents/governance/README.md", ("Current Contents", "Paths")),
            ):
                with self.subTest(path=path):
                    self.assertEqual(expected, readme_index_shape(registry, path))

    def test_historical_h2_documents_anchor_remains_readable(self) -> None:
        from scripts.validation.readme_index import document_table_span

        legacy = "## Documents\n| Path | Purpose |\n| --- | --- |\n| spec.md | Issued Spec |\n## Usage\n"
        span = document_table_span(legacy, parent=None)
        self.assertIsNotNone(span)
        assert span is not None
        self.assertTrue(legacy[span[0] : span[1]].startswith("## Documents"))

    def test_repository_workflow_inventory_is_bounded_to_workflow_create_and_review(
        self,
    ) -> None:
        from scripts.validation import repo_metadata

        inventory = (
            "#### Workflow Inventory\n"
            "| Workflow | Classification | Purpose |\n"
            "| --- | --- | --- |\n"
            "| `ci.yml` | CI/CD workflow | Execute current checks |\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            github = root / ".github"
            workflows = github / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "ci.yml").write_text("name: CI\n", encoding="utf-8")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            registry.write_text(
                json.dumps({"schema_version": "7.0.0"}), encoding="utf-8"
            )
            readme = github / "repository-surface.md"
            valid = "## Workflow\n### Create and Review\n" + inventory
            with (
                patch.object(repo_metadata, "ROOT", root),
                patch.object(repo_metadata, "GITHUB_DIR", github),
                patch.object(repo_metadata, "METADATA_WORKFLOW_DIR", workflows),
            ):
                readme.write_text(valid, encoding="utf-8")
                self.assertEqual([], repo_metadata.validate_about_workflow_coverage())
                for malformed in (
                    "## Contents\n### Create and Review\n" + inventory,
                    "## Workflow\n### Elsewhere\n" + inventory,
                    valid + "\n" + inventory,
                ):
                    with self.subTest(malformed=malformed.splitlines()[:2]):
                        readme.write_text(malformed, encoding="utf-8")
                        self.assertTrue(
                            repo_metadata.validate_about_workflow_coverage()
                        )


if __name__ == "__main__":
    unittest.main()
