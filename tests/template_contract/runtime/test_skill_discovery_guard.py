"""Contract tests for A07-SKILLS discovery and boundary guard (SPEC-0054)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))

import skill_discovery_guard as sdg


class SkillDiscoveryGuardTests(unittest.TestCase):
    def test_live_repository_skills_pass_contract(self) -> None:
        findings = sdg.validate_skill_discovery(REPO_ROOT)
        self.assertEqual(findings, [])
        contract = sdg.load_skill_discovery_contract(REPO_ROOT)
        self.assertTrue(contract["providers"]["antigravity"]["reuse_canonical"])
        self.assertFalse(contract["providers"]["antigravity"]["observed_live"])
        self.assertFalse(
            contract["external_creator_skills"]["anthropic-skills:skill-creator"][
                "installed"
            ]
        )

    def test_rejects_foreign_provider_keys_in_canonical_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            contract_path = root / sdg.CONTRACT_REL_PATH
            contract_path.parent.mkdir(parents=True, exist_ok=True)
            contract_path.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0.0",
                        "canonical_root": ".agents/skills",
                        "providers": {
                            "antigravity": {
                                "forbidden_foreign_keys": [
                                    "disable-model-invocation",
                                    "explicit-only",
                                ]
                            }
                        },
                        "blueprint_mapping": {"qa": "demo-skill"},
                    }
                ),
                encoding="utf-8",
            )
            skill_md = root / ".agents/skills/demo-skill/SKILL.md"
            skill_md.parent.mkdir(parents=True, exist_ok=True)
            for line in (
                "disable-model-invocation: true",
                '"disable-model-invocation": true',
                "'disable-model-invocation': true",
                '"disable\\x2dmodel-invocation": true',
                "? disable-model-invocation\n: true",
            ):
                with self.subTest(line=line):
                    skill_md.write_text(
                        f"---\nname: demo-skill\ndescription: Demo\n{line}\n---\n# Demo\n",
                        encoding="utf-8",
                    )
                    codes = [f.code for f in sdg.validate_skill_discovery(root)]
                    self.assertEqual(["FOREIGN_PROVIDER_KEY"], codes)
            for header in (
                "name: [",
                "- name",
                "name: demo-skill",
                "updated: 2026-13-45",
                "size: !!bool abc",
                "size: !!timestamp abc",
                "[" * 3000,
            ):
                with self.subTest(header=header[:30]):
                    skill_md.write_text(f"---\n{header}\n---\n", encoding="utf-8")
                    codes = [f.code for f in sdg.validate_skill_discovery(root)]
                    self.assertEqual(["INVALID_FRONTMATTER"], codes)

    def test_rejects_duplicate_skill_name_and_missing_blueprint_owner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            contract_path = root / sdg.CONTRACT_REL_PATH
            contract_path.parent.mkdir(parents=True, exist_ok=True)
            contract_path.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0.0",
                        "canonical_root": ".agents/skills",
                        "providers": {"antigravity": {"forbidden_foreign_keys": []}},
                        "blueprint_mapping": {"missing_owner": "ghost-skill"},
                    }
                ),
                encoding="utf-8",
            )
            for folder in ("skill-a", "skill-b"):
                p = root / ".agents/skills" / folder / "SKILL.md"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(
                    "---\nname: same-name\ndescription: Duplicate\n---\n# Dup\n",
                    encoding="utf-8",
                )
            findings = sdg.validate_skill_discovery(root)
            codes = {f.code for f in findings}
            self.assertIn("DUPLICATE_SKILL_NAME", codes)
            self.assertIn("MISSING_BLUEPRINT_OWNER", codes)


if __name__ == "__main__":
    unittest.main()
