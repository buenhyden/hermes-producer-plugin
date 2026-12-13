"""Fresh G7 documents may begin at their declared form status."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from scripts.lib.form_generations import CURRENT_GENERATION
from scripts.lib.common_document import NATIVE_START, native_payload
from scripts.lib.lifecycle_transitions import _evaluate_new_document
from scripts.lib.registry_parsing import _parse_registry_text


ROOT = Path(__file__).resolve().parents[3]
PROFILES = (
    "sdlc:requirement",
    "sdlc:spec",
    "sdlc:plan",
    "sdlc:task",
)
DECLARED_G7_PROFILES = frozenset(
    {
        "governance:rule",
        "governance:contract",
        "governance:provider",
        "governance:role",
        "governance:control",
        "governance:skill",
        "governance:skill-reference",
        "sdlc:requirement",
        "sdlc:architecture-description",
        "sdlc:spec",
        "sdlc:plan",
        "sdlc:task",
        "operation:guide",
        "operation:policy",
        "operation:runbook",
        "governance:knowledge",
        "governance:project-map",
        "governance:prompt",
        "governance:workspace-architecture",
        "governance:workspace-glossary",
        "governance:workspace-maintenance",
        "governance:workspace-project",
        "governance:workspace-decision",
        "governance:workspace-process",
        "governance:workspace-quality",
        "governance:workspace-environment",
    }
)
STATUSLESS_NATIVE_PROFILES = frozenset(
    {
        "governance:claude-agent",
        "governance:codex-agent",
        "governance:claude-skill",
        "governance:codex-skill",
    }
)


class GenerationSevenInitialStatusTests(unittest.TestCase):
    def registry(self, source: str):
        registry, errors = _parse_registry_text(
            source, source_path="docs/99.templates/registry.json"
        )
        self.assertIsNotNone(registry, errors)
        return registry

    def test_current_forms_start_at_their_declared_draft_even_with_return_edges(self):
        registry = self.registry(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )
        self.assertEqual(CURRENT_GENERATION, registry.schema_version)
        self.assertEqual(
            DECLARED_G7_PROFILES,
            {profile.id for profile in registry.profiles if profile.initial_status},
        )
        self.assertTrue(
            all(
                profile.initial_status is None
                for profile in registry.profiles
                if profile.id in STATUSLESS_NATIVE_PROFILES
            )
        )
        for profile_id in DECLARED_G7_PROFILES:
            with self.subTest(profile=profile_id):
                profile = next(
                    item for item in registry.profiles if item.id == profile_id
                )
                form = (ROOT / profile.template).read_text(encoding="utf-8")
                if NATIVE_START in form:
                    form = native_payload(form, require_outer=True)
                match = re.search(r'^\s*status: "([^"]+)"$', form, re.MULTILINE)
                self.assertIsNotNone(match)
                status = match.group(1)
                self.assertEqual("draft", status)
                self.assertEqual(status, profile.initial_status)
                self.assertIn(status, profile.allowed_statuses)
                if profile_id in {"sdlc:requirement", "sdlc:spec", "sdlc:plan"}:
                    self.assertTrue(
                        any(
                            status in destinations
                            for destinations in profile.transitions.values()
                        ),
                        "the Requirement, Spec, and Plan fixtures must exercise return edges",
                    )
                self.assertIsNone(
                    _evaluate_new_document(registry, profile, profile.template, status)
                )
                nondefault = next(
                    value for value in profile.allowed_statuses if value != status
                )
                finding = _evaluate_new_document(
                    registry, profile, profile.template, nondefault
                )
                self.assertIsNotNone(finding)
                self.assertEqual("LIFECYCLE_TRANSITION_UNDECLARED_START", finding.code)


if __name__ == "__main__":
    unittest.main()
