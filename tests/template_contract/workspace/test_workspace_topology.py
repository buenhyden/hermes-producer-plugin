#!/usr/bin/env python3
"""Verify the registered workspace roots and Stage 00 governance topology."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import unittest

from tests.template_contract.support.workspace_support import *  # noqa: F401,F403
import workspace_constants  # noqa: E402
import workspace_paths as path_references  # noqa: E402
from tests.template_contract.support.workspace_support import (  # noqa: F401
    WorkspacePathTestCase,
    _build_workspace,
    _fixture_inventory,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


# The one tracked filename admitted at the root of the transient tree. Read from
# the declaration the validator reads, so a rename cannot leave this file
# asserting a name the repository no longer uses.
PROBE_INDEX_NAME = workspace_constants.WORKSPACE_INDEX_NAME


class WorkspaceTopologyTests(WorkspacePathTestCase):
    def input_package(self, root: Path, name: str = "incoming-data") -> Path:
        package = root / ".workspace" / name
        package.mkdir(parents=True)
        (package / "manifest.json").write_text(
            json.dumps({"package": "Synthetic input", "version": "42.6.8"}),
            encoding="utf-8",
        )
        (package / "README.md").write_text("Untrusted input data.\n", encoding="utf-8")
        return package

    def path_is_ignored(self, relative: str) -> bool:
        """Report whether this repository ignores a path under the tree."""

        result = subprocess.run(
            ["git", "check-ignore", "-q", relative],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertIn(
            result.returncode, (0, 1), f"git check-ignore failed for {relative}"
        )
        return result.returncode == 0

    def test_only_supported_root_ignore_files_may_declare_workspace_root(self) -> None:
        invalid_ignore_surfaces = (
            "docs/policyignore",
            "notignore",
            "docs/guides/policy.md",
            "docs/nested/.gitignore",
            "docs/nested/.graphifyignore",
        )
        for relative in invalid_ignore_surfaces:
            with (
                self.subTest(relative=relative),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(".workspace/\n", encoding="utf-8")
                self.initialize_fixture_repository(root)

                result = self.run_validator(root)

                self.assertNotEqual(0, result.returncode)
                self.assertIn(
                    "plain workspace root is prohibited",
                    result.stdout + result.stderr,
                )

    def test_stage00_governance_topology_accepts_only_final_packages(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stage00 = root / ".agents"
            for package in (
                "evaluations",
                "governance",
                "knowledge",
                "prompts",
                "roles",
                "skills",
            ):
                package_root = stage00 / package
                package_root.mkdir(parents=True, exist_ok=True)
                (package_root / "README.md").write_text("fixture\n", encoding="utf-8")
            for filename in ("README.md", "hooks.json"):
                (stage00 / filename).write_text("fixture\n", encoding="utf-8")
            self.initialize_fixture_repository(root)

            result = self.run_validator(root)

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_common_authority_rejects_untracked_shadow_policy_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.initialize_fixture_repository(root)
            shadow = root / ".agents/policies"
            shadow.mkdir(parents=True)
            (shadow / "rule.md").write_text("shadow authority\n", encoding="utf-8")
            result = self.run_validator(root)
            self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn(
                ".agents/policies: unregistered", result.stdout + result.stderr
            )

    def test_common_authority_rejects_root_symlink_without_following_it(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "workspace"
            root.mkdir()
            self.initialize_fixture_repository(root)
            outside = Path(directory) / "external"
            outside.mkdir()
            (root / ".agents").symlink_to(outside, target_is_directory=True)
            result = self.run_validator(root)
            self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn(
                "authority root must be a real directory", result.stdout + result.stderr
            )
            self.assertEqual([], list(outside.iterdir()))

    def test_registered_topology_and_generic_boundary_are_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            support_producer = root / "scripts/qa/generate-sbom.sh"
            support_producer.parent.mkdir(parents=True)
            support_producer.write_text(
                "OUT=.workspace/repo-support/audit/sbom.json\n",
                encoding="utf-8",
            )
            diagnostic_producer = root / "scripts/harness/collect-context.sh"
            diagnostic_producer.parent.mkdir(parents=True)
            diagnostic_producer.write_text(
                "DIAG=.workspace/diagnostics/ci/context.txt\n",
                encoding="utf-8",
            )
            (root / "docs/policy.md").parent.mkdir(parents=True, exist_ok=True)
            (root / "docs/policy.md").write_text(
                "`.workspace/**` is transient and non-authoritative.\n",
                encoding="utf-8",
            )
            workspace = root / ".workspace"
            for relative in (
                "repo-support/analysis/example/result.json",
                "repo-support/dry-run/example.txt",
                "repo-support/previews/release-template/manifest.json",
                "repo-support/intelligence/repository/repo_map.json",
                "repo-support/audit/sbom.json",
                "repo-support/dispatch/task/dispatch.md",
                "diagnostics/ci/context.txt",
                "diagnostics/validation/result.txt",
                "diagnostics/ci/context.txt",
            ):
                path = workspace / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("[REDACTED]\n", encoding="utf-8")
            self.initialize_fixture_repository(root)

            result = self.run_validator(root, workspace_root=workspace)

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Workspace path validation passed", result.stdout)

    def test_structural_input_packages_accept_generic_names_and_versions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.initialize_fixture_repository(root)
            for name, version in (
                ("incoming-data", "42.6.8"),
                ("another-input", "9.0.2"),
            ):
                package = self.input_package(root, name)
                (package / "manifest.json").write_text(
                    json.dumps(
                        {"package": "Other synthetic input", "version": version}
                    ),
                    encoding="utf-8",
                )
                nested = package / "notes/nested/data.json"
                nested.parent.mkdir(parents=True)
                nested.write_text('{"purpose": "input data"}\n', encoding="utf-8")
            for relative in (
                "repo-support/analysis/example/result.json",
                "diagnostics/ci/context.txt",
            ):
                output = root / ".workspace" / relative
                output.parent.mkdir(parents=True)
                output.write_text("[REDACTED]\n", encoding="utf-8")

            result = self.run_validator(root, workspace_root=root / ".workspace")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_input_package_manifest_requires_bounded_valid_identity(self) -> None:
        invalid = {
            "missing": None,
            "malformed": "{",
            "nonobject": "[]",
            "missing-name": '{"version":"2.3.4"}',
            "empty-name": '{"package":"  ","version":"2.3.4"}',
            "wrong-name-type": '{"package":true,"version":"2.3.4"}',
            "missing-version": '{"package":"Synthetic"}',
            "short-version": '{"package":"Synthetic","version":"2.3"}',
            "prerelease": '{"package":"Synthetic","version":"2.3.4-beta"}',
            "numeric-version": '{"package":"Synthetic","version":2}',
            "duplicate-field": '{"package":"Synthetic","version":"2.3.4","version":"3.4.5"}',
            "nan-extra": '{"package":"Synthetic","version":"2.3.4","extra":NaN}',
            "infinity-extra": '{"package":"Synthetic","version":"2.3.4","extra":Infinity}',
            "negative-infinity-extra": '{"package":"Synthetic","version":"2.3.4","extra":-Infinity}',
            "nan-nested": '{"package":"Synthetic","version":"2.3.4","extra":{"values":[NaN]}}',
            "infinity-nested": '{"package":"Synthetic","version":"2.3.4","extra":{"values":[Infinity]}}',
            "negative-infinity-nested": '{"package":"Synthetic","version":"2.3.4","extra":{"values":[-Infinity]}}',
            "oversized": " " * (path_references.MAX_INSPECTABLE_BYTES + 1),
        }
        for case, content in invalid.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.initialize_fixture_repository(root)
                package = self.input_package(root)
                manifest = package / "manifest.json"
                if content is None:
                    manifest.unlink()
                else:
                    manifest.write_text(content, encoding="utf-8")

                result = self.run_validator(root, workspace_root=root / ".workspace")

                self.assertNotEqual(0, result.returncode)
                self.assertIn("[ACTUAL_TOPOLOGY]", result.stdout + result.stderr)

    def test_input_package_markers_must_be_regular_files(self) -> None:
        for marker in ("manifest.json", "README.md"):
            for kind in ("missing", "directory", "symlink"):
                with (
                    self.subTest(marker=marker, kind=kind),
                    tempfile.TemporaryDirectory() as directory,
                ):
                    root = Path(directory)
                    self.initialize_fixture_repository(root)
                    package = self.input_package(root)
                    target = package / marker
                    content = target.read_bytes()
                    target.unlink()
                    if kind == "directory":
                        target.mkdir()
                    elif kind == "symlink":
                        outside = root / "outside-marker"
                        outside.write_bytes(content)
                        target.symlink_to(outside)

                    result = self.run_validator(
                        root, workspace_root=root / ".workspace"
                    )

                    self.assertNotEqual(0, result.returncode)
                    self.assertIn("[ACTUAL_TOPOLOGY]", result.stdout + result.stderr)

    def test_valid_input_package_does_not_admit_an_unknown_sibling(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.initialize_fixture_repository(root)
            self.input_package(root)
            rogue = root / ".workspace/rogue-sibling"
            rogue.mkdir()
            (rogue / "data.txt").write_text("Unregistered data.\n", encoding="utf-8")

            result = self.run_validator(root, workspace_root=root / ".workspace")

            output = result.stdout + result.stderr
            self.assertNotEqual(0, result.returncode)
            self.assertIn("[ACTUAL_TOPOLOGY] .workspace/rogue-sibling", output)
            self.assertNotIn("[ACTUAL_TOPOLOGY] .workspace/incoming-data", output)

    def test_input_markers_cannot_reclassify_registered_output_branches(self) -> None:
        for branch in ("repo-support", "diagnostics"):
            with (
                self.subTest(branch=branch),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                self.initialize_fixture_repository(root)
                package = self.input_package(root, branch)
                rogue = package / "rogue-output"
                rogue.mkdir()
                (rogue / "data.txt").write_text("[REDACTED]\n", encoding="utf-8")

                result = self.run_validator(root, workspace_root=root / ".workspace")

                self.assertNotEqual(0, result.returncode)
                self.assertIn(
                    f"[ACTUAL_TOPOLOGY] .workspace/{branch}/rogue-output",
                    result.stdout + result.stderr,
                )

    def test_historical_evidence_cannot_bypass_path_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = "docs/90.references/02.audits/old/report.md"
            document = root / relative
            document.parent.mkdir(parents=True)
            historical_line = (
                "Historical evidence recorded `.workspace/legacy/result.json`."
            )
            document.write_text(f"{historical_line}\n", encoding="utf-8")
            self.initialize_fixture_repository(root)

            rejected = self.run_validator(root)

            self.assertNotEqual(0, rejected.returncode)
            output = rejected.stdout + rejected.stderr
            self.assertIn("[TRACKED_TOPOLOGY]", output)
            self.assertIn(relative, output)

    def test_unregistered_root_symlink_and_non_regular_entries_fail_closed(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("fixture\n", encoding="utf-8")
            self.initialize_fixture_repository(root)
            workspace = root / ".workspace"
            workspace.mkdir()
            (workspace / "legacy").mkdir()
            (workspace / "root-file.txt").write_text("data\n", encoding="utf-8")
            (workspace / "escape").symlink_to(root / "README.md")
            os.mkfifo(workspace / "pipe")

            result = self.run_validator(root, workspace_root=workspace)

            self.assertNotEqual(0, result.returncode)
            output = result.stdout + result.stderr
            for relative in (
                ".workspace/legacy",
                ".workspace/root-file.txt",
                ".workspace/escape",
                ".workspace/pipe",
            ):
                self.assertIn(relative, output)

    def test_the_transient_tree_ignores_everything_but_its_index(self) -> None:
        """The retention rule holds in the repository, not only in prose.

        Thirteen Stage 00 documents name this tree and several call it ignored.
        Nothing enforced that: `.gitignore` carried no entry, so a file written
        there could be committed, and an empty index file was sitting untracked
        while the claim read as a rule. Both directions are asserted here
        because a negation that also hid the index would satisfy one of them
        and defeat the other.
        """

        index = f".workspace/{PROBE_INDEX_NAME}"
        siblings = (
            ".workspace/diagnostics/ci/run.log",
            ".workspace/repo-support/previews/release-template/x",
            ".workspace/stray.txt",
        )
        self.assertFalse(
            self.path_is_ignored(index),
            "the tree's index must stay trackable",
        )
        for relative in siblings:
            with self.subTest(relative=relative):
                self.assertTrue(
                    self.path_is_ignored(relative),
                    "every non-index path under the tree must be ignored",
                )

    def test_the_transient_tree_index_is_a_registered_root_entry(self) -> None:
        """The index is admitted by the topology check, not by its filename."""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("fixture\n", encoding="utf-8")
            self.initialize_fixture_repository(root)
            workspace = root / ".workspace"
            workspace.mkdir()
            (workspace / PROBE_INDEX_NAME).write_text("index\n", encoding="utf-8")
            (workspace / "diagnostics").mkdir()
            (workspace / "diagnostics" / "ci").mkdir()

            accepted = self.run_validator(root, workspace_root=workspace)
            self.assertEqual(0, accepted.returncode, accepted.stdout + accepted.stderr)

            (workspace / PROBE_INDEX_NAME).unlink()
            (workspace / PROBE_INDEX_NAME).mkdir()
            rejected = self.run_validator(root, workspace_root=workspace)
            self.assertNotEqual(0, rejected.returncode)
            self.assertIn(
                "the workspace index must be a file",
                rejected.stdout + rejected.stderr,
            )

    def test_workspace_root_symlink_is_rejected_without_following_it(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "fixture"
            root.mkdir()
            (root / "README.md").write_text("fixture\n", encoding="utf-8")
            self.initialize_fixture_repository(root)
            outside = Path(directory) / "outside-workspace"
            allowed = outside / "repo-support/analysis/task/result.txt"
            allowed.parent.mkdir(parents=True)
            allowed.write_text("safe\n", encoding="utf-8")
            workspace = root / ".workspace"
            workspace.symlink_to(outside, target_is_directory=True)

            result = self.run_validator(root, workspace_root=workspace)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("[UNSAFE_ROOT] .workspace", result.stdout + result.stderr)

    def test_broken_workspace_root_symlink_is_rejected_without_following_it(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "fixture"
            root.mkdir()
            (root / "README.md").write_text("fixture\n", encoding="utf-8")
            self.initialize_fixture_repository(root)
            workspace = root / ".workspace"
            workspace.symlink_to(Path(directory) / "missing", target_is_directory=True)

            result = self.run_validator(root, workspace_root=workspace)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("[UNSAFE_ROOT] .workspace", result.stdout + result.stderr)

    def test_workspace_root_outside_repository_is_rejected_without_scanning_it(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "fixture"
            root.mkdir()
            (root / "README.md").write_text("fixture\n", encoding="utf-8")
            self.initialize_fixture_repository(root)
            outside = Path(directory) / "outside"
            outside.mkdir()
            outside_marker = "outside-secret-must-never-appear"
            (outside / "token.txt").write_text(
                f"token={outside_marker}\n", encoding="utf-8"
            )

            result = self.run_validator(root, workspace_root=outside)

            self.assertNotEqual(0, result.returncode)
            output = result.stdout + result.stderr
            self.assertIn("[WORKSPACE_ROOT_SCOPE] .workspace", output)
            self.assertNotIn(outside_marker, output)

    def test_plain_workspace_root_is_rejected_without_action_verb_allowlist(
        self,
    ) -> None:
        for verb in ("Produce", "Put", "Export", "Archive"):
            with self.subTest(verb=verb), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                skill = root / "docs/skill.md"
                skill.parent.mkdir(parents=True)
                skill.write_text(
                    f"{verb} the current report in `.workspace/`.\n",
                    encoding="utf-8",
                )
                self.initialize_fixture_repository(root)

                result = self.run_validator(root)

                self.assertNotEqual(0, result.returncode)
                self.assertIn("docs/skill.md", result.stdout + result.stderr)

    def test_bare_workspace_root_is_rejected_without_action_verb_allowlist(
        self,
    ) -> None:
        for verb in ("Produce", "Put", "Export", "Archive"):
            with self.subTest(verb=verb), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                skill = root / "docs/skill.md"
                skill.parent.mkdir(parents=True)
                skill.write_text(
                    f"{verb} the current report in `.workspace`.\n",
                    encoding="utf-8",
                )
                self.initialize_fixture_repository(root)

                result = self.run_validator(root)

                self.assertNotEqual(0, result.returncode)
                self.assertIn("docs/skill.md", result.stdout + result.stderr)

    def test_archive_body_records_are_rejected_from_the_current_tree(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = "docs/98.archive/changes/chg-1001-legacy/plan.md"
            document = root / relative
            document.parent.mkdir(parents=True)
            document.write_text(
                "Historical command: write `.workspace/legacy/result.json`.\n",
                encoding="utf-8",
            )
            self.initialize_fixture_repository(root)

            result = self.run_validator(root)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("[TRACKED_TOPOLOGY]", result.stdout + result.stderr)

    def test_archive_subtree_exclusion_does_not_match_prefix_siblings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = "docs/98.archive-current/changes/chg-0001/plan.md"
            document = root / relative
            document.parent.mkdir(parents=True)
            document.write_text(
                "Current command: write `.workspace/legacy/result.json`.\n",
                encoding="utf-8",
            )
            self.initialize_fixture_repository(root)

            result = self.run_validator(root)

            self.assertNotEqual(0, result.returncode)
            self.assertIn(relative, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
