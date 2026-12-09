#!/usr/bin/env python3
"""Document and form language follow each registered profile declaration."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import functools
import json
import re
import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from tests.template_contract.support.governance_support import *  # noqa: F401,F403
from tests.template_contract.support.governance_support import ROOT
from scripts.validation import docs_prose
from scripts.lib import document_contracts
from scripts.lib.common_document import envelope_findings, native_payload, NATIVE_START
from scripts.lib.markdown_links import visible_markdown

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = (
    "scripts",
    "tests",
)

HANGUL = re.compile("[가-힣]")
TEMPLATE_DATA_HEADERS = frozenset(
    {
        "| Path | Purpose |",
        "| Path | Purpose | Owner |",
        "| Retained path | Original path | Source object | Archived | Disposition | Replacement or current owner |",
        "| Retained path | Assessment | Availability | Current owner or replacement | Decision | Reason | Assessed | Hold |",
    }
)


@functools.lru_cache(maxsize=1)
def data_headers() -> frozenset[str]:
    """Fixed data tables plus the role core tables, whose columns are core labels.

    The adopted role core fixes English table columns for every workspace; the
    body language of a form stays its own binding (D24).
    """
    from scripts.lib.role_core import core_roles, core_tables

    core = {
        "| " + " | ".join(table["columns"]) + " |"
        for role in (core_roles() or {}).values()
        for table in core_tables(role)
    }
    return TEMPLATE_DATA_HEADERS | core


def load():  # noqa: ANN201
    registry, diagnostics = document_contracts.load_registry(
        ROOT / "docs/99.templates/registry.json", repo_root=ROOT
    )
    assert registry is not None and not diagnostics
    return registry


def visible_lines(text: str) -> list[str]:
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)
    text = docs_prose.UNCHECKED_KOREAN_FIRST_SECTIONS.sub("", text)
    source = text.splitlines()
    retained = []
    index = 0
    while index < len(source):
        header = source[index]
        if header in data_headers() and index + 1 < len(source):
            width = len(docs_prose._table_cells(header) or ())
            separator = source[index + 1]
            if (
                width
                and docs_prose.is_markdown_table_separator(separator)
                and len(docs_prose._table_cells(separator) or ()) == width
            ):
                end = index + 2
                while end < len(source) and source[end].lstrip().startswith("|"):
                    if len(docs_prose._table_cells(source[end]) or ()) != width:
                        break
                    end += 1
                index = end
                continue
        retained.append(header)
        index += 1
    lines = []
    for line in retained:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        residue = re.sub(r"\{\{[A-Z0-9_]+\}\}|[\s|:*`.,;()\-—\[\]0-9]", "", line)
        if residue:
            lines.append(line)
    return lines


def english_form_prose(text: str) -> str:
    """Keep authored English prose and headings, excluding fixed outer labels."""
    if NATIVE_START in text:
        return visible_markdown(native_payload(text))
    core = json.loads(
        (
            ROOT / "docs/99.templates/01.contracts/common-document-contract.json"
        ).read_text()
    )
    machine_headings = {
        *("## " + heading for heading in core["headings"]),
        *(
            "### " + child
            for children in core["headings"].values()
            for child in children
        ),
    }
    return "\n".join(
        line
        for line in visible_markdown(text).splitlines()
        if line not in machine_headings
    )


class ProfileLanguageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.profiles = {profile.id: profile for profile in load().profiles}

    def test_profile_language(self) -> None:
        self.assertEqual(
            "ko-first", docs_prose.profile_language(self.profiles["operation:runbook"])
        )
        self.assertEqual(
            "en-first", docs_prose.profile_language(self.profiles["sdlc:spec"])
        )
        self.assertEqual(
            "en-first",
            docs_prose.profile_language(self.profiles["governance:rule"]),
        )
        for profile in self.profiles.values():
            if profile.readme.get("index"):
                with self.subTest(profile=profile.id):
                    self.assertEqual("ko-first", docs_prose.profile_language(profile))

    def test_every_form_projects_its_language(self) -> None:
        languages, errors = docs_prose.template_languages(load())
        self.assertEqual([], errors)
        for template, language in sorted(languages.items()):
            if not template.endswith(".md"):
                continue
            lines = visible_lines((ROOT / template).read_text(encoding="utf-8"))
            with self.subTest(template=template, language=language):
                if language == "ko-first":
                    self.assertEqual(
                        [], [line for line in lines if not HANGUL.search(line)]
                    )
                if language == "en-first":
                    text = (ROOT / template).read_text(encoding="utf-8")
                    self.assertEqual([], envelope_findings(text))
                    self.assertIsNone(HANGUL.search(english_form_prose(text)))

    def test_only_registered_machine_headings_are_exempt_from_english_prose(
        self,
    ) -> None:
        self.assertIsNone(HANGUL.search(english_form_prose("## 문서 개요\n")))
        for authored in ("A Korean sentence: 실제 본문.\n", "#### 한국어 역할 제목\n"):
            with self.subTest(authored=authored):
                self.assertIsNotNone(HANGUL.search(english_form_prose(authored)))

    def test_agents_routers_are_english_first(self) -> None:
        tracked = subprocess.run(
            ["git", "ls-files", "AGENTS.md", "*/AGENTS.md"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.split()
        self.assertTrue(tracked)
        for path in tracked:
            matches = [
                profile
                for profile in load().profiles
                if any(docs_prose._posix_glob_match(t, path) for t in profile.targets)
            ]
            with self.subTest(path=path):
                self.assertEqual(1, len(matches))
                self.assertEqual("en-first", docs_prose.profile_language(matches[0]))

    def test_visible_lines_keep_prose_table_cells_outside_index_ledgers(self) -> None:
        text = (
            "## Documents\n\n| Path | Purpose |\n| --- | --- |\n"
            "| [x](./x.md) | English index title |\n\n"
            "## Measurements\n\n| Metric | Explanation |\n| --- | --- |\n"
            "| one | An explanatory English sentence in a data cell |\n"
        )
        self.assertEqual(
            [
                "| Metric | Explanation |",
                "| one | An explanatory English sentence in a data cell |",
            ],
            visible_lines(text),
        )

    def test_template_data_table_exemption_requires_matching_width(self) -> None:
        malformed = (
            "## Contents\n\n### Current Items\n\n#### Documents\n\n"
            "| Path | Purpose |\n| --- |\n"
            "| [x](./x.md) | An English explanation remains visible here |\n"
        )
        self.assertIn(
            "| [x](./x.md) | An English explanation remains visible here |",
            visible_lines(malformed),
        )

    def test_shared_form_has_one_language(self) -> None:
        registry = load()
        runbook = self.profiles["operation:runbook"]
        spec = replace(self.profiles["sdlc:spec"], template=runbook.template)
        mixed = replace(registry, profiles=(runbook, spec))
        _languages, errors = docs_prose.template_languages(mixed)
        self.assertEqual(1, len(errors))
        self.assertIn(runbook.template, errors[0])

    def test_retained_profile_without_new_language_field_uses_legacy_scope(
        self,
    ) -> None:
        for profile_id, expected in (
            ("common:changelog", "native"),
            ("operation:runbook", "ko-first"),
            ("sdlc:spec", "owner-defined"),
        ):
            with self.subTest(profile=profile_id):
                retained = replace(self.profiles[profile_id], prose_language=None)
                self.assertEqual(expected, docs_prose.profile_language(retained))


class KoreanFirstProseTests(unittest.TestCase):
    PATH = "docs/05.operations/README.md"

    def issues(self, text: str) -> list[str]:
        return docs_prose.korean_first_prose_issues(self.PATH, text)

    def test_english_paragraph_is_reported(self) -> None:
        issues = self.issues(
            "This directory stores metadata for the minimal governance template.\n"
        )
        self.assertEqual(1, len(issues))
        self.assertIn("DOC_KOREAN_FIRST_PROSE", issues[0])

    def test_english_list_item_is_reported(self) -> None:
        self.assertEqual(
            1,
            len(self.issues("- Run the release preparation command before tagging.\n")),
        )

    def test_english_table_cell_is_reported(self) -> None:
        self.assertEqual(
            1,
            len(
                self.issues(
                    "| 이름 | 근거 |\n| --- | --- |\n"
                    "| `ws` | Basis: consumer and documented direct governance entry |\n"
                )
            ),
        )

    def test_korean_and_mixed_prose_pass(self) -> None:
        self.assertEqual(
            [],
            self.issues(
                "이 디렉터리는 운영 문서를 담습니다.\n\n"
                "release preparation command와 validation profile을 함께 실행합니다.\n"
            ),
        )

    def test_index_and_ledger_tables_are_ignored(self) -> None:
        text = "".join(
            f"## {section}\n\n| A | B |\n| --- | --- |\n"
            "| [x](./x/) | Summary taken from an English document title here |\n\n"
            for section in ("Documents", "Retention Envelopes", "Retention Assessments")
        )
        self.assertEqual([], self.issues(text))

    def test_code_links_and_tokens_are_ignored(self) -> None:
        self.assertEqual(
            [],
            self.issues(
                "```bash\nrun every one of these english words in a fence now\n```\n\n"
                "실행: `bash scripts/ws.sh release-prep --output-dir a b c d e f`\n\n"
                "1. 확인합니다: `bash scripts/ws.sh\n"
                "   release-prep --output-dir preview and more words here`\n"
            ),
        )

    def test_short_english_fragment_passes(self) -> None:
        self.assertEqual([], self.issues("See the Release Runbook.\n"))

    def test_scope_follows_the_language_rule(self) -> None:
        paths = docs_prose.korean_first_paths(
            frozenset(
                {
                    "README.md",
                    "scripts/README.md",
                    ".github/repository-surface.md",
                    "docs/05.operations/03.runbooks/0001-x.md",
                    "docs/03.specs/0001-x/spec.md",
                    "docs/98.archive/01.superseded/0001-x/README.md",
                    "docs/98.archive/README.md",
                }
            )
        )
        self.assertEqual(
            [
                ".github/repository-surface.md",
                "README.md",
                "docs/05.operations/03.runbooks/0001-x.md",
                "docs/98.archive/README.md",
                "scripts/README.md",
            ],
            paths,
        )


class EnglishFirstProseTests(unittest.TestCase):
    PATH = "docs/03.specs/0175-r10-reconciliation/spec.md"

    def test_korean_explanatory_paragraph_is_reported(self) -> None:
        issues = docs_prose.english_first_prose_issues(
            self.PATH, "이 문서는 현재 작업의 목적과 범위를 자세히 설명합니다.\n"
        )
        self.assertEqual(1, len(issues))
        self.assertIn("DOC_ENGLISH_FIRST_PROSE", issues[0])

    def test_short_korean_prose_is_reported(self) -> None:
        self.assertEqual(
            1,
            len(
                docs_prose.english_first_prose_issues(self.PATH, "범위를 설명합니다.\n")
            ),
        )

    def test_mixed_prose_with_one_latin_word_is_reported(self) -> None:
        self.assertEqual(
            1,
            len(
                docs_prose.english_first_prose_issues(
                    self.PATH, "This document는 현재 범위를 설명합니다.\n"
                )
            ),
        )

    def test_korean_list_and_table_cell_are_reported(self) -> None:
        issues = docs_prose.english_first_prose_issues(
            self.PATH,
            "- 이 문서는 현재 작업의 목적과 범위를 자세히 설명합니다.\n\n"
            "| Item | Explanation |\n| --- | --- |\n"
            "| A | 이 문서는 현재 작업의 목적과 범위를 자세히 설명합니다. |\n",
        )
        self.assertEqual(2, len(issues))

    def test_a_korean_column_holds_names_not_prose(self) -> None:
        """DOC-06 and Q09: a column headed Korean carries the Korean term."""
        table = (
            "| Term ID | Term | Korean | Definition |\n| --- | --- | --- | --- |\n"
            "| TERM-POLICY | Policy | 정책 | A current norm. |\n"
        )
        self.assertEqual([], docs_prose.english_first_prose_issues(self.PATH, table))
        issues = docs_prose.english_first_prose_issues(
            self.PATH, table.replace("A current norm.", "현재 규범.")
        )
        self.assertEqual(1, len(issues))
        self.assertIn("현재 규범", issues[0])
        # Only a vocabulary table (Term ID beside Korean) holds names.
        self.assertEqual(
            1,
            len(
                docs_prose.english_first_prose_issues(
                    self.PATH,
                    "| Rule | Korean |\n| --- | --- |\n"
                    "| R1 | 이 규칙은 현재 작업의 범위를 설명합니다. |\n",
                )
            ),
        )
        # Only the header names the column; Hangul elsewhere is still prose.
        self.assertEqual(
            1,
            len(
                docs_prose.english_first_prose_issues(
                    self.PATH, table.replace("| Korean |", "| Name |")
                )
            ),
        )

    def test_english_prose_and_native_evidence_pass(self) -> None:
        self.assertEqual(
            [],
            docs_prose.english_first_prose_issues(
                self.PATH,
                "This document describes the current work and its scope.\n\n"
                "## 검증 결과\n\n"
                "> 이 문장은 사용자 승인 원문으로 그대로 보존합니다.\n\n"
                "The [한국어 원문](./source.md) is linked as native evidence.\n\n"
                "```text\n이 문장은 원시 로그에 포함된 실제 기록입니다.\n```\n",
            ),
        )

    def test_scope_skips_readmes_and_archives(self) -> None:
        active = "docs/03.specs/0175-r10-reconciliation/spec.md"
        completed = "docs/03.specs/0155-x/01.tasks/tsk-0001-old.md"
        self.assertEqual(
            [completed, active],
            docs_prose.english_first_paths(
                frozenset(
                    {
                        active,
                        completed,
                        "docs/03.specs/README.md",
                        "docs/98.archive/01.superseded/0175-x/spec.md",
                    }
                )
            ),
        )

    def test_completed_task_keeps_historical_prose(self) -> None:
        self.assertEqual(
            [],
            docs_prose.english_first_prose_issues(
                "docs/03.specs/0155-x/01.tasks/tsk-0001-old.md",
                '---\nstatus: "completed"\n---\n\n'
                "이 문서는 완료된 작업의 과거 승인 기록을 그대로 보존합니다.\n",
            ),
        )

    def test_readiness_runs_english_prose_check(self) -> None:
        source = (ROOT / "scripts/validation/readiness.py").read_text(encoding="utf-8")
        self.assertIn("docs_prose.validate_english_first_prose()", source)

    def test_validator_reports_unavailable_git_inventory(self) -> None:
        failed = mock.Mock(returncode=128, stdout=b"", stderr=b"not a git repository")
        with mock.patch.object(docs_prose.subprocess, "run", return_value=failed):
            issues = docs_prose.validate_english_first_prose()
        self.assertEqual(1, len(issues))
        self.assertIn("git ls-files", issues[0])
        self.assertIn("not a git repository", issues[0])

    def test_validator_reads_tracked_document_prose(self) -> None:
        registry = load()
        rel_path = self.PATH
        listed = mock.Mock(returncode=0, stdout=(rel_path + "\0").encode(), stderr=b"")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / rel_path
            path.parent.mkdir(parents=True)
            path.write_text("범위를 설명합니다.\n", encoding="utf-8")
            with (
                mock.patch.object(docs_prose, "ROOT", root),
                mock.patch.object(docs_prose, "_registry", return_value=registry),
                mock.patch.object(docs_prose.subprocess, "run", return_value=listed),
            ):
                self.assertIn(
                    "DOC_ENGLISH_FIRST_PROSE",
                    "\n".join(docs_prose.validate_english_first_prose()),
                )
                path.write_text("This document explains the scope.\n", encoding="utf-8")
                self.assertEqual([], docs_prose.validate_english_first_prose())


class KoreanFirstTreeTests(unittest.TestCase):
    def test_readiness_runs_the_prose_check(self) -> None:
        source = (ROOT / "scripts/validation/readiness.py").read_text(encoding="utf-8")
        self.assertIn("docs_prose.validate_korean_first_prose()", source)


class LanguageCheckPrecisionTests(unittest.TestCase):
    """SPEC-0129: the prose and form-language checks fail closed."""

    def test_an_unmatched_backtick_hides_no_paragraph(self) -> None:
        issues = docs_prose.korean_first_prose_issues(
            "README.md",
            "한국어 문장 `foo 입니다.\n\n"
            "This paragraph is written entirely in English words here.\n\n"
            "다음 `bar` 입니다.\n",
        )
        self.assertEqual(1, len(issues))

    def test_an_unavailable_inventory_is_an_error(self) -> None:
        from unittest import mock

        failed = mock.Mock(returncode=128, stdout=b"", stderr=b"not a git repository")
        with mock.patch.object(docs_prose.subprocess, "run", return_value=failed):
            issues = docs_prose.validate_korean_first_prose()
        self.assertEqual(1, len(issues))
        self.assertIn("git ls-files", issues[0])

    def test_readiness_reports_a_mixed_language_form(self) -> None:
        registry = load()
        profiles = {profile.id: profile for profile in registry.profiles}
        runbook = profiles["operation:runbook"]
        spec = replace(profiles["sdlc:spec"], template=runbook.template)
        issues = docs_prose.validate_form_languages(
            replace(registry, profiles=(runbook, spec))
        )
        self.assertEqual(1, len(issues))
        source = (ROOT / "scripts/validation/readiness.py").read_text(encoding="utf-8")
        self.assertIn("docs_prose.validate_form_languages()", source)


class VendoredKoreanFirstTests(unittest.TestCase):
    def test_korean_first_scope_skips_a_vendored_readme(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".gitattributes").write_text("vendor/** linguist-vendored\n")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            self.assertEqual(
                ["README.md"],
                docs_prose.korean_first_paths(
                    frozenset({"README.md", "vendor/lib/README.md"}), root=root
                ),
            )

    def test_only_an_unregistered_readme_leaves_the_korean_first_scope(
        self,
    ) -> None:
        runbook = "docs/05.operations/03.runbooks/0001-x.md"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".gitattributes").write_text("** linguist-vendored\n")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            self.assertEqual(
                [runbook, "docs/README.md"],
                docs_prose.korean_first_paths(
                    frozenset({"docs/README.md", runbook, "vendor/lib/README.md"}),
                    root=root,
                ),
            )

    def test_a_failed_attribute_query_is_reported(self) -> None:
        failing = mock.patch.object(
            docs_prose,
            "vendored_readmes",
            side_effect=RuntimeError("git check-attr failed: probe"),
        )
        with failing:
            self.assertIn(
                "git check-attr failed: probe",
                "\n".join(docs_prose.validate_korean_first_prose()),
            )


if __name__ == "__main__":
    unittest.main()
