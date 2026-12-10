"""Git text reads must preserve UTF-8 document content on Windows."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts" / "lib"))
import git_lineage


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class GitLineageUtf8Tests(unittest.TestCase):
    def test_git_text_reads_utf8_blob(self):
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git", "init", "-q", directory], check=True)
            content = "한글 문서\n"
            blob = (
                subprocess.run(
                    ["git", "hash-object", "-w", "--stdin"],
                    cwd=directory,
                    input=content.encode("utf-8"),
                    capture_output=True,
                    check=True,
                )
                .stdout.decode("ascii")
                .strip()
            )
            result = git_lineage.run(
                ["git", "cat-file", "-p", blob],
                cwd=directory,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(result.stdout, content)
