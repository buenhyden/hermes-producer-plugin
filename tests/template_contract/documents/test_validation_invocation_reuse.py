"""The document command reuses work produced within one invocation."""

from __future__ import annotations

import contextlib
import io
import json
import runpy
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import document_validation  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


class ValidationInvocationReuseTests(unittest.TestCase):
    def test_current_document_is_parsed_once_for_validation_and_history(self) -> None:
        command = runpy.run_path(str(ROOT / "scripts/validation/documents.py"))
        main = command["main"]
        calls: list[str] = []
        original_validation_parse = document_validation.parse_profile_frontmatter
        original_command_parse = main.__globals__["_parse_registered_frontmatter"]

        def validation_parse(*args: object, **kwargs: object):
            calls.append("validate")
            return original_validation_parse(*args, **kwargs)

        def command_parse(*args: object, **kwargs: object):
            calls.append("history")
            return original_command_parse(*args, **kwargs)

        # Stage 03 may be empty, so use the newest tracked current ADR.
        path = max(
            subprocess.run(
                ["git", "ls-files", "docs/02.architecture/02.decisions/[0-9]*.md"],
                cwd=ROOT,
                text=True,
                capture_output=True,
                check=True,
            ).stdout.split()
        )
        output = io.StringIO()
        with (
            patch.object(
                document_validation, "parse_profile_frontmatter", validation_parse
            ),
            patch.dict(
                main.__globals__, {"_parse_registered_frontmatter": command_parse}
            ),
            contextlib.redirect_stdout(output),
        ):
            main(
                [
                    "contracts",
                    "--root",
                    str(ROOT),
                    "--mode",
                    "paths",
                    "--path",
                    path,
                    "--format",
                    "json",
                ]
            )

        payload = json.loads(output.getvalue())
        self.assertEqual(1, payload["validated"])
        self.assertEqual(["validate"], calls)


if __name__ == "__main__":
    unittest.main()
