"""G7 repair boundaries keep index structure and prose checks independent."""

from __future__ import annotations

import unittest
from pathlib import Path

from scripts.lib.document_index_validation import canonical_documents_table
from scripts.validation.docs_prose import korean_first_prose_issues


ROOT = Path(__file__).resolve().parents[3]


class GenerationSevenRepairBoundaryTests(unittest.TestCase):
    def test_index_accepts_exact_three_column_header_but_not_indented_code(self):
        table = (
            "| Path | Purpose | Owner |\n"
            "| --- | --- | --- |\n"
            "| [Guide](./guide.md) | 보존된 안내 | [Role](./role.md) |\n"
        )
        self.assertTrue(canonical_documents_table(table))
        self.assertFalse(
            canonical_documents_table("    " + table.replace("\n", "\n    "))
        )
        self.assertFalse(
            canonical_documents_table(
                table.replace("| --- | --- | --- |", "| --- | --- |")
            )
        )

    def test_exact_g7_index_data_may_be_english_while_authored_prose_is_checked(self):
        table = (
            "## Current Contents\n### Paths\n#### Documents\n"
            "| Path | Purpose | Owner |\n| --- | --- | --- |\n"
            "| [Guide](./guide.md) | This legacy document records the archived runner configuration and original operating notes. | [Role](./role.md) |\n"
        )
        self.assertEqual([], korean_first_prose_issues("docs/README.md", table))
        prose = (
            table
            + "\nThis authored paragraph explains the current runner configuration in English only.\n"
        )
        self.assertTrue(korean_first_prose_issues("docs/README.md", prose))
        malformed = table.replace("| --- | --- | --- |", "| --- | --- |")
        self.assertTrue(korean_first_prose_issues("docs/README.md", malformed))


if __name__ == "__main__":
    unittest.main()
