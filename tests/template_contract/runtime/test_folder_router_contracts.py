#!/usr/bin/env python3
"""A folder AGENTS.md routes agents to owners and never stands alone."""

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
    rogue_before_scope,
)

from root_router_contracts import validate_folder_routers  # noqa: E402

ROUTER = """# AGENTS.md

> Agent route for this folder.

## Scope

### Allowed Scope

Agents author example documents here.

#### Non-goals

Nothing outside this folder.

### Instruction Precedence

- Owner: [Role](../.agents/roles/role.md)
- Claude: [agent](../.claude/agents/role.md)
- Codex: [agent](../.codex/agents/role.toml)

## Workflow

### Intake

Keep one document per file.

### Execution

Edit only owned files.

## Boundaries

### Authority

Stop at the [Role](../.agents/roles/role.md#hard-stops) Hard Stops.

### Secrets and External Effects

Ask before protected actions.

## Verification

### Checks

- `python3 scripts/validation/documents.py cross-links`

### Reporting

Record actual results.

#### Handoff

Record results in the Task.
"""


class FolderRouterContractTests(unittest.TestCase):
    def fixture(self, directory: str, router: str = ROUTER) -> Path:
        root = Path(directory)
        for path in (
            ".agents/roles/role.md",
            ".claude/agents/role.md",
            ".codex/agents/role.toml",
            "area/README.md",
            "scripts/validation/documents.py",
        ):
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text("x\n", encoding="utf-8")
        (root / "area/AGENTS.md").write_text(router, encoding="utf-8")
        registry = root / "docs/99.templates/registry.json"
        registry.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "docs/99.templates/registry.json", registry)
        return root

    def codes(self, root: Path) -> set[str]:
        return {item.code for item in validate_folder_routers(root)}

    def test_valid_router_passes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(set(), self.codes(self.fixture(directory)))

    def test_repository_folder_routers_pass(self) -> None:
        self.assertEqual((), validate_folder_routers(ROOT))

    def test_stop_and_escalate_must_link_the_role_hard_stops(self) -> None:
        self.assertIn("#hard-stops", ROUTER)
        pointer = "Stop at the [Role](../.agents/roles/role.md#hard-stops) Hard Stops."
        cases = {
            "no pointer": ROUTER.replace(pointer, "Stop when risk expands."),
            "role link without the anchor": ROUTER.replace("#hard-stops", ""),
            "pointer under another H3": ROUTER.replace(
                pointer, "Stop when risk expands."
            ).replace(
                "Edit only owned files.",
                "Edit only owned files; see [Role](../.agents/roles/role.md#hard-stops).",
            ),
        }
        for name, router in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                self.assertNotEqual(ROUTER, router)
                self.assertEqual(
                    {"FOLDER_ROUTER_HARD_STOPS"},
                    self.codes(self.fixture(directory, router)),
                )
        accepted = {
            "titled link": 'Stop at the [Role](../.agents/roles/role.md#hard-stops "Hard Stops") Hard Stops.',
            "angle-bracket link": "Stop at the [Role](<../.agents/roles/role.md#hard-stops>) Hard Stops.",
            "reference link": "Stop at the [Role][hs] Hard Stops.\n\n[hs]: ../.agents/roles/role.md#hard-stops",
        }
        for name, replacement in accepted.items():
            with self.subTest(accepted=name), tempfile.TemporaryDirectory() as d:
                router = ROUTER.replace(pointer, replacement)
                self.assertNotIn(
                    "FOLDER_ROUTER_HARD_STOPS", self.codes(self.fixture(d, router))
                )
        with tempfile.TemporaryDirectory() as directory:
            router = ROUTER.replace(
                pointer, "Stop at the `[Role](../.agents/roles/role.md#hard-stops)`."
            )
            self.assertIn(
                "FOLDER_ROUTER_HARD_STOPS", self.codes(self.fixture(directory, router))
            )

    def test_router_without_readme_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory)
            (root / "area/README.md").unlink()
            self.assertIn("FOLDER_ROUTER_README", self.codes(root))

    def test_router_needs_exact_sections(self) -> None:
        router = ROUTER.replace("## Boundaries", "## Overview")
        with tempfile.TemporaryDirectory() as directory:
            self.assertIn(
                "FOLDER_ROUTER_SECTIONS", self.codes(self.fixture(directory, router))
            )

    def test_router_h3_breaks_emit_only_their_code(self) -> None:
        for suffix, mutate in MUTATIONS.items():
            with (
                self.subTest(suffix=suffix),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = self.fixture(directory, mutate(ROUTER))
                self.assertEqual({"FOLDER_ROUTER_" + suffix}, self.codes(root))

    def test_misplaced_h3_is_missing_and_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, MISPLACED(ROUTER))
            self.assertEqual(
                {
                    "FOLDER_ROUTER_SUBSECTION_MISSING",
                    "FOLDER_ROUTER_SUBSECTION_UNKNOWN",
                },
                self.codes(root),
            )

    def test_fenced_fake_heading_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(
                set(), self.codes(self.fixture(directory, fenced_fake(ROUTER)))
            )

    def test_h3_before_the_first_h2_is_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, rogue_before_scope(ROUTER))
            self.assertEqual({"FOLDER_ROUTER_SUBSECTION_UNKNOWN"}, self.codes(root))

    def test_fenced_h3_before_the_first_h2_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, fenced_rogue_before_scope(ROUTER))
            self.assertEqual(set(), self.codes(root))

    def test_only_real_h3_inside_a_fence_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, fenced_only_h3(ROUTER))
            self.assertEqual({"FOLDER_ROUTER_SUBSECTION_MISSING"}, self.codes(root))

    def test_profile_without_form_contract_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory)
            drop_form_contract(
                root / "docs/99.templates/registry.json", "governance:agents-folder"
            )
            self.assertIn("FOLDER_ROUTER_REGISTRY_PROFILE", self.codes(root))

    def test_unloadable_profile_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory)
            (root / "docs/99.templates/registry.json").unlink()
            self.assertIn("FOLDER_ROUTER_REGISTRY_PROFILE", self.codes(root))

    def test_router_needs_the_h1(self) -> None:
        router = ROUTER.replace("# AGENTS.md", "# Area")
        with tempfile.TemporaryDirectory() as directory:
            self.assertIn(
                "FOLDER_ROUTER_H1", self.codes(self.fixture(directory, router))
            )

    def test_router_links_each_surface(self) -> None:
        for line in ("- Owner:", "- Claude:", "- Codex:"):
            router = "\n".join(
                item
                for item in ROUTER.splitlines()
                # The Hard Stops pointer also links `.agents/roles/`; drop it so
                # the Owner line is the only role route under test.
                if not item.startswith((line, "Stop at the"))
            )
            with self.subTest(line=line), tempfile.TemporaryDirectory() as directory:
                self.assertIn(
                    "FOLDER_ROUTER_ROUTES", self.codes(self.fixture(directory, router))
                )

    def test_router_links_resolve(self) -> None:
        router = ROUTER.replace("role.toml", "missing.toml")
        with tempfile.TemporaryDirectory() as directory:
            self.assertIn(
                "FOLDER_ROUTER_LINK", self.codes(self.fixture(directory, router))
            )

    def test_router_agent_links_name_a_linked_role(self) -> None:
        cases = {
            "claude names another role": (
                "- Claude: [agent](../.claude/agents/role.md)",
                "- Claude: [agent](../.claude/agents/other.md)",
            ),
            "codex names another role": (
                "- Codex: [agent](../.codex/agents/role.toml)",
                "- Codex: [agent](../.codex/agents/other.toml)",
            ),
        }
        for name, (old, new) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = self.fixture(directory, ROUTER.replace(old, new))
                for other in (".claude/agents/other.md", ".codex/agents/other.toml"):
                    (root / other).write_text("x\n", encoding="utf-8")
                self.assertEqual({"FOLDER_ROUTER_ROLE_MISMATCH"}, self.codes(root))

    def test_router_command_script_paths_resolve(self) -> None:
        router = ROUTER.replace(
            "`python3 scripts/validation/documents.py cross-links`",
            "`python3 scripts/validation/absent.py cross-links`",
        )
        self.assertNotEqual(ROUTER, router)
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, router)
            self.assertEqual({"FOLDER_ROUTER_CHECK_SCRIPT"}, self.codes(root))

    def test_route_links_must_name_a_canonical_source(self) -> None:
        cases = {
            "owner changed only": (
                "- Owner: [Role](../.agents/roles/role.md)",
                "- Owner: [Role](../.agents/roles/other.md)",
                "",
            ),
            "stop pointer names another role": (
                "Stop at the [Role](../.agents/roles/role.md#hard-stops) Hard Stops.",
                "Stop at the [Other](../.agents/roles/other.md#hard-stops) Hard Stops.",
                "",
            ),
            "claude skill names another skill": (
                "Keep one document per file.",
                "Keep one document per file.",
                "- Procedure: [Skill](../.agents/skills/one/SKILL.md)\n"
                "- Skill: [Skill](../.claude/skills/two/SKILL.md)\n",
            ),
        }
        for name, (old, new, extra) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                router = ROUTER.replace(old, new)
                if extra:
                    router = router.replace(
                        "- Codex: [agent](../.codex/agents/role.toml)\n",
                        "- Codex: [agent](../.codex/agents/role.toml)\n" + extra,
                    )
                self.assertNotEqual(ROUTER, router)
                root = self.fixture(directory, router)
                for other in (
                    ".agents/roles/other.md",
                    ".agents/skills/one/SKILL.md",
                    ".claude/skills/two/SKILL.md",
                ):
                    (root / other).parent.mkdir(parents=True, exist_ok=True)
                    (root / other).write_text("x\n", encoding="utf-8")
                self.assertEqual({"FOLDER_ROUTER_ROLE_MISMATCH"}, self.codes(root))

    def test_fenced_instruction_precedence_heading_is_not_the_owner_list(self) -> None:
        fake = (
            "```markdown\n### Instruction Precedence\n\n"
            "- [Role](../.agents/roles/role.md)\n"
            "- [Other](../.agents/roles/other.md)\n```\n\n"
        )
        router = ROUTER.replace("## Scope\n", fake + "## Scope\n", 1).replace(
            "- Claude: [agent](../.claude/agents/role.md)",
            "- Claude: [agent](../.claude/agents/other.md)",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory, router)
            for other in (".agents/roles/other.md", ".claude/agents/other.md"):
                (root / other).write_text("x\n", encoding="utf-8")
            self.assertIn("FOLDER_ROUTER_ROLE_MISMATCH", self.codes(root))

    def test_check_script_in_a_fence_must_exist(self) -> None:
        router = ROUTER.replace(
            "### Reporting",
            "```bash\nbash scripts/absent.sh\n```\n\n### Reporting",
        )
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(
                {"FOLDER_ROUTER_CHECK_SCRIPT"},
                self.codes(self.fixture(directory, router)),
            )

    def test_router_stays_short(self) -> None:
        router = ROUTER + "\n" * 90 + "Extra.\n"
        with tempfile.TemporaryDirectory() as directory:
            self.assertIn(
                "FOLDER_ROUTER_LENGTH", self.codes(self.fixture(directory, router))
            )

    def test_router_below_another_router_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory)
            package = root / "area/0001-package"
            package.mkdir()
            (package / "README.md").write_text("x\n", encoding="utf-8")
            (package / "AGENTS.md").write_text(
                ROUTER.replace("](../", "](../../"), encoding="utf-8"
            )
            self.assertIn("FOLDER_ROUTER_NESTED", self.codes(root))


if __name__ == "__main__":
    unittest.main()
