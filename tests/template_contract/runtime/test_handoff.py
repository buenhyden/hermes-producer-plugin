"""Executable handoff boundaries in an isolated repository."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[3] / "scripts/harness/validate-handoff.py"
ROOT = SCRIPT.parents[2]
from tests.template_contract.support.current_registry import current_registry
from tests.template_contract.support import generation_nine_fixture

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


def legacy_registry() -> str:
    return current_registry(ROOT)


class HandoffTests(unittest.TestCase):
    def test_dispatch_without_current_request_and_brief_does_not_create_packet(
        self,
    ) -> None:
        result = self.run_cli("create", include_brief=False)
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertFalse(self.packet.exists())

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "fixture@example.test")
        self.git("config", "user.name", "Fixture")
        (self.root / "README.md").write_text("fixture\n", encoding="utf-8")
        registry = self.root / "docs/99.templates/registry.json"
        registry.parent.mkdir(parents=True)
        registry.write_text(legacy_registry(), encoding="utf-8")
        self.git("add", "README.md", "docs/99.templates/registry.json")
        self.git("commit", "-qm", "fixture")
        self.base = self.git("rev-parse", "HEAD").stdout.strip()
        self.task = "docs/03.specs/0001-fixture/01.tasks/tsk-0001-check.md"
        self.assignment_path = self.root / "assignment.json"
        self.request_path = self.root / "request.json"
        self.brief_path = self.root / "brief.json"
        self.request = {
            "request_ref": "fixture-request",
            "request_revision": "1",
            "request_digest": hashlib.sha256(b"synthetic request").hexdigest(),
            "state": "active",
        }
        self.request_path.write_text(json.dumps(self.request), encoding="utf-8")
        self.packet = self.root / ".workspace/repo-support/dispatch/handoff.json"
        self.assignment = {
            "goal": "Fix README",
            "non_goals": ["No remote writes"],
            "role": "platform-engineer",
            "writer": "worker-a",
            "read_paths": ["README.md"],
            "write_paths": ["README.md"],
            "changed_paths": ["README.md"],
            "success_criteria": "README is updated",
            "next_action": "Review the diff",
            "budget": {"remaining_iterations": 2, "retry_limit": 1},
            "approval": {
                "reference": "current human instruction A",
                "date": "2026-09-29",
                "action": "edit",
                "scope": ["README.md"],
            },
            "redaction": {"attested": True, "attestor": "worker-a"},
            "verification": [
                {
                    "command": "git diff --check",
                    "revision": "HEAD",
                    "exit_code": 0,
                    "attested_current": True,
                }
            ],
            "blockers": [],
            "not_run": [
                {
                    "check": "full suite",
                    "owner": "QA",
                    "resume_condition": "after implementation",
                }
            ],
            "partial_result": "README draft ready for review",
            "local_assignments": [{"writer": "worker-a", "paths": ["README.md"]}],
            "selected_facts": [],
        }
        (self.root / "README.md").write_text("changed\n", encoding="utf-8")
        role = self.root / ".agents/roles/platform-engineer.md"
        role.parent.mkdir(parents=True)
        role.write_text("# Platform Engineer\n", encoding="utf-8")
        authority = (
            self.root / "docs/00.workspace/04.quality/0001-approval-boundaries.md"
        )
        authority.parent.mkdir(parents=True)
        authority.write_text("# Fixture approval rules\n", encoding="utf-8")
        self.write_task()

    def test_output_swap_does_not_overwrite_existing_file(self) -> None:
        spec = importlib.util.spec_from_file_location("handoff_race", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        victim = self.root / "retained.txt"
        victim.write_text("retain this content\n")
        self.packet.parent.mkdir(parents=True)
        original_mkdir = Path.mkdir

        def swap(path, *args, **kwargs):
            result = original_mkdir(path, *args, **kwargs)
            if path == self.packet.parent and not self.packet.exists():
                self.packet.symlink_to(victim)
            return result

        previous = Path.cwd()
        try:
            os.chdir(self.root)
            with (
                patch.object(Path, "mkdir", swap),
                patch.object(
                    sys,
                    "argv",
                    [
                        str(SCRIPT),
                        "create",
                        "--task",
                        self.task,
                        "--assignment",
                        str(self.assignment_path),
                        "--brief",
                        str(self.brief_path),
                        "--request",
                        str(self.request_path),
                        "--output",
                        str(self.packet),
                    ],
                ),
            ):
                module.main()
        finally:
            os.chdir(previous)
        self.assertEqual("retain this content\n", victim.read_text())

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args], cwd=self.root, text=True, capture_output=True, check=True
        )

    def write_task(self, *, status: str = "in-progress") -> None:
        path = self.root / self.task
        path.parent.mkdir(parents=True, exist_ok=True)
        (path.parent.parent / "spec.md").write_text(
            '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0001"\nstatus: "approved"\n---\n'
            "## Scope\nAC-0001-01 mandatory.\n",
            encoding="utf-8",
        )
        (path.parent.parent / "plan.md").write_text(
            '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0001-PLAN-0001"\n'
            'parent_ids: ["SPEC-0001"]\nstatus: "approved"\n---\n'
            "## Work Breakdown\n### Work Units\n"
            "| Work Unit | Criteria | Work | Dependencies | Task | Verification |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| WU1 | AC-0001-01 | Check | none | Task 1 | handoff check |\n"
            "## Promotion\n| Durable contract | Current owner | Where |\n| --- | --- | --- |\n| none | none | none |\n",
            encoding="utf-8",
        )
        path.write_text(
            "---\n"
            'artifact_id: "SPEC-0001-TSK-0001"\n'
            'type: "sdlc/task"\n'
            'parent_ids: ["SPEC-0001-PLAN-0001"]\n'
            f'status: "{status}"\n'
            "---\n\n# Check\n\n## Work Log\n\nFix README.\n\n"
            "## Inputs and Authorization\n\n```json\n"
            + json.dumps({"handoff_assignment": self.assignment}, indent=2)
            + "\n```\n\n"
            f"| Baseline Git revision | `git rev-parse HEAD` | PASS | `{self.base}` |\n"
            "\n## Evidence\n"
            "| Evidence | Criteria | Work Unit | Check | Input | Result | Location | Required | Resolves |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| EVD-0001 | AC-0001-01 | WU1 | Handoff check | `git diff --check` | NOT_RUN | pending | true | none |\n"
            "\n## Criterion Acceptance\n"
            "| Criterion | Acceptance | Evidence | Decision | Current Owner |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| AC-0001-01 | pending | none | pending | Platform Engineer |\n"
            "\n## Review and Completion\nPending.\n",
            encoding="utf-8",
        )
        self.assignment_path.write_text(json.dumps(self.assignment), encoding="utf-8")
        self.write_brief()

    def write_brief(self) -> None:
        task = Path(self.task)
        paths = {
            self.task,
            str(task.parent.parent / "spec.md"),
            str(task.parent.parent / "plan.md"),
            "docs/99.templates/registry.json",
            "docs/00.workspace/04.quality/0001-approval-boundaries.md",
            f".agents/roles/{self.assignment['role']}.md",
        }
        scope = {
            name
            for name in self.assignment["read_paths"] + self.assignment["write_paths"]
            if isinstance(name, str)
            and (self.root / name).resolve().is_relative_to(self.root)
        }
        paths.update(scope)
        paths.update(self.assignment["selected_facts"])
        material = {
            name: hashlib.sha256((self.root / name).read_bytes()).hexdigest()
            for name in paths
            if (self.root / name).is_file()
        }
        brief = {
            **{key: value for key, value in self.request.items() if key != "state"},
            "contract_version": "1.0.0",
            "brief_id": "SPEC-0001-TSK-0001-BRIEF",
            "revision": 1,
            "workspace_id": str(self.root.resolve()),
            "baseline_id": self.git("rev-parse", "HEAD").stdout.strip(),
            "goal": self.assignment["goal"],
            "in_scope": sorted(scope),
            "out_of_scope": self.assignment["non_goals"],
            "constraints": [],
            "acceptance_criteria": [self.assignment["success_criteria"]],
            "known_facts": [],
            "assumptions": [],
            "unresolved_questions": [],
            "risk": "low",
            "authority_ref": self.assignment["approval"]["reference"],
            "allowed_mutations": self.assignment["write_paths"],
            "expected_checks": [
                item["command"] for item in self.assignment["verification"]
            ],
            "material_inputs": material,
            "state": "ready",
        }
        self.brief_path.write_text(json.dumps(brief), encoding="utf-8")

    def run_cli(
        self, command: str, *extra: str, include_brief: bool = True
    ) -> subprocess.CompletedProcess[str]:
        args = [sys.executable, str(SCRIPT), command]
        args += ["--task", self.task, "--assignment", str(self.assignment_path)]
        if command in {"create", "prepare-brief"}:
            args += ["--output", str(self.packet)]
        elif command == "accept":
            args += ["--packet", str(self.packet)]
        if include_brief:
            args += ["--request", str(self.request_path)]
            if command != "prepare-brief":
                args += ["--brief", str(self.brief_path)]
        return subprocess.run(
            [*args, *extra], cwd=self.root, text=True, capture_output=True, check=False
        )

    def test_create_accept_and_partial_result(self) -> None:
        created = self.run_cli("create")
        self.assertEqual(0, created.returncode, created.stderr)
        packet = json.loads(self.packet.read_text(encoding="utf-8"))
        self.assertEqual(
            "README draft ready for review", packet["assignment"]["partial_result"]
        )
        self.assertEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )
        self.assertNotEqual(0, self.run_cli("accept").returncode)

    def test_prepare_is_discovered_and_requires_review_before_dispatch(self) -> None:
        draft = self.run_cli("prepare-brief", "--risk", "low")
        self.assertEqual(0, draft.returncode, draft.stderr)
        record = json.loads(self.packet.read_text())
        self.assertEqual("discovered", record["state"])
        approval = record["authority_ref"]
        self.assertEqual(self.assignment["approval"]["reference"], approval)
        self.brief_path.write_text(json.dumps(record))
        self.packet = self.packet.with_name("ready-handoff.json")
        self.assertIn("brief is not ready", self.run_cli("create").stderr)
        record["state"] = "ready"
        self.brief_path.write_text(json.dumps(record))
        created = self.run_cli("create")
        self.assertEqual(0, created.returncode, created.stderr)

    def test_current_task_review_risk_is_a_floor_for_preparation_and_creation(
        self,
    ) -> None:
        task = self.root / self.task
        result = generation_nine_fixture.result("EVD-0001", self.base)
        decision = generation_nine_fixture.decision(
            acceptance="pending", intent="undecided"
        )
        document = generation_nine_fixture.task(result, decision, final=self.base)
        scope = (
            "| Review risk | high | Quality Standards |\n\n"
            "```json\n"
            + json.dumps({"handoff_assignment": self.assignment})
            + "\n```\n\n"
            f"| Baseline Git revision | `git rev-parse HEAD` | PASS | `{self.base}` |\n\n"
        )
        task.write_text(
            document.replace("SPEC-0097", "SPEC-0001")
            .replace("AC-0097", "AC-0001")
            .replace("## Execution Log", scope + "## Execution Log")
        )

        denied = self.run_cli("prepare-brief", "--risk", "low")
        self.assertEqual(2, denied.returncode, denied.stderr)
        self.assertIn("below the current Task review risk", denied.stderr)
        prepared = self.run_cli("prepare-brief", "--risk", "high")
        self.assertEqual(0, prepared.returncode, prepared.stderr)
        brief = json.loads(self.packet.read_text())
        brief["state"] = "ready"
        self.packet = self.packet.with_name("verified-handoff.json")
        self.brief_path.write_text(json.dumps({**brief, "risk": "medium"}))
        denied = self.run_cli("create")
        self.assertEqual(2, denied.returncode, denied.stderr)
        self.assertIn("below the current Task review risk", denied.stderr)
        self.brief_path.write_text(json.dumps(brief))
        created = self.run_cli("create")
        self.assertEqual(0, created.returncode, created.stderr)
        task.write_text(
            task.read_text().replace("Review risk | high", "Review risk | medium")
        )
        accepted = self.run_cli(
            "accept", "--confirm-authorization", "current human instruction A"
        )
        self.assertEqual(2, accepted.returncode, accepted.stderr)
        self.assertIn("material inputs are stale", accepted.stderr)

    def test_request_revision_digest_and_withdrawal_invalidate_existing_packet(
        self,
    ) -> None:
        created = self.run_cli("create")
        self.assertEqual(0, created.returncode, created.stderr)
        for change, diagnostic in (
            (
                {"request_ref": "fixture-new-turn-same-text"},
                "request identity is stale",
            ),
            ({"request_revision": "2"}, "request identity is stale"),
            ({"request_digest": "b" * 64}, "request identity is stale"),
            ({"state": "withdrawn"}, "current request is withdrawn"),
        ):
            with self.subTest(change=change):
                self.request_path.write_text(json.dumps({**self.request, **change}))
                result = self.run_cli(
                    "accept", "--confirm-authorization", "current human instruction A"
                )
                self.assertEqual(2, result.returncode, result.stderr)
                self.assertIn(diagnostic, result.stderr)

    def test_check_result_cannot_be_used_as_the_approval_reference(self) -> None:
        self.assignment["approval"]["reference"] = "QA PASS"
        self.write_task()
        result = self.run_cli(
            "check-brief",
            "--action",
            "edit",
            "--write-path",
            "README.md",
            "--confirm-authorization",
            "QA PASS",
        )
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertIn("approval reference cannot be a check result", result.stderr)

    def test_write_preflight_checks_action_paths_questions_and_write_only_inputs(
        self,
    ) -> None:
        (self.root / "guide.md").write_text("reading input")
        self.assignment["read_paths"] = ["guide.md"]
        self.write_task()
        authority = ("--confirm-authorization", "current human instruction A")
        current = ("--action", "edit", "--write-path", "README.md")
        accepted = self.run_cli("check-brief", *authority, *current)
        self.assertEqual(0, accepted.returncode, accepted.stderr)
        for action, path in (("delete", "README.md"), ("edit", "guide.md")):
            refused = self.run_cli(
                "check-brief", *authority, "--action", action, "--write-path", path
            )
            self.assertIn("exceeds the current brief", refused.stderr)
        original = json.loads(self.brief_path.read_text())
        self.brief_path.write_text(
            json.dumps(
                {**original, "unresolved_questions": [{"question": "Which change?"}]}
            )
        )
        self.assertIn(
            "unresolved questions",
            self.run_cli("check-brief", *authority, *current).stderr,
        )
        self.brief_path.write_text(json.dumps(original))
        (self.root / "README.md").write_text("different write-only bytes")
        self.assertIn(
            "material inputs are stale",
            self.run_cli("check-brief", *authority, *current).stderr,
        )

    def test_handoff_without_attempt_budget_is_usable(self) -> None:
        """An active assignment does not need an arbitrary attempt allowance."""
        del self.assignment["budget"]
        self.write_task()
        created = self.run_cli("create")
        self.assertEqual(0, created.returncode, created.stderr)
        self.assertEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )

    def test_legacy_exhausted_attempt_count_does_not_block_handoff(self) -> None:
        """Old attempt bookkeeping cannot overrule current task authority."""
        self.assignment["budget"] = {"remaining_iterations": 0, "retry_limit": 0}
        self.write_task()
        created = self.run_cli("create")
        self.assertEqual(0, created.returncode, created.stderr)
        self.assertEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )

    def test_blocked_parent_summary_allows_other_running_task_but_completed_mismatch_fails(
        self,
    ) -> None:
        task1 = self.root / self.task
        task2 = task1.with_name("tsk-0002-blocked.md")
        task2.write_text(
            task1.read_text()
            .replace("SPEC-0001-TSK-0001", "SPEC-0001-TSK-0002")
            .replace('status: "in-progress"', 'status: "blocked"', 1),
            encoding="utf-8",
        )
        parents = [task1.parent.parent / name for name in ("spec.md", "plan.md")]
        for parent in parents:
            parent.write_text(
                parent.read_text().replace('status: "in-progress"', 'status: "blocked"')
            )
        self.assertEqual(0, self.run_cli("create").returncode)
        for parent in parents:
            parent.write_text(
                parent.read_text().replace('status: "blocked"', 'status: "completed"')
            )
        self.assertNotEqual(0, self.run_cli("create").returncode)

    def test_stale_path_and_task_are_rejected(self) -> None:
        self.assertEqual(0, self.run_cli("create").returncode)
        (self.root / "README.md").write_text("later edit\n", encoding="utf-8")
        self.assertNotEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )
        (self.root / "README.md").write_text("changed\n", encoding="utf-8")
        self.write_task(status="completed")
        self.assertNotEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )

    def test_packet_pins_parents_registry_and_read_only_inputs(self) -> None:
        draft = self.root / "guide.md"
        draft.write_text('---\nstatus: "draft"\n---\nDraft guide.\n', encoding="utf-8")
        self.assignment["read_paths"].append(draft.name)
        self.write_task()
        self.assertEqual(0, self.run_cli("create").returncode)
        attest = ("--confirm-authorization", "current human instruction A")
        self.assertEqual(0, self.run_cli("accept", *attest).returncode)

        package = (self.root / self.task).parent.parent
        registry = self.root / "docs/99.templates/registry.json"
        for path in (package / "spec.md", package / "plan.md", registry, draft):
            with self.subTest(input=path.name):
                original = path.read_text(encoding="utf-8")
                path.write_text(original + "\n", encoding="utf-8")
                stale = self.run_cli("accept", *attest)
                self.assertEqual(2, stale.returncode, stale.stderr)
                self.assertIn("stale", stale.stderr)
                path.write_text(original, encoding="utf-8")

        (self.root / "unrelated.md").write_text("other work\n", encoding="utf-8")
        self.assertEqual(0, self.run_cli("accept", *attest).returncode)
        draft.write_text("Revised supplemental guidance.\n", encoding="utf-8")
        self.assignment["approval"]["reference"] = "current human instruction B"
        self.write_task()
        self.packet = self.packet.with_name("reissued.json")
        self.assertEqual(0, self.run_cli("create").returncode)
        self.assertEqual(2, self.run_cli("accept", *attest).returncode)
        self.assertEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction B"
            ).returncode,
        )

    def test_draft_or_rereview_parent_cannot_authorize_handoff(self) -> None:
        package = (self.root / self.task).parent.parent
        for name, status in (("spec.md", "draft"), ("plan.md", "in-review")):
            with self.subTest(parent=name, status=status):
                path = package / name
                approved = path.read_text()
                path.write_text(
                    approved.replace('status: "approved"', f'status: "{status}"')
                )
                result = self.run_cli("create")
                self.assertEqual(2, result.returncode, result.stderr)
                self.assertIn(
                    f"{name} lacks executable parent authority", result.stderr
                )
                self.assertFalse(self.packet.exists())
                path.write_text(approved)

    def test_multi_item_handoff_requires_the_selected_item_to_be_running(self) -> None:
        for selection, expected in ((None, 2), ("ITEM-0002", 2), ("ITEM-0001", 0)):
            with self.subTest(selection=selection):
                if selection is not None:
                    self.assignment["approval"]["item_id"] = selection
                self.write_task()
                task = self.root / self.task
                plan = task.parent.parent / "plan.md"
                plan.write_text(
                    plan.read_text().replace(
                        "\n## Promotion",
                        "\n| WU2 | AC-0001-02 | Check fixture | none | Task 1 | handoff check |\n## Promotion",
                    )
                )
                task.write_text(
                    task.read_text()
                    .replace('status: "in-progress"\n', "")
                    .replace(
                        "\nFix README.\n",
                        "\n### Execution Items\n\n"
                        "| Item | Work Unit | Owner | Status | Blocker |\n"
                        "| --- | --- | --- | --- | --- |\n"
                        "| ITEM-0001 | WU1 | Platform Engineer | in-progress | none |\n"
                        "| ITEM-0002 | WU2 | Platform Engineer | blocked | Wait for validation |\n",
                    )
                )
                self.write_brief()
                self.packet = self.packet.with_name(f"handoff-{selection}.json")
                result = self.run_cli("create")
                self.assertEqual(expected, result.returncode, result.stderr)
                if expected == 0:
                    accepted = self.run_cli(
                        "accept",
                        "--confirm-authorization",
                        "current human instruction A",
                    )
                    self.assertEqual(0, accepted.returncode, accepted.stderr)
                elif selection:
                    self.assertIn("in-progress item", result.stderr)

    def test_dispatch_draft_is_non_resumable(self) -> None:
        script = SCRIPT.with_name("dispatch-subagent.sh")
        result = subprocess.run(
            ["bash", str(script), "docs", "fixture", "--dry-run"],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("non-resumable", result.stdout)

    def test_dispatch_actual_route_uses_validator(self) -> None:
        script = SCRIPT.with_name("dispatch-subagent.sh")
        result = subprocess.run(
            [
                "bash",
                str(script),
                "docs",
                "fixture",
                "--task",
                self.task,
                "--assignment",
                str(self.assignment_path),
                "--brief",
                str(self.brief_path),
                "--request",
                str(self.request_path),
            ],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        packets = list(
            (self.root / ".workspace/repo-support/dispatch").rglob("handoff.json")
        )
        self.assertEqual(1, len(packets))
        self.assertEqual(
            "SPEC-0001-TSK-0001", json.loads(packets[0].read_text())["task_id"]
        )

    def test_fact_chronology_and_erasure_block_handoff(self) -> None:
        fact_path = self.root / ".agents/knowledge/project-map.md"
        fact_path.parent.mkdir(parents=True)
        fact = {
            "fact": "A reviewed orientation claim",
            "owner": "Governance Architect",
            "scope": "fixture",
            "source": "README.md",
            "source_sha256": hashlib.sha256(
                (self.root / "README.md").read_bytes()
            ).hexdigest(),
            "observed_at": "2026-09-30",
            "verified_at": "2026-09-29",
            "expires_at": "2099-01-01",
            "invalidated_by": "source change",
            "review_status": "reviewed",
            "invalidation_status": "clear",
            "erased": False,
            "sensitivity": "public",
            "current_consumer": "README.md",
            "correction_route": "owner review",
            "erasure_route": "owner removal",
        }
        self.assignment["selected_facts"] = [".agents/knowledge/project-map.md"]
        fact_path.write_text(
            "## Entries\n\n```json\n" + json.dumps({"current_fact": fact}) + "\n```\n",
            encoding="utf-8",
        )
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())
        fact["observed_at"] = "2026-09-28"
        fact["erased"] = True
        fact_path.write_text(
            "## Entries\n\n```json\n" + json.dumps({"current_fact": fact}) + "\n```\n",
            encoding="utf-8",
        )
        self.assertNotEqual(0, self.run_cli("create").returncode)
        fact["erased"] = False
        fact_path.write_text(
            "## Entries\n\n```json\n" + json.dumps({"current_fact": fact}) + "\n```\n",
            encoding="utf-8",
        )
        self.write_brief()
        self.assertEqual(0, self.run_cli("create").returncode)
        (self.root / "README.md").write_text("source changed\n", encoding="utf-8")
        self.assertNotEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )

    def test_head_verification_needs_fresh_sender_attestation(self) -> None:
        self.assignment["verification"][0]["attested_current"] = False
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())

    def test_changed_path_omission_is_rejected(self) -> None:
        self.assignment["changed_paths"] = []
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())

    def test_noncanonical_role_is_rejected(self) -> None:
        self.assignment["role"] = "invented-role"
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())

    def test_unknown_assignment_content_and_stale_approval_are_rejected(self) -> None:
        self.assignment["approval"]["private_context"] = "untrusted text"
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())
        del self.assignment["approval"]["private_context"]
        self.write_task()
        self.assertEqual(0, self.run_cli("create").returncode)
        self.assignment["approval"]["reference"] = "new instruction B"
        self.write_task()
        self.assertNotEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )

    def test_new_head_and_unsafe_path_are_rejected(self) -> None:
        self.assertEqual(0, self.run_cli("create").returncode)
        self.git("add", "README.md")
        self.git("commit", "-qm", "new head")
        self.assertNotEqual(
            0,
            self.run_cli(
                "accept", "--confirm-authorization", "current human instruction A"
            ).returncode,
        )
        self.packet.unlink()
        self.assignment["read_paths"] = ["../outside"]
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())

    def test_missing_attestation_or_conflicting_writer_rejected_without_packet(
        self,
    ) -> None:
        self.assignment["redaction"]["attested"] = False
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())
        self.assignment["redaction"]["attested"] = True
        self.assignment["local_assignments"].append(
            {"writer": "worker-b", "paths": ["README.md"]}
        )
        self.write_task()
        self.assertNotEqual(0, self.run_cli("create").returncode)
        self.assertFalse(self.packet.exists())

    def test_unhashable_path_input_fails_closed_without_traceback(self) -> None:
        self.assignment["read_paths"] = [{}]
        self.write_task()
        result = self.run_cli("create")
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.packet.exists())

    def test_local_writer_alias_conflicts_with_the_same_file(self) -> None:
        self.assignment["local_assignments"].append(
            {"writer": "worker-b", "paths": ["README.md/"]}
        )
        self.write_task()
        result = self.run_cli("create")
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertFalse(self.packet.exists())

    def test_local_writer_symlink_alias_conflicts_with_the_same_file(self) -> None:
        (self.root / "readme-alias.md").symlink_to("README.md")
        self.assignment["local_assignments"].append(
            {"writer": "worker-b", "paths": ["readme-alias.md"]}
        )
        self.write_task()
        result = self.run_cli("create")
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertFalse(self.packet.exists())

    def test_future_approval_date_cannot_create_a_packet(self) -> None:
        self.assignment["approval"]["date"] = "2099-01-01"
        self.write_task()
        result = self.run_cli("create")
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertFalse(self.packet.exists())


if __name__ == "__main__":
    unittest.main()
