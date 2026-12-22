"""A completed generation-9 package passes the repository-level readers.

Review finding B1 of PR #201: a body-only check said a generation-9 Task could
complete while `documents.py execution` rejected every real package. M6: the
cells only generation 9 carries (Method, Tool and Config, Exit) are retained
observations like any other.
"""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.lib.form_generations import CURRENT_GENERATION
from tests.template_contract.support import generation_nine_package as package
from tests.template_contract.support.workspace_support import copy_workspace

SPEC = "docs/03.specs/0990-synthetic-generation-nine/spec.md"
TASK = "docs/03.specs/0990-synthetic-generation-nine/01.tasks/tsk-0001-synthetic.md"


def commit(root: Path, message: str) -> None:
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", message],
        cwd=root,
        check=True,
    )


def documents(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "scripts/validation/documents.py", *args],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )


def transitions(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "scripts/validation/transitions.py", *args],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )


class GenerationNinePackageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="gen9-package-"))
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.root)], check=False)
        copy_workspace(self.root)
        self.final = package.git(self.root, "rev-parse", "HEAD")
        registry = self.root / "docs/99.templates/registry.json"
        data = json.loads(registry.read_text(encoding="utf-8"))
        data["identity_controls"]["issued_high_water"]["SPEC"] = 990
        registry.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        package.build(self.root, review=False, status="in-progress", final=self.final)
        commit(self.root, "in progress")

    def complete(self) -> None:
        package.build(self.root, final=self.final)
        commit(self.root, "completed")

    def test_completed_package_passes_execution(self) -> None:
        self.complete()
        result = documents(self.root, "execution", "--spec", SPEC)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(f"generation={CURRENT_GENERATION} form=9.0.0", result.stdout)
        self.assertIn("complete=True", result.stdout)

    def test_completed_package_passes_lifecycle(self) -> None:
        self.complete()
        result = documents(self.root, "lifecycle")
        self.assertNotIn("0990-synthetic", result.stdout + result.stderr)

    def test_lifecycle_reuses_matching_task_observation_for_cancellation(self) -> None:
        command = runpy.run_path(str(self.root / "scripts/validation/documents.py"))
        registry, errors = command["load_registry"](
            self.root / "docs/99.templates/registry.json", repo_root=self.root
        )
        self.assertFalse(errors)
        read_snapshot = command["lifecycle_snapshot"]
        package_paths = (SPEC, str(Path(SPEC).with_name("plan.md")), TASK)

        def snapshot():
            with patch.dict(
                read_snapshot.__globals__,
                {"_discover_governed_paths": lambda *_: package_paths},
            ):
                return read_snapshot(self.root, registry)

        original = snapshot()
        validator = command[
            "document_lifecycle"
        ].validate_lifecycle_snapshot.__globals__
        findings = validator["_spec_package_findings"]
        evaluate_task = validator["effective_task"]
        module = sys.modules[findings.__module__]
        with patch.object(module, "effective_task", wraps=evaluate_task) as observed:
            self.assertFalse(findings(original, root=self.root))
            observed.assert_not_called()

        task = self.root / TASK
        source = task.read_text(encoding="utf-8")
        cancellation = {
            "reason": "Fixture cancellation",
            "authorization_ref": "unrelated",
            "criteria_disposition": "AC-0990-01 and AC-0990-02 withdrawn by scope change.",
        }
        source = source.replace('status: "in-progress"\n', "", 1).replace(
            "\n---\n", f"\ncancellation: {json.dumps(cancellation)}\n---\n", 1
        )
        items = (
            "#### Execution Items\n\n"
            "| Item | Work Unit | Owner | Status | Blocker |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| ITEM-0001 | WU1 | Governance Architect | cancelled | none |\n"
            "| ITEM-0002 | WU1 | Governance Architect | in-progress | none |"
        )
        task.write_text(source.replace("The fixture work.", items, 1), encoding="utf-8")
        with patch.object(module, "effective_task", wraps=evaluate_task) as observed:
            stale_findings = findings(original, root=self.root)
            observed.assert_called_once()
        self.assertIn(
            "LIFECYCLE_TASK_CANCELLATION_UNRESOLVED",
            {item.code for item in stale_findings},
        )
        refreshed = snapshot()
        with patch.object(module, "effective_task", wraps=evaluate_task) as observed:
            self.assertEqual(stale_findings, findings(refreshed, root=self.root))
            observed.assert_not_called()

    def test_cancelled_package_requires_scoped_disposition_in_execution_view(
        self,
    ) -> None:
        task = self.root / TASK
        text = task.read_text(encoding="utf-8")
        cancellation = {
            "reason": "Fixture cancellation",
            "authorization_ref": "unrelated",
            "criteria_disposition": "AC-0990-01 and AC-0990-02 withdrawn by scope change.",
        }
        cancelled = text.replace('status: "in-progress"', 'status: "cancelled"', 1)

        def record_cancellation() -> None:
            task.write_text(
                cancelled.replace(
                    "\n---\n", f"\ncancellation: {json.dumps(cancellation)}\n---\n", 1
                ),
                encoding="utf-8",
            )

        record_cancellation()
        result = documents(self.root, "execution", "--spec", SPEC)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("cancelled Task scope disposition is unavailable", result.stdout)

        cancellation["authorization_ref"] = SPEC
        spec = self.root / SPEC
        spec.write_text(
            spec.read_text(encoding="utf-8").replace(
                "### In Scope\n",
                f"### In Scope\n\n{cancellation['criteria_disposition']}\n",
                1,
            ),
            encoding="utf-8",
        )
        record_cancellation()
        result = documents(self.root, "execution", "--spec", SPEC)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("state=cancelled complete=False", result.stdout)

    def test_existing_parent_approval_requires_current_task_receipts(self) -> None:
        spec = self.root / SPEC
        plan = spec.with_name("plan.md")
        parents = {path: path.read_text(encoding="utf-8") for path in (spec, plan)}
        for path, status in ((spec, "draft"), (plan, "in-review")):
            path.write_text(
                parents[path].replace('status: "approved"', f'status: "{status}"', 1),
                encoding="utf-8",
            )
        commit(self.root, "unapproved parents")
        base = package.git(self.root, "rev-parse", "HEAD")
        draft = spec.read_text(encoding="utf-8")
        draft_version = next(
            line for line in draft.splitlines() if line.startswith("version: ")
        )
        version = json.loads(draft_version.removeprefix("version: "))
        major, minor, patch = version.split(".")
        spec.write_text(
            draft.replace(
                draft_version, f'version: "{major}.{minor}.{int(patch) + 1}"', 1
            )
            + "\nDraft review note.\n",
            encoding="utf-8",
        )
        result = transitions(self.root)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        for path, text in parents.items():
            path.write_text(text, encoding="utf-8")
        result = transitions(self.root)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(2, result.stdout.count("current Task approval receipt"))

        commit(self.root, "status-only approvals")
        result = transitions(self.root, "--base", base)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(2, result.stdout.count("current Task approval receipt"))

        package.git(self.root, "switch", "--detach", base)
        for path, text in parents.items():
            path.write_text(text, encoding="utf-8")
        task = self.root / TASK
        with_receipts = (
            task.read_text(encoding="utf-8")
            .replace('version: "0.1.0"', 'version: "0.1.1"', 1)
            .replace(
                "\n\n## Execution Log",
                "\n| SPEC-0990 | draft->approved | User authorizes the fixture Spec scope in this revision | "
                "docs/00.workspace/04.quality/0001-approval-boundaries.md | "
                f"{TASK} |\n"
                "| SPEC-0990-PLAN-0001 | in-review->approved | User authorizes the revised fixture Plan scope | "
                "docs/00.workspace/04.quality/0001-approval-boundaries.md | "
                f"{TASK} |\n\n## Execution Log",
                1,
            )
        )
        task.write_text(
            with_receipts.replace(
                "#### Lifecycle Authorizations", "#### Other Notes", 1
            ),
            encoding="utf-8",
        )
        result = transitions(self.root)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(2, result.stdout.count("current Task approval receipt"))

        task.write_text(with_receipts, encoding="utf-8")
        result = transitions(self.root)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        commit(self.root, "approved parents and current Task receipts")
        result = transitions(self.root, "--base", base)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_merge_approval_requires_a_declared_parent_edge_and_current_receipt(
        self,
    ) -> None:
        spec = self.root / SPEC
        approved = spec.read_text(encoding="utf-8")
        draft = approved.replace('status: "approved"', 'status: "draft"', 1)
        spec.write_text(draft, encoding="utf-8")
        commit(self.root, "common draft Spec")
        base = package.git(self.root, "rev-parse", "HEAD")
        spec.write_text(
            draft.replace('status: "draft"', 'status: "cancelled"', 1), encoding="utf-8"
        )
        commit(self.root, "cancelled first-parent Spec")
        first = package.git(self.root, "rev-parse", "HEAD")

        package.git(self.root, "switch", "--detach", base)
        (self.root / "fixture-note.txt").write_text(
            "Unrelated second-parent change.\n", encoding="utf-8"
        )
        commit(self.root, "second parent retains draft")
        second = package.git(self.root, "rev-parse", "HEAD")

        task = self.root / TASK
        authorization = (
            task.read_text(encoding="utf-8")
            .replace('version: "0.1.0"', 'version: "0.1.1"', 1)
            .replace(
                "\n\n## Execution Log",
                "\n| SPEC-0990 | draft->approved | User authorizes the fixture Spec scope in this revision | "
                f"docs/00.workspace/04.quality/0001-approval-boundaries.md | {TASK} |\n\n## Execution Log",
                1,
            )
        )

        package.git(self.root, "switch", "--detach", first)
        package.git(self.root, "merge", "--no-ff", "--no-commit", second)
        spec.write_text(approved, encoding="utf-8")
        commit(self.root, "novel merge-only approval without evidence")
        result = transitions(self.root, "--base", first)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("current Task approval receipt", result.stdout)

        package.git(self.root, "switch", "--detach", first)
        package.git(self.root, "merge", "--no-ff", "--no-commit", second)
        spec.write_text(approved, encoding="utf-8")
        task.write_text(authorization, encoding="utf-8")
        commit(self.root, "authorized approval from the second-parent draft")
        result = transitions(self.root, "--base", first)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

        package.git(self.root, "switch", "--detach", second)
        task.write_text(authorization, encoding="utf-8")
        commit(self.root, "receipt already on the draft parent")
        stale = package.git(self.root, "rev-parse", "HEAD")
        package.git(self.root, "switch", "--detach", first)
        package.git(self.root, "merge", "--no-ff", "--no-commit", stale)
        spec.write_text(approved, encoding="utf-8")
        commit(self.root, "merge-only approval retaining the draft-parent receipt")
        result = transitions(self.root, "--base", first)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("current Task approval receipt", result.stdout)

        package.git(self.root, "switch", "--detach", second)
        spec.write_text(
            draft.replace('status: "draft"', 'status: "cancelled"', 1), encoding="utf-8"
        )
        commit(self.root, "second parent without an approval edge")
        cancelled = package.git(self.root, "rev-parse", "HEAD")
        package.git(self.root, "switch", "--detach", first)
        package.git(self.root, "merge", "--no-ff", "--no-commit", cancelled)
        spec.write_text(approved, encoding="utf-8")
        task.write_text(authorization, encoding="utf-8")
        commit(self.root, "merge-only approval without a declared edge")
        result = transitions(self.root, "--base", first)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("no declared parent transition to approved", result.stdout)

    def test_resume_requires_a_new_blocker_resolution_note(self) -> None:
        task = self.root / TASK
        active = task.read_text(encoding="utf-8")
        task.write_text(
            active.replace('status: "in-progress"', 'status: "blocked"', 1),
            encoding="utf-8",
        )
        commit(self.root, "blocked Task")
        base = package.git(self.root, "rev-parse", "HEAD")
        for status_line in (
            'status: "in-progress"',
            r'status: "in\u002dprogress"',
            "status: 'in-progress'",
            'status : "in-progress"',
            'status\t: "in-progress"',
        ):
            with self.subTest(status_line=status_line):
                task.write_text(
                    active.replace('status: "in-progress"', status_line, 1),
                    encoding="utf-8",
                )
                package.git(self.root, "add", TASK)
                result = transitions(self.root)
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIn("fresh resume evidence", result.stdout)

        commit(self.root, "status-only resume")
        result = transitions(self.root, "--base", base)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("fresh resume evidence", result.stdout)

        package.git(self.root, "switch", "--detach", base)
        task.write_text(
            active.replace('version: "0.1.0"', 'version: "0.1.1"', 1).replace(
                "### Blockers and Decisions\n\nNone.",
                "### Blockers and Decisions\n\nResume: the missing fixture is now available.",
                1,
            ),
            encoding="utf-8",
        )
        spec = self.root / SPEC
        approved = spec.read_text(encoding="utf-8")
        spec.write_text(
            approved.replace('status: "approved"', 'status: "in-review"', 1),
            encoding="utf-8",
        )
        result = transitions(self.root)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "resume transition requires approved Spec and Plan", result.stdout
        )
        spec.write_text(approved, encoding="utf-8")
        result = transitions(self.root)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        commit(self.root, "resumed Task with blocker resolution")
        result = transitions(self.root, "--base", base)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        verified = package.git(self.root, "rev-parse", "HEAD")

        package.git(self.root, "switch", "--detach", base)
        package.git(self.root, "merge", "--no-ff", "--no-commit", verified)
        commit(self.root, "merge already verified resume")
        result = transitions(self.root, "--base", base)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

        package.git(self.root, "switch", "--detach", base)
        (self.root / "fixture-note.txt").write_text("Synthetic branch.\n")
        commit(self.root, "unrelated change")
        unrelated = package.git(self.root, "rev-parse", "HEAD")
        package.git(self.root, "switch", "--detach", base)
        package.git(self.root, "merge", "--no-ff", "--no-commit", unrelated)
        task.write_text(active, encoding="utf-8")
        commit(self.root, "invented merge-only resume")
        result = transitions(self.root, "--base", base)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("fresh resume evidence", result.stdout)

    def test_item_resume_requires_evidence_naming_the_affected_item(self) -> None:
        task = self.root / TASK
        source = task.read_text(encoding="utf-8").replace(
            'status: "in-progress"\n', "", 1
        )
        items = (
            "#### Execution Items\n\n"
            "| Item | Work Unit | Owner | Status | Blocker |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| ITEM-0001 | WU1 | Governance Architect | blocked | Wait for the fixture |\n"
            "| ITEM-0002 | WU1 | Governance Architect | ready | none |"
        )
        blocked = source.replace("The fixture work.", items, 1)
        task.write_text(blocked, encoding="utf-8")
        commit(self.root, "blocked Execution Item")
        base = package.git(self.root, "rev-parse", "HEAD")
        resumed = blocked.replace('version: "0.1.0"', 'version: "0.1.1"', 1).replace(
            "blocked | Wait for the fixture", "in-progress | none", 1
        )
        task.write_text(resumed, encoding="utf-8")
        result = transitions(self.root)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("ITEM-0001 requires fresh resume evidence", result.stdout)

        commit(self.root, "Execution Item status only")
        result = transitions(self.root, "--base", base)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("ITEM-0001 requires fresh resume evidence", result.stdout)

        package.git(self.root, "switch", "--detach", base)
        note = (
            "### Blockers and Decisions\n\nResume: ITEM-0002 fixture is now available."
        )
        wrong = resumed.replace("### Blockers and Decisions\n\nNone.", note, 1)
        task.write_text(wrong, encoding="utf-8")
        package.git(self.root, "add", TASK)
        result = transitions(self.root)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("ITEM-0001 requires fresh resume evidence", result.stdout)

        verified_source = resumed.replace(
            "### Blockers and Decisions\n\nNone.",
            note.replace("ITEM-0002", "ITEM-0001"),
            1,
        )
        task.write_text(verified_source, encoding="utf-8")
        result = transitions(self.root)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        commit(self.root, "Execution Item blocker cleared")
        result = transitions(self.root, "--base", base)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        verified = package.git(self.root, "rev-parse", "HEAD")

        package.git(self.root, "switch", "--detach", base)
        package.git(self.root, "merge", "--no-ff", "--no-commit", verified)
        commit(self.root, "merge verified Execution Item resume")
        result = transitions(self.root, "--base", base)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

        package.git(self.root, "switch", "--detach", base)
        cleared = verified_source.replace("in-progress | none", "ready | none", 1)
        task.write_text(cleared, encoding="utf-8")
        commit(self.root, "other parent has the same item ready")
        ready = package.git(self.root, "rev-parse", "HEAD")
        merged = resumed.replace('version: "0.1.1"', 'version: "0.1.2"', 1)
        package.git(self.root, "switch", "--detach", base)
        package.git(self.root, "merge", "--no-ff", "--no-commit", ready)
        task.write_text(merged, encoding="utf-8")
        commit(self.root, "invented merge-only Execution Item resume")
        result = transitions(self.root, "--base", base)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("ITEM-0001 requires fresh resume evidence", result.stdout)

        package.git(self.root, "switch", "--detach", base)
        package.git(self.root, "merge", "--no-ff", "--no-commit", ready)
        task.write_text(
            merged.replace(
                "### Blockers and Decisions\n\nNone.",
                "### Blockers and Decisions\n\nResume: ITEM-0001 has a verified fixture after the merge.",
                1,
            ).replace(
                "ITEM-0002 | WU1 | Governance Architect | ready",
                "ITEM-0002 | WU1 | Governance Architect | in-progress",
                1,
            ),
            encoding="utf-8",
        )
        commit(self.root, "novel item state records the blocker resolution")
        result = transitions(self.root, "--base", base)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_changed_exit_of_a_retained_row_is_rejected(self) -> None:
        task = self.root / TASK
        text = task.read_text(encoding="utf-8")
        task.write_text(
            text.replace(
                "| Python 3.12 unittest | `python3 -m unittest x` | 1 |",
                "| Python 3.12 unittest | `python3 -m unittest x` | 2 |",
                1,
            ),
            encoding="utf-8",
        )
        commit(self.root, "rewrite exit")
        self.complete()
        result = documents(self.root, "execution", "--spec", SPEC)
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("complete=False", result.stdout)

    def test_changed_tool_of_a_retained_row_is_rejected(self) -> None:
        task = self.root / TASK
        text = task.read_text(encoding="utf-8")
        task.write_text(
            text.replace("| Python 3.12 unittest |", "| Python 3.13 unittest |", 1),
            encoding="utf-8",
        )
        commit(self.root, "rewrite tool")
        self.complete()
        result = documents(self.root, "execution", "--spec", SPEC)
        self.assertNotEqual(0, result.returncode, result.stdout)

    def test_readiness_reads_tdd_phases_from_generation_nine_rows(self) -> None:
        """The readiness TDD check, the second consumer of the phases, reads
        the same generation-9 rows as completion does."""
        self.complete()
        result = subprocess.run(
            [sys.executable, "scripts/validation/readiness.py", "doc-readiness"],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotIn("0990-synthetic", result.stdout + result.stderr)

    def evidence_summary(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                "scripts/validation/readiness.py",
                "tdd-coverage",
                "--fail-on-missing",
                "--tasks-dir",
                str((self.root / TASK).parent),
            ],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_evidence_summary_reads_generation_nine_documentation_checks(self) -> None:
        from task_generation9 import has_deterministic_completion_check

        self.complete()
        task = self.root / TASK
        source = task.read_text(encoding="utf-8").replace(
            "| Change kind | behavior |", "| Change kind | documentation |", 1
        )
        task.write_text(source, encoding="utf-8")
        result = self.evidence_summary()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Completed Tasks with evidence: 1", result.stdout)

        body = source.split("---", 2)[-1]
        review_only = "\n".join(
            line for line in body.splitlines() if "| automated |" not in line
        )
        self.assertIs(False, has_deterministic_completion_check(review_only))

    def test_evidence_summary_retains_tasks_without_approved_spec(self) -> None:
        spec = self.root / SPEC
        source = spec.read_text(encoding="utf-8")
        spec.write_text(
            source.replace('status: "approved"', 'status: "draft"'), encoding="utf-8"
        )
        pending = self.evidence_summary()
        self.assertEqual(0, pending.returncode, pending.stdout + pending.stderr)
        self.assertIn("Pending Tasks: 1", pending.stdout)

        self.complete()
        for phase in ("draft", "in-review"):
            with self.subTest(phase=phase):
                spec.write_text(
                    source.replace('status: "approved"', f'status: "{phase}"'),
                    encoding="utf-8",
                )
                result = self.evidence_summary()
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertIn("Unavailable Tasks: 1", result.stdout)
                self.assertIn("current approved Spec", result.stderr)

        spec.write_text(source, encoding="utf-8")
        plan = spec.with_name("plan.md")
        plan.write_text(
            plan.read_text(encoding="utf-8").replace(
                'status: "approved"', 'status: "in-review"', 1
            ),
            encoding="utf-8",
        )
        plan_pending = self.evidence_summary()
        self.assertEqual(
            1, plan_pending.returncode, plan_pending.stdout + plan_pending.stderr
        )
        self.assertIn("Unavailable Tasks: 1", plan_pending.stdout)
        self.assertIn("approved Spec and Plan", plan_pending.stderr)

        spec.unlink()
        missing = self.evidence_summary()
        self.assertEqual(1, missing.returncode, missing.stdout + missing.stderr)
        self.assertIn("Unavailable Tasks: 1", missing.stdout)

    def test_tdd_phases_are_read_from_generation_nine_rows(self) -> None:
        from task_generation9 import missing_tdd_phases

        self.complete()
        body = (self.root / TASK).read_text(encoding="utf-8").split("---", 2)[-1]
        self.assertEqual([], missing_tdd_phases(body))
        no_red = body.replace("| 1 | FAIL |", "| 0 | PASS |")
        self.assertIn("RED", missing_tdd_phases(no_red))
        no_review = body.replace("| review |", "| manual |").replace(
            "REFACTOR", "follow-up"
        )
        self.assertEqual(["REFACTOR"], missing_tdd_phases(no_review))

    def test_an_expected_red_recorded_as_not_required_still_counts(self) -> None:
        """Quality Standards R45: RED is an expected FAIL; Required is not its mark."""
        from task_generation9 import missing_tdd_phases

        self.complete()
        body = (self.root / TASK).read_text(encoding="utf-8").split("---", 2)[-1]
        rows = [line for line in body.splitlines() if "| FAIL |" in line]
        self.assertTrue(rows)
        optional = body
        for line in rows:
            cells = line.split(" | ")
            cells[-2] = "false"  # Required, then Resolves
            optional = optional.replace(line, " | ".join(cells))
        self.assertNotEqual(body, optional)
        self.assertEqual([], missing_tdd_phases(optional))
        # A PASS that resolves nothing is still no GREEN.
        unresolved = optional
        for line in optional.splitlines():
            if "| PASS |" in line and not line.rstrip().endswith("| none |"):
                cells = line.rstrip().rstrip("|").rstrip().split(" | ")
                unresolved = unresolved.replace(
                    line, " | ".join(cells[:-1] + ["none |"])
                )
        self.assertIn("GREEN", missing_tdd_phases(unresolved))


_FORM_SPEC = """---
title: "Sample"
version: "0.1.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-11-19"
layer: "specs"
artifact_id: "SPEC-0001"
---

# Sample
"""
_FORM_PLAN = """---
title: "Sample Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-11-19"
layer: "specs"
artifact_id: "SPEC-0001-PLAN-0001"
parent_ids: ["SPEC-0001"]
---

# Sample Plan

## Promotion Map

### Owner and Receipt

{table}
"""
# SPEC-0001 is an issued identifier whose package Stage 03 no longer holds.
_FORM_TABLES = {
    "8.0.0": "| Promotion ID | Target Owner | Acceptance | Evidence |\n"
    "| --- | --- | --- | --- |\n"
    "| PRM-0001-01 | Governance Architect | AC-0001-01 | EVD-0001 |",
    "9.0.0": "| Promotion ID | Origin | Target Owner | Target Document "
    "| Consumer Update | Verification | Receipt Task |\n"
    "| --- | --- | --- | --- | --- | --- | --- |\n"
    "| PRM-0001-01 | AC-0001-01 | Governance Architect | x | x | V-0001-01 "
    "| SPEC-0001-TSK-0001 |",
}


class ExecutionFormTests(unittest.TestCase):
    def test_a_package_reports_the_form_its_plan_is_written_in(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "workspace"
            copy_workspace(root)
            package = root / "docs/03.specs/0001-form-sample"
            package.mkdir(parents=True)
            (package / "spec.md").write_text(_FORM_SPEC, encoding="utf-8")
            for form, table in _FORM_TABLES.items():
                with self.subTest(form=form):
                    (package / "plan.md").write_text(
                        _FORM_PLAN.format(table=table), encoding="utf-8"
                    )
                    result = documents(
                        root,
                        "execution",
                        "--spec",
                        "docs/03.specs/0001-form-sample/spec.md",
                    )
                    self.assertIn(f"form={form}", result.stdout, result.stderr)


if __name__ == "__main__":
    unittest.main()
