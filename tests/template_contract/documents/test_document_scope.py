"""Changed-document scope keeps inbound, package and confinement guarantees."""

from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
sys.path.insert(0, str(ROOT / "scripts/lib"))
from document_scope import current_scope, document_scope

SOURCE_TREES = ("scripts/validation", "scripts/lib")


class DocumentScopeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def test_anchor_change_selects_inbound_and_not_unrelated(self):
        self.write("docs/target.md", "# New anchor\n")
        self.write("docs/source.md", "[target](target.md#old-anchor)\n")
        self.write("docs/unrelated.md", "# Unrelated\n")
        with document_scope(self.root, ("docs/target.md",)) as scope:
            self.assertIn("docs/source.md", scope.paths)
            self.assertNotIn("docs/unrelated.md", scope.paths)
            self.assertIs(scope, current_scope(self.root))
        self.assertIsNone(current_scope(self.root))

    def test_deleted_old_name_still_selects_inbound(self):
        self.write("docs/source.md", "[deleted](old.md)\n")
        self.write("docs/new.md", "# Renamed\n")
        with document_scope(self.root, ("docs/old.md", "docs/new.md")) as scope:
            self.assertIn("docs/source.md", scope.paths)

    def test_task_change_keeps_whole_package(self):
        package = "docs/03.specs/0001-example"
        for path in ("spec.md", "plan.md", "01.tasks/tsk-0001-example.md"):
            self.write(f"{package}/{path}", "# Package\n")
        with document_scope(
            self.root, (f"{package}/01.tasks/tsk-0001-example.md",)
        ) as scope:
            self.assertEqual(3, len(scope.paths))

    def test_ignored_preview_and_unrelated_tree_are_not_sources(self):
        self.write(".gitignore", "_workspace/\n")
        self.write("docs/source.md", "# Source\n")
        self.write("_workspace/preview/docs/problem.md", "[broken](missing.md)\n")
        self.write("tests/fixtures/unrelated.md", "[broken](missing.md)\n")
        with document_scope(self.root, None) as scope:
            self.assertEqual(frozenset({"docs/source.md"}), scope.sources)

    def test_rejects_escape_and_symlink_input(self):
        self.write("docs/regular.md", "# Regular\n")
        (self.root / "docs/link.md").symlink_to(self.root / "docs/regular.md")
        for path in (
            "../secret.md",
            "/absolute.md",
            "docs/../secret.md",
            "docs/link.md",
        ):
            with (
                self.subTest(path=path),
                self.assertRaises(ValueError),
                document_scope(self.root, (path,)),
            ):
                pass

    def test_router_inventory_excludes_ignored_preview(self):
        from root_router_contracts import folder_router_paths

        self.write(".gitignore", "_workspace/\n")
        self.write("docs/AGENTS.md", "# AGENTS.md\n")
        self.write("_workspace/preview/docs/AGENTS.md", "# Copied router\n")
        self.assertEqual(("docs/AGENTS.md",), folder_router_paths(self.root))

    def test_text_observation_is_shared_only_within_invocation(self):
        self.write("docs/source.md", "# First\n")
        with document_scope(self.root, ("docs/source.md",)) as scope:
            self.assertEqual("# First\n", scope.text("docs/source.md"))
            self.write("docs/source.md", "# Second\n")
            self.assertEqual("# First\n", scope.text("docs/source.md"))
        with document_scope(self.root, ("docs/source.md",)) as scope:
            self.assertEqual("# Second\n", scope.text("docs/source.md"))

    def test_deleted_identity_selects_bare_id_consumer_from_base(self):
        self.write("docs/owner.md", '---\nartifact_id: "ADR-0001"\n---\n# Owner\n')
        self.write("docs/consumer.md", "Current authority is ADR-0001.\n")
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(self.root),
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            ],
            check=True,
        )
        (self.root / "docs/owner.md").unlink()
        with document_scope(self.root, ("docs/owner.md",), base="HEAD") as scope:
            self.assertIn("docs/consumer.md", scope.paths)

    def test_shared_parse_is_cleared_and_diagnostic_lists_are_independent(self):
        import frontmatter_parsing

        text = "# No frontmatter\n"
        with patch.object(
            frontmatter_parsing,
            "_parse_frontmatter",
            wraps=frontmatter_parsing._parse_frontmatter,
        ) as parser:
            with frontmatter_parsing.frontmatter_invocation():
                _, first = frontmatter_parsing.parse_frontmatter(text, path="doc.md")
                first.clear()
                _, second = frontmatter_parsing.parse_frontmatter(text, path="doc.md")
                self.assertTrue(second)
                self.assertEqual(1, parser.call_count)
            frontmatter_parsing.parse_frontmatter(text, path="doc.md")
            self.assertEqual(2, parser.call_count)

    def test_selected_crosslink_rejects_missing_target_anchor(self):
        from document_scope import run_document_member

        self.write("docs/99.templates/registry.json", "{}")
        self.write("docs/target.md", "# New anchor\n")
        self.write("docs/source.md", "[target](target.md#old-anchor)\n")
        self.write("docs/unrelated.md", "[unrelated](never-existed.md)\n")
        output = io.StringIO()
        with (
            patch(
                "document_scope.load_registry",
                return_value=(SimpleNamespace(profiles=()), []),
            ),
            document_scope(self.root, ("docs/target.md",)),
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(1, run_document_member("cross-links", root=self.root))
        self.assertIn("ANCHOR: docs/source.md", output.getvalue())
        self.assertNotIn("docs/unrelated.md", output.getvalue())

    def test_registry_symlink_is_rejected_before_loading(self):
        self.write("outside.json", "{}")
        target = self.root / "docs/99.templates/registry.json"
        target.parent.mkdir(parents=True)
        target.symlink_to(self.root / "outside.json")
        with patch("document_scope.load_registry") as loader:
            with self.assertRaises(ValueError), document_scope(self.root, ()):
                pass
            loader.assert_not_called()

    def test_former_task_path_keeps_other_package_inbound_anchor_check(self):
        from document_scope import run_document_member

        target = "docs/03.specs/0001-example/01.tasks/tsk-0001-example.md"
        source = "docs/03.specs/0002-consumer/spec.md"
        self.write("docs/99.templates/registry.json", "{}")
        self.write(target, "# New anchor\n")
        self.write(
            source, "[task](../0001-example/tasks/tsk-0001-example.md#old-anchor)\n"
        )
        output = io.StringIO()
        with (
            patch(
                "document_scope.load_registry",
                return_value=(SimpleNamespace(profiles=()), []),
            ),
            document_scope(self.root, (target,)) as scope,
            contextlib.redirect_stdout(output),
        ):
            self.assertIn(source, scope.paths)
            self.assertEqual(1, run_document_member("cross-links", root=self.root))
        self.assertIn("ANCHOR: " + source, output.getvalue())

    def test_conditional_record_scope_preserves_external_task_context(self):
        from dataclasses import replace
        from datetime import date

        from lifecycle_snapshot import _conditional_record_findings
        from lifecycle_types import LifecycleDocument

        task = LifecycleDocument(
            "docs/03.specs/0001-example/01.tasks/tsk-0001-example.md",
            "sdlc:task",
            "in-progress",
            "SRE Ops",
            date(2026, 1, 1),
            (),
            (),
            stable_identity="SPEC-0001-TSK-0001",
        )
        postmortem = LifecycleDocument(
            "docs/05.operations/04.incidents/2026/inc-2026-0001-example/postmortem.md",
            "operation:postmortem",
            "published",
            "SRE Ops",
            date(2026, 1, 1),
            (),
            (),
            body="## Facts\n\nObserved failure and bounded impact.\n\n## Causes\n\nA failed dependency caused the outage.\n\n## Actions\n\n### Owners and Checks\n\n| Action | Owner | Condition | Evidence |\n| --- | --- | --- | --- |\n| Repair dependency | SRE Ops | Next rollout | SPEC-0001-TSK-0001 integration check |\n",
        )
        registry = SimpleNamespace(
            profiles=(
                SimpleNamespace(id="sdlc:task", required_keys_by_status={}),
                SimpleNamespace(id="operation:postmortem", required_keys_by_status={}),
            )
        )
        for target in (
            task,
            replace(task, status="cancelled"),
            replace(task, owner="Other Owner"),
        ):
            with self.subTest(state=target.status, owner=target.owner):
                documents = (postmortem, target)
                broad = _conditional_record_findings(registry, documents)
                scoped = _conditional_record_findings(
                    registry, documents, paths=frozenset({postmortem.path})
                )
                self.assertEqual(broad, scoped)
                self.assertEqual(
                    target.status == "cancelled" or target.owner != "SRE Ops",
                    any(
                        item.code == "LIFECYCLE_POSTMORTEM_ACTION_MISSING"
                        for item in scoped
                    ),
                )

    def test_package_index_removal_keeps_global_metadata_diagnostic(self):
        from datetime import date

        from lifecycle_snapshot import _spec_package_findings
        from lifecycle_types import LifecycleDocument

        package = "docs/03.specs/0001-example"
        docs = tuple(
            LifecycleDocument(
                package + "/" + name,
                profile,
                "approved",
                "Owner",
                date(2026, 1, 1),
                (),
                (),
            )
            for name, profile in (("spec.md", "sdlc:spec"), ("plan.md", "sdlc:plan"))
        )
        self.write("docs/03.specs/README.md", "# Index with missing package row\n")
        with patch(
            "lifecycle_snapshot.package_execution_view",
            return_value=SimpleNamespace(diagnostics=()),
        ):
            broad = _spec_package_findings(docs, root=self.root)
            scoped = _spec_package_findings(
                docs, root=self.root, paths=frozenset({"docs/03.specs/README.md"})
            )
        self.assertEqual(broad, scoped)
        self.assertIn(
            "LIFECYCLE_PACKAGE_INDEX_MISMATCH", {item.code for item in scoped}
        )

    def test_selected_contract_rejects_bad_frontmatter_without_unrelated_body(self):
        import documents
        from document_contracts import load_registry
        from document_scope import run_document_member

        registry, diagnostics = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        self.assertFalse(diagnostics)
        self.write("docs/99.templates/registry.json", "{}")
        target = "docs/05.operations/01.guides/0001-example.md"
        other = "docs/05.operations/01.guides/0002-unrelated.md"
        self.write(target, "# Missing required frontmatter\n")
        self.write(other, "# Also invalid but outside this change\n")
        output = io.StringIO()
        with (
            patch("document_scope.load_registry", return_value=(registry, [])),
            patch.object(
                documents, "validate_issued_identity_history", return_value=()
            ),
            document_scope(self.root, (target,)),
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(
                1, run_document_member("document-contract-all", root=self.root)
            )
        self.assertIn("FM_MISSING", output.getvalue())
        self.assertIn(target, output.getvalue())
        self.assertNotIn(other, output.getvalue())

    def test_scope_ignores_ambient_git_repository_overrides(self):
        import os

        self.write("docs/source.md", "# Source\n")
        with (
            patch.dict(
                os.environ,
                {"GIT_DIR": "/does-not-exist/.git", "GIT_WORK_TREE": "/does-not-exist"},
            ),
            document_scope(self.root, ("docs/source.md",)) as scope,
        ):
            self.assertIn("docs/source.md", scope.sources)

    def test_unreadable_base_does_not_become_empty_previous_identity(self):
        self.write("docs/source.md", "# Source\n")
        with (
            self.assertRaises(subprocess.CalledProcessError),
            document_scope(self.root, ("docs/source.md",), base="nonexistent-revision"),
        ):
            pass

    def test_new_registered_owner_path_joins_same_index(self):
        self.write("docs/99.templates/registry.json", "{}")
        self.write("handbook/generated.owner", "# Registered owner\n")
        registry = SimpleNamespace(
            profiles=(SimpleNamespace(targets=("handbook/*.owner",)),)
        )
        with (
            patch("document_scope.load_registry", return_value=(registry, [])),
            document_scope(self.root, ("handbook/generated.owner",)) as scope,
        ):
            self.assertIn("handbook/generated.owner", scope.sources)
