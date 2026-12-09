"""DOC-07: link extraction follows CommonMark label line rules."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "scripts/lib") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts/lib"))

from markdown_links import local_markdown_link_occurrences  # noqa: E402


class MarkdownLinkExtractionTests(unittest.TestCase):
    def links(self, text: str) -> list[tuple[str, str]]:
        return [
            (path, fragment)
            for _, path, fragment in local_markdown_link_occurrences(text)
        ]

    def test_label_wrapped_across_one_line_break_is_a_link(self) -> None:
        self.assertEqual(
            [("x.md", "y"), ("z.md", "w")],
            self.links("see [A\nB](x.md#y) and [C](z.md#w)"),
        )

    def test_blank_line_ends_a_label(self) -> None:
        self.assertEqual([("z.md", "")], self.links("[A\n\nB](x.md) and [C](z.md)"))


if __name__ == "__main__":
    unittest.main()
