"""Contracts for the workspace policy relocation map (ADR-0037).

Historical records keep the policy path they were written with; readers map
it to the current path. The map must name only moved policies whose former
path is gone and whose current path exists, keep anchors, and leave every
other path unchanged.
"""

from __future__ import annotations

import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import policy_paths  # noqa: E402

# Records written before ADR-0037 or the Q07 cutover keep the former paths;
# everything else is current and must name the new location.
HISTORICAL = re.compile(
    r"^(?:.workspace/workspace_governance_[^/]+/"
    r"|CHANGELOG\.md$"
    r"|docs/98\.archive/"
    r"|docs/99\.templates/01\.contracts/"
    r"|\.agents/evaluations/[^/]+\.json$"
    r"|docs/03\.specs/\d{4}-"
    r"|scripts/lib/policy_paths\.py$"
    r"|tests/template_contract/documents/test_policy_relocation\.py$)"
)


class PolicyRelocationTests(unittest.TestCase):
    def test_every_former_path_is_gone_and_every_current_path_exists(self) -> None:
        for old, new in policy_paths.RELOCATED.items():
            with self.subTest(old=old):
                self.assertFalse((ROOT / old).exists(), old)
                self.assertTrue((ROOT / new).is_file(), new)
                self.assertTrue(new.startswith(policy_paths.WORKSPACE_POLICY_ROOT))

    def test_no_current_file_names_a_former_path(self) -> None:
        listed = (
            subprocess.run(
                ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
            )
            .stdout.decode()
            .split("\0")
        )
        offenders = []
        for name in filter(None, listed):
            if HISTORICAL.match(name) or not (ROOT / name).is_file():
                continue
            try:
                text = (ROOT / name).read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            offenders += [
                f"{name}: {old}" for old in policy_paths.RELOCATED if old in text
            ]
        self.assertEqual(offenders, [])

    def test_a_former_path_maps_with_its_anchor(self) -> None:
        self.assertEqual(
            policy_paths.current_policy_path(".agents/governance/sdlc.md#contract"),
            "docs/00.workspace/03.process/0006-sdlc.md#contract",
        )

    def test_an_unmoved_path_is_unchanged(self) -> None:
        for path in (".agents/governance/bootstrap.md", "docs/README.md", "x.md#a"):
            self.assertEqual(policy_paths.current_policy_path(path), path)

    def test_only_a_stage03_link_to_a_moved_policy_is_relocated(self) -> None:
        old = str(ROOT / ".agents/governance/sdlc.md")
        task = "docs/03.specs/0001-x/tasks/tsk-0001-x.md"
        self.assertEqual(
            policy_paths.relocated_link_target(ROOT, task, old),
            str(ROOT / "docs/00.workspace/03.process/0006-sdlc.md"),
        )
        self.assertEqual(
            policy_paths.relocated_link_target(ROOT, "docs/README.md", old), old
        )
        missing = str(ROOT / ".agents/governance/never-existed.md")
        self.assertEqual(
            policy_paths.relocated_link_target(ROOT, task, missing), missing
        )

    def test_every_moved_file_is_gone_and_present_at_its_current_path(self) -> None:
        for old, new in policy_paths.MOVED_FILES.items():
            with self.subTest(old=old):
                self.assertFalse((ROOT / old).exists(), old)
                self.assertTrue((ROOT / new).is_file(), new)
                self.assertEqual([old], policy_paths.former_paths(new))

    def test_current_common_glossary_does_not_map_to_a_former_owner(self) -> None:
        self.assertEqual(
            policy_paths.current_path(".agents/knowledge/glossary.md#terms"),
            ".agents/knowledge/glossary.md#terms",
        )

    def test_former_mixed_vocabulary_maps_to_its_common_owner(self) -> None:
        self.assertEqual(
            policy_paths.current_path(
                "docs/00.workspace/01.project/vocabulary.md#terms"
            ),
            ".agents/knowledge/glossary.md#terms",
        )

    def test_a_pre_cutover_task_path_maps_to_its_numbered_folder(self) -> None:
        self.assertEqual(
            policy_paths.current_path("docs/03.specs/0146-x/tasks/tsk-0001-x.md", ROOT),
            "docs/03.specs/0146-x/01.tasks/tsk-0001-x.md",
        )

    def test_a_pre_cutover_plan_link_binds_its_task(self) -> None:
        import document_path_binding

        self.assertEqual(
            document_path_binding._current_task_link("[TSK-0001](tasks/tsk-0001-x.md)"),
            "[TSK-0001](01.tasks/tsk-0001-x.md)",
        )
        self.assertEqual(
            document_path_binding._current_task_link("[TSK-0001](01.tasks/t.md)"),
            "[TSK-0001](01.tasks/t.md)",
        )

    def test_approval_authority_is_named_at_either_path(self) -> None:
        self.assertTrue(
            policy_paths.names_approval_authority(
                "| .agents/governance/approval-boundaries.md |"
            )
        )
        self.assertTrue(
            policy_paths.names_approval_authority(policy_paths.APPROVAL_AUTHORITY)
        )
        self.assertFalse(policy_paths.names_approval_authority("CI green"))


if __name__ == "__main__":
    unittest.main()
