"""Handoff reads the Inputs and Authorization Task section."""

from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(
    os.environ.get("PROJECT_TEMPLATE_ROOT", Path(__file__).resolve().parents[3])
)
SCRIPT = Path(
    os.environ.get("G7_HANDOFF_CANDIDATE", ROOT / "scripts/harness/validate-handoff.py")
)


def _module():
    spec = importlib.util.spec_from_file_location("generation_seven_handoff", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GenerationSevenHandoffTests(unittest.TestCase):
    def _assignment(
        self, generation: str, heading: str, view_state: str = "in-progress"
    ) -> dict:
        module = _module()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = "docs/03.specs/9001-fixture/01.tasks/tsk-0001-work.md"
            task = root / relative
            task.parent.mkdir(parents=True)
            package = task.parent.parent
            (package / "spec.md").write_text(
                '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-9001"\nstatus: "approved"\n---\n',
                encoding="utf-8",
            )
            (package / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-9001-PLAN-0001"\nparent_ids: ["SPEC-9001"]\nstatus: "approved"\n---\n',
                encoding="utf-8",
            )
            assignment = {"goal": "Keep the approved handoff boundary"}
            task.write_text(
                '---\ntype: "sdlc/task"\nartifact_id: "SPEC-9001-TSK-0001"\nparent_ids: ["SPEC-9001-PLAN-0001"]\nstatus: "in-progress"\n---\n'
                f"## {heading}\n```json\n{json.dumps({'handoff_assignment': assignment})}\n```\n"
                "| Baseline Git revision | `git rev-parse HEAD` | PASS | `"
                + "a" * 40
                + "` |\n## Related Documents\n",
                encoding="utf-8",
            )
            view = SimpleNamespace(execution_state=view_state)
            task_state = SimpleNamespace(valid=True, state="in-progress", item_ids=())
            with (
                patch.object(
                    module, "select_contract_generation", return_value=generation
                ),
                patch.object(module, "effective_task", return_value=task_state),
                patch.object(module, "package_execution_view", return_value=view),
            ):
                return module.task_assignment(root, relative)[0]

    def test_selected_seven_reads_inputs_and_authorization(self) -> None:
        self.assertEqual(
            {"goal": "Keep the approved handoff boundary"},
            self._assignment("7.0.0", "Inputs and Authorization"),
        )

    def test_seven_single_in_progress_task_can_handoff_while_peer_blocks_package(
        self,
    ) -> None:
        self.assertEqual(
            {"goal": "Keep the approved handoff boundary"},
            self._assignment("7.0.0", "Inputs and Authorization", "blocked"),
        )


if __name__ == "__main__":
    unittest.main()
