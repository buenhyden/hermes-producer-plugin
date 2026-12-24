"""Tests for A06-HOOKS Antigravity native hook adapter and capability registry."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
_SPEC = importlib.util.spec_from_file_location(
    "antigravity_hook_adapter",
    ROOT / "scripts" / "harness" / "antigravity-hook-adapter.py",
)
adapter = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(adapter)


class AntigravityHookAdapterTests(unittest.TestCase):
    def _payload(self, root: Path, event: str, command: str = "git status") -> bytes:
        return json.dumps(
            {
                "hookEventName": event,
                "conversationId": "conv-1",
                "workspacePaths": [str(root)],
                "cwd": str(root),
                "toolCall": {
                    "id": "tc-1",
                    "name": "run_command",
                    "args": {"CommandLine": command},
                },
            }
        ).encode("utf-8")

    def test_pretool_allows_safe_command_and_denies_the_delivery_limits(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ok = adapter.handle_hook_bytes(
                self._payload(root, "PreToolUse", "git status"),
                canonical_workspace_root=root,
            )
            self.assertEqual({"decision": "allow"}, ok)
            self.assertNotIn("auto_approve", ok)
            self.assertNotIn("permissionOverrides", ok)

            for bad_cmd in (
                "git push --force origin main",
                "gh pr merge 5 --admin",
                "git push origin HEAD:main",
                "git push origin main",
                "git.exe push origin HEAD:main",
            ):
                with self.subTest(bad_cmd=bad_cmd):
                    res = adapter.handle_hook_bytes(
                        self._payload(root, "PreToolUse", bad_cmd),
                        canonical_workspace_root=root,
                    )
                    self.assertEqual("deny", res["decision"])

    def test_pretool_leaves_a_work_branch_push_and_asks_when_unresolved(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for expected, command in (
                ("allow", "git push -u origin feat/x"),
                ("allow", "git push -u origin feat/x && rm -f a.tmp"),
                ("allow", 'git commit -m "docs: never git push --force here"'),
                ("force_ask", "cd $SOMEWHERE && git push"),
            ):
                with self.subTest(command=command):
                    result = adapter.handle_hook_bytes(
                        self._payload(root, "PreToolUse", command),
                        canonical_workspace_root=root,
                    )
                    self.assertEqual(expected, result["decision"])

    def test_powershell_spelling_and_the_command_directory_are_read(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for name, branch in (("work", "feat/x"), ("prot", "main")):
                repo = str(root / name)
                subprocess.run(["git", "init", "-q", "-b", branch, repo], check=True)
                identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
                commit = ["commit", "-q", "--allow-empty", "-m", "init"]
                subprocess.run(["git", "-C", repo, *identity, *commit], check=True)
            for expected, command, where in (
                ("deny", "git push origin `\n main", None),
                ("deny", r"C:\Git\cmd\git.exe push origin main", None),
                ("deny", "git push", "prot"),
                ("force_ask", "git push", "missing"),
                ("force_ask", "git push", 7),
                ("allow", "ls", 7),
            ):
                with self.subTest(command=command, where=where):
                    payload = json.loads(self._payload(root, "PreToolUse", command))
                    payload["cwd"] = str(root / "work")
                    if where is not None:
                        payload["toolCall"]["args"]["Cwd"] = (
                            str(root / where) if isinstance(where, str) else where
                        )
                    result = adapter.handle_hook_bytes(
                        json.dumps(payload).encode(), canonical_workspace_root=root
                    )
                    self.assertEqual(expected, result["decision"])

    def test_a_missing_guard_asks_on_delivery(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with patch.object(adapter, "GUARD", root / "missing.py"):
                for expected, command in (
                    ("force_ask", "git push origin main"),
                    ("force_ask", "gh pr merge 5 --admin"),
                    ("allow", "ls"),
                ):
                    with self.subTest(command=command):
                        result = adapter.handle_hook_bytes(
                            self._payload(root, "PreToolUse", command),
                            canonical_workspace_root=root,
                        )
                        self.assertEqual(expected, result["decision"])

    def test_denies_malformed_json_and_duplicate_keys(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bad_json = adapter.handle_hook_bytes(
                b"{not-json", canonical_workspace_root=root
            )
            self.assertEqual("deny", bad_json["decision"])

            dup_keys = adapter.handle_hook_bytes(
                b'{"hookEventName":"PreToolUse","hookEventName":"Stop"}',
                canonical_workspace_root=root,
            )
            self.assertEqual("deny", dup_keys["decision"])

    def test_denies_a_terminal_command_that_it_cannot_read(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for args in (
                None,
                [],
                {},
                {"CommandText": "git push origin main"},
                {"CommandLine": ["git", "push", "origin", "main"]},
                {"CommandLine": ""},
                {"CommandLine": " \n"},
                {"CommandLine": "", "command": "ls"},
                {"CommandLine": "ls", "command": "git push origin main"},
            ):
                with self.subTest(args=args):
                    payload = json.loads(self._payload(root, "PreToolUse"))
                    payload["toolCall"]["args"] = args
                    result = adapter.handle_hook_bytes(
                        json.dumps(payload).encode(), canonical_workspace_root=root
                    )
                    self.assertEqual("deny", result["decision"])

    def test_posttool_returns_empty_json_and_stop_returns_stop(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self.assertEqual(
                {},
                adapter.handle_hook_bytes(
                    self._payload(root, "PostToolUse"), canonical_workspace_root=root
                ),
            )
            self.assertEqual(
                {"decision": "stop"},
                adapter.handle_hook_bytes(
                    self._payload(root, "Stop"), canonical_workspace_root=root
                ),
            )

    def test_cli_outputs_pure_json_on_stdout(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "harness" / "antigravity-hook-adapter.py"),
            ],
            input=self._payload(ROOT, "PreToolUse", "git status"),
            capture_output=True,
            cwd=ROOT,
            check=False,
        )
        self.assertEqual(0, proc.returncode)
        self.assertEqual({"decision": "allow"}, json.loads(proc.stdout.decode("utf-8")))

    def test_the_registered_hook_guards_the_command_tool_only(self) -> None:
        config = json.loads((ROOT / ".agents/hooks.json").read_text(encoding="utf-8"))
        self.assertEqual(["git-delivery-guard"], list(config))
        self.assertEqual(["PreToolUse"], list(config["git-delivery-guard"]))
        (entry,) = config["git-delivery-guard"]["PreToolUse"]
        self.assertEqual("run_command", entry["matcher"])
        (handler,) = entry["hooks"]
        registry = json.loads(
            (ROOT / ".agents/governance/hook-capability-registry.json").read_text(
                encoding="utf-8"
            )
        )["providers"]["antigravity"]
        self.assertEqual(".agents/hooks.json", registry["surface_config"])
        self.assertEqual(registry["timeout_seconds"], handler["timeout"])
        self.assertEqual(f"python3 {registry['adapter']}", handler["command"])
        if shutil.which("python3") is None:
            self.skipTest("python3 is not on PATH")
        # The registered command in cmd.exe on Windows and sh elsewhere, as the
        # product runs it, and in the encoding of the machine.
        encodings = {"PYTHONUTF8", "PYTHONIOENCODING"}
        env = {k: v for k, v in os.environ.items() if k not in encodings}
        for expected, command in (
            ("deny", "git push origin main"),
            ("deny", "git push origin 기능:main"),
            ("deny", "git push origin é:main"),
            ("allow", "git status"),
        ):
            with self.subTest(command=command):
                proc = subprocess.run(
                    handler["command"],
                    shell=True,
                    input=self._payload(ROOT, "PreToolUse", command),
                    capture_output=True,
                    cwd=ROOT,
                    env=env,
                    check=False,
                )
                self.assertEqual(0, proc.returncode, proc.stderr)
                self.assertEqual(
                    expected, json.loads(proc.stdout.decode("utf-8"))["decision"]
                )

    def test_an_adapter_error_asks_instead_of_failing_open(self) -> None:
        output = io.StringIO()
        with (
            patch.object(adapter, "handle_hook_bytes", side_effect=RuntimeError("x")),
            patch.object(adapter.sys, "stdin", io.TextIOWrapper(io.BytesIO(b"{}"))),
            patch.object(adapter.sys, "stdout", output),
        ):
            self.assertEqual(0, adapter.main())
        self.assertEqual("force_ask", json.loads(output.getvalue())["decision"])

    def test_cli_finds_its_repository_from_any_directory(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/harness/antigravity-hook-adapter.py"),
                ],
                input=self._payload(ROOT, "PreToolUse", "git status"),
                capture_output=True,
                cwd=td,
                check=False,
            )
        self.assertEqual({"decision": "allow"}, json.loads(proc.stdout))


if __name__ == "__main__":
    unittest.main()
