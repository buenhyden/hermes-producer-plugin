"""Contracts for the SDLC policy's Responsibility Layers.

Every Stage 00 policy, read from the Registry's policy profiles, has exactly
one responsibility layer, so the same meaning is never owned by two layers
(for example a workspace approval rule restated as an agent-execution rule),
and approval meaning stays with the workspace layer. Other registered
workspace documents, such as the vocabulary or a workspace guide, are not
policies and need no layer.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path, PurePosixPath

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = ROOT / "docs/99.templates/registry.json"
SDLC = ROOT / "docs/00.workspace/03.process/0006-sdlc.md"
WORKSPACE_ROOT = "docs/00.workspace/"
AGENT_ROOT = ".agents/governance/"
POLICY_PROFILES = frozenset(
    {
        "governance:rule",
        "governance:contract",
        "governance:control",
        "governance:provider",
    }
)
# Every other profile that claims a Stage 00 path, classified as not a policy.
# A new profile with a Stage 00 target must join one of the two sets, so it
# cannot escape the layer requirement by being unlisted.
NON_POLICY_PROFILES = frozenset(
    {
        "governance:readme-runtime-governance",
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
# A Stage 00 policy is workspace (W), agent-execution (A) or enforcement (I).
POLICY_LAYERS = set("WAI")
ROW = re.compile(r"^\| `([^`]+\.md)` \| ([A-Z]) \|", re.MULTILINE)


def section(text: str, heading: str) -> str:
    start = text.index(heading)
    end = text.find("\n#### ", start + len(heading))
    return text[start : end if end != -1 else None]


def stage00_profiles(profiles: list[dict]) -> set[str]:
    """Profile IDs that claim any Stage 00 workspace or agent-governance path."""

    return {
        profile["id"]
        for profile in profiles
        if any(
            target.startswith((WORKSPACE_ROOT, AGENT_ROOT))
            for target in profile["targets"]
        )
    }


def policy_paths(profiles: list[dict]) -> list[str]:
    """Stage 00 targets of the policy profiles, one entry per claim."""

    return [
        target
        for profile in profiles
        if profile["id"] in POLICY_PROFILES
        for target in profile["targets"]
        if target.startswith((WORKSPACE_ROOT, AGENT_ROOT))
    ]


def layer_findings(rows: list[tuple[str, str]], paths: list[str]) -> list[str]:
    """Compare the layer table with the registered Stage 00 policies."""

    findings = []
    if len(paths) != len(set(paths)):
        findings.append("a policy path is claimed by two policy profiles")
    by_name: dict[str, list[str]] = {}
    for path in paths:
        name = re.sub(r"^\d{4}-", "", PurePosixPath(path).name)
        by_name.setdefault(name, []).append(path)
    for name, owners in sorted(by_name.items()):
        if len(owners) > 1:
            findings.append(f"{name}: two policy owners {sorted(owners)}")
    names = [name for name, _ in rows]
    if len(names) != len(set(names)):
        findings.append("a policy has two layers")
    for name in sorted(set(by_name) - set(names)):
        findings.append(f"{name}: registered policy has no layer")
    for name, layer in rows:
        owners = by_name.get(name)
        if owners is None:
            findings.append(f"{name}: layer row names no registered policy")
            continue
        if layer not in POLICY_LAYERS:
            findings.append(f"{name}: unknown layer {layer}")
        # A W policy lives in the workspace plane; A and I stay with agents.
        if (layer == "W") != owners[0].startswith(WORKSPACE_ROOT):
            findings.append(f"{name}: layer {layer} disagrees with {owners[0]}")
    return findings


class ResponsibilityLayerTests(unittest.TestCase):
    def setUp(self) -> None:
        text = SDLC.read_text(encoding="utf-8")
        self.layers = section(text, "#### Responsibility Layers")
        self.rows = ROW.findall(self.layers)
        self.profiles = json.loads(REGISTRY.read_text(encoding="utf-8"))["profiles"]

    def test_every_policy_has_exactly_one_layer(self) -> None:
        self.assertEqual(layer_findings(self.rows, policy_paths(self.profiles)), [])

    def test_every_stage00_profile_is_classified(self) -> None:
        self.assertEqual(
            sorted(stage00_profiles(self.profiles)),
            sorted(POLICY_PROFILES | NON_POLICY_PROFILES),
        )

    def test_an_unclassified_stage00_profile_is_rejected(self) -> None:
        new = {"id": "governance:new-rule", "targets": [".agents/governance/new.md"]}
        self.assertNotIn("governance:new-rule", POLICY_PROFILES | NON_POLICY_PROFILES)
        self.assertIn("governance:new-rule", stage00_profiles([new]))

    def test_every_workspace_document_is_registered(self) -> None:
        claimed = {target for profile in self.profiles for target in profile["targets"]}
        documents = {
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / WORKSPACE_ROOT).rglob("*.md")
        }
        self.assertEqual(sorted(documents - claimed), [])

    def test_a_workspace_document_that_is_not_a_policy_needs_no_layer(self) -> None:
        rows = [("sdlc.md", "W")]
        paths = ["docs/00.workspace/03.process/0006-sdlc.md"]
        guide = {
            "id": "operation:guide",
            "targets": ["docs/00.workspace/05.environment/x.md"],
        }
        self.assertEqual(policy_paths([guide]), [])
        self.assertEqual(layer_findings(rows, paths), [])

    def test_a_policy_owned_in_both_planes_is_rejected(self) -> None:
        rows = [("shared.md", "W")]
        paths = [
            "docs/00.workspace/03.process/shared.md",
            ".agents/governance/shared.md",
        ]
        self.assertIn(
            "shared.md: two policy owners", " ".join(layer_findings(rows, paths))
        )

    def test_a_wrong_plane_or_an_unregistered_policy_is_rejected(self) -> None:
        self.assertEqual(
            layer_findings(
                [("bootstrap.md", "W")], [".agents/governance/bootstrap.md"]
            ),
            ["bootstrap.md: layer W disagrees with .agents/governance/bootstrap.md"],
        )
        self.assertEqual(
            layer_findings([], ["docs/00.workspace/04.quality/new.md"]),
            ["new.md: registered policy has no layer"],
        )
        self.assertEqual(
            layer_findings([("ghost.md", "W")], []),
            ["ghost.md: layer row names no registered policy"],
        )

    def test_approval_meaning_belongs_to_the_workspace_layer(self) -> None:
        self.assertIn(("approval-boundaries.md", "W"), self.rows)

    def test_proportional_records_name_a_change_without_a_spec(self) -> None:
        text = SDLC.read_text(encoding="utf-8")
        records = section(text, "#### Proportional Records")
        self.assertIn("no new Spec Package", records)


if __name__ == "__main__":
    unittest.main()
