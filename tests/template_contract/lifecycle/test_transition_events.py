"""Registry transition events and the document-revision rule."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import lifecycle_events
import registry_transition_events as events
from registry_form_parsing import Rejection

TRANSITIONS = {"draft": ("approved",), "approved": ()}
EVENT = {
    "actor": "governance-architect",
    "precondition": "Independent review passed",
    "changed_fields": ["approved_by"],
    "evidence": ["approved_by", "Review"],
}


def doc(status: str, *, version="1.0.0", extra="", body="Body.\n") -> str:
    return (
        f'---\nversion: "{version}"\nstatus: "{status}"\nupdated: "2026-11-14"\n'
        f"{extra}---\n\n# Title\n\n{body}"
    )


class TransitionEventTests(unittest.TestCase):
    def profile(self):
        parsed = events.parse(
            {"transition_events": {"draft>approved": EVENT}}, TRANSITIONS
        )
        self.assertIsInstance(parsed, dict)
        return SimpleNamespace(transition_events=parsed)

    def test_declared_event_with_evidence_passes(self) -> None:
        after = doc(
            "approved", extra='approved_by: "user"\n', body="## Review\n\nOk.\n"
        )
        self.assertIsNone(
            lifecycle_events.transition_event_reason(
                self.profile(), doc("draft"), after
            )
        )

    def test_changed_field_outside_the_event_is_rejected(self) -> None:
        after = doc(
            "approved",
            extra='approved_by: "user"\nowner: "someone"\n',
            body="## Review\n\nOk.\n",
        )
        reason = lifecycle_events.transition_event_reason(
            self.profile(), doc("draft"), after
        )
        self.assertIn("may not change ['owner']", reason or "")

    def test_missing_evidence_is_rejected(self) -> None:
        after = doc("approved", extra='approved_by: "user"\n')
        reason = lifecycle_events.transition_event_reason(
            self.profile(), doc("draft"), after
        )
        self.assertIn("leaves no evidence ['Review']", reason or "")

    def test_profile_without_events_is_unchanged(self) -> None:
        bare = SimpleNamespace(transition_events={})
        self.assertIsNone(
            lifecycle_events.transition_event_reason(
                bare, doc("draft"), doc("approved")
            )
        )

    def test_event_edges_must_equal_transitions(self) -> None:
        extra = {"draft>approved": EVENT, "approved>draft": EVENT}
        self.assertIsInstance(
            events.parse({"transition_events": extra}, TRANSITIONS), Rejection
        )
        self.assertIsInstance(
            events.parse({"transition_events": {}}, TRANSITIONS), Rejection
        )

    def test_event_needs_every_field_and_evidence(self) -> None:
        for broken in ({**EVENT, "evidence": []}, {"actor": "x"}):
            with self.subTest(broken=broken):
                self.assertIsInstance(
                    events.parse(
                        {"transition_events": {"draft>approved": broken}}, TRANSITIONS
                    ),
                    Rejection,
                )

    def test_unknown_actor_is_reported(self) -> None:
        profile = SimpleNamespace(
            id="sdlc:spec",
            transition_events={("draft", "approved"): {**EVENT, "actor": "nobody"}},
        )
        registry = SimpleNamespace(profiles=[profile])
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                [("sdlc:spec", "nobody")], events.actor_findings(registry, Path(tmp))
            )
        self.assertEqual(
            [],
            events.actor_findings(
                SimpleNamespace(
                    profiles=[
                        SimpleNamespace(
                            id="sdlc:spec",
                            transition_events={("draft", "approved"): EVENT},
                        )
                    ]
                ),
                ROOT,
            ),
        )

    def test_actor_is_a_role_file_not_the_readme_or_a_path(self) -> None:
        for actor in ("README", "../roles/governance-architect", "x/y"):
            with self.subTest(actor=actor):
                registry = SimpleNamespace(
                    profiles=[
                        SimpleNamespace(
                            id="sdlc:spec",
                            transition_events={
                                ("draft", "approved"): {**EVENT, "actor": actor}
                            },
                        )
                    ]
                )
                self.assertEqual(
                    [("sdlc:spec", actor)], events.actor_findings(registry, ROOT)
                )

    def test_required_profile_without_events_is_reported(self) -> None:
        registry = SimpleNamespace(
            profiles=[
                SimpleNamespace(
                    id="sdlc:task",
                    transitions={"draft": ("ready",)},
                    transition_events={},
                )
            ]
        )
        self.assertEqual(
            [("sdlc:task", "no transition_events for this required profile")],
            events.actor_findings(registry, ROOT),
        )

    def test_empty_evidence_section_is_missing_evidence(self) -> None:
        after = doc(
            "approved",
            extra='approved_by: "user"\n',
            body="## Review\n\n## Next\n\nText.\n",
        )
        reason = lifecycle_events.transition_event_reason(
            self.profile(), doc("draft"), after
        )
        self.assertIn("leaves no evidence", reason or "")

    def test_fenced_example_cannot_supply_transition_evidence(self) -> None:
        after = doc(
            "approved",
            extra='approved_by: "user"\n',
            body="```markdown\n## Review\n\nAn example, not review evidence.\n```\n",
        )
        reason = lifecycle_events.transition_event_reason(
            self.profile(), doc("draft"), after
        )
        self.assertIn("leaves no evidence ['Review']", reason or "")

    def test_permitted_heading_variants_retain_actual_evidence(self) -> None:
        for heading in ("  ## Review", "##\tReview ###"):
            with self.subTest(heading=heading):
                after = doc(
                    "approved",
                    extra='approved_by: "user"\n',
                    body=f"{heading}\n\nActual review evidence.\n",
                )
                self.assertIsNone(
                    lifecycle_events.transition_event_reason(
                        self.profile(), doc("draft"), after
                    )
                )


class DocumentRevisionTests(unittest.TestCase):
    def test_a_downgrade_is_rejected_even_without_a_content_change(self) -> None:
        reason = lifecycle_events.unchanged_version_reason(
            doc("approved", version="2.0.0"), doc("approved", version="1.0.0")
        )
        self.assertIn("never goes down", reason or "")

    def test_a_declared_event_field_is_not_content(self) -> None:
        profile = SimpleNamespace(
            transition_events={
                ("accepted", "superseded"): {
                    **EVENT,
                    "changed_fields": ["superseded_by"],
                }
            }
        )
        before = doc("accepted")
        after = doc("superseded", extra='superseded_by: ["ADR-0099"]\n')
        self.assertIsNone(
            lifecycle_events.unchanged_version_reason(before, after, profile)
        )
        self.assertIsNotNone(lifecycle_events.unchanged_version_reason(before, after))

    def test_content_change_without_a_raised_version_is_rejected(self) -> None:
        reason = lifecycle_events.unchanged_version_reason(
            doc("approved"), doc("approved", body="Changed.\n")
        )
        self.assertIn("does not raise 1.0.0", reason or "")
        lowered = lifecycle_events.unchanged_version_reason(
            doc("approved"), doc("approved", version="0.9.0", body="Changed.\n")
        )
        self.assertIsNotNone(lowered)

    def test_raised_version_and_status_only_moves_pass(self) -> None:
        self.assertIsNone(
            lifecycle_events.unchanged_version_reason(
                doc("approved"), doc("approved", version="1.0.1", body="Changed.\n")
            )
        )
        self.assertIsNone(
            lifecycle_events.unchanged_version_reason(doc("draft"), doc("approved"))
        )

    def test_build_metadata_alone_does_not_raise_a_version(self) -> None:
        self.assertIsNotNone(
            lifecycle_events.unchanged_version_reason(
                doc("approved"),
                doc("approved", version="1.0.0+build.2", body="Changed.\n"),
            )
        )


class SdlcEventTableTests(unittest.TestCase):
    """PR #201 review M7: events follow the SDLC Transition Events table."""

    def test_registry_events_match_the_sdlc_table(self) -> None:
        from registry_loading import load_registry

        registry, diagnostics = load_registry(
            ROOT / "docs/99.templates/registry.json", repo_root=ROOT
        )
        self.assertEqual([], diagnostics)
        self.assertEqual([], events.sdlc_findings(registry, ROOT))

    def test_a_cancel_edge_described_as_resume_is_reported(self) -> None:
        event = {
            "actor": "governance-architect",
            "changed_fields": [],
            "evidence": ["x"],
        }
        profile = SimpleNamespace(
            id="sdlc:task",
            transition_events={
                ("blocked", "cancelled"): dict(event, precondition="Resume: x"),
                ("blocked", "ready"): dict(
                    event, precondition="Resume: x", actor="ops-manager"
                ),
            },
        )
        found = events.sdlc_findings(SimpleNamespace(profiles=[profile]), ROOT)
        self.assertIn("blocked>cancelled", found[0][1])
        self.assertIn(("sdlc:task", "events name more than one owning actor"), found)


if __name__ == "__main__":
    unittest.main()
