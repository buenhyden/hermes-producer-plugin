"""Repository-local verification tools are not application stacks."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts" / "lib"))
import stack_discovery


class WorkspaceEnvStackDiscoveryTests(unittest.TestCase):
    def test_excluded_tools_are_not_stat_ed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tool = root / ".workspace-env" / "package.json"
            tool.parent.mkdir()
            tool.touch()
            original = Path.is_file

            def is_file(path):
                if path == tool:
                    raise OSError("excluded tool cannot be inspected")
                return original(path)

            with patch.object(Path, "is_file", is_file):
                self.assertEqual(stack_discovery.active_stack_manifests(root), [])

    def test_tool_manifests_are_excluded_but_application_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tool = root / ".workspace-env" / "node" / "node_modules" / "tool"
            tool.mkdir(parents=True)
            (tool / "package.json").write_text("{}", encoding="utf-8")
            (root / "package.json").write_text("{}", encoding="utf-8")
            self.assertEqual(
                stack_discovery.active_stack_manifests(root), [root / "package.json"]
            )

    @unittest.skipIf(os.name == "nt", "requires POSIX shell")
    def test_shell_discovery_excludes_tool_directory(self):
        script = Path(__file__).resolve().parents[3] / "scripts/lib/stack-discovery.sh"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tool = root / ".workspace-env" / "node" / "node_modules" / "tool"
            tool.mkdir(parents=True)
            (tool / "package.json").write_text("{}", encoding="utf-8")
            (root / "package.json").write_text("{}", encoding="utf-8")
            result = subprocess.run(
                [
                    "bash",
                    "-c",
                    'source "$1"; stack_discovery_find_stack_manifests "$2"',
                    "bash",
                    str(script),
                    str(root),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(result.stdout.splitlines(), [str(root / "package.json")])
