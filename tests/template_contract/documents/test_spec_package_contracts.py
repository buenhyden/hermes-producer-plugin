#!/usr/bin/env python3
"""Stage 03 Spec Package identity, lifecycle, and composition contracts."""

from __future__ import annotations

import json
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib import form_generations  # noqa: E402
from scripts.lib.document_contracts import (  # noqa: E402
    load_registry,
    parse_frontmatter,
    validate_document,
    validate_template_asset,
)
from scripts.lib.document_lifecycle import validate_lifecycle_snapshot  # noqa: E402
from scripts.lib.spec_plan_authority import package_execution_view  # noqa: E402
from scripts.validation import docs_inventory  # noqa: E402
from scripts.validation import spec_evidence  # noqa: E402
from scripts.validation.documents import lifecycle_snapshot  # noqa: E402
from tests.template_contract.support.current_registry import current_registry
from tests.template_contract.support.workspace_support import copy_workspace
from tests.template_contract.support.revision_checkers import close_revision_checkers  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"
STAGE03 = ROOT / "docs/03.specs"
SPEC_TEMPLATE = ROOT / "docs/99.templates/02.templates/03.specs/spec.template.md"


def seed_committed_registry(root: Path) -> None:
    """Commit the current Registry so fixtures read it from Git."""
    registry = root / "docs/99.templates/registry.json"
    registry.parent.mkdir(parents=True)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    registry.write_text(current_registry(ROOT), encoding="utf-8")
    subprocess.run(
        ["git", "add", "docs/99.templates/registry.json"], cwd=root, check=True
    )
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.test",
            "commit",
            "-qm",
            "committed registry",
        ],
        cwd=root,
        check=True,
    )


def stage03_package_rows(text: str) -> set[str]:
    """Return package directories indexed by the current Documents table."""
    pattern = re.compile(
        r"^\|\s*\[[^\]]+\]\(\./(?P<package>[0-9]{4}-[^/)]+)/?\)\s*\|",
        re.MULTILINE,
    )
    return {match.group("package") for match in pattern.finditer(text)}


class SpecPackageContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry(REGISTRY_PATH, repo_root=ROOT)
        if cls.registry is None or diagnostics:
            raise AssertionError(diagnostics)
        cls.profiles = {profile.id: profile for profile in cls.registry.profiles}

    def authored_spec(self) -> str:
        profile = self.profiles["sdlc:spec"]
        values = {
            "title": '"Synthetic Spec Package"',
            "version": '"1.0.0"',
            "owner": '"Governance Architect"',
            "layer": "specs",
            "status": "draft",
            "updated": '"2026-08-31"',
            "type": "sdlc/spec",
            "artifact_id": "SPEC-0999",
        }
        frontmatter = "\n".join(
            f"{key}: {values[key]}" for key in profile.required_keys
        )
        sections = "\n\n".join(
            f"## {heading}\n\nAuthored contract evidence."
            for heading in form_generations.GENERATION7_H2["sdlc:spec"]
        )
        return form_generations.migrate(
            f"---\n{frontmatter}\n---\n\n# Synthetic Spec Package\n\n{sections}\n",
            "sdlc:spec",
        )

    def test_registry_has_one_spec_package_model(self) -> None:
        # Before the family normalization, "the specs family" and "the profiles
        # of the Spec Package" were the same set, so selecting on the `specs:`
        # prefix was enough. The `sdlc` family is broader - it also carries the
        # requirement, architecture and data-model profiles - so this now
        # selects on the stage the profile actually governs. The folder
        # AGENTS.md router lives in the stage but is no package profile.
        spec_profiles = {
            profile.id
            for profile in self.registry.profiles
            if any(
                target.startswith("docs/03.specs/")
                and target not in {"docs/03.specs/AGENTS.md", "docs/03.specs/CLAUDE.md"}
                for target in profile.targets
            )
        }
        self.assertEqual(
            {
                "sdlc:readme-docs-stage",
                "sdlc:spec",
                "sdlc:plan",
                "sdlc:task",
                "sdlc:data-model",
                "sdlc:openapi",
                "sdlc:graphql-schema",
                "sdlc:proto-service",
            },
            spec_profiles,
        )
        self.assertFalse(
            any(
                token in profile_id
                for profile_id in spec_profiles
                for token in ("manifest", "full", "reduced")
            )
        )

    def test_spec_package_lifecycle_is_exact(self) -> None:
        profile = self.profiles["sdlc:spec"]
        self.assertEqual(
            (
                "draft",
                "in-review",
                "approved",
                "cancelled",
                "superseded",
            ),
            profile.allowed_statuses,
        )
        self.assertEqual(
            {
                "draft": ("in-review", "approved", "cancelled"),
                "in-review": ("draft", "approved", "cancelled", "superseded"),
                "approved": ("in-review", "cancelled", "superseded"),
                "cancelled": (),
                "superseded": (),
            },
            profile.transitions,
        )
        self.assertEqual(
            ("approved",),
            profile.authorized_initial_statuses,
        )
        self.assertEqual(
            ("approved",),
            profile.current_allowed_statuses,
        )
        self.assertEqual(("artifact_id",), profile.stable_identity.keys)
        self.assertEqual({"artifact_id": "SPEC"}, profile.stable_identity.prefixes)

    def test_registry_profiles_do_not_own_test_fixtures(self) -> None:
        registry_data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        for profile in registry_data["profiles"]:
            with self.subTest(profile=profile["id"]):
                self.assertNotIn("fixtures", profile)
                self.assertNotIn("target_group", profile)
                self.assertNotIn("required_companions", profile)

    def test_stage03_package_shape_and_completion_are_coherent(self) -> None:
        package_dirs = sorted(path for path in STAGE03.iterdir() if path.is_dir())
        package_rows = stage03_package_rows(
            (STAGE03 / "README.md").read_text(encoding="utf-8")
        )
        cancelled_tasks: set[str] = set()
        for package in package_dirs:
            self.assertFalse((package / "README.md").exists())
            self.assertFalse((package / "design.md").exists())
            self.assertFalse((package / "tests.md").exists())
            specification = package / "spec.md"
            self.assertTrue(specification.is_file())
            relative = specification.relative_to(ROOT).as_posix()
            parsed, diagnostics = parse_frontmatter(
                specification.read_text(encoding="utf-8"),
                path=relative,
            )
            self.assertEqual([], diagnostics)
            assert parsed is not None
            package_status = parsed.fields["status"].value
            self.assertIn(package.name, package_rows)
            if package_status != "completed" or any(
                'status: "in-progress"' in task.read_text(encoding="utf-8")
                or 'status: "ready"' in task.read_text(encoding="utf-8")
                for task in (package / "01.tasks").glob("*.md")
            ):
                continue

            plan = package / "plan.md"
            self.assertTrue(plan.is_file())
            relative = plan.relative_to(ROOT).as_posix()
            parsed_plan, diagnostics = parse_frontmatter(
                plan.read_text(encoding="utf-8"),
                path=relative,
            )
            self.assertEqual([], diagnostics)
            assert parsed_plan is not None
            self.assertEqual("completed", parsed_plan.fields["status"].value)

            tasks = sorted((package / "01.tasks").glob("*.md"))
            self.assertTrue(tasks)
            for task in tasks:
                relative = task.relative_to(ROOT).as_posix()
                parsed_task, diagnostics = parse_frontmatter(
                    task.read_text(encoding="utf-8"),
                    path=relative,
                )
                self.assertEqual([], diagnostics)
                assert parsed_task is not None
                task_status = parsed_task.fields["status"].value
                self.assertIn(task_status, {"completed", "cancelled"})
                if task_status == "cancelled":
                    cancelled_tasks.add(relative)

        if cancelled_tasks:
            snapshot = lifecycle_snapshot(ROOT, self.registry)
            self.assertLessEqual(cancelled_tasks, {item.path for item in snapshot})
            findings = validate_lifecycle_snapshot(
                self.registry,
                snapshot,
                as_of=datetime.now(timezone.utc).date(),
                root=ROOT,
            )
            self.assertEqual(
                [],
                [finding for finding in findings if finding.path in cancelled_tasks],
            )

    def test_derived_stage03_index_enforces_package_row_co_removal(self) -> None:
        header = """\
## Current Contents
### Paths
#### Documents

| Path | Purpose |
| --- | --- |
"""
        package_member = "docs/03.specs/0999-example/spec.md"
        missing_row = docs_inventory.readme_inventory_issues(
            "docs/03.specs/README.md",
            header,
            frozenset({"docs/03.specs/README.md", package_member}),
        )
        self.assertTrue(
            any("missing=['./0999-example/']" in item for item in missing_row)
        )

        stale_row = docs_inventory.readme_inventory_issues(
            "docs/03.specs/README.md",
            header + "| [example](./0999-example/) | Example package |\n",
            frozenset({"docs/03.specs/README.md"}),
        )
        self.assertTrue(any("stale=['./0999-example/']" in item for item in stale_row))

    def test_registered_spec_template_validates_required_sections(self) -> None:
        relative = SPEC_TEMPLATE.relative_to(ROOT).as_posix()
        text = SPEC_TEMPLATE.read_text(encoding="utf-8")
        diagnostics = validate_template_asset(
            self.registry,
            path=relative,
            text=text,
        )
        self.assertEqual([], diagnostics)

    def test_missing_spec_sections_report_exact_diagnostics(self) -> None:
        source = self.authored_spec()
        source = source.replace(
            "\n## Behavior Contract\n",
            "\n## Removed Behavior Contract\n",
            1,
        ).replace(
            "\n## References\n",
            "\n## Removed References\n",
            1,
        )
        diagnostics = validate_document(
            self.registry,
            path="docs/03.specs/0999-synthetic/spec.md",
            text=source,
        )
        self.assertEqual(
            {"Behavior Contract", "References"},
            {
                diagnostic.expected
                for diagnostic in diagnostics
                if diagnostic.code == "DOC_MISSING_SECTION"
            },
        )


class SpecPackageCompletenessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry(REGISTRY_PATH, repo_root=ROOT)
        if cls.registry is None or diagnostics:
            raise AssertionError(diagnostics)
        cls.validate = staticmethod(spec_evidence.validate_stage03_package_completeness)

    def document(self, profile_id: str, *, spec_id: str = "SPEC-0999") -> str:
        profile = next(item for item in self.registry.profiles if item.id == profile_id)
        values = {
            "title": '"Spec Package composition evidence"',
            "version": '"1.0.0"',
            "owner": '"Governance Architect"',
            "layer": "specs",
            "status": "active" if profile_id != "sdlc:task" else "completed",
            "updated": '"2026-08-31"',
            "type": f"sdlc/{profile.profile}",
            "artifact_id": (
                spec_id
                if profile_id == "sdlc:spec"
                else f"{spec_id}-PLAN-0001"
                if profile_id == "sdlc:plan"
                else f"{spec_id}-TSK-0999"
            ),
            "parent_ids": (
                f'["{spec_id}"]'
                if profile_id == "sdlc:plan"
                else f'["{spec_id}-PLAN-0001"]'
            ),
        }
        frontmatter = "\n".join(
            f"{key}: {values[key]}" for key in profile.required_keys
        )
        sections = "\n\n".join(
            f"## {heading}\n\nAuthored Spec Package composition evidence."
            for heading in form_generations.GENERATION7_H2[profile_id]
        )
        return form_generations.migrate(
            f"---\n{frontmatter}\n---\n\n"
            f"# Spec Package composition evidence\n\n{sections}\n",
            profile_id,
        )

    def validate_files(self, files: dict[str, str]) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed_committed_registry(root)
            package = root / "docs/03.specs/0999-composition"
            for relative, text in files.items():
                path = package / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            original_root = self.validate.__globals__["ROOT"]
            try:
                self.validate.__globals__["ROOT"] = root
                return self.validate()
            finally:
                self.validate.__globals__["ROOT"] = original_root


class SpecTraceabilityCoherenceTests(unittest.TestCase):
    """A Spec traces what it declares and names only current Stage 01/02 IDs."""

    def spec(self, tmp: Path, acceptance: str, traceability: str) -> Path:
        seed_committed_registry(tmp)
        path = tmp / "docs/03.specs/0001-sample/spec.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0001"\nstatus: "approved"\n---\n'
            "# Sample\n\n"
            "## Acceptance Criteria\n\n"
            "| ID | Observable result | Requirement ID |\n| --- | --- | --- |\n"
            f"{acceptance}\n\n"
            "## Verification\n\nnone\n\n"
            "## Traceability\n\n"
            "| Requirement ID | Architecture ID | Acceptance ID | Verification ID |\n"
            "| --- | --- | --- | --- |\n"
            f"{traceability}\n\n"
            "## Related Documents\n\n- none\n",
            encoding="utf-8",
        )
        return path

    def test_declared_identifier_set_is_read_from_current_documents(self) -> None:
        declared = spec_evidence.stage12_declared_identifiers()

        self.assertIn("REQ-0001-FR-0001", declared)
        self.assertIn("ADR-0031", declared)
        self.assertNotIn("ADR-9999", declared)
        self.assertNotIn("REQ-0001-FR-0404", declared)


class SpecPackagePromotionTests(unittest.TestCase):
    """A completed package declares a promotion, and the declaration resolves."""

    def plan(self, tmp: Path, rows: str, *, status: str = "approved") -> Path:
        path = tmp / "docs/03.specs/0001-sample/plan.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        spec = path.parent / "spec.md"
        if not spec.exists():
            spec.write_text(
                f'---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0001"\nstatus: "{status}"\n---\n'
                "## Acceptance Criteria\n| ID | Criterion | Acceptance |\n| --- | --- | --- |\n"
                "| AC-1 | Sample. | accepted |\n",
                encoding="utf-8",
            )
        path.write_text(
            f'---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0001-PLAN-0001"\n'
            f'parent_ids: ["SPEC-0001"]\nstatus: "{status}"\n---\n\n# Sample\n\n'
            "## Promotion\n\n"
            "| Durable contract | Promoted to | Where |\n| --- | --- | --- |\n"
            f"{rows}\n\n"
            "## Related Documents\n\n- none\n",
            encoding="utf-8",
        )
        return path

    def authority(self, tmp: Path, relative: str, status: str) -> None:
        path = tmp / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\nstatus: {status}\n---\n\n# Authority\n", encoding="utf-8"
        )

    def test_acceptance_tokens_preserve_issued_namespaced_widths(self) -> None:
        for value in ("AC-0001-01", "AC-0001-001", "AC-1"):
            with self.subTest(value=value):
                self.assertEqual([value], spec_evidence.ACCEPTANCE_ID.findall(value))
        for value in ("AC-0001-0001", "AC-0001-001-2", "AC-0001-01-2"):
            with self.subTest(value=value):
                self.assertEqual([], spec_evidence.ACCEPTANCE_ID.findall(value))

    def test_an_empty_current_stage_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            original = spec_evidence.ROOT
            spec_evidence.ROOT = tmp
            try:
                findings = spec_evidence.validate_spec_package_promotion()
            finally:
                spec_evidence.ROOT = original

        self.assertEqual([], findings)

    def test_a_package_that_has_not_completed_is_not_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            self.plan(tmp, "", status="draft")
            plans = spec_evidence.completed_package_plans(root=tmp)

        self.assertEqual([], plans)


class ExecutionPlanSourceTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = directory / "repository"
        self.addCleanup(close_revision_checkers, self.root)  # Windows locks its cwd
        copy_workspace(self.root)
        self.spec = self.root / "docs/03.specs/0001-synthetic/spec.md"
        self.spec.parent.mkdir(parents=True)
        self.spec.write_text(
            '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0001"\n'
            'status: "approved"\n---\n',
            encoding="utf-8",
        )
        self.plan = self.spec.with_name("plan.md")
        self.plan.write_text(
            '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0001-PLAN-0001"\n'
            'parent_ids: ["SPEC-0001"]\nstatus: "approved"\n---\n\n'
            "## Promotion Map\n\n### Owner and Receipt\n\n"
            "| Promotion ID | Target Owner | Acceptance | Evidence |\n"
            "| --- | --- | --- | --- |\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "docs/03.specs"], cwd=self.root, check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.test",
                "commit",
                "-qm",
                "regular package parents",
            ],
            cwd=self.root,
            check=True,
        )
        self.revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=self.root, text=True
        ).strip()
        self.outside = directory / "synthetic-marker.md"

    def execute(self) -> tuple[subprocess.CompletedProcess[str], dict]:
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/validation/documents.py"),
                "execution",
                "--spec",
                self.spec.relative_to(self.root).as_posix(),
                "--format",
                "json",
            ],
            cwd=self.root,
            env={**os.environ, "PROJECT_TEMPLATE_ROOT": str(self.root)},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertTrue(result.stdout, result.stderr)
        return result, json.loads(result.stdout)

    def test_execution_uses_only_the_selected_regular_plan(self) -> None:
        result, payload = self.execute()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("8.0.0", payload["form_generation"])

        self.outside.write_bytes(b"\xffsynthetic non-UTF-8 marker")
        self.plan.unlink()
        self.plan.symlink_to(self.outside)
        result, payload = self.execute()
        self.assertEqual(1, result.returncode)
        self.assertIsNone(payload["form_generation"])
        self.assertIsNone(payload["execution_state"])
        self.assertIn("plan.md authority unavailable", payload["diagnostics"])

        historical = package_execution_view(self.root, self.spec.parent, self.revision)
        self.assertEqual("8.0.0", historical.form_generation)
        self.assertEqual(("approved", "approved"), historical.parent_authority_statuses)

    def test_execution_reports_missing_and_malformed_plan_as_unavailable(self) -> None:
        self.plan.unlink()
        for malformed in (False, True):
            with self.subTest(malformed=malformed):
                if malformed:
                    self.plan.write_text(
                        "---\ninvalid frontmatter\n---\n", encoding="utf-8"
                    )
                result, payload = self.execute()
                self.assertEqual(1, result.returncode)
                self.assertIsNone(payload["form_generation"])
                self.assertIsNone(payload["execution_state"])
                self.assertIn("plan.md authority unavailable", payload["diagnostics"])


class SpecAuthorityIdentityTests(unittest.TestCase):
    """SPEC-0060: the Spec authority declares itself with the universal key."""

    @classmethod
    def setUpClass(cls) -> None:
        registry, diagnostics = load_registry(REGISTRY_PATH, repo_root=ROOT)
        assert registry is not None and not diagnostics
        cls.registry = registry
        cls.profile = next(item for item in registry.profiles if item.id == "sdlc:spec")

    def test_the_spec_declares_its_package_in_artifact_id(self) -> None:
        """`spec_id` on a Spec repeated the document's own identity.

        `identity_controls.declaration_key` is `artifact_id`, and the Spec was
        the one authority answering with a different key for the same value.
        """

        self.assertIn("artifact_id", self.profile.required_keys)
        self.assertNotIn("spec_id", self.profile.required_keys)
        self.assertNotIn("spec_id", self.profile.optional_keys)

    def test_a_plan_and_a_task_keep_their_owner_reference(self) -> None:
        """A current Plan or Task declares its direct parent only."""

        for profile_id in ("sdlc:plan", "sdlc:task"):
            profile = next(
                item for item in self.registry.profiles if item.id == profile_id
            )
            with self.subTest(profile=profile_id):
                self.assertIn("parent_ids", profile.required_keys)
                self.assertNotIn("spec_id", profile.required_keys)
                self.assertIn("artifact_id", profile.required_keys)
                self.assertEqual(("artifact_id",), profile.stable_identity.keys)


if __name__ == "__main__":
    unittest.main()
