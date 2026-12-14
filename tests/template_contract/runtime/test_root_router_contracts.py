#!/usr/bin/env python3
"""Focused regression tests for the two supported root routers."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts/validation"))

from tests.template_contract.support.router_form_mutations import (  # noqa: E402
    MISPLACED,
    MUTATIONS,
    drop_form_contract,
    fenced_fake,
    fenced_only_h3,
    fenced_rogue_before_scope,
    postflight_link_in_intake,
    rogue_before_scope,
)

from root_router_contracts import ROUTER_SPECS, validate_root_router_contracts  # noqa: E402


class RootRouterContractTests(unittest.TestCase):
    def fixture_root(self) -> tempfile.TemporaryDirectory[str]:
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        for rel_path in ROUTER_SPECS:
            shutil.copy2(ROOT / rel_path, root / rel_path)
        registry = root / "docs/99.templates/registry.json"
        registry.parent.mkdir(parents=True)
        shutil.copy2(ROOT / "docs/99.templates/registry.json", registry)
        return temp

    def rewrite(self, root: Path, mutate) -> None:
        path = root / "AGENTS.md"
        path.write_text(mutate(path.read_text(encoding="utf-8")), encoding="utf-8")

    def test_router_h3_breaks_emit_only_their_code(self) -> None:
        for suffix, mutate in MUTATIONS.items():
            with self.subTest(suffix=suffix), self.fixture_root() as directory:
                root = Path(directory)
                self.rewrite(root, mutate)
                self.assertEqual({"ROUTER_" + suffix}, self.codes(root))

    def test_misplaced_h3_is_missing_and_unknown(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            self.rewrite(root, MISPLACED)
            self.assertEqual(
                {"ROUTER_SUBSECTION_MISSING", "ROUTER_SUBSECTION_UNKNOWN"},
                self.codes(root),
            )

    def test_fenced_fake_heading_is_ignored(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            self.rewrite(root, fenced_fake)
            self.assertEqual(set(), self.codes(root))

    def test_h3_before_the_first_h2_is_unknown(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            self.rewrite(root, rogue_before_scope)
            self.assertEqual({"ROUTER_SUBSECTION_UNKNOWN"}, self.codes(root))

    def test_fenced_h3_before_the_first_h2_is_ignored(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            self.rewrite(root, fenced_rogue_before_scope)
            self.assertEqual(set(), self.codes(root))

    def test_only_real_h3_inside_a_fence_is_missing(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            self.rewrite(root, fenced_only_h3)
            self.assertEqual({"ROUTER_SUBSECTION_MISSING"}, self.codes(root))

    def test_tab_and_closing_hash_headings_are_valid_headings(self) -> None:
        variants = {
            "tab_h3": ("### Execution\n", "###\tExecution\n"),
            "closed_h3": ("### Execution\n", "### Execution ###\n"),
            "tab_h2": ("## Verification\n", "##\tVerification\n"),
            "closed_h2": ("## Verification\n", "## Verification ##\n"),
        }
        for name, (old, new) in variants.items():
            with self.subTest(name), self.fixture_root() as directory:
                root = Path(directory)
                self.rewrite(root, lambda t: t.replace(old, new, 1))
                self.assertEqual(set(), self.codes(root))

    def test_profile_without_form_contract_is_reported(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            drop_form_contract(
                root / "docs/99.templates/registry.json", "governance:agents-root"
            )
            self.assertIn("ROUTER_REGISTRY_PROFILE", self.codes(root))

    def test_postflight_link_must_stay_under_verification(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            self.rewrite(root, postflight_link_in_intake)
            self.assertEqual({"ROUTER_SECTION_LINK"}, self.codes(root))

    def test_unloadable_profile_is_reported(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            (root / "docs/99.templates/registry.json").unlink()
            self.assertIn("ROUTER_REGISTRY_PROFILE", self.codes(root))

    def codes(self, root: Path) -> set[str]:
        return {item.code for item in validate_root_router_contracts(root)}

    def test_claude_requires_common_entry_import(self) -> None:
        with self.fixture_root() as directory:
            root = Path(directory)
            path = root / "CLAUDE.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace("@AGENTS.md\n", ""),
                encoding="utf-8",
            )
            self.assertIn("ROUTER_IMPORTS", self.codes(root))

    def test_common_entry_rejects_codex_only_syntax(self) -> None:
        for token in ("spawn_agent", "fork_turns", "agent_type", ".codex/agents/"):
            with self.subTest(token=token), self.fixture_root() as directory:
                root = Path(directory)
                path = root / "AGENTS.md"
                path.write_text(
                    path.read_text(encoding="utf-8") + f"\nUse `{token}`.\n",
                    encoding="utf-8",
                )
                self.assertIn("ROUTER_PROVIDER_SYNTAX", self.codes(root))

    def test_authority_directory_symlink_is_rejected_without_reading_target(
        self,
    ) -> None:
        with (
            self.fixture_root() as directory,
            tempfile.TemporaryDirectory() as external,
        ):
            root = Path(directory)
            target = Path(external)
            (target / "unsafe.md").write_bytes(b"\xff")
            (root / ".agents").symlink_to(target, target_is_directory=True)
            codes = self.codes(root)
            self.assertIn("ROUTER_SYMLINK", codes)

    def test_rejects_missing_bootstrap_route(self) -> None:
        with self.fixture_root() as temp_dir:
            root = Path(temp_dir)
            path = root / "AGENTS.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    ".agents/governance/bootstrap.md",
                    ".agents/governance/missing.md",
                ),
                encoding="utf-8",
            )
            self.assertTrue(self.codes(root) & {"ROUTER_LINK", "ROUTER_SECTION_LINK"})

    def test_rejects_missing_registry_path_route(self) -> None:
        """The Registry route survives losing its link, as a path route.

        The Documentation Protocol forbids a link from a root router into a
        numbered `docs/` stage, so the Registry is required as a code-span
        path instead. Dropping that path must still be caught, or the rule
        change would have quietly removed the route requirement.
        """
        for router in ("AGENTS.md", "CLAUDE.md"):
            with self.subTest(router=router), self.fixture_root() as temp_dir:
                root = Path(temp_dir)
                path = root / router
                path.write_text(
                    path.read_text(encoding="utf-8").replace(
                        "`docs/99.templates/registry.json`",
                        "the document registry",
                    ),
                    encoding="utf-8",
                )
                self.assertIn("ROUTER_SECTION_PATH_ROUTE", self.codes(root))

    def test_registry_route_as_a_link_is_rejected(self) -> None:
        """A restored link would violate the outbound direction rule."""
        with self.fixture_root() as temp_dir:
            root = Path(temp_dir)
            path = root / "AGENTS.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Stage 99 registry (`docs/99.templates/registry.json`)",
                    "[Stage 99 registry](docs/99.templates/registry.json)",
                ),
                encoding="utf-8",
            )
            codes = self.codes(root)
            self.assertTrue(
                codes & {"ROUTER_LINK_UNEXPECTED", "ROUTER_SECTION_PATH_ROUTE"}, codes
            )

    def test_rejects_extra_provider_route(self) -> None:
        with self.fixture_root() as temp_dir:
            root = Path(temp_dir)
            path = root / "AGENTS.md"
            path.write_text(
                path.read_text(encoding="utf-8")
                + "\n[provider note](.gemini/README.md)\n",
                encoding="utf-8",
            )
            self.assertIn("ROUTER_LINK_UNEXPECTED", self.codes(root))

    def test_rejects_missing_common_skill_catalog_route(self) -> None:
        with self.fixture_root() as temp_dir:
            root = Path(temp_dir)
            path = root / "AGENTS.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    ".agents/skills/README.md",
                    ".agents/skills/missing.md",
                ),
                encoding="utf-8",
            )
            self.assertTrue(self.codes(root) & {"ROUTER_LINK", "ROUTER_SECTION_LINK"})

    def test_postflight_route_is_required_in_each_router(self) -> None:
        for router in ("AGENTS.md", "CLAUDE.md"):
            with self.subTest(router=router), self.fixture_root() as temp_dir:
                root = Path(temp_dir)
                path = root / router
                path.write_text(
                    path.read_text(encoding="utf-8").replace(
                        "docs/00.workspace/04.quality/0004-postflight.md",
                        ".agents/governance/unknown.md",
                    ),
                    encoding="utf-8",
                )
                self.assertIn("ROUTER_SECTION_LINK", self.codes(root))

    def test_rejects_copied_policy_section(self) -> None:
        with self.fixture_root() as temp_dir:
            root = Path(temp_dir)
            path = root / "CLAUDE.md"
            path.write_text(
                path.read_text(encoding="utf-8")
                + "\n## Rules\n\nAgents MUST copy this provider policy.\n",
                encoding="utf-8",
            )
            self.assertIn("ROUTER_SECTIONS", self.codes(root))

    def test_rejects_duplicate_native_role_marker(self) -> None:
        with self.fixture_root() as temp_dir:
            root = Path(temp_dir)
            (root / "EXTRA.md").write_text(
                "# Extra\n\n> Thin Claude runtime shim.\n",
                encoding="utf-8",
            )
            self.assertIn("ROUTER_ROLE_DUPLICATE", self.codes(root))


if __name__ == "__main__":
    unittest.main()
