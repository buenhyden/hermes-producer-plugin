"""SPEC-0073: an outer section never repeats a section of its own body."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import unittest

# Trees that hold a tracked Markdown file (scripts/lib/test_impact.py).
SOURCE_TREES = ("scripts", "tests")

ROOT = Path(__file__).resolve().parents[3]
# Each outer section with the body titles that hold the same content. `관련 문서`
# has none: it holds typed relations, and a body list of links may stand beside it.
TWINS = {
    "목적과 독자": {
        "Purpose",
        "Purpose and Readers",
        "Audience",
        "Objective",
        "Objective and Parent",
        "Goal",
        "Outcome",
    },
    "책임과 적용 범위": {
        "Owner",
        "Owners",
        "Ownership",
        "Applies To",
        "Excluded Responsibilities",
    },
    "입력과 전제": {
        "Prerequisites",
        "Inputs",
        "Inputs and Authority",
        "Inputs and Outputs",
    },
    "적용 방법": {"Usage", "Steps", "First Use", "Application and Limits"},
    "확인 기준": {
        "Checks",
        "Selected Checks",
        "Criteria",
        "Mechanisms",
        "Expected Results",
    },
    "외부 근거": {"References", "Question and Sources", "Provenance"},
}
# Archived records stay as they are, and a test reads no live Spec Package.
_SKIPPED = re.compile(r"docs/(98\.archive|03\.specs/\d{4}-[^/]+)/")
_NOT_VISIBLE = re.compile(r"^```.*?^```|<!--.*?-->", re.S | re.M)
_HEADING = re.compile(r"^(#{3,6}) (.+?)\s*$", re.M)


def twins(text: str) -> list[tuple[str, str]]:
    outer, body, section = [], set(), None
    for marks, title in _HEADING.findall(_NOT_VISIBLE.sub("", text)):
        if marks == "###":
            section = title
            outer += [title] if title in TWINS else []
        elif section == "본문과 규칙":
            body.add(title)
    return [(title, twin) for title in outer for twin in sorted(TWINS[title] & body)]


class OuterSectionTwinTests(unittest.TestCase):
    def test_a_repeated_section_is_found(self) -> None:
        text = (
            "## 문서 개요\n\n### 목적과 독자\n\nx\n\n### 본문과 규칙\n\n#### Purpose\n"
        )
        self.assertEqual(twins(text), [("목적과 독자", "Purpose")])

    def test_a_subheading_or_a_relation_table_is_not_a_repeat(self) -> None:
        own = "### 목적과 독자\n\n#### Purpose\n\n### 본문과 규칙\n\n#### Scope\n"
        links = "### 본문과 규칙\n\n#### Related Documents\n\n### 관련 문서\n"
        self.assertEqual(twins(own) + twins(links), [])

    def test_no_form_or_document_repeats_an_outer_section(self) -> None:
        listed = subprocess.run(
            ["git", "ls-files", "-z", "--", "*.md"],
            cwd=ROOT,
            capture_output=True,
            check=True,
        ).stdout.decode("utf-8")
        for name in filter(None, listed.split("\0")):
            path = ROOT / name
            if _SKIPPED.match(name) or not path.is_file():
                continue
            with self.subTest(path=name):
                self.assertEqual(twins(path.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
