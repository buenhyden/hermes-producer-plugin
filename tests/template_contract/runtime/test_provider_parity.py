"""Each model class keeps one tier and one effort across the three providers."""

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]
SUPPORT = ROOT / ".agents/governance/provider-support.md"
CLASSES = {"reasoning", "operations", "implementation", "bounded"}


def rows(header: str) -> list[list[str]]:
    lines = SUPPORT.read_text(encoding="utf-8").splitlines()
    found = []
    for line in lines[lines.index(header) + 2 :]:
        if not line.startswith("|"):
            break
        found.append([cell.strip().strip("`") for cell in line.strip("|").split("|")])
    return found


class ProviderParityTests(unittest.TestCase):
    def test_each_class_has_one_tier_and_effort(self) -> None:
        claude, codex = (
            json.loads((ROOT / f".{name}/role-projections.json").read_text("utf-8"))
            for name in ("claude", "codex")
        )
        if {claude["model_selection"], codex["model_selection"]} != {"configured"}:
            self.skipTest("model selection is left to project intake")
        tiers = {
            model: tier
            for tier, *models in rows("| Tier | Claude | Codex | Antigravity |")
            for model in models
        }
        table = rows("| Class | Tier | Effort | Antigravity model | Session command |")
        self.assertEqual(CLASSES, {row[0] for row in table})
        for name, tier, effort, label, command in table:
            with self.subTest(model_class=name):
                native = re.fullmatch(r"(Gemini \w+) \((\w+)\)", label)
                self.assertIsNotNone(native, label)
                self.assertEqual((tier, effort), (tiers[native[1]], native[2].lower()))
                self.assertTrue(command.endswith(f"-{effort}"), command)
                for source, key in ((claude, "effort"), (codex, "reasoning_effort")):
                    choice = source["classes"][name]
                    self.assertEqual(
                        (tier, effort), (tiers[choice["model"]], choice[key])
                    )


if __name__ == "__main__":
    unittest.main()
