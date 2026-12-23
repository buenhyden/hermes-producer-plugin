#!/usr/bin/env python3
"""Stage 02 current-topology, identity, and decision contracts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib import document_lifecycle  # noqa: E402
from scripts.lib.document_contracts import (  # noqa: E402
    load_registry,
    parse_frontmatter,
)
from scripts.lib.document_identity import resolve_document_identity  # noqa: E402
from tests.template_contract.support.derived_workspace import needs_template_document  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"
STAGE02 = ROOT / "docs/02.architecture"
DESCRIPTION = (
    STAGE02 / "01.descriptions/0001-agentic-sdlc-documentation-architecture.md"
)


def registered_adr_target_forms(registry_data: dict[str, object]) -> list[str]:
    profile = next(
        item
        for item in registry_data["profiles"]
        if item["id"] == "sdlc:architecture-decision"
    )
    return list(profile["targets"])


def registered_adr_paths(registry_data: dict[str, object]) -> set[str]:
    """Resolve the decision bodies the Registry target form admits.

    The profile carries a path form rather than a file list, so the current
    decision log is whatever that form matches on disk. SPEC-0055 removed the
    enumeration because it made the Registry an inventory that had to be
    edited for every decision, and because the guarantee it provided - that no
    stale body silently becomes governed - now comes from the Stage 02 index
    check instead.
    """

    names: set[str] = set()
    for target in registered_adr_target_forms(registry_data):
        if not target.startswith("docs/02.architecture/02.decisions/"):
            continue
        names |= {path.name for path in ROOT.glob(target)}
    return names


def lifecycle_document(
    path: Path, registry: object
) -> document_lifecycle.LifecycleDocument:
    relative = path.relative_to(ROOT).as_posix()
    parsed, diagnostics = parse_frontmatter(
        path.read_text(encoding="utf-8"),
        path=relative,
    )
    if parsed is None or diagnostics:
        raise AssertionError(diagnostics)
    identity, identity_diagnostics = resolve_document_identity(
        registry,
        path=relative,
        fields=parsed.fields,
    )
    if identity is None or identity_diagnostics:
        raise AssertionError(identity_diagnostics)
    return document_lifecycle.LifecycleDocument(
        path=relative,
        profile_id=identity.profile_id,
        status=parsed.fields["status"].value,
        owner=parsed.fields["owner"].value,
        last_updated=date.fromisoformat(parsed.fields["updated"].value),
        related_paths=(),
        h2_sections=(),
        stable_identity=identity.stable_value,
        relationship_values=tuple(
            sorted(
                (key, parsed.fields[key].value)
                for key in ("supersedes", "superseded_by")
                if key in parsed.fields
            )
        ),
    )


class ArchitectureContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry(REGISTRY_PATH, repo_root=ROOT)
        if cls.registry is None or diagnostics:
            raise AssertionError(diagnostics)
        cls.registered_decisions = registered_adr_paths(
            json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        )

    def test_stage02_has_one_router_and_two_document_directories(self) -> None:
        self.assertEqual(
            {"README.md", "AGENTS.md", "CLAUDE.md", "01.descriptions", "02.decisions"},
            {item.name for item in STAGE02.iterdir()},
        )
        self.assertFalse((STAGE02 / "01.descriptions/README.md").exists())
        self.assertFalse((STAGE02 / "02.decisions/README.md").exists())

    def test_current_decision_log_contains_only_live_architecture_choices(self) -> None:
        """Every file in the decision log is a governed, current decision.

        The Registry no longer enumerates the bodies, so this asserts the
        property the enumeration used to imply: nothing sits in `decisions/`
        that the registered form does not admit, and every admitted body
        declares a status the decision lifecycle allows.
        """
        present = {path.name for path in (STAGE02 / "02.decisions").glob("*.md")}
        self.assertEqual(self.registered_decisions, present)
        self.assertTrue(present)
        allowed = set(
            next(
                item
                for item in json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))[
                    "profiles"
                ]
                if item["id"] == "sdlc:architecture-decision"
            )["allowed_statuses"]
        )
        for name in sorted(present):
            path = STAGE02 / "02.decisions" / name
            relative = path.relative_to(ROOT).as_posix()
            with self.subTest(path=relative):
                parsed, diagnostics = parse_frontmatter(
                    path.read_text(encoding="utf-8"), path=relative
                )
                self.assertEqual([], diagnostics)
                assert parsed is not None
                self.assertIn(parsed.fields["status"].value, allowed)

    def test_current_adrs_form_a_clean_lifecycle_snapshot(self) -> None:
        documents = tuple(
            lifecycle_document(STAGE02 / "02.decisions" / name, self.registry)
            for name in sorted(self.registered_decisions)
        )
        self.assertEqual(
            [],
            document_lifecycle.validate_lifecycle_snapshot(
                self.registry,
                documents,
                as_of=date(2026, 9, 4),
                root=ROOT,
            ),
        )

    def test_missing_supersession_target_is_still_rejected(self) -> None:
        current = lifecycle_document(
            STAGE02 / "02.decisions/0031-canonical-hermes-source.md",
            self.registry,
        )
        mutated = replace(
            current,
            status="superseded",
            relationship_values=(("superseded_by", "ADR-9999"),),
        )
        diagnostics = document_lifecycle.validate_lifecycle_snapshot(
            self.registry,
            (mutated,),
            as_of=date(2026, 9, 4),
        )
        self.assertIn(
            "LIFECYCLE_SUPERSESSION_TARGET_MISSING",
            {item.code for item in diagnostics},
        )

    @needs_template_document(
        "docs/02.architecture/01.descriptions/0001-agentic-sdlc-documentation-architecture.md"
    )
    def test_architecture_maps_retained_completion_and_relocation(
        self,
    ) -> None:
        text = DESCRIPTION.read_text(encoding="utf-8")
        self.assertIn("integration Task Promotion receipt", text)
        self.assertIn("integration Task holds the Promotion receipt", text)
        self.assertIn("deletes the package from Stage 03", text)
        self.assertIn("Consolidated Decisions", text)
        self.assertIn("00.workspace/03.process/documentation-protocol.md", text)
        self.assertNotIn("derived README co-removal", text)


if __name__ == "__main__":
    unittest.main()
