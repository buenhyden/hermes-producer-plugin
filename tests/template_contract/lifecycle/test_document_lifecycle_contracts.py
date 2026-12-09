#!/usr/bin/env python3
"""Verify the lifecycle runtime surface and the declared lifecycle itself."""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3]))

import re
import subprocess
import tempfile
import unittest

from tests.template_contract.support.lifecycle_support import *  # noqa: F401,F403
from tests.template_contract.support.current_registry import current_registry


def _seed_current_registry(root: _Path) -> None:
    """Give a synthetic legacy package its real retained Registry contract."""

    source = current_registry(ROOT).encode("utf-8")
    target = root / "docs/99.templates/registry.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source)


class LifecycleRuntimeSurfaceTests(LifecycleContractTestsBase):
    def test_root_readme_responsibilities_use_current_spec_and_archive_terms(
        self,
    ) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")

        def responsibility_cell(path: str) -> str:
            prefix = f"| `{path}` |"
            rows = tuple(
                line for line in readme.splitlines() if line.startswith(prefix)
            )
            self.assertEqual(1, len(rows), f"README responsibility row: {path}")
            return rows[0].removeprefix(prefix).removesuffix("|").strip()

        spec_responsibility = responsibility_cell("docs/03.specs/")
        spec_semantics = re.compile(
            r"(?<![0-9A-Za-z가-힣_])Spec[ \t]+Package와[ \t]+그[ \t]+안의"
            r"[ \t]+Spec,[ \t]+Plan,[ \t]+Task(?![0-9A-Za-z가-힣_])"
        )
        self.assertRegex(spec_responsibility, spec_semantics)
        self.assertIsNone(
            spec_semantics.search("Spec Package-like Spec-like Plan-like Task-like")
        )
        retired_identity = re.compile(
            r"(?<![A-Za-z0-9_])(?:manifests?|change[- ]packages?)"
            r"(?![A-Za-z0-9_])",
            re.IGNORECASE,
        )
        self.assertIsNone(
            retired_identity.search(spec_responsibility),
            "Stage 03 current responsibility must use Spec Package identity",
        )

        archive_responsibility = responsibility_cell("docs/98.archive/")
        archive_semantics = (
            (
                "disposition catalog",
                re.compile(r"(?<![0-9A-Za-z가-힣_])disposition[ \t]+catalog"),
            ),
            (
                "Git-history recovery",
                re.compile(r"Git[ \t]+이력으로[ \t]+복구"),
            ),
        )
        for responsibility, pattern in archive_semantics:
            with self.subTest(responsibility=responsibility):
                self.assertRegex(archive_responsibility, pattern)
        # ADR-0023: no body is retained in Stage 98.
        self.assertNotRegex(archive_responsibility, r"동결[ \t]+원문")


class EffectiveTaskTests(unittest.TestCase):
    def test_first_completion_requires_healthy_nonterminal_history(self) -> None:
        from scripts.lib.task_effective import (
            _fresh_task_completion,
            had_retained_execution_start,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = _Path(directory)
            task = root / "docs/03.specs/0148-sample/01.tasks/tsk-0001-work.md"
            task.parent.mkdir(parents=True)
            _seed_current_registry(root)
            subprocess.run(
                ["git", "init", "-q"], cwd=root, check=True, capture_output=True
            )
            subprocess.run(
                ["git", "add", "."], cwd=root, check=True, capture_output=True
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "generation four",
                ],
                cwd=root,
                check=True,
                capture_output=True,
            )
            registry_path = root / "docs/99.templates/registry.json"
            registry_path.write_text(current_registry(ROOT), encoding="utf-8")
            package = task.parent.parent
            (package / "spec.md").write_text(
                '---\ntype: "sdlc/spec"\nartifact_id: "SPEC-0148"\n'
                'status: "approved"\n---\n',
                encoding="utf-8",
            )
            (package / "plan.md").write_text(
                '---\ntype: "sdlc/plan"\nartifact_id: "SPEC-0148-PLAN-0001"\n'
                'parent_ids: ["SPEC-0148"]\nstatus: "approved"\n---\n',
                encoding="utf-8",
            )
            task.write_text(
                '---\ntype: "sdlc/task"\nartifact_id: "SPEC-0148-TSK-0001"\n'
                'parent_ids: ["SPEC-0148-PLAN-0001"]\n'
                'status: "in-progress"\n---\n',
                encoding="utf-8",
            )
            subprocess.run(
                ["git", "add", "."], cwd=root, check=True, capture_output=True
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "started",
                ],
                cwd=root,
                check=True,
                capture_output=True,
            )
            task.write_text('---\nstatus: "ready"\n---\n')
            self.assertTrue(had_retained_execution_start(root, task))
            task.write_text('---\nstatus: "completed"\n---\n')
            self.assertTrue(_fresh_task_completion(root, task))
            subprocess.run(
                ["git", "add", "."], cwd=root, check=True, capture_output=True
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "finished",
                ],
                cwd=root,
                check=True,
                capture_output=True,
            )
            self.assertFalse(_fresh_task_completion(root, task))

    def test_historical_qualified_source_rejects_symlink_blob(self) -> None:
        from scripts.lib.task_effective import historical_regular_blob

        with tempfile.TemporaryDirectory() as directory:
            root = _Path(directory)
            task_dir = root / "docs/03.specs/0146-sample/01.tasks"
            task_dir.mkdir(parents=True)
            source = task_dir / "tsk-0003-source.md"
            target = task_dir / "target.md"
            target.write_text("retained")
            source.symlink_to("target.md")
            subprocess.run(
                ["git", "init", "-q"], cwd=root, check=True, capture_output=True
            )
            subprocess.run(
                ["git", "add", "."], cwd=root, check=True, capture_output=True
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    "commit",
                    "-qm",
                    "symlink",
                ],
                cwd=root,
                check=True,
                capture_output=True,
            )
            revision = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=root,
                check=True,
                text=True,
                capture_output=True,
            ).stdout.strip()
            self.assertFalse(
                historical_regular_blob(
                    root, revision, source.relative_to(root).as_posix()
                )
            )
            self.assertTrue(
                historical_regular_blob(
                    root, revision, target.relative_to(root).as_posix()
                )
            )


class MixedGenerationSupersessionTests(unittest.TestCase):
    def test_current_typed_successor_resolves_frozen_scalar_reciprocity(self) -> None:
        from datetime import date
        from scripts.lib.document_contracts import load_registry
        from scripts.lib.lifecycle_snapshot import _validate_supersession_graph
        from scripts.lib.lifecycle_types import LifecycleDocument

        registry, errors = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        self.assertIsNotNone(registry, errors)
        old = LifecycleDocument(
            path="docs/98.archive/01.superseded/02.architecture/02.decisions/0014-old.md",
            profile_id="sdlc:architecture-decision",
            status="superseded",
            owner="Architect",
            last_updated=date(2026, 9, 1),
            related_paths=(),
            h2_sections=(),
            stable_identity="ADR-0014",
            relationship_values=(("superseded_by", "ADR-0018"),),
        )
        new = LifecycleDocument(
            path="docs/02.architecture/02.decisions/0018-current.md",
            profile_id="sdlc:architecture-decision",
            status="accepted",
            owner="Architect",
            last_updated=date(2026, 10, 5),
            related_paths=(),
            h2_sections=(),
            stable_identity="ADR-0018",
            relationship_values=(("supersedes", '["ADR-0014"]'),),
        )
        self.assertEqual([], _validate_supersession_graph(registry, (old, new)))
        from dataclasses import replace

        wrong = replace(new, relationship_values=(("supersedes", '["ADR-0999"]'),))
        codes = {
            item.code for item in _validate_supersession_graph(registry, (old, wrong))
        }
        # A predecessor may leave the tree, so the successor-side reciprocal binds.
        self.assertIn("LIFECYCLE_SUPERSESSION_ONE_SIDED", codes)


# Terminal domain states remain profile-specific. This set verifies that every
# terminal has an intentional meaning without pretending the terminal word and
# the Stage 98 disposition must be identical.
TERMINAL_OUTCOMES = frozenset(
    {
        "completed",
        "cancelled",
        "rejected",
        "resolved",
        "closed",
        "published",
        "superseded",
        "retired",
        "sealed",
        "active",
    }
)


def _terminals(profile) -> frozenset[str]:
    # A status that requires closure evidence (a resolved Incident) closes the
    # lifecycle even though an actual recurrence may reopen it.
    return frozenset(
        status
        for status, destinations in profile.transitions.items()
        if not destinations or status in profile.required_keys_by_status
    )


class DeclaredLifecycleTests(LifecycleContractTestsBase):
    """Profile lifecycles are connected graphs with intentional outcomes."""

    def test_the_reader_saw_profiles_and_transitions(self) -> None:
        """A silent empty read would pass every other case in this class."""
        self.assertNotEqual((), self.registry.profiles)
        self.assertTrue(
            any(profile.transitions for profile in self.registry.profiles),
            "the reader found no lifecycle transitions",
        )

    def test_every_declared_status_is_reachable_from_the_entry_state(self) -> None:
        """A declared status must belong to the profile's executable graph."""
        unreachable: dict[str, list[str]] = {}
        for profile in self.registry.profiles:
            entry = profile.allowed_statuses[0]
            reached = {entry}
            pending = [entry]
            while pending:
                source = pending.pop()
                for destination in profile.transitions[source]:
                    if destination not in reached:
                        reached.add(destination)
                        pending.append(destination)
            missing = sorted(set(profile.allowed_statuses) - reached)
            if missing:
                unreachable[profile.id] = missing

        self.assertEqual({}, unreachable, "all lifecycle states must be reachable")

    def test_every_terminal_is_an_intentional_domain_outcome(self) -> None:
        """A terminal names a domain outcome, not necessarily its disposition."""
        offenders: dict[str, list[str]] = {}
        for profile in self.registry.profiles:
            for status in _terminals(profile):
                if status in TERMINAL_OUTCOMES:
                    continue
                offenders.setdefault(status, []).append(profile.id)

        self.assertEqual({}, offenders, "every terminal must have defined semantics")

    def test_every_nonterminal_can_reach_a_terminal(self) -> None:
        """Blocked or review loops must retain an explicit path to closure."""
        offenders: dict[str, list[str]] = {}
        for profile in self.registry.profiles:
            can_finish = set(_terminals(profile))
            changed = True
            while changed:
                changed = False
                for status, destinations in profile.transitions.items():
                    if status in can_finish or not any(
                        destination in can_finish for destination in destinations
                    ):
                        continue
                    can_finish.add(status)
                    changed = True
            missing = sorted(set(profile.allowed_statuses) - can_finish)
            if missing:
                offenders[profile.id] = missing

        self.assertEqual({}, offenders, "all lifecycle states need a terminal path")

    def test_reciprocal_supersession_profiles_register_their_terminal(
        self,
    ) -> None:
        """Profiles promising reciprocal replacement must expose that state."""
        missing = [
            profile.id
            for profile in self.registry.profiles
            if profile.supersession is not None
            and "superseded" not in profile.allowed_statuses
        ]
        self.assertEqual([], missing)


if __name__ == "__main__":
    unittest.main()
