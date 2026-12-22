"""Tests for A06-HOOKS Antigravity native hook adapter and capability registry."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import memory_state_guard as guard  # noqa: E402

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

    def test_pretool_allows_safe_command_and_denies_force_push_and_admin_merge(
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
                "git push --force origin work",
                "git.exe push --force origin work",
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
                ("ask", "cd $SOMEWHERE && git push"),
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
                ("ask", "git push", "missing"),
                ("ask", "git push", 7),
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

    def test_a_missing_guard_asks_on_delivery_and_keeps_its_own_denials(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with patch.object(adapter, "GUARD", root / "missing.py"):
                for expected, command in (
                    ("ask", "git push origin main"),
                    ("deny", "gh pr merge 5 --admin"),
                    ("allow", "ls"),
                ):
                    with self.subTest(command=command):
                        result = adapter.handle_hook_bytes(
                            self._payload(root, "PreToolUse", command),
                            canonical_workspace_root=root,
                        )
                        self.assertEqual(expected, result["decision"])

    def test_denies_malformed_json_duplicate_keys_and_stale_generation(self) -> None:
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

            ident = guard.StoreIdentity("hermes", 2, "active", "workspace-memory")
            stale = adapter.handle_hook_bytes(
                self._payload(root, "PreToolUse", "git status"),
                canonical_workspace_root=root,
                store_identity=ident,
                writer_generation=1,
            )
            self.assertEqual("deny", stale["decision"])
            self.assertIn("GENERATION_MISMATCH", str(stale["reason"]))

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


if __name__ == "__main__":
    unittest.main()
