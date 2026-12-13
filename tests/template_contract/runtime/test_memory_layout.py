"""Tests for A04A-MEMORY-LAYOUT 3-DB canonical contract, resolver, and collision guard."""

from __future__ import annotations

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import memory_layout  # noqa: E402


class MemoryLayoutTests(unittest.TestCase):
    def test_loads_contract_and_resolves_three_canonical_dbs(self) -> None:
        contract = memory_layout.load_shared_memory_contract(ROOT)
        self.assertEqual("2.0.0", contract["contract_version"])
        self.assertEqual(["codex", "claude", "antigravity"], contract["providers"])

        layout = memory_layout.resolve_layout(ROOT)
        self.assertEqual(
            ROOT.resolve() / ".workspace-memory" / "memory.sqlite3", layout.memory_db
        )
        self.assertEqual(
            ROOT.resolve() / ".workspace-memory" / "capture.sqlite3", layout.capture_db
        )
        self.assertEqual(
            ROOT.resolve() / ".workspace-memory" / "analysis.sqlite3",
            layout.analysis_db,
        )
        self.assertEqual(ROOT.resolve() / ".workspace", layout.temporary_root)

    def test_state_transitions_and_generation_rotation_plan(self) -> None:
        memory_layout.validate_state_transition("active", "maintenance", repo_root=ROOT)
        memory_layout.validate_state_transition("maintenance", "fenced", repo_root=ROOT)
        memory_layout.validate_state_transition("fenced", "verify_only", repo_root=ROOT)
        memory_layout.validate_state_transition("verify_only", "active", repo_root=ROOT)
        with self.assertRaises(memory_layout.LayoutError) as bad:
            memory_layout.validate_state_transition(
                "uninitialized", "active", repo_root=ROOT
            )
        self.assertEqual("INVALID_STATE_TRANSITION", bad.exception.code)

        plan = memory_layout.plan_generation_rotation(
            workspace_id="hermes-producer-plugin",
            current_generation=1,
            current_state="active",
            repo_root=ROOT,
        )
        self.assertEqual(2, plan["new_generation"])
        self.assertFalse(plan["mutated"])

    def test_target_collision_rejects_mismatched_existing_db(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "memory.sqlite3"
            conn = sqlite3.connect(target)
            conn.execute("CREATE TABLE store_meta(key TEXT PRIMARY KEY, value TEXT)")
            conn.execute("INSERT INTO store_meta VALUES('purpose', 'session-capture')")
            conn.execute("INSERT INTO store_meta VALUES('workspace_id', 'other')")
            conn.commit()
            conn.close()

            with self.assertRaises(memory_layout.LayoutError) as err:
                memory_layout.check_target_collision(
                    target,
                    expected_purpose="workspace-memory",
                    expected_workspace_id="hermes-producer-plugin",
                )
            self.assertEqual("TARGET_COLLISION", err.exception.code)


if __name__ == "__main__":
    unittest.main()
