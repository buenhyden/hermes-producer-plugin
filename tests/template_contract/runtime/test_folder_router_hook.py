"""Behavior of the provider hook that delivers folder AGENTS.md routers."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = Path("scripts/harness/folder-router-context.py")


# Session capture hooks (SPEC-0112) share these files with the folder router.
CAPTURE_EVENTS = {
    "claude": (
        "UserPromptSubmit",
        "Stop",
        "StopFailure",
        "PostToolUseFailure",
        "SubagentStop",
        "PreCompact",
        "SessionEnd",
    ),
    "codex": (
        "SessionStart",
        "UserPromptSubmit",
        "Stop",
        "SubagentStop",
        "PreCompact",
        "SessionEnd",
    ),
}


class FolderRouterHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "project"
        (self.root / "scripts/harness").mkdir(parents=True)
        shutil.copy2(ROOT / SCRIPT, self.root / SCRIPT)
        (self.root / "AGENTS.md").write_text("# root router\n")
        for folder, line in (
            ("docs/02.architecture", "> Agent route for Stage 02 Architecture."),
            ("tests", "> Agent route for tests."),
        ):
            (self.root / folder).mkdir(parents=True)
            (self.root / folder / "AGENTS.md").write_text(f"# AGENTS.md\n\n{line}\n")
            (self.root / folder / "README.md").write_text("# readme\n")
        (self.root / "docs/02.architecture/02.decisions").mkdir()
        (self.root / "README.md").write_text("# root readme\n")
        (self.root / ".gitignore").write_text("vendor/\n")
        self.git("init", "-q")
        self.git("add", ".")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def run_hook(
        self, payload: object, cwd: Path | None = None
    ) -> subprocess.CompletedProcess:
        text = payload if isinstance(payload, str) else json.dumps(payload)
        return subprocess.run(
            [sys.executable, str(self.root / SCRIPT)],
            cwd=cwd or self.root,
            input=text,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def context(self, result: subprocess.CompletedProcess) -> str:
        self.assertEqual(0, result.returncode, result.stderr)
        if not result.stdout.strip():
            return ""
        output = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual("PreToolUse", output["hookEventName"])
        return output["additionalContext"]

    def claude(self, session: str, tool: str, **tool_input: str) -> dict:
        return {
            "session_id": session,
            "hook_event_name": "PreToolUse",
            "tool_name": tool,
            "tool_input": tool_input,
        }

    def test_claude_read_delivers_the_nearest_folder_router(self) -> None:
        path = str(self.root / "docs/02.architecture/02.decisions/x.md")
        text = self.context(self.run_hook(self.claude("s1", "Read", file_path=path)))
        self.assertIn("docs/02.architecture/AGENTS.md", text)
        self.assertIn("> Agent route for Stage 02 Architecture.", text)
        self.assertNotIn("Agent route for tests", text)

    def test_codex_apply_patch_delivers_each_touched_router(self) -> None:
        patch = (
            "*** Begin Patch\n*** Update File: docs/02.architecture/README.md\n@@\n-a\n+b\n"
            "*** Add File: tests/new_test.py\n+x\n*** End Patch\n"
        )
        payload = {
            "session_id": "s2",
            "hook_event_name": "PreToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"command": patch},
        }
        text = self.context(self.run_hook(payload))
        self.assertIn("> Agent route for Stage 02 Architecture.", text)
        self.assertIn("> Agent route for tests.", text)

    def test_codex_shell_command_paths_deliver_routers(self) -> None:
        payload = {
            "session_id": "s3",
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "sed -n 1,5p tests/README.md"},
        }
        self.assertIn("> Agent route for tests.", self.context(self.run_hook(payload)))

    def test_literal_nested_shell_commands_route_the_files_they_name(self) -> None:
        payload = {
            "session_id": "nested-shell",
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "bash -lc 'sh -c \"cat tests/README.md\"'"},
        }
        self.assertIn("> Agent route for tests.", self.context(self.run_hook(payload)))

    def test_command_text_in_a_regular_argument_is_not_a_nested_shell(self) -> None:
        payload = {
            "session_id": "quoted-data",
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "printf '%s' 'cat tests/README.md'"},
        }
        self.assertEqual("", self.context(self.run_hook(payload)))

    def test_an_unchanged_router_is_suppressed_in_the_same_session(self) -> None:
        path = str(self.root / "tests/README.md")
        first = self.context(self.run_hook(self.claude("s4", "Read", file_path=path)))
        second = self.context(self.run_hook(self.claude("s4", "Edit", file_path=path)))
        other = self.context(self.run_hook(self.claude("s5", "Read", file_path=path)))
        self.assertIn("Agent route for tests", first)
        self.assertEqual("", second)
        self.assertIn("Agent route for tests", other)

    def test_changed_content_redisplays_router_in_same_session(self) -> None:
        payload = {
            "session_id": "router-revision",
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "sed -n 1,5p tests/README.md"},
        }
        self.assertIn("Agent route for tests", self.context(self.run_hook(payload)))
        (self.root / "tests/AGENTS.md").write_text("# Updated test router\n")
        self.assertIn("Updated test router", self.context(self.run_hook(payload)))
        self.assertEqual("", self.context(self.run_hook(payload)))

    def test_legacy_or_invalid_cache_cannot_suppress_router(self) -> None:
        path = str(self.root / "tests/README.md")
        payload = self.claude("old-cache", "Read", file_path=path)
        self.assertIn("Agent route for tests", self.context(self.run_hook(payload)))
        cache = self.root / "_workspace/diagnostics/hooks/folder-routers"
        (state,) = cache.glob("*.json")
        for obsolete in (["tests/AGENTS.md"], {"tests/AGENTS.md": "invalid"}):
            with self.subTest(obsolete=obsolete):
                state.write_text(json.dumps(obsolete))
                self.assertIn(
                    "Agent route for tests", self.context(self.run_hook(payload))
                )
                self.assertEqual("", self.context(self.run_hook(payload)))

    def test_root_files_and_outside_paths_deliver_nothing(self) -> None:
        for path in (str(self.root / "README.md"), "/etc/hosts", "../outside.md"):
            result = self.run_hook(self.claude("s6", "Read", file_path=path))
            self.assertEqual("", self.context(result), path)

    def test_malformed_or_foreign_input_never_blocks(self) -> None:
        for payload in ("", "{malformed", "[]", '{"tool_input": 5}'):
            result = self.run_hook(payload)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual("", result.stdout)

    def test_untracked_ignored_or_escaping_routers_are_not_delivered(self) -> None:
        vendor = self.root / "vendor/pkg"
        vendor.mkdir(parents=True)
        (vendor / "AGENTS.md").write_text("# INJECTED FROM DEPENDENCY\n")
        loose = self.root / "loose"
        loose.mkdir()
        (loose / "AGENTS.md").write_text("# UNTRACKED ROUTER\n")
        outside = Path(self.directory.name) / "outside.md"
        outside.write_text("# OUTSIDE CONTENT\n")
        linked = self.root / "linked"
        linked.mkdir()
        (linked / "AGENTS.md").symlink_to(outside)
        self.git("add", "linked")
        for folder in ("vendor/pkg", "loose", "linked"):
            path = str(self.root / folder / "x.md")
            text = self.context(
                self.run_hook(self.claude("s8", "Read", file_path=path))
            )
            self.assertEqual("", text, folder)

    def test_routers_beyond_the_cap_stay_undelivered(self) -> None:
        folders = [f"area{index:02d}" for index in range(12)]
        for folder in folders:
            (self.root / folder).mkdir()
            (self.root / folder / "AGENTS.md").write_text(
                f"# {folder}\n" + "x" * 1500 + "\n"
            )
        self.git("add", ".")
        payload = {
            "session_id": "s9",
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "ls " + " ".join(f"{f}/a" for f in folders)},
        }
        first = self.context(self.run_hook(payload))
        second = self.context(self.run_hook(payload))
        shown = {f for f in folders if f"`{f}/AGENTS.md`" in first}
        again = {f for f in folders if f"`{f}/AGENTS.md`" in second}
        self.assertTrue(shown and len(shown) < len(folders), shown)
        self.assertEqual(set(folders) - shown, again)

    def test_an_unreadable_router_never_fails_the_hook(self) -> None:
        (self.root / "tests/AGENTS.md").write_bytes(b"\xff\xfe not utf-8\n")
        path = str(self.root / "tests/README.md")
        result = self.run_hook(self.claude("s10", "Read", file_path=path))
        self.assertEqual(0, result.returncode, result.stderr)

    def test_compaction_resets_delivery_for_that_session_only(self) -> None:
        path = str(self.root / "tests/README.md")
        for session in ("c1", "c2"):
            self.context(self.run_hook(self.claude(session, "Read", file_path=path)))
        compact = self.run_hook(
            {"session_id": "c1", "hook_event_name": "PostCompact", "trigger": "auto"}
        )
        self.assertEqual(0, compact.returncode, compact.stderr)
        self.assertEqual("", compact.stdout)
        again = self.context(self.run_hook(self.claude("c1", "Edit", file_path=path)))
        other = self.context(self.run_hook(self.claude("c2", "Edit", file_path=path)))
        self.assertIn("Agent route for tests", again)
        self.assertEqual("", other)

    def test_a_compaction_reset_never_fails_on_a_bad_record(self) -> None:
        import hashlib

        name = hashlib.sha256(b"c3").hexdigest()[:32] + ".json"
        (self.root / "_workspace/diagnostics/hooks/folder-routers" / name).mkdir(
            parents=True
        )
        result = self.run_hook({"session_id": "c3", "hook_event_name": "PostCompact"})
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stdout + result.stderr)

    def test_relative_paths_resolve_from_the_session_cwd(self) -> None:
        payload = self.claude("s7", "Glob", path="decisions", pattern="*.md")
        text = self.context(
            self.run_hook(payload, cwd=self.root / "docs/02.architecture")
        )
        self.assertIn("> Agent route for Stage 02 Architecture.", text)


class FolderRouterHookWiringTests(unittest.TestCase):
    def test_claude_reads_folder_routers_through_folder_claude_md(self) -> None:
        settings = json.loads((ROOT / ".claude/settings.json").read_text())
        # Claude uses no folder-router hook (ADR-0027); its one PreToolUse hook
        # is the Git delivery guard, and the capture hooks carry no router context.
        self.assertEqual(
            {"SessionStart", "PreToolUse", *CAPTURE_EVENTS["claude"]},
            set(settings["hooks"]),
        )
        self.assertNotIn("folder-router-context", json.dumps(settings["hooks"]))
        tracked = set(
            subprocess.run(
                ["git", "-C", str(ROOT), "ls-files", "*AGENTS.md", "*CLAUDE.md"],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.split()
        )
        routers = sorted(r for r in tracked if "/" in r and r.endswith("AGENTS.md"))
        self.assertTrue(routers)
        for router in routers:
            claude = str(Path(router).with_name("CLAUDE.md"))
            self.assertIn(claude, tracked, router)
            self.assertEqual(
                "# CLAUDE.md\n\n@AGENTS.md\n", (ROOT / claude).read_text(), claude
            )
        nested = {r for r in tracked if "/" in r and r.endswith("CLAUDE.md")}
        self.assertEqual({str(Path(r).with_name("CLAUDE.md")) for r in routers}, nested)

    def test_codex_pre_tool_use_runs_the_shared_script(self) -> None:
        hooks = json.loads((ROOT / ".codex/hooks.json").read_text())["hooks"]
        self.assertEqual(
            {"PreToolUse", "PostCompact", *CAPTURE_EVENTS["codex"]}, set(hooks)
        )
        entry = hooks["PreToolUse"][0]
        self.assertEqual("apply_patch|Bash", entry["matcher"])
        command = entry["hooks"][0]["command"]
        self.assertIn("scripts/harness/folder-router-context.py", command)
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                ["bash", "-c", command],
                cwd=directory,
                input="{}",
                capture_output=True,
                text=True,
                timeout=10,
            )
        self.assertEqual(0, result.returncode, result.stderr)

    def test_codex_resets_delivery_after_compaction(self) -> None:
        entries = json.loads((ROOT / ".codex/hooks.json").read_text())["hooks"][
            "PostCompact"
        ]
        # The folder router comes first; the capture hook records the compaction.
        self.assertEqual(2, len(entries))
        self.assertEqual(["*", "*"], [entry["matcher"] for entry in entries])
        command = entries[0]["hooks"][0]["command"]
        self.assertIn("scripts/harness/folder-router-context.py", command)
        self.assertIn("session-capture.py", entries[1]["hooks"][0]["command"])

    def test_codex_project_config_is_unchanged(self) -> None:
        config = tomllib.loads((ROOT / ".codex/config.toml").read_text())
        self.assertEqual(
            {"memories": {"generate_memories": False, "use_memories": False}}, config
        )

    def test_every_tracked_folder_router_is_reachable(self) -> None:
        routers = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "*AGENTS.md"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        folders = [router for router in routers if "/" in router]
        self.assertTrue(folders)
        for router in folders:
            # No session_id: the hook keeps no state, so the repository is untouched.
            payload = {
                "hook_event_name": "PreToolUse",
                "tool_name": "Read",
                "tool_input": {
                    "file_path": str(ROOT / Path(router).parent / "README.md")
                },
            }
            result = subprocess.run(
                [sys.executable, str(ROOT / SCRIPT)],
                cwd=ROOT,
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn(router, result.stdout, router)


class CodexAdvisoryWrapperTests(unittest.TestCase):
    WARNING = "folder-router-context.py failed; advisory context unavailable\n"

    def commands(self) -> dict[str, str]:
        hooks = json.loads((ROOT / ".codex/hooks.json").read_text())["hooks"]
        return {
            event: hooks[event][0]["hooks"][0]["command"]
            for event in ("PreToolUse", "PostCompact")
        }

    def invoke(
        self, command: str, root: Path, *, path: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        environment = dict(os.environ)
        if path is not None:
            environment["PATH"] = path
        return subprocess.run(
            ["/bin/bash", "-c", command],
            cwd=root,
            input='{"private_input":"DO_NOT_ECHO_INPUT"}',
            capture_output=True,
            text=True,
            timeout=10,
            env=environment,
            check=False,
        )

    def test_missing_helper_warns_without_blocking_or_leaking_input(self) -> None:
        for event, command in self.commands().items():
            with self.subTest(event=event), tempfile.TemporaryDirectory() as directory:
                result = self.invoke(command, Path(directory))
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertEqual(self.WARNING, result.stderr)
                self.assertNotIn("DO_NOT_ECHO_INPUT", result.stderr)

    def test_missing_python_warns_without_blocking_or_leaking_input(self) -> None:
        for event, command in self.commands().items():
            with self.subTest(event=event), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                helper = root / SCRIPT
                helper.parent.mkdir(parents=True)
                helper.write_text("print('SHOULD_NOT_RUN')\n", encoding="utf-8")
                empty_path = root / "no-executables"
                empty_path.mkdir()
                result = self.invoke(command, root, path=str(empty_path))
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertEqual(self.WARNING, result.stderr)
                self.assertNotIn("DO_NOT_ECHO_INPUT", result.stderr)

    def test_helper_failure_warns_without_raw_stderr_or_input(self) -> None:
        for event, command in self.commands().items():
            with self.subTest(event=event), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                helper = root / SCRIPT
                helper.parent.mkdir(parents=True)
                helper.write_text(
                    "import sys\n"
                    "sys.stderr.write('RAW_HELPER_ERROR DO_NOT_ECHO_INPUT\\n')\n"
                    "raise SystemExit(23)\n",
                    encoding="utf-8",
                )
                result = self.invoke(command, root)
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertEqual(self.WARNING, result.stderr)
                self.assertNotIn("RAW_HELPER_ERROR", result.stderr)
                self.assertNotIn("DO_NOT_ECHO_INPUT", result.stderr)

    def test_valid_helper_context_is_preserved(self) -> None:
        for event, command in self.commands().items():
            with self.subTest(event=event), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                helper = root / SCRIPT
                helper.parent.mkdir(parents=True)
                expected = (
                    '{"hookSpecificOutput":{"hookEventName":"'
                    + event
                    + '","additionalContext":"folder router"}}\n'
                )
                helper.write_text(
                    "import sys\n" + f"sys.stdout.write({expected!r})\n",
                    encoding="utf-8",
                )
                result = self.invoke(command, root)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual(expected, result.stdout)
                self.assertEqual("", result.stderr)


if __name__ == "__main__":
    unittest.main()
