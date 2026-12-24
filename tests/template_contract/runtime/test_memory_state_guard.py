"""Tests for the Antigravity hook event check and normalization."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import memory_state_guard as guard  # noqa: E402


class MemoryStateGuardTests(unittest.TestCase):
    def test_antigravity_envelope_maps_fields_and_rejects_legacy_gemini_and_wrong_root(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as td:
            other = Path(td) / "other"
            target = Path(td) / "target"
            other.mkdir()
            target.mkdir()

            env = guard.normalize_antigravity_event(
                {
                    "hookEventName": "PreToolUse",
                    "conversationId": "conv-123",
                    "workspacePaths": [str(other), str(target)],
                    "cwd": str(target),
                    "transcriptPath": str(target / "t.jsonl"),
                    "modelName": "gemini-2.5-pro",
                    "lastUserInput": "run checks",
                    "toolCall": {"id": "tc-1", "name": "run_command", "args": {}},
                },
                canonical_workspace_root=target,
                provider_surface="ide",
            )
            self.assertEqual("antigravity", env["provider"])
            self.assertEqual("ide", env["provider_surface"])
            self.assertEqual(str(target.resolve()), env["workspace_root"])
            self.assertIsNone(env["exit_code"])
            self.assertIsNone(env["parent_id"])

            for payload, code in (
                ({"hookEventName": "BeforeTool"}, "LEGACY_GEMINI_EVENT"),
                ({"hookEventName": "Other"}, "UNSUPPORTED_ANTIGRAVITY_EVENT"),
                (
                    {"hookEventName": "Stop", "workspacePaths": [str(other)]},
                    "WORKSPACE_ROOT_UNMATCHED",
                ),
            ):
                with (
                    self.subTest(code),
                    self.assertRaises(guard.StoreGuardError) as refused,
                ):
                    guard.normalize_antigravity_event(
                        {"conversationId": "c1", **payload},
                        canonical_workspace_root=target,
                    )
                self.assertEqual(code, refused.exception.code)


if __name__ == "__main__":
    unittest.main()
