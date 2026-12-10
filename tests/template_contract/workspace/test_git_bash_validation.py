"""The workspace entrypoint runs under native Windows Git Bash."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GIT_BASH = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"


@unittest.skipUnless(os.name == "nt" and GIT_BASH.is_file(), "requires Git Bash")
class GitBashValidationTests(unittest.TestCase):
    def test_validate_enables_utf8_for_native_python(self):
        env = os.environ.copy()
        env["PYTHONUTF8"] = "0"
        script = (
            'python.exe() { printf "%s" "$PYTHONUTF8"; }; '
            "export -f python.exe; exec bash scripts/ws.sh validate"
        )
        result = subprocess.run(
            [str(GIT_BASH), "-c", script],
            cwd=ROOT,
            env=env,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))
        self.assertEqual(result.stdout, b"1")

    def test_validate_uses_active_python_on_path(self):
        env = os.environ.copy()
        env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]
        result = subprocess.run(
            [str(GIT_BASH), "scripts/ws.sh", "validate", "--profile", "nonexistent"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2, result.stderr.decode(errors="replace"))
        self.assertIn(b"unknown validation profile", result.stderr)
