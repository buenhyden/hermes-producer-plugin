"""Finite workspace inspection includes all bytes of supported artifacts."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
import workspace_paths

MiB = 1024 * 1024


class WorkspaceInspectionBudgetTests(unittest.TestCase):
    def test_benign_file_between_two_and_four_mib_is_inspected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "benign.csv"
            artifact.write_bytes(b"x" * (2 * MiB + 512 * 1024))
            self.assertIsNone(workspace_paths.classify_secret_inspection(artifact))

    def test_synthetic_secret_after_two_mib_is_detected_as_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "probe.csv"
            synthetic_key = "AKIA" + "C" * 16
            artifact.write_text(
                "x" * (2 * MiB + 256) + synthetic_key,
                encoding="utf-8",
            )
            self.assertEqual(
                "content", workspace_paths.classify_secret_inspection(artifact)
            )

    def test_file_above_four_mib_is_refused_as_uninspected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "too-large.csv"
            artifact.write_bytes(b"x" * (4 * MiB + 1))
            self.assertEqual(
                "size", workspace_paths.classify_secret_inspection(artifact)
            )

    def test_unreadable_file_remains_distinct_from_content_and_size(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "unreadable.csv"
            artifact.write_text("synthetic", encoding="utf-8")
            with mock.patch.object(
                Path, "read_text", side_effect=PermissionError("synthetic denial")
            ):
                self.assertEqual(
                    "unreadable", workspace_paths.classify_secret_inspection(artifact)
                )


if __name__ == "__main__":
    unittest.main()
