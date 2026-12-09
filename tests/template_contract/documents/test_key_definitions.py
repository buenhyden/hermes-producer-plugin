"""DOC-04: every canonical front-matter key has one Registry definition."""

from __future__ import annotations

import copy
from dataclasses import replace
import json
import re
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.lib.document_contracts import load_registry  # noqa: E402
from scripts.lib.registry_role_graphs import validate_key_definitions  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
# The Registry names the consumer files it reads.
SOURCE_TREES = ("scripts",)

# A key read as a key: a quoted token, `key:`/`key=` or an attribute, never a word.
_KEY_AS_KEY = r"""(?:["'`]{key}["'`]|\b{key}\s*[:=](?!=)|\.{key}\b)"""
REGISTRY_PATH = ROOT / "docs/99.templates/registry.json"


class KeyDefinitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry, diagnostics = load_registry(REGISTRY_PATH, repo_root=ROOT)
        if cls.registry is None or diagnostics:
            raise AssertionError(diagnostics)

    def codes(self, registry) -> list[str]:
        found: list[str] = []
        validate_key_definitions(registry, lambda code, **kwargs: found.append(code))
        return found

    def test_every_canonical_key_has_one_definition_in_order(self) -> None:
        self.assertEqual(
            list(self.registry.canonical_key_order),
            list(self.registry.key_definitions),
        )
        self.assertEqual([], self.codes(self.registry))

    def test_definition_consumers_read_their_key(self) -> None:
        """A consumer names the key, unless it is the generic document validator."""

        generic = "scripts/lib/document_validation.py"
        for key, definition in self.registry.key_definitions.items():
            for path in definition["consumers"]:
                with self.subTest(key=key, path=path):
                    self.assertTrue((ROOT / path).is_file())
                    if path != generic:
                        text = (ROOT / path).read_text(encoding="utf-8")
                        self.assertRegex(text, _KEY_AS_KEY.format(key=re.escape(key)))

    def test_unmapped_scalar_format_is_rejected(self) -> None:
        profile = self.registry.profiles[0]
        for scalar_format in ("boolean", "stable-artifact-id"):
            with self.subTest(scalar_format=scalar_format):
                formats = {**profile.scalar_formats, "owner": scalar_format}
                changed = replace(profile, scalar_formats=formats)
                registry = replace(self.registry, profiles=(changed,))
                self.assertIn("REG_INVALID_KEY_DEFINITION", self.codes(registry))

    def test_key_match_needs_a_key_not_a_word(self) -> None:
        pattern = _KEY_AS_KEY.format(key="status")
        for prose in ("the status of the type", "# name the status here"):
            self.assertIsNone(re.search(pattern, prose), prose)
        for code in ('fields["status"]', "status: str", "doc.status"):
            self.assertIsNotNone(re.search(pattern, code), code)

    def test_broken_definitions_are_rejected(self) -> None:
        def mutated(change):
            definitions = copy.deepcopy(self.registry.key_definitions)
            change(definitions)
            return replace(self.registry, key_definitions=definitions)

        cases = {
            "missing key": lambda d: d.pop("owner"),
            "unknown key": lambda d: d.update(extra=copy.deepcopy(d["owner"])),
            "missing field": lambda d: d["owner"].pop("lifecycle"),
            "empty purpose": lambda d: d["owner"].update(purpose=" "),
            "unknown value type": lambda d: d["owner"].update(value_type="blob"),
            "unknown writer": lambda d: d["owner"].update(writer="anyone"),
            "no consumer": lambda d: d["owner"].update(consumers=[]),
            "type disagrees with a profile format": lambda d: d["version"].update(
                value_type="date"
            ),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                self.assertIn("REG_INVALID_KEY_DEFINITION", self.codes(mutated(change)))

    def test_retired_keys_stay_out_of_the_registry(self) -> None:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        for key in (
            "cancellation_reason",
            "cancellation_approval",
            "acceptance_disposition",
            "decision",
            "rationale",
        ):
            with self.subTest(key=key):
                self.assertNotIn(key, data["canonical_key_order"])


if __name__ == "__main__":
    unittest.main()
