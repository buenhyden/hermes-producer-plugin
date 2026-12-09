"""provider_workers.result() reads outcome, session, usage and cost from synthetic JSONL streams.

Each case feeds a fixed event stream to the real function; no CLI is run.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

from provider_workers import result


def stream(*events: object, extra: bytes = b"") -> bytes:
    lines = [json.dumps(e).encode() for e in events]
    return b"\n".join(lines) + (b"\n" + extra if extra else b"\n")


def unit(name: str) -> dict:
    return {"id": "unit-a", "provider": {"name": name, "model": "model-x"}}


CLAUDE_OK = stream(
    {"type": "system", "subtype": "init", "tools": ["Read", "Edit"]},
    {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "session_id": "claude-session-1",
        "num_turns": 3,
        "total_cost_usd": 0.0421,
        "usage": {"input_tokens": 100, "output_tokens": 20},
        "result": "Changed the file.",
    },
)

CODEX_OK = stream(
    {"type": "thread.started", "thread_id": "thread-42"},
    {"type": "turn.started"},
    {
        "type": "item.completed",
        "item": {"id": "i1", "type": "agent_message", "text": "first message"},
    },
    {
        "type": "item.completed",
        "item": {"id": "i2", "type": "agent_message", "text": "last message"},
    },
    {"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 5}},
    {"type": "turn.completed", "usage": {"input_tokens": 20, "output_tokens": 7}},
    extra=b"this line is not json\n",
)


class ClaudeResultTests(unittest.TestCase):
    def test_success_reports_session_turns_and_cost(self) -> None:
        out = result(unit("claude"), CLAUDE_OK, "requested-session")
        self.assertTrue(out["ok"])
        self.assertEqual(out["session"], "claude-session-1")
        self.assertEqual(out["turns"], 3)
        self.assertEqual(out["cost_usd"], 0.0421)
        self.assertEqual(out["tools"], ["Read", "Edit"])

    def test_is_error_true_is_not_ok(self) -> None:
        log = stream(
            {"type": "result", "subtype": "success", "is_error": True, "num_turns": 1}
        )
        self.assertFalse(result(unit("claude"), log, "s")["ok"])

    def test_missing_result_event_is_not_ok(self) -> None:
        log = stream({"type": "system", "subtype": "init", "tools": []})
        out = result(unit("claude"), log, "requested-session")
        self.assertFalse(out["ok"])
        self.assertEqual(out["session"], "requested-session")
        self.assertIsNone(out.get("cost_usd"))


class CodexResultTests(unittest.TestCase):
    def test_success_sums_usage_and_keeps_last_message(self) -> None:
        out = result(unit("codex"), CODEX_OK, None)
        self.assertTrue(out["ok"])
        self.assertEqual(out["session"], "thread-42")
        self.assertEqual(out["usage"], {"input_tokens": 30, "output_tokens": 12})
        self.assertEqual(out["message"], "last message")
        self.assertIsNone(out["cost_usd"])

    def test_turn_failed_is_not_ok_and_reports_error(self) -> None:
        log = stream(
            {"type": "thread.started", "thread_id": "thread-7"},
            {"type": "turn.failed", "error": {"message": "sandbox denied write"}},
        )
        out = result(unit("codex"), log, None)
        self.assertFalse(out["ok"])
        self.assertIn("sandbox denied write", out["error"])

    def test_malformed_events_fail_closed_without_raising(self) -> None:
        cases = (
            stream(
                {
                    "type": "item.completed",
                    "item": {"type": "agent_message", "text": None},
                }
            ),
            stream({"type": "turn.completed", "usage": ["not", "a", "dict"]}),
            b"[" * 100000 + b"\n",
        )
        for log in cases:
            with self.subTest(log=log[:40]):
                self.assertFalse(result(unit("codex"), log, None)["ok"])

    def test_non_json_lines_are_ignored(self) -> None:
        log = b"garbage\n" + CODEX_OK + b"\n{not: json\n"
        out = result(unit("codex"), log, None)
        self.assertTrue(out["ok"])
        self.assertEqual(out["session"], "thread-42")
        self.assertEqual(out["output_bytes"], len(log))


if __name__ == "__main__":
    unittest.main()
