"""The PR target determines strict Template main admission."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests.template_contract.profiles.test_changed_profile_selection import (
    ROOT,
    SPEC_TEXT,
    git,
    impact,
    write,
)


class MainPrStrictGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        git(self.root, "init", "-q", "-b", "dev")
        registry = self.root / "docs/99.templates/registry.json"
        registry.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
        self.document = "docs/03.specs/0999-fixture/spec.md"
        write(self.root, self.document, SPEC_TEXT)
        git(self.root, "add", ".")
        git(
            self.root,
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "commit",
            "-qm",
            "initial",
        )
        self.identity = patch.object(
            impact.profiles,
            "load_identity",
            return_value=SimpleNamespace(workspace_mode="template"),
        )
        self.identity.start()
        self.addCleanup(self.identity.stop)

    def plan(self, target: str, *, event: str = "pull_request"):
        with patch.dict(
            "os.environ", {"GITHUB_EVENT_NAME": event, "GITHUB_BASE_REF": target}
        ):
            return impact.select_impact("HEAD", root=self.root, stage="pr")

    def test_main_target_document_pr_keeps_content_leaves_and_one_strict_guard(
        self,
    ) -> None:
        write(self.root, self.document, SPEC_TEXT + "Changed prose.\n")
        plan = self.plan("main")
        self.assertTrue(plan.ordinary_document_only)
        self.assertEqual(1, plan.members.count("template-distribution-strict"))
        self.assertIn("document-contract-all", plan.members)
        self.assertIn("cross-links", plan.members)

    def test_main_target_nochange_pr_still_runs_strict_guard(self) -> None:
        plan = self.plan("main")
        self.assertEqual((), plan.changed_paths)
        self.assertEqual(1, plan.members.count("template-distribution-strict"))

    def test_dev_target_and_derived_workspace_do_not_claim_main_release(self) -> None:
        self.assertNotIn("template-distribution-strict", self.plan("dev").members)
        with patch.object(
            impact.profiles,
            "load_identity",
            return_value=SimpleNamespace(workspace_mode="derived"),
        ):
            self.assertNotIn("template-distribution-strict", self.plan("main").members)

    def test_detached_main_target_is_valid_and_invalid_target_fails_closed(
        self,
    ) -> None:
        git(self.root, "checkout", "--detach", "-q")
        self.assertEqual(
            1, self.plan("main").members.count("template-distribution-strict")
        )
        with self.assertRaises(impact.ImpactError):
            self.plan("untrusted")

    def test_spoofed_base_without_pr_event_does_not_upgrade_dev(self) -> None:
        self.assertNotIn(
            "template-distribution-strict", self.plan("main", event="push").members
        )


if __name__ == "__main__":
    unittest.main()
