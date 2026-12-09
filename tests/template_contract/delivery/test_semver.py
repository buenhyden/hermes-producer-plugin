"""Version precedence for document history and product releases."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))

import semver_rules as semver  # noqa: E402
from lifecycle_events import unchanged_version_reason  # noqa: E402


def release_owner():
    spec = importlib.util.spec_from_file_location(
        "versioned_release_semver_under_test",
        ROOT / "scripts/setup/versioned-release.py",
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SemverTests(unittest.TestCase):
    def test_section_eleven_precedence_chain(self) -> None:
        chain = (
            "1.0.0-alpha",
            "1.0.0-alpha.1",
            "1.0.0-alpha.beta",
            "1.0.0-beta",
            "1.0.0-beta.2",
            "1.0.0-beta.11",
            "1.0.0-rc.1",
            "1.0.0",
            "1.9.0",
            "1.10.0",
            "2.0.0",
        )
        for left, right in zip(chain, chain[1:]):
            with self.subTest(left=left, right=right):
                self.assertEqual(-1, semver.compare_semver(left, right))
                self.assertEqual(1, semver.compare_semver(right, left))

    def test_build_metadata_does_not_change_precedence(self) -> None:
        self.assertEqual(0, semver.compare_semver("1.2.3+build.1", "1.2.3+build.2"))
        self.assertEqual(0, semver.compare_semver("1.0.0+a", "1.0.0"))

    def test_product_grammar_preserves_semver_suffixes(self) -> None:
        for value in ("01.2.3", "1.2", "1.2.3-01", "v1.2.3", "1.2.3-", "1.2.3+"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                semver.parse_semver(value)
        self.assertEqual((1, 2, 3, ("rc", "1")), semver.parse_semver("1.2.3-rc.1+b.7"))

    def test_document_history_orders_current_and_legacy_versions(self) -> None:
        def document(version: str, body: str = "Old content.") -> str:
            return f'---\nversion: "{version}"\n---\n{body}\n'

        for lower, higher in (("1.9.0", "1.10.0"), ("1.10.0-rc.1", "1.10.0")):
            with self.subTest(lower=lower, higher=higher):
                self.assertIsNone(
                    unchanged_version_reason(document(lower), document(higher, "New."))
                )
        self.assertIn(
            "a version never goes down",
            unchanged_version_reason(document("1.10.0"), document("1.9.0")) or "",
        )

    def test_document_revision_never_skips_valid_quoted_numeric_values(self) -> None:
        def document(scalar: str) -> str:
            return f"---\nversion: {scalar}\n---\nBody.\n"

        for higher in ('"' + "9" * 4301 + '.0.0"', "'1.10.0'", r'"\u0031.10.0"'):
            with self.subTest(scalar=higher[:40]):
                reason = unchanged_version_reason(document(higher), document('"1.9.0"'))
                self.assertIn("a version never goes down", reason or "")

    def test_document_patch_increment_keeps_the_full_numeric_range(self) -> None:
        self.assertEqual(
            "1.2.1" + "0" * 4301,
            semver.increment_document_patch("1.2." + "9" * 4301),
        )

    def test_single_document_revision_resets_lower_components(self) -> None:
        def document(version: str) -> str:
            return f'---\nversion: "{version}"\n---\nBody.\n'

        before = document("1.9.7")
        for edition in ("2.1.3", "1.10.4"):
            with self.subTest(edition=edition):
                after = document(edition) + "An edit.\n"
                reason = unchanged_version_reason(before, after, single_revision=True)
                self.assertIn("reset", reason or "")
                self.assertIsNone(unchanged_version_reason(before, after))
        for edition in ("2.0.0", "1.10.0", "1.9.8"):
            with self.subTest(edition=edition):
                self.assertIsNone(
                    unchanged_version_reason(
                        before, document(edition) + "An edit.\n", single_revision=True
                    )
                )

    def test_numbering_generation_is_not_a_version(self) -> None:
        for value in ("2", "8", "SPEC-0001"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                semver.parse_semver(value)

    def test_canonical_skill_revision_reads_nested_governance_metadata(self) -> None:
        def skill(version: str, status: str = "active", body: str = "Body.") -> str:
            return (
                '---\nname: "sample"\ndescription: "Sample."\nmetadata:\n'
                f'  version: "{version}"\n  status: "{status}"\n---\n{body}\n'
            )

        profile = SimpleNamespace(id="governance:skill", frontmatter_mode="agent-skill")
        path = ".agents/skills/sample/SKILL.md"
        before = skill("1.10.0")
        for after, expected in (
            (skill("1.9.0"), "never goes down"),
            (skill("1.10.0", body="Edited."), "does not raise"),
            (skill("1.10.1", body="Edited."), None),
            (skill("1.10.0", status="deprecated"), None),
        ):
            with self.subTest(expected=expected):
                result = unchanged_version_reason(before, after, profile, path=path)
                if expected:
                    self.assertIn(expected, result or "")
                else:
                    self.assertIsNone(result)

    def test_release_tag_forbids_build_metadata_and_downgrade(self) -> None:
        owner = release_owner()
        with self.assertRaisesRegex(owner.ReleaseError, "build metadata"):
            owner.semver("v1.0.0+b")
        with self.assertRaises(owner.ReleaseError):
            owner.semver("v1.0.0\n")
        self.assertEqual((1, 0, 0, ("rc", "1")), owner.semver("v1.0.0-rc.1"))
        self.assertGreater(owner.compare_version("v1.10.0", "v1.9.0"), 0)
        with self.assertRaisesRegex(owner.ReleaseError, "older than an existing"):
            owner_tags = ["v1.0.0", "v2.0.0"]
            original = owner.current_tags
            owner.current_tags = lambda _oid: owner_tags
            try:
                owner.previous_tag("v1.5.0", "a" * 40)
            finally:
                owner.current_tags = original


if __name__ == "__main__":
    unittest.main()
