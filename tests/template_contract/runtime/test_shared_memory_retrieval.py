"""Retrieval contracts for Korean, mixed-script and conflicting memories.

Every case runs on a throwaway Git repository and its own database. Hangul
terms match without relying on spacing or a trailing particle, a term shorter
than two syllables is refused, and a memory with an unanswered conflict says so.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
TASK_REF = "SPEC-0001-TSK-0001"
_SPEC = importlib.util.spec_from_file_location(
    "memory_store_retrieval", ROOT / "scripts/harness/memory-store.py"
)
assert _SPEC is not None and _SPEC.loader is not None
ms = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = ms
_SPEC.loader.exec_module(ms)


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        env={
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.invalid",
            "HOME": str(cwd),
            "PATH": "/usr/bin:/bin",
        },
    )


class RetrievalTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.root = Path(self._temp.name) / "main"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        (self.root / "source.md").write_text("v1\n", encoding="utf-8")
        git(self.root, "add", "source.md")
        git(self.root, "commit", "-q", "-m", "init")
        ms.init_store(self.root, "ws-retrieval")

    def tearDown(self) -> None:
        self._temp.cleanup()

    def put(self, memory_id: str, claim: str, revision: int = 0, **extra) -> dict:
        fields: dict = {
            "memory_id": memory_id,
            "tier": "long-term",
            "owner": "Platform Engineer",
            "body": {"claim": claim, "reason": "synthetic"},
            "sources": ["source.md"],
            "expected_revision": revision,
            "eligibility": "current",
        }
        fields.update(extra)
        return ms.put(self.root, **fields)

    def ids(self, text: str, **options) -> list[str]:
        return [
            hit["memory_id"]
            for hit in ms.query(self.root, text, **options, task_ref=TASK_REF)[
                "results"
            ]
        ]

    def test_hangul_terms_ignore_spacing(self) -> None:
        self.put("joined", "재시도정책은 입력을 숨긴다")
        self.put("spaced", "재시도 정책 문서")
        self.assertEqual(["joined", "spaced"], self.ids("재시도 정책"))
        self.assertEqual(["joined", "spaced"], self.ids("재시도정책"))

    def test_a_trailing_particle_is_dropped(self) -> None:
        self.put("k1", "배포 정책 변경")
        self.assertEqual(["k1"], self.ids("정책은"))
        self.assertEqual(["k1"], self.ids("정책을"))

    def test_two_syllables_match_and_one_is_refused(self) -> None:
        self.put("k1", "배포 포트는 8443으로 변경되었다")
        self.assertEqual(["k1"], self.ids("포트"))
        for text in ("값", "는"):
            with self.subTest(text=text), self.assertRaises(ms.StoreError) as raised:
                ms.query(self.root, text, task_ref=TASK_REF)
            self.assertEqual("MEMORY_QUERY_INVALID", raised.exception.code)

    def test_mixed_script_pieces_are_indexed(self) -> None:
        self.put("k1", "배포 포트는 8443으로 변경되었다")
        self.put("note", "SPEC-0110에서 기준선 전환")
        self.assertEqual(["k1"], self.ids("8443"))
        self.assertEqual(["note"], self.ids("SPEC-0110에서 기준선"))
        self.assertEqual([], self.ids("8080"))

    def test_hangul_only_queries_page_with_cursors(self) -> None:
        for index in range(3):
            self.put(f"m{index}", f"배포 설정 {index}")
        first = ms.query(self.root, "배포 설정", limit=2, task_ref=TASK_REF)
        self.assertEqual(["m0", "m1"], [hit["memory_id"] for hit in first["results"]])
        rest = ms.query(
            self.root,
            "배포 설정",
            limit=2,
            cursor=first["next_cursor"],
            task_ref=TASK_REF,
        )
        self.assertEqual(["m2"], [hit["memory_id"] for hit in rest["results"]])
        with self.assertRaises(ms.StoreError) as raised:
            ms.query(
                self.root,
                "배포 변경",
                limit=2,
                cursor=first["next_cursor"],
                task_ref=TASK_REF,
            )
        self.assertEqual("MEMORY_CURSOR_INVALID", raised.exception.code)

    def test_withdrawn_and_superseded_records_stay_out(self) -> None:
        self.put("k1", "배포 포트 8080")
        self.put("k1", "배포 포트 8080", revision=1, eligibility="withdrawn")
        self.assertEqual([], self.ids("배포 포트"))
        self.assertEqual([], self.ids("8080"))

    def test_an_unanswered_conflict_is_reported(self) -> None:
        self.put("k1", "배포 포트 8443")
        with self.assertRaises(ms.StoreError):
            self.put("k1", "배포 포트 9000", revision=0)
        self.assertEqual(
            [], ms.query(self.root, "배포 포트", task_ref=TASK_REF)["results"]
        )
        current = ms.read(self.root, "k1", task_ref=TASK_REF)
        self.assertEqual([], current["memories"])
        self.assertEqual(
            [{"memory_id": "k1", "reason": "conflict", "source_status": "current"}],
            current["excluded"],
        )
        self.assertEqual(
            1,
            len(ms.read(self.root, "k1", history=True, task_ref=TASK_REF)["conflicts"]),
        )
        # A later write against the current revision answers the conflict.
        self.put("k1", "배포 포트 8443 확인", revision=1)
        (hit,) = ms.query(self.root, "배포 포트", task_ref=TASK_REF)["results"]
        self.assertEqual(0, hit["unresolved_conflicts"])

    def test_a_query_splitting_into_too_many_terms_is_refused(self) -> None:
        text = "".join(f"a{index:02d}가나" for index in range(1, 34))
        with self.assertRaises(ms.StoreError) as raised:
            ms.query(self.root, text, task_ref=TASK_REF)
        self.assertEqual("MEMORY_QUERY_INVALID", raised.exception.code)

    def test_a_short_hangul_suffix_on_a_mixed_word_is_ignored(self) -> None:
        self.put("k1", "2026년 배포 일정")
        self.assertEqual(["k1"], self.ids("2026년 배포"))
        self.assertEqual(["k1"], self.ids("2026년"))

    def test_a_term_does_not_match_inside_a_longer_syllable(self) -> None:
        self.put("all", "모든 입력")
        self.put("mode", "실행 모드 설정")
        self.assertEqual(["mode"], self.ids("모드"))
        self.assertEqual(["mode"], self.ids("모드는"))

    def test_carriage_returns_count_as_whitespace(self) -> None:
        self.put("k1", "재시도\r\n정책")
        self.assertEqual(["k1"], self.ids("재시도정책"))

    def test_other_scripts_match_themselves(self) -> None:
        self.put("hi", "विद्या")
        self.assertEqual(["hi"], self.ids("विद्या"))

    def test_the_snippet_shows_a_spacing_insensitive_match(self) -> None:
        self.put("k1", "서론 " * 60 + "재시도 정책 문서")
        (hit,) = ms.query(self.root, "재시도정책", task_ref=TASK_REF)["results"]
        self.assertIn("재시도 정책", hit["snippet"])

    def test_a_history_read_holds_no_lock_while_hashing_sources(self) -> None:
        self.put("k1", "배포 포트 8443")
        original = ms._source_status
        writes: list[dict] = []

        def hash_then_write(root, envelope):
            if not writes:
                writes.append(self.put("k2", "동시 기록"))
            return original(root, envelope)

        with unittest.mock.patch.object(ms, "_source_status", hash_then_write):
            history = ms.read(self.root, history=True, task_ref=TASK_REF)
        self.assertEqual(1, writes[0]["revision"])
        self.assertEqual(["k1"], [m["memory_id"] for m in history["memories"]])


if __name__ == "__main__":
    unittest.main()
