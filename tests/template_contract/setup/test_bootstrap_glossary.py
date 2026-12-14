"""Bootstrap binds the local glossary while retaining common definitions."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

from tests.template_contract.support.workspace_support import (
    BOOTSTRAP_ARGS,
    ROOT,
    copy_release_workspace,
    identity,
    run,
    tree_fingerprint,
)

SOURCE_TREES = ("scripts/setup/lib", "scripts/validation", "scripts/lib")
COMMON = ".agents/knowledge/glossary.md"
LOCAL = "docs/00.workspace/01.project/0002-glossary.md"


class BootstrapGlossaryTests(unittest.TestCase):
    @staticmethod
    def stub_activation(root: Path, code: int) -> None:
        ws = root / "scripts/ws.sh"
        ws.write_text(
            "#!/usr/bin/env bash\n"
            f'if [[ "${{1:-}}" == "validate-derived" ]]; then exit {code}; fi\n'
            "exit 0\n",
            encoding="utf-8",
        )
        ws.chmod(0o755)

    @staticmethod
    def generator_fixture(root: Path) -> Path:
        from scripts.lib.common_document import profile_binding, wrap_document

        shutil.copytree(ROOT / "scripts/lib", root / "scripts/lib")
        script = Path("scripts/setup/lib/bootstrap-documents.sh")
        for relative in (
            script,
            Path("scripts/setup/lib/bootstrap-common.sh"),
            Path("docs/99.templates/registry.json"),
            Path(LOCAL),
            Path("docs/99.templates/01.contracts/common-document-contract.json"),
            Path("docs/99.templates/01.contracts/common-document-bindings.json"),
        ):
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, target)
        registry = json.loads((root / "docs/99.templates/registry.json").read_text())
        for profile_id in ("governance:workspace-glossary", "sdlc:requirement"):
            profile = next(
                row for row in registry["profiles"] if row["id"] == profile_id
            )
            target = root / profile["template"]
            target.parent.mkdir(parents=True, exist_ok=True)
            binding = profile_binding(ROOT, profile_id)
            target.write_text(
                wrap_document(
                    (ROOT / profile["template"]).read_text(),
                    kind=binding["kind"],
                    scope={"subject": "Fixture form", "layer": binding["scope_layer"]},
                )
            )
        (root / "docs/01.requirements").mkdir(parents=True)
        return root / script

    @staticmethod
    def run_generators(root: Path, script: Path) -> subprocess.CompletedProcess:
        inputs = (
            "DESCRIPTION PRODUCT_PURPOSE TARGET_USERS CORE_FEATURES SUCCESS_CRITERIA "
            "DATA_CONSTRAINTS SECURITY_CONSTRAINTS EXTERNAL_SERVICES ENVIRONMENTS "
            "OBSERVABILITY SLO_NEEDED APP_TYPE LANGUAGE_STACK FRAMEWORK_STACK RUNTIME_STACK "
            "PACKAGE_MANAGER DATABASE_STACK DEPLOYMENT_TARGET CI_TARGET RELEASE_MODEL"
        ).split()
        environment = {
            **os.environ,
            **dict.fromkeys(inputs, "reviewed"),
            "REPO_ROOT": str(root),
            "PROJECT_NAME": "Field & Lab",
            "DRY_RUN": "false",
            "INTAKE_FILE": "",
        }
        return subprocess.run(
            [
                "bash",
                "-euo",
                "pipefail",
                "-c",
                'source "${1%/*}/bootstrap-common.sh"; source "$1"; '
                "replace_github_metadata() { :; }; run_readme_updater() { :; }; "
                "bootstrap_replace_project_documents; write_intake_document",
                "fixture",
                str(script),
            ],
            cwd=root,
            env=environment,
            capture_output=True,
            text=True,
        )

    def test_bound_generators_emit_common_outer_and_actual_subject(self) -> None:
        from scripts.lib.common_document import (
            canonical_metadata,
            is_enveloped,
            role_view,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_generators(root, self.generator_fixture(root))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            for profile_id, relative in (
                ("governance:workspace-glossary", LOCAL),
                ("sdlc:requirement", "docs/01.requirements/0001-project-intake.md"),
            ):
                text = (root / relative).read_text()
                self.assertTrue(is_enveloped(text))
                metadata = canonical_metadata(
                    text, profile_id=profile_id, path=relative, root=root
                )
                self.assertEqual("Field & Lab", metadata["scope"]["subject"])
                self.assertEqual(
                    "draft" if profile_id == "sdlc:requirement" else "active",
                    metadata["lifecycle"],
                )
                self.assertNotIn("REQ-0001-IF-0001", text)
                self.assertNotIn("initial_authorization:", text)
                self.assertTrue(
                    re.search(r"^## (?:Purpose|Overview)$", role_view(text), re.M)
                )

    def test_bound_generators_follow_registered_outer_prose_language(self) -> None:
        from scripts.lib.common_document import role_view

        payloads = {}
        with tempfile.TemporaryDirectory() as directory:
            for language in ("en-first", "ko-first"):
                root = Path(directory) / language
                root.mkdir()
                script = self.generator_fixture(root)
                registry_path = root / "docs/99.templates/registry.json"
                registry = json.loads(registry_path.read_text())
                for profile in registry["profiles"]:
                    if profile["id"] in {
                        "governance:workspace-glossary",
                        "sdlc:requirement",
                    }:
                        profile["prose_language"] = language
                registry_path.write_text(json.dumps(registry))
                result = self.run_generators(root, script)
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                payloads[language] = {}
                for relative in (LOCAL, "docs/01.requirements/0001-project-intake.md"):
                    text = (root / relative).read_text()
                    outer_purpose = text.split("### 목적과 독자\n", 1)[1].split(
                        "### 책임과 적용 범위", 1
                    )[0]
                    if language == "ko-first":
                        self.assertNotIn("This ", outer_purpose)
                        self.assertRegex(outer_purpose, "[가-힣]")
                    else:
                        self.assertIn("Document: ", outer_purpose)
                    payloads[language][relative] = role_view(text)
        self.assertEqual(payloads["en-first"], payloads["ko-first"])

    def test_bootstrap_rebinds_only_workspace_scope_headers(self) -> None:
        from scripts.lib.common_document import (
            outer_descriptions,
            role_view,
            wrap_document,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = self.generator_fixture(root)
            header = (
                '---\ntitle: "Workspace procedure"\nversion: "1.0.0"\n'
                'type: "governance/rule"\nstatus: "active"\nowner: "Governance Architect"\n'
                'updated: "2026-11-20"\n---\n# Workspace procedure\n\n'
                "## Purpose\n\nPreserve the Project-Template product reference.\n"
            )
            workspace = root / "docs/00.workspace/04.quality/fixture.md"
            workspace.parent.mkdir(parents=True)
            source = wrap_document(
                header,
                kind="policy",
                scope={"subject": "Project-Template", "layer": "workspace"},
            )
            workspace.write_text(source)
            semantic_heading = workspace.with_name("semantic-heading.md")
            semantic_source = source.replace(
                "### 책임과 적용 범위", "   ###\t책임과 적용 범위 ###", 1
            ).replace("## 내용 계약", "  ##\t내용 계약 ##", 1)
            semantic_heading.write_text(semantic_source)
            korean = workspace.with_name("korean.md")
            korean_source = wrap_document(
                header,
                kind="policy",
                scope={"subject": "Project-Template", "layer": "workspace"},
                prose_language="ko-first",
            )
            korean.write_text(korean_source)
            custom = workspace.with_name("custom.md")
            old_fact = outer_descriptions(
                source, scope={"subject": "Project-Template", "layer": "workspace"}
            )["책임과 적용 범위"]
            custom_fact = (
                "This authored responsibility keeps its Project-Template reference."
            )
            custom_source = source.replace(old_fact, custom_fact, 1)
            custom.write_text(custom_source)
            product = workspace.with_name("product.md")
            product_source = wrap_document(
                header,
                kind="policy",
                scope={"subject": "Project-Template toolkit", "layer": "product"},
            )
            product.write_text(product_source)
            native = workspace.with_name("AGENTS.md")
            native.write_text("# Native route\nRead the canonical policy.\n")
            native_before = native.read_bytes()
            result = self.run_generators(root, script)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            for target, original, label in (
                (workspace, source, "Subject"),
                (korean, korean_source, "대상"),
                (semantic_heading, semantic_source, "Subject"),
            ):
                updated = target.read_text()
                scope = json.loads(re.search(r"(?m)^scope: (.+)$", updated).group(1))
                self.assertEqual(
                    {"subject": "Field & Lab", "layer": "workspace"}, scope
                )
                self.assertIn(f"{label}: Field & Lab.", updated)
                self.assertNotIn(f"{label}: Project-Template.", updated)
                self.assertEqual(
                    role_view(original).split("---", 2)[-1],
                    role_view(updated).split("---", 2)[-1],
                )
            self.assertEqual(
                custom_source.replace(
                    '"subject": "Project-Template"', '"subject": "Field & Lab"', 1
                ),
                custom.read_text(),
            )
            self.assertEqual(product_source, product.read_text())
            self.assertEqual(native_before, native.read_bytes())

    def test_bootstrap_binds_only_the_local_glossary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "fixture"
            copy_release_workspace(root)
            self.stub_activation(root, 0)
            common_before = (root / COMMON).read_bytes()
            project_name = "Field & Lab"
            args = list(BOOTSTRAP_ARGS)
            args[args.index("--name") + 1] = project_name

            result = run(
                ["bash", "scripts/setup/bootstrap-project.sh", *args], cwd=root
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("derived", identity.load_identity(root).workspace_mode)
            retained = (
                root / "docs/00.workspace/05.environment/0001-environment-readiness.md"
            ).read_text()
            scope = json.loads(re.search(r"(?m)^scope: (.+)$", retained).group(1))
            self.assertEqual({"subject": project_name, "layer": "workspace"}, scope)
            responsibility = retained.split("### 책임과 적용 범위\n", 1)[1].split(
                "## 내용 계약", 1
            )[0]
            self.assertIn(project_name, responsibility)
            self.assertNotIn("Subject: Project-Template.", responsibility)
            self.assertEqual(common_before, (root / COMMON).read_bytes())
            local = (root / LOCAL).read_text(encoding="utf-8")
            self.assertIn(f"# {project_name} Workspace Glossary", local)
            self.assertIn("LOCAL-WORKSPACE-NAME", local)
            from scripts.lib.common_document import role_view

            self.assertIn(
                project_name, role_view(local).split("## Local Extensions", 1)[1]
            )
            self.assertIn("LOCAL-ACTIVE-MODE", local)
            self.assertIn("`workspace_mode=derived`", local)
            self.assertNotIn("initial_authorization:", local)
            for stale in (
                "LOCAL-TEMPLATE-DEV",
                "LOCAL-TEMPLATE-MAIN",
                "LOCAL-TEMPLATE-MODE",
                "`workspace_mode=template`",
                "this Project-Template repository",
            ):
                self.assertNotIn(stale, local)
            registry = json.loads(
                (root / "docs/99.templates/registry.json").read_text()
            )
            # Reuse the exact immutable edition, including before staging a
            # registered candidate, as the vocabulary tests do.
            adoption = next(
                row
                for row in registry["contract_adoptions"]
                if row["contract_id"] == "repository-vocabulary"
            )
            snapshot = Path(
                "docs/99.templates/01.contracts/"
                f"repository-vocabulary-{adoption['version']}.json"
            )
            (root / snapshot).write_bytes((ROOT / snapshot).read_bytes())
            profile = next(
                row
                for row in registry["profiles"]
                if row["id"] == "governance:workspace-glossary"
            )
            from scripts.lib.common_document import is_enveloped, role_view

            self.assertEqual(
                is_enveloped((root / profile["template"]).read_text()),
                is_enveloped(local),
            )
            self.assertEqual(
                profile["required_sections"],
                re.findall(r"^## (.+)$", role_view(local), re.M),
            )
            check = run(
                [
                    "python3",
                    "-B",
                    "-c",
                    "import sys; from pathlib import Path; "
                    "sys.path.insert(0, 'scripts/validation'); "
                    "from docs_vocabulary import vocabulary_findings; "
                    "findings = vocabulary_findings(Path.cwd()); "
                    "print('\\n'.join(findings)); sys.exit(bool(findings))",
                ],
                cwd=root,
            )
            self.assertEqual(0, check.returncode, check.stdout + check.stderr)

    def test_activation_failure_restores_local_glossary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "fixture"
            copy_release_workspace(root)
            self.stub_activation(root, 41)
            local_before = (root / LOCAL).read_bytes()
            common_before = (root / COMMON).read_bytes()
            before = tree_fingerprint(root)

            result = run(
                ["bash", "scripts/setup/bootstrap-project.sh", *BOOTSTRAP_ARGS],
                cwd=root,
            )

            self.assertEqual(41, result.returncode, result.stdout + result.stderr)
            self.assertEqual(local_before, (root / LOCAL).read_bytes())
            self.assertEqual(common_before, (root / COMMON).read_bytes())
            self.assertEqual(before, tree_fingerprint(root))
            self.assertEqual("template", identity.load_identity(root).workspace_mode)


if __name__ == "__main__":
    unittest.main()
