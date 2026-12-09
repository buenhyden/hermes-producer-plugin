"""Provider worker contract: unit checks, argv mapping, prompt and env filtering.

Every unit is synthetic; no provider CLI runs and no live file is read.
"""

from __future__ import annotations

import copy
import math
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import provider_workers as pw

CLAUDE_UNIT = {
    "id": "W",
    "provider": {"name": "claude", "model": "fixture-model", "max_budget_usd": 0.1},
    "goal": "write owned.txt",
    "inputs": ["seed.txt"],
    "owned_paths": ["owned.txt"],
    "verification": [["test", "-s", "owned.txt"]],
}
CODEX_UNIT = {
    **CLAUDE_UNIT,
    "provider": {"name": "codex", "model": "fixture-model"},
}


def fresh(base: dict) -> dict:
    return copy.deepcopy(base)


class CheckUnitTests(unittest.TestCase):
    def test_complete_claude_and_codex_units_are_accepted(self) -> None:
        for base in (CLAUDE_UNIT, CODEX_UNIT):
            with self.subTest(provider=base["provider"]["name"]):
                pw.check_unit(fresh(base))

    def test_contract_gaps_are_refused(self) -> None:
        cases = {
            "missing goal": lambda u: u.pop("goal"),
            "blank goal": lambda u: u.update(goal=" "),
            "empty inputs": lambda u: u.update(inputs=[]),
            "empty owned paths": lambda u: u.update(owned_paths=[]),
            "missing verification": lambda u: u.pop("verification"),
            "empty verification": lambda u: u.update(verification=[]),
            "unknown provider": lambda u: u["provider"].update(name="gemini"),
            "zero budget": lambda u: u["provider"].update(max_budget_usd=0),
            "negative budget": lambda u: u["provider"].update(max_budget_usd=-1),
            "over-cap budget": lambda u: u["provider"].update(
                max_budget_usd=pw.MAX_SPEND_USD + 0.5
            ),
            "nan budget": lambda u: u["provider"].update(max_budget_usd=math.nan),
            "bool budget": lambda u: u["provider"].update(max_budget_usd=True),
            "verification not a list": lambda u: u.update(verification=5),
            "unencodable goal": lambda u: u.update(goal="lone \ud800 surrogate"),
        }
        for label, mutate in cases.items():
            with self.subTest(label):
                broken = fresh(CLAUDE_UNIT)
                mutate(broken)
                with self.assertRaises(pw.ContractError):
                    pw.check_unit(broken)


class ArgvTests(unittest.TestCase):
    def test_claude_argv_is_restricted_with_session_and_budget(self) -> None:
        args = pw.argv(fresh(CLAUDE_UNIT), "sid-1", Path("/work"))
        self.assertEqual(args[0], "claude")
        self.assertIn("--restricted", args)
        self.assertEqual(args[args.index("--session-id") + 1], "sid-1")
        self.assertEqual(args[args.index("--max-budget-usd") + 1], "0.1")
        # --tools bounds the available set; nothing is pre-approved.
        self.assertEqual(
            args[args.index("--tools") + 1].split(","),
            ["Read", "Glob", "Grep", "Edit", "Write"],
        )

    def test_codex_argv_sandboxes_and_reads_prompt_from_stdin(self) -> None:
        args = pw.argv(fresh(CODEX_UNIT), None, Path("/work"))
        self.assertEqual(args[0], "codex")
        self.assertEqual(args[args.index("--sandbox") + 1], "workspace-write")
        self.assertEqual(args[-1], "-")
        # /tmp holds the admission pool, so the sandbox must not write it.
        for key in ("exclude_slash_tmp", "exclude_tmpdir_env_var"):
            self.assertIn(f"sandbox_workspace_write.{key}=true", args)

    def test_claude_argv_pre_approves_no_tool(self) -> None:
        # --allowedTools could pre-approve edits outside the worktree.
        args = pw.argv(fresh(CLAUDE_UNIT), "sid-1", Path("/work"))
        self.assertNotIn("--allowedTools", args)


class PromptTests(unittest.TestCase):
    def test_prompt_states_goal_inputs_and_owned_paths(self) -> None:
        text = pw.prompt(fresh(CLAUDE_UNIT))
        self.assertIn("worker W", text)
        self.assertIn("Goal: write owned.txt", text)
        self.assertIn("- seed.txt", text)
        self.assertIn("- owned.txt", text)


class EnvTests(unittest.TestCase):
    def test_env_keeps_only_allowed_variables(self) -> None:
        parent = {
            "PATH": "/bin",
            "ANTHROPIC_API_KEY": "fixture-key",  # pragma: allowlist secret
            "CLAUDECODE": "1",
            "FIXTURE_SECRET": "fixture-value",  # pragma: allowlist secret
        }
        with mock.patch.dict(os.environ, parent, clear=True):
            kept = pw.env()
        self.assertEqual(kept, {k: parent[k] for k in ("PATH", "ANTHROPIC_API_KEY")})
        self.assertTrue(set(kept) <= set(pw.ENV_ALLOW))
        # A unit check runs worker-authored code and needs no provider credential.
        with mock.patch.dict(os.environ, parent, clear=True):
            self.assertEqual(pw.env(check=True), {"PATH": "/bin"})

    def test_a_long_stream_keeps_its_head_events(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "w.log"
            head = b'{"type": "system", "subtype": "init", "tools": ["Read"]}\n'
            log.write_bytes(head + b"x" * (pw.MAX_LOG + pw.HEAD_LOG) + b"\n{}\n")
            text, size = pw.read_log(log)
            self.assertTrue(text.startswith(head))
            self.assertEqual(size, log.stat().st_size)
            self.assertLess(len(text), size)


if __name__ == "__main__":
    unittest.main()
