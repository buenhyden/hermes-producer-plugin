#!/usr/bin/env python3
"""Verify history reads and issued identity across an owner-ID renumbering."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.lib import git_lineage, identity_history

OLD = "docs/03.specs/0146-sample"
NEW = "docs/03.specs/0001-sample"
TASK = "tasks/tsk-0001-sample.md"
TASK_TEXT = (
    '---\nartifact_id: "SPEC-0146-TSK-0001"\nparent_ids: ["SPEC-0146-PLAN-0001"]\n---\n'
    "\nSPEC-0146 prose moves. [Peer](../../0147-peer/spec.md)\n"
    "\n## Evidence\n\n| EVD-0001 | SPEC-0146 evidence stays |\n"
    "\n## Related Documents\n\nSee SPEC-0147.\n"
)

SPEC_TEXT = '---\nartifact_id: "SPEC-0146"\n---\n'


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True
    ).stdout


def _registry(generations: list[dict] | None) -> str:
    controls: dict[str, object] = {"issued_high_water": {"SPEC": 147}}
    if generations is not None:
        controls["numbering_generations"] = generations
    return json.dumps({"identity_controls": controls}) + "\n"


class NumberingGenerationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        _git(self.root, "init", "-q")
        _git(self.root, "config", "user.email", "t@example.invalid")
        _git(self.root, "config", "user.name", "t")
        (self.root / OLD / "tasks").mkdir(parents=True)
        (self.root / OLD / TASK).write_text(TASK_TEXT, encoding="utf-8")
        (self.root / OLD / "spec.md").write_text(SPEC_TEXT, encoding="utf-8")
        registry = self.root / git_lineage.REGISTRY_PATH
        registry.parent.mkdir(parents=True)
        registry.write_text(_registry(None), encoding="utf-8")
        _git(self.root, "add", ".")
        _git(self.root, "commit", "-qm", "base")
        self.base = _git(self.root, "rev-parse", "HEAD").strip()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def convert(self) -> None:
        generation = {
            "generation": 2,
            "prefixes": ["SPEC"],
            "base_revision": self.base,
            "migrations": [
                {
                    "old_id": "SPEC-0146",
                    "new_id": "SPEC-0001",
                    "old_path": OLD,
                    "new_path": NEW,
                },
                {
                    "old_id": "SPEC-0147",
                    "new_id": "SPEC-0002",
                    "old_path": "docs/03.specs/0147-peer",
                    "new_path": "docs/03.specs/0002-peer",
                },
            ],
        }
        (self.root / git_lineage.REGISTRY_PATH).write_text(
            _registry([generation]), encoding="utf-8"
        )
        _git(self.root, "mv", OLD, NEW)

    def show(self, spec: str) -> str:
        return git_lineage.run(
            ["git", "show", spec], cwd=self.root, capture_output=True, text=True
        ).stdout

    def test_without_a_generation_history_reads_are_unchanged(self) -> None:
        self.assertEqual(TASK_TEXT, self.show(f"HEAD:{OLD}/{TASK}"))
        self.assertEqual("", self.show(f"HEAD:{NEW}/{TASK}"))

    def test_missing_generation_base_retains_reachable_issuance(self) -> None:
        generation = SimpleNamespace(
            generation=2, prefixes=("SPEC",), base_revision="a" * 40, migrations=()
        )
        head = SimpleNamespace(
            stdout=json.dumps(
                {"identity_controls": {"numbering_generations": [{"generation": 2}]}}
            )
        )
        with (
            patch.object(git_lineage, "generations", return_value=(generation,)),
            patch.object(identity_history, "_git_read", side_effect=(head, None)),
        ):
            history, _ = identity_history._generation_adjusted(
                self.root, {("SPEC", 6)}, {"SPEC": 6}
            )
        self.assertIn(("SPEC", 6), history)

    def test_a_current_path_reads_its_former_text_as_converted(self) -> None:
        self.convert()
        text = self.show(f"{self.base}:{NEW}/{TASK}")
        self.assertIn('artifact_id: "SPEC-0001-TSK-0001"', text)
        self.assertIn('["SPEC-0001-PLAN-0001"]', text)
        self.assertIn("SPEC-0001 prose moves.", text)
        self.assertIn("| SPEC-0146 evidence stays |", text)
        self.assertIn("See SPEC-0002.", text)
        self.assertIn("(../../0002-peer/spec.md)", text)

    def test_a_revision_before_two_generations_reads_through_both(self) -> None:
        self.convert()
        _git(self.root, "add", ".")
        _git(self.root, "commit", "-qm", "generation 2")
        second = _git(self.root, "rev-parse", "HEAD").strip()
        third = "docs/03.specs/0003-sample"
        generations = json.loads(
            (self.root / git_lineage.REGISTRY_PATH).read_text(encoding="utf-8")
        )["identity_controls"]["numbering_generations"]
        generations.append(
            {
                "generation": 3,
                "prefixes": ["SPEC"],
                "base_revision": second,
                "migrations": [
                    {
                        "old_id": "SPEC-0001",
                        "new_id": "SPEC-0003",
                        "old_path": NEW,
                        "new_path": third,
                    }
                ],
            }
        )
        (self.root / git_lineage.REGISTRY_PATH).write_text(
            _registry(generations), encoding="utf-8"
        )
        _git(self.root, "mv", NEW, third)
        # Before generation 2 the file sat at OLD with SPEC-0146; it reads as
        # both conversions wrote it, at its current path.
        text = self.show(f"{self.base}:{third}/{TASK}")
        self.assertIn('artifact_id: "SPEC-0003-TSK-0001"', text)
        self.assertIn("| SPEC-0146 evidence stays |", text)
        # Between the two generations only generation 3 applies: the current
        # path resolves to where that revision held the file.
        between = self.show(f"{second}:{third}/{TASK}")
        self.assertIn("| SPEC-0146 evidence stays |", between)

    def test_a_frozen_id_maps_from_the_generation_it_was_written_in(self) -> None:
        self.convert()
        _git(self.root, "add", ".")
        _git(self.root, "commit", "-qm", "generation 2")
        second = _git(self.root, "rev-parse", "HEAD").strip()
        record = "docs/record.md"
        (self.root / record).write_text("| SPEC-0146 | frozen |\n", encoding="utf-8")
        _git(self.root, "add", ".")
        _git(self.root, "commit", "-qm", "a later owner reuses 0146")
        generations = json.loads(
            (self.root / git_lineage.REGISTRY_PATH).read_text(encoding="utf-8")
        )["identity_controls"]["numbering_generations"]
        generations.append(
            {
                "generation": 3,
                "prefixes": ["SPEC"],
                "base_revision": _git(self.root, "rev-parse", "HEAD").strip(),
                "migrations": [
                    {
                        "old_id": "SPEC-0001",
                        "new_id": "SPEC-0003",
                        "old_path": NEW,
                        "new_path": "docs/03.specs/0003-sample",
                    },
                    {
                        "old_id": "SPEC-0146",
                        "new_id": "SPEC-0005",
                        "old_path": "docs/03.specs/0146-later",
                        "new_path": "docs/03.specs/0005-later",
                    },
                ],
            }
        )
        (self.root / git_lineage.REGISTRY_PATH).write_text(
            _registry(generations), encoding="utf-8"
        )
        # Written after generation 2, SPEC-0146 names the later owner.
        self.assertEqual(
            "SPEC-0005", git_lineage.written_id(self.root, "SPEC-0146", (record,))
        )
        # Written before generation 2, it names the first owner, now SPEC-0003.
        self.assertEqual(
            "SPEC-0003",
            git_lineage.written_id(self.root, "SPEC-0146", (f"{OLD}/{TASK}",)),
        )
        self.assertEqual(
            "SPEC-0003", git_lineage.current_id(self.root, "SPEC-0001", second)
        )
        # An ID not yet committed reads as of HEAD, never through every
        # generation at once.
        self.assertEqual(
            "SPEC-0005",
            git_lineage.written_id(self.root, "SPEC-0146", ("docs/uncommitted.md",)),
        )

    def test_a_folder_move_without_renumbering_reads_its_former_path(self) -> None:
        """A RUN, AD or DATA owner only changed folder at the Q07 cutover."""
        former = "docs/05.operations/runbooks/0001-x.md"
        current = "docs/05.operations/03.runbooks/0001-x.md"
        (self.root / former).parent.mkdir(parents=True)
        (self.root / former).write_text("runbook\n", encoding="utf-8")
        _git(self.root, "add", ".")
        _git(self.root, "commit", "-qm", "runbook")
        before = _git(self.root, "rev-parse", "HEAD").strip()
        (self.root / current).parent.mkdir(parents=True)
        _git(self.root, "mv", former, current)
        _git(self.root, "commit", "-qm", "number the folder")
        self.assertEqual("runbook\n", self.show(f"{before}:{current}"))
        self.assertEqual("runbook\n", self.show(f"HEAD:{current}"))
        log = git_lineage.run(
            ["git", "log", "--format=%H", before, "--", current],
            cwd=self.root,
            capture_output=True,
            text=True,
        ).stdout.split()
        self.assertEqual([before], log)

    def test_a_former_path_named_directly_also_reads_as_converted(self) -> None:
        self.convert()
        text = self.show(f"{self.base}:{OLD}/{TASK}")
        self.assertIn('artifact_id: "SPEC-0001-TSK-0001"', text)

    def test_a_post_conversion_file_keeps_former_paths_it_quotes(self) -> None:
        self.convert()
        quoted = f"| Check | {OLD}/spec.md | FAIL | frozen |\n"
        (self.root / NEW / TASK).write_text(TASK_TEXT + quoted, encoding="utf-8")
        _git(self.root, "add", ".")
        _git(self.root, "commit", "-qm", "convert")
        self.assertIn(quoted, self.show(f"HEAD:{NEW}/{TASK}"))

    def test_listings_name_current_paths_unless_a_former_path_is_named(self) -> None:
        self.convert()
        listing = git_lineage.run(
            ["git", "ls-tree", "-r", "--name-only", self.base, "--", "docs"],
            cwd=self.root,
            capture_output=True,
            text=True,
        ).stdout
        self.assertIn(f"{NEW}/{TASK}", listing)
        self.assertNotIn(OLD, listing)
        direct = git_lineage.run(
            ["git", "ls-tree", "--name-only", self.base, "--", f"{OLD}/{TASK}"],
            cwd=self.root,
            capture_output=True,
            text=True,
        ).stdout
        self.assertEqual(f"{OLD}/{TASK}\n", direct)

    def test_former_ids_compose_to_current_ids(self) -> None:
        self.convert()
        self.assertEqual(
            "SPEC-0001-TSK-0003::EVD-0001",
            git_lineage.current_id(self.root, "SPEC-0146-TSK-0003::EVD-0001"),
        )
        self.assertEqual("SPEC-0999", git_lineage.current_id(self.root, "SPEC-0999"))

    def test_introducing_a_generation_restarts_issuance_at_zero(self) -> None:
        self.convert()
        historical, previous = identity_history._generation_adjusted(
            self.root, {("SPEC", 146), ("SPEC", 147), ("ADR", 3)}, {"SPEC": 147}
        )
        self.assertEqual({("ADR", 3)}, historical)
        self.assertEqual(0, previous["SPEC"])

    def test_after_the_conversion_only_added_ids_count(self) -> None:
        self.convert()
        (self.root / NEW / "spec.md").write_text(
            SPEC_TEXT.replace("SPEC-0146", "SPEC-0001"), encoding="utf-8"
        )
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "convert")
        historical, previous = identity_history._generation_adjusted(
            self.root, {("SPEC", 146)}, {"SPEC": 2}
        )
        # The added line and the migration table both issue; SPEC-0002 is the
        # peer the table issued without an added artifact line.
        self.assertEqual({("SPEC", 1), ("SPEC", 2)}, historical)
        self.assertEqual(2, previous["SPEC"])

    def test_a_kept_number_is_issued_by_the_committed_table(self) -> None:
        """An owner whose number a generation kept adds no artifact_id line."""
        self.convert()
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "convert without touching identity lines")
        historical, _ = identity_history._generation_adjusted(
            self.root, set(), {"SPEC": 2}
        )
        self.assertEqual({("SPEC", 1), ("SPEC", 2)}, historical)

    def test_a_side_ref_from_before_the_base_is_former_issuance(self) -> None:
        # An unmerged ref that branched before the base issued former IDs.
        branch = _git(self.root, "rev-parse", "--abbrev-ref", "HEAD").strip()
        _git(self.root, "checkout", "-q", "--orphan", "side")
        (self.root / "docs/03.specs/0150-side").mkdir()
        (self.root / "docs/03.specs/0150-side/spec.md").write_text(
            SPEC_TEXT.replace("SPEC-0146", "SPEC-0150"), encoding="utf-8"
        )
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "side")
        _git(self.root, "checkout", "-q", branch)
        self.test_after_the_conversion_only_added_ids_count()

    def test_disabled_reads_history_as_written(self) -> None:
        self.convert()
        with git_lineage.disabled():
            self.assertEqual(TASK_TEXT, self.show(f"{self.base}:{OLD}/{TASK}"))
            self.assertEqual("", self.show(f"{self.base}:{NEW}/{TASK}"))

    def test_an_unchanged_file_is_proven_at_the_base_with_its_former_path(self) -> None:
        self.convert()
        relative = f"{NEW}/{TASK}"
        converted = self.show(f"{self.base}:{relative}")
        (self.root / relative).write_text(converted, encoding="utf-8")
        self.assertEqual(
            (self.base, (f"{OLD}/{TASK}",)),
            git_lineage.proven_at_base(self.root, (relative,)),
        )
        (self.root / relative).write_text(converted + "edit\n", encoding="utf-8")
        self.assertIsNone(git_lineage.proven_at_base(self.root, (relative,)))


if __name__ == "__main__":
    unittest.main()
