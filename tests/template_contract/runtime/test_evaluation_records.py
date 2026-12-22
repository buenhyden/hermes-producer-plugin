"""Evaluation records keep their type, version and frozen digest chain."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "scripts/validation") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts/validation"))

import evaluation_records  # noqa: E402
from tests.template_contract.support.derived_workspace import (  # noqa: E402
    absent_in_derived,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


class EvaluationRecordTests(unittest.TestCase):
    def copy(self, directory: str) -> Path:
        records = f"{evaluation_records.RECORDS}/sdlc-traceability-runs-v1.1.json"
        if absent_in_derived(records):
            self.skipTest(f"template evaluation records not held here: {records}")
        root = Path(directory)
        shutil.copytree(
            ROOT / evaluation_records.RECORDS, root / evaluation_records.RECORDS
        )
        return root

    def edited(self, name: str, change) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            path = root / evaluation_records.RECORDS / name
            data = json.loads(path.read_text(encoding="utf-8"))
            change(data)
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            return evaluation_records.findings(root)

    def test_live_records_pass(self) -> None:
        self.assertEqual([], evaluation_records.findings(ROOT))

    def test_a_stale_cross_record_digest_fails(self) -> None:
        def stale(data: dict) -> None:
            data["rubric_sha256"] = "sha256:" + "0" * 64

        self.assertTrue(self.edited("sdlc-traceability-runs-v1.1.json", stale))

    def test_bad_version_missing_type_and_malformed_digest_fail(self) -> None:
        for name, change in {
            "version": lambda d: d.update(version="1.2"),
            "type": lambda d: d.pop("record_type"),
            "digest": lambda d: d.update(blind_scores_sha256="abc"),
        }.items():
            with self.subTest(case=name):
                self.assertTrue(
                    self.edited("sdlc-traceability-prompts-runs-v1.0.json", change)
                )

    def test_a_changed_superseded_record_fails_its_nested_digest(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            path = (
                root / evaluation_records.RECORDS / "sdlc-traceability-runs-v1.0.json"
            )
            path.write_bytes(path.read_bytes() + b" ")
            found = evaluation_records.findings(root)
        self.assertTrue(any("supersedes.sha256" in f for f in found), found)

    def test_an_unresolved_superseded_record_fails_closed(self) -> None:
        name = "sdlc-traceability-runs-v1.1.json"
        with self.subTest(case="deleted"):
            with tempfile.TemporaryDirectory() as directory:
                root = self.copy(directory)
                old = "sdlc-traceability-runs-v1.0.json"
                (root / evaluation_records.RECORDS / old).unlink()
                found = evaluation_records.findings(root)
            self.assertTrue(any("supersedes.sha256" in f for f in found), found)
        for case, change in {
            "missing sibling": lambda d: d["supersedes"].update(path="absent.json"),
            "no path": lambda d: d["supersedes"].pop("path"),
        }.items():
            with self.subTest(case=case):
                found = self.edited(name, change)
                self.assertTrue(any("supersedes.sha256" in f for f in found), found)

    def test_a_digest_of_the_wrong_kind_fails(self) -> None:
        dataset = (
            ROOT / evaluation_records.RECORDS / "sdlc-traceability-datasets-v1.0.json"
        )
        if absent_in_derived(dataset.relative_to(ROOT).as_posix()):
            self.skipTest(f"template evaluation record not held here: {dataset.name}")
        digest = "sha256:" + hashlib.sha256(dataset.read_bytes()).hexdigest()
        found = self.edited(
            "sdlc-traceability-runs-v1.1.json",
            lambda d: d.update(rubric_sha256=digest),
        )
        self.assertTrue(any("_rubric" in f for f in found), found)

    def test_semver_follows_the_schema_grammar_at_any_depth(self) -> None:
        for bad in ("1.2.3-01", "1.2.3-rc.01", "01.2.3", "v1.2.3"):
            with self.subTest(version=bad):
                self.assertTrue(
                    self.edited(
                        "sdlc-traceability-prompts-runs-v1.0.json",
                        lambda d, bad=bad: d.update(version=bad),
                    )
                )

        def nested(data: dict) -> None:
            data["rubrics"][0]["version"] = "1.0.0-01"

        self.assertTrue(self.edited("agent-contract-rubrics.json", nested))

    def test_a_malformed_nested_digest_fails(self) -> None:
        def nested(data: dict) -> None:
            data["supersedes"]["sha256"] = "abc"

        self.assertTrue(self.edited("sdlc-traceability-runs-v1.1.json", nested))

    def test_an_unversioned_archive_aggregate_passes(self) -> None:
        self.assertEqual(
            [],
            self.edited("agent-contract-runs.json", lambda d: d.pop("version", None)),
        )

    def test_readiness_runs_the_check(self) -> None:
        source = (ROOT / "scripts/validation/readiness.py").read_text(encoding="utf-8")
        self.assertIn("evaluation_records.findings()", source)


if __name__ == "__main__":
    unittest.main()
