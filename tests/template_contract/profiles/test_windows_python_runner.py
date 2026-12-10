"""Native Windows validators use the active interpreter and its dependencies."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts" / "validation"))
import profiles


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class WindowsPythonRunnerTests(unittest.TestCase):
    def test_python_leaf_uses_active_interpreter(self):
        code = "import sys; assert sys.executable == " + repr(sys.executable)
        with open(os.devnull, "rb") as stdin:
            result = profiles._run_command(
                ("python3", "-c", code), root=Path.cwd(), stdin=stdin
            )
        self.assertEqual(result, 0)
