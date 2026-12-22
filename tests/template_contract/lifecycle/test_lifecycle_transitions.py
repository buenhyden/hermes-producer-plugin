"""A status may only move along an edge its own profile declares.

`registry_validation.py` already confirms that a profile's `transitions`
graph is well formed. Nothing compared a document's status against the status
it declared before the change, so SPEC-0109 moved six documents from `draft`
to `completed` in one commit -- an edge neither `sdlc:spec` nor `sdlc:task`
declares -- and every check passed. These tests hold that comparison open.

The negative cases are the seeds `transition_support` also feeds to the
diagnostic emission suite, so the contracts asserted here and the codes proven
to still fire there cannot drift apart. What is added here is the other half:
the movements and the changes that must keep passing, because a check that
rejects everything closes the gap no better than one that rejects nothing.
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from dataclasses import replace
from datetime import date
from pathlib import Path

from scripts.lib.document_lifecycle import (
    LifecycleDocument,
    validate_lifecycle_snapshot,
)
from scripts.lib.lifecycle_transitions import (
    _evaluate_movement,
    changed_transition_diagnostics,
    has_comparable_history,
)
from scripts.lib.registry_parsing import _parse_registry_text
from scripts.lib.semver_rules import increment_document_patch
from tests.template_contract.support.transition_support import (
    SPEC_PROFILE,
    TASK_PROFILE,
    archive_destination,
    fixture,
    movable_spec,
    profile,
    relocate,
    replace_status,
    replace_type,
    reported_codes,
    restore,
    seed_undeclared_movement,
    seed_unresolvable_path,
    undeclared_statuses,
)
from tests.template_contract.support.workspace_support import (
    validation_profile_members,
)
from tests.template_contract.support.derived_workspace import (
    is_derived,
    needs_template_document,
)  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

# A Skill declares its status inside the native `metadata` string map.
SKILL_STATUS_LINE = re.compile(r'^  status: "([^"]+)"$', re.MULTILINE)


class RetiredAdmissionTests(unittest.TestCase):
    def registry(self):
        data = json.loads(
            (
                _Path(__file__).resolve().parents[3] / "docs/99.templates/registry.json"
            ).read_text()
        )
        registry, errors = _parse_registry_text(
            json.dumps(data), source_path="docs/99.templates/registry.json"
        )
        self.assertIsNotNone(registry, errors)
        return registry

    def test_schema_three_cutover_no_longer_admits_draft_to_active(self):
        registry = self.registry()
        selected = profile(registry, "governance:readme-repository-surface")
        historical = subprocess.CompletedProcess(
            [], 0, stdout='{"schema_version":"3.0.0"}'
        )
        with patch(
            "scripts.lib.lifecycle_transitions._run_git", return_value=historical
        ):
            finding = _evaluate_movement(
                registry,
                Path("/tmp"),
                selected,
                ".workspace/README.md",
                "draft",
                "active",
            )
        self.assertIsNotNone(finding)

    def test_completed_profile_migration_cannot_replay_as_current_type_change(self):
        from tests.template_contract.support.profile_migration_support import (
            retained_migration_row,
        )

        try:
            source_revision = retained_migration_row()["source_revision"]
        except RuntimeError as error:
            if not is_derived():
                raise
            self.skipTest(f"template history not held here: {error}")
        path = ".github/repository-surface.md"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ("docs/99.templates/registry.json", path):
                source = subprocess.check_output(
                    ["git", "show", f"{source_revision}:{relative}"],
                    cwd=_Path(__file__).resolve().parents[3],
                )
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "before completed profile migration",
                ],
                cwd=root,
                check=True,
            )
            repository = _Path(__file__).resolve().parents[3]
            (root / "docs/99.templates/registry.json").write_bytes(
                (repository / "docs/99.templates/registry.json").read_bytes()
            )
            (root / path).write_bytes((repository / path).read_bytes())
            findings = changed_transition_diagnostics(self.registry(), root)
        self.assertTrue(
            any(
                item.path == path and item.code == "LIFECYCLE_TRANSITION_UNRESOLVED"
                for item in findings
            ),
            findings,
        )


class TransitionCheckTests(unittest.TestCase):
    """Run every case against a fixture repository that owns a real `HEAD`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.root, cls.registry = fixture()

    def setUp(self) -> None:
        self._created: list[Path] = []

    def tearDown(self) -> None:
        restore(self.root, self._created)

    def codes(self) -> list[str]:
        return [
            item.code
            for item in changed_transition_diagnostics(self.registry, self.root)
        ]

    @needs_template_document(
        "docs/05.operations/02.policies/0003-self-hosted-pr-runner.md"
    )
    def test_unchanged_incoming_active_document_is_not_a_new_status(self) -> None:
        """A pending merge preserves the incoming parent's existing lifecycle."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = _Path(__file__).resolve().parents[3]
            registry_path = Path("docs/99.templates/registry.json")
            document = Path(
                "docs/05.operations/02.policies/0003-self-hosted-pr-runner.md"
            )
            registry, errors = _parse_registry_text(
                (source / registry_path).read_text(encoding="utf-8"),
                source_path=registry_path.as_posix(),
            )
            self.assertIsNotNone(registry, errors)
            self.git(root, "init", "-q", "-b", "main")
            target = root / registry_path
            target.parent.mkdir(parents=True)
            target.write_bytes((source / registry_path).read_bytes())
            self.git(root, "add", registry_path.as_posix())
            self.git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "baseline",
            )
            self.git(root, "branch", "incoming")
            self.git(root, "checkout", "-q", "incoming")
            target = root / document
            target.parent.mkdir(parents=True)
            target.write_bytes((source / document).read_bytes())
            self.git(root, "add", document.as_posix())
            self.git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "incoming policy",
            )
            self.git(root, "checkout", "-q", "main")
            self.git(root, "merge", "--no-commit", "--no-ff", "incoming")
            self.assertEqual([], changed_transition_diagnostics(registry, root))
            target.write_bytes(target.read_bytes() + b"\nChanged after merge.\n")
            self.assertTrue(changed_transition_diagnostics(registry, root))

    @staticmethod
    def git(root: Path, *args: str) -> bytes:
        return subprocess.run(
            ["git", *args], cwd=root, check=True, capture_output=True
        ).stdout

    def test_retired_generation_two_alias_does_not_admit_transition(self) -> None:
        selected = profile(self.registry, SPEC_PROFILE)
        historical = subprocess.CompletedProcess(
            [], 0, stdout='{"schema_version":"2.0.0"}'
        )
        with patch(
            "scripts.lib.lifecycle_transitions._run_git", return_value=historical
        ):
            finding = _evaluate_movement(
                self.registry,
                self.root,
                selected,
                "docs/03.specs/0001-seeded/spec.md",
                "review",
                "approved",
            )
        self.assertIsNotNone(finding)

    def _item_fixture_root(self, source: Path) -> Path:
        self._item_fixture_directory = tempfile.TemporaryDirectory()
        root = Path(self._item_fixture_directory.name) / "workspace"
        shutil.copytree(source, root, symlinks=True)
        return root

    def _item_fixture_cleanup(self) -> None:
        self._item_fixture_directory.cleanup()

    def test_completed_package_requires_completed_plan_and_finished_tasks(self) -> None:
        package = "docs/03.specs/0001-seeded-completed"

        def member(name: str, profile_id: str, status: str) -> LifecycleDocument:
            return LifecycleDocument(
                path=f"{package}/{name}",
                profile_id=profile_id,
                status=status,
                owner="QA Inspector",
                last_updated=date(2026, 9, 28),
                related_paths=(),
                h2_sections=(),
            )

        spec = member("spec.md", SPEC_PROFILE, "completed")
        plan = member("plan.md", "sdlc:plan", "completed")
        task = member("01.tasks/tsk-0001-seeded.md", TASK_PROFILE, "completed")

        def codes_for(*members: LifecycleDocument) -> set[str]:
            return {
                item.code
                for item in validate_lifecycle_snapshot(
                    self.registry, members, as_of=date(2026, 9, 28)
                )
            }

        self.assertNotIn("LIFECYCLE_PACKAGE_INCOHERENT", codes_for(spec, plan, task))
        self.assertIn("LIFECYCLE_PACKAGE_INCOHERENT", codes_for(spec, task))
        self.assertIn(
            "LIFECYCLE_PACKAGE_INCOHERENT",
            codes_for(spec, plan, replace(task, status="in-progress")),
        )

    def test_slug_rename_does_not_hide_an_issued_task_deletion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "workspace"
            subprocess.run(
                ["git", "clone", "-q", "--no-hardlinks", str(self.root), str(root)],
                check=True,
            )
            old = root / "docs/03.specs/0001-seeded-completed"
            first = old / "01.tasks/tsk-0001-seeded.md"
            second = old / "01.tasks/tsk-0002-seeded.md"
            second.write_text(
                first.read_text(encoding="utf-8").replace(
                    "SPEC-0001-TSK-0001", "SPEC-0001-TSK-0002"
                ),
                encoding="utf-8",
            )
            for arguments in (
                ("add", "--", str(second.relative_to(root))),
                (
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.com",
                    "commit",
                    "-q",
                    "-m",
                    "fixture: issue second task",
                ),
            ):
                subprocess.run(
                    ["git", "-c", "core.hooksPath=/dev/null", *arguments],
                    cwd=root,
                    check=True,
                )
            new = old.with_name("0001-renamed-completed")
            old.rename(new)

            def member(name: str, profile_id: str, identity: str) -> LifecycleDocument:
                return LifecycleDocument(
                    path=f"docs/03.specs/{new.name}/{name}",
                    profile_id=profile_id,
                    status="completed",
                    owner="QA Inspector",
                    last_updated=date(2026, 9, 28),
                    related_paths=(),
                    h2_sections=(),
                    stable_identity=identity,
                )

            spec = member("spec.md", SPEC_PROFILE, "SPEC-0001")
            plan = member("plan.md", "sdlc:plan", "SPEC-0001-PLAN-0001")
            task1 = member(
                "01.tasks/tsk-0001-seeded.md", TASK_PROFILE, "SPEC-0001-TSK-0001"
            )
            task2 = member(
                "01.tasks/tsk-0002-seeded.md", TASK_PROFILE, "SPEC-0001-TSK-0002"
            )

            def codes_for(*documents: LifecycleDocument) -> set[str]:
                return {
                    item.code
                    for item in validate_lifecycle_snapshot(
                        self.registry, documents, as_of=date(2026, 9, 28), root=root
                    )
                }

            self.assertNotIn(
                "LIFECYCLE_ISSUED_TASK_MISSING", codes_for(spec, plan, task1, task2)
            )
            (new / "01.tasks/tsk-0002-seeded.md").unlink()
            self.assertIn("LIFECYCLE_ISSUED_TASK_MISSING", codes_for(spec, plan, task1))

    # Contract 1: a movement follows a declared edge ----------------------

    def test_an_undeclared_movement_is_rejected(self) -> None:
        """AC-0113-001. The shortcut SPEC-0109 took must now fail."""

        self.assertIn(
            "LIFECYCLE_TRANSITION_UNDECLARED",
            reported_codes(seed_undeclared_movement)(),
        )

    def test_a_declared_movement_passes(self) -> None:
        """AC-0113-002. Rejecting everything closes the gap no better."""

        path, status = movable_spec(self.registry, self.root)
        review_status = "in-review"
        self.assertIn(
            review_status, profile(self.registry, SPEC_PROFILE).transitions[status]
        )
        path.write_text(
            replace_status(path.read_text(encoding="utf-8"), review_status),
            encoding="utf-8",
        )
        self.assertEqual([], self.codes())

    def test_an_unchanged_status_is_not_a_movement(self) -> None:
        """Editing a document's body is not a lifecycle event; it is a revision,
        so it raises `version` (Versioning; Documentation Protocol section 4)."""

        path, _ = movable_spec(self.registry, self.root)
        original = path.read_text(encoding="utf-8")
        edited = original + "\nSeeded body line.\n"
        path.write_text(edited, encoding="utf-8")
        self.assertIn("LIFECYCLE_TRANSITION_UNRESOLVED", self.codes())
        major = re.search(r'^version: "(\d+)\.', edited, re.M).group(1)
        path.write_text(
            re.sub(
                r'^version: "[^"]+"',
                f'version: "{int(major) + 1}.0.0"',
                edited,
                1,
                re.M,
            ),
            encoding="utf-8",
        )
        self.assertEqual([], self.codes())

    # Contract 2: a new document starts where no edge points ---------------

    # Contract 4: what cannot be checked is reported, never passed ---------

    def test_an_unresolvable_governed_path_is_reported(self) -> None:
        """AC-0113-004. Silence on an unreadable document is the hole itself."""

        self.assertIn(
            "LIFECYCLE_TRANSITION_UNRESOLVED",
            reported_codes(seed_unresolvable_path)(),
        )

    def test_an_ungoverned_change_is_not_reported(self) -> None:
        """The scope boundary. A script is not a governed document."""

        seeded = self.root / "scripts" / "seeded-note.txt"
        self._created.append(seeded)
        seeded.write_text("not a governed document\n", encoding="utf-8")
        self.assertEqual([], self.codes())

    # SPEC-0114: a relocation keeps the lifecycle of its previous path ------

    def _on_each_route(self, case) -> None:
        """Run `case` for each way an author can move a file.

        `mv` and `git mv` perform the same relocation and Git reports them
        differently, so each case must hold on both. The fixture is restored
        between routes so the second is never judged against the first.
        """

        for staged in (False, True):
            with self.subTest(staged=staged):
                try:
                    case(staged)
                finally:
                    restore(self.root, self._created)
                    self._created.clear()

    def test_rename_uses_head_registry_and_rejects_unproven_history(self) -> None:
        registry_path = "docs/99.templates/registry.json"
        current_text = (self.root / registry_path).read_text(encoding="utf-8")
        readme_text = (self.root / ".agents/evaluations/README.md").read_text(
            encoding="utf-8"
        )
        for historical in ("registered", "ungoverned", "corrupt", "missing"):
            with (
                self.subTest(historical=historical),
                tempfile.TemporaryDirectory() as tmp,
            ):
                root = Path(tmp)
                old_path = (
                    "notes/README.md"
                    if historical == "ungoverned"
                    else "evals/README.md"
                )
                old_readme = root / old_path
                old_readme.parent.mkdir(parents=True)
                old_readme.write_text(readme_text, encoding="utf-8")
                old_registry = root / registry_path
                if historical != "missing":
                    old_registry.parent.mkdir(parents=True)
                    if historical == "corrupt":
                        old_registry.write_text("{", encoding="utf-8")
                    else:
                        data = json.loads(current_text)
                        if historical == "registered":
                            selected = next(
                                item
                                for item in data["profiles"]
                                if item["id"] == "governance:readme-repository-surface"
                            )
                            selected["targets"] = [
                                old_path
                                if target == ".agents/evaluations/README.md"
                                else target
                                for target in selected["targets"]
                            ]
                        old_registry.write_text(json.dumps(data), encoding="utf-8")
                subprocess.run(["git", "init", "-q"], cwd=root, check=True)
                subprocess.run(
                    ["git", "config", "user.email", "test@example.invalid"],
                    cwd=root,
                    check=True,
                )
                subprocess.run(
                    ["git", "config", "user.name", "Test"], cwd=root, check=True
                )
                subprocess.run(["git", "add", "."], cwd=root, check=True)
                subprocess.run(
                    [
                        "git",
                        "-c",
                        "core.hooksPath=/dev/null",
                        "commit",
                        "-qm",
                        "fixture",
                    ],
                    cwd=root,
                    check=True,
                )
                old_registry.parent.mkdir(parents=True, exist_ok=True)
                old_registry.write_text(current_text, encoding="utf-8")
                destination = root / ".agents/evaluations/README.md"
                destination.parent.mkdir(parents=True)
                subprocess.run(
                    ["git", "mv", old_path, str(destination.relative_to(root))],
                    cwd=root,
                    check=True,
                )
                codes = [
                    item.code
                    for item in changed_transition_diagnostics(self.registry, root)
                ]
                # common/readme has only active as its authorized initial state;
                # a formerly ungoverned import starts there without inherited history.
                expected = (
                    []
                    if historical in {"registered", "ungoverned"}
                    else ["LIFECYCLE_TRANSITION_UNRESOLVED"]
                )
                self.assertEqual(expected, codes)

    def _relocate_movable_spec(self, staged: bool) -> Path:
        path, _ = movable_spec(self.registry, self.root)
        destination = (
            archive_destination(self.registry, self.root, path.parent) / path.name
        )
        relocate(self.root, path, destination, self._created, staged=staged)
        return destination

    def test_a_relocation_across_profiles_is_reported(self) -> None:
        """AC-0114-005.

        A Spec rewritten as a Task keeps a status that is also the Task
        graph's initial status, so reading it as a new document passes it in
        silence. Two graphs cannot be compared, so the move is reported.
        """

        def case(staged: bool) -> None:
            path, _ = movable_spec(self.registry, self.root)
            destination = path.parent / "01.tasks" / "tsk-0096-seeded.md"
            relocate(self.root, path, destination, self._created, staged=staged)
            destination.write_text(
                replace_type(
                    destination.read_text(encoding="utf-8"), self.registry, TASK_PROFILE
                ),
                encoding="utf-8",
            )
            self.assertEqual(["LIFECYCLE_TRANSITION_UNRESOLVED"], self.codes())

        self._on_each_route(case)

    # SPEC-0114: a status is read the way its own profile declares it ------

    def test_an_edit_to_a_native_format_path_is_not_a_movement(self) -> None:
        """AC-0114-009.

        A provider projection or interface contract carries no Frontmatter by
        contract, and its profile forbids governed keys in the file. Parsing
        it as flat Frontmatter reported every edit to it as unchecked, which
        blocked the commit of any change to a provider surface.
        """

        exercised = []
        for selected in self.registry.profiles:
            if selected.frontmatter_mode != "absent":
                continue
            paths = sorted(
                path for target in selected.targets for path in self.root.glob(target)
            )
            if not paths:
                continue
            exercised.append(selected.id)
            with self.subTest(profile=selected.id):
                try:
                    paths[0].write_text(
                        paths[0].read_text(encoding="utf-8") + "\n# seeded\n",
                        encoding="utf-8",
                    )
                    self.assertEqual([], self.codes())
                finally:
                    restore(self.root, self._created)
        self.assertTrue(exercised, "the fixture carries no native-format path")

    def test_a_skill_status_is_read_from_its_native_envelope(self) -> None:
        """AC-0114-010. The envelope moves the status; it does not hide it."""

        selected = next(
            item
            for item in self.registry.profiles
            if item.frontmatter_mode == "agent-skill"
        )
        path = min(
            path for target in selected.targets for path in self.root.glob(target)
        )
        text = path.read_text(encoding="utf-8")
        match = SKILL_STATUS_LINE.search(text)
        if match is None:
            self.fail("the Skill carries no native metadata.status")
        status = match.group(1)

        with self.subTest(change="body"):
            try:
                edited = text + "\nSeeded body line.\n"
                path.write_text(edited, encoding="utf-8")
                self.assertEqual(["LIFECYCLE_TRANSITION_UNRESOLVED"], self.codes())
                revised = re.sub(
                    r'^  version: "([^"]+)"$',
                    lambda match: f'  version: "{increment_document_patch(match[1])}"',
                    edited,
                    count=1,
                    flags=re.MULTILINE,
                )
                path.write_text(revised, encoding="utf-8")
                self.assertEqual([], self.codes())
            finally:
                restore(self.root, self._created)

        with self.subTest(change="undeclared edge"):
            jumped = undeclared_statuses(self.registry, selected.id, status)[0]
            path.write_text(
                SKILL_STATUS_LINE.sub(f'  status: "{jumped}"', text, count=1),
                encoding="utf-8",
            )
            self.assertEqual(["LIFECYCLE_TRANSITION_UNDECLARED"], self.codes())

    # The route the check runs on ------------------------------------------

    def test_a_tree_with_no_history_is_not_applicable(self) -> None:
        """A first commit has no previous status to move away from.

        Failing there would block the first commit of every derived project
        while enforcing nothing, so absent history is separated from a Git
        query that genuinely failed.
        """

        self.assertTrue(has_comparable_history(self.root))
        with tempfile.TemporaryDirectory() as directory:
            self.assertFalse(has_comparable_history(Path(directory)))

    def test_the_commit_gate_runs_the_member(self) -> None:
        """AC-0113-005.

        The local check compares the working tree against `HEAD`.
        The `fast` profile must include it to see staged movements before
        the commit hook finishes. Hosted edition replay reads committed input
        and is exercised separately.
        """

        for name in ("fast", "task", "full"):
            with self.subTest(profile=name):
                self.assertIn("lifecycle-transitions", validation_profile_members(name))


if __name__ == "__main__":
    unittest.main()
