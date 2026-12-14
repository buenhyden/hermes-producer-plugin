"""DOC-06 and the Repository Vocabulary: one meaning per term, stated languages."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "scripts/validation") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts/validation"))

import docs_vocabulary  # noqa: E402

HEADER = (
    "| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |\n"
    "| --- | --- | --- | --- | --- | --- | --- |\n"
)
GLOSSARY = (
    "# Repository Vocabulary\n\n## Repository Vocabulary\n\n"
    + HEADER
    + "| TERM-POLICY | Policy | 정책 | A norm. | A Task | [Policies](../p.md) | 1.0.0 |\n"
    "| TERM-PROFILE | Document Profile | 문서 프로필 | A form. | A run | [Profiles](../f.md) | 1.0.0 |\n"
    "\n## Local Extensions\n\n"
    + HEADER
    + "| LOCAL-ROLE | Role | 역할 | A duty. | A Skill | [Roles](../r.md) | None |\n"
    "| LOCAL-RUN | Validation profile | 검증 프로필 | Checks. | Document Profile (TERM-PROFILE) | None | None |\n"
    "\n## Maintenance\n"
)


class RepositoryVocabularyTests(unittest.TestCase):
    def test_split_owners_reject_local_redefinition(self) -> None:
        """A local file cannot redefine a term from the common owner."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative, text in (
                (
                    ".agents/knowledge/glossary.md",
                    "## Repository Vocabulary\n\n"
                    + HEADER
                    + "| TERM-POLICY | Policy | 정책 | A norm. | A Task | [Owner](owner.md) | 1.0.0 |\n",
                ),
                (
                    "docs/00.workspace/01.project/0002-glossary.md",
                    "## Local Extensions\n\n"
                    + HEADER
                    + "| LOCAL-POLICY | POLICY | 로컬 정책 | A different norm. | TERM-POLICY | None | None |\n",
                ),
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            self.assertTrue(
                any(
                    "redefines" in item
                    for item in docs_vocabulary.vocabulary_findings(root)
                )
            )

    def test_split_owner_absence_is_not_a_success(self) -> None:
        """One existing owner or an adopted contract requires both files."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            common = root / ".agents/knowledge/glossary.md"
            common.parent.mkdir(parents=True)
            common.write_text(
                "## Repository Vocabulary\n\n"
                + HEADER
                + "| TERM-POLICY | Policy | 정책 | A norm. | A Task | [Owner](owner.md) | 1.0.0 |\n"
            )
            self.assertTrue(
                any(
                    docs_vocabulary.LOCAL_GLOSSARY in item and "missing" in item
                    for item in docs_vocabulary.vocabulary_findings(root)
                )
            )
            common.unlink()
            registry = root / docs_vocabulary.REGISTRY
            registry.parent.mkdir(parents=True)
            registry.write_text(
                json.dumps(
                    {
                        "contract_adoptions": [
                            {
                                "contract_id": "repository-vocabulary",
                                "state": "adopted",
                                "version": "1.0.0",
                            }
                        ]
                    }
                )
            )
            findings = docs_vocabulary.vocabulary_findings(root)
            for relative in (docs_vocabulary.GLOSSARY, docs_vocabulary.LOCAL_GLOSSARY):
                self.assertTrue(
                    any(
                        relative in item and "owner is missing" in item
                        for item in findings
                    )
                )
            registry.write_text(
                json.dumps(
                    {
                        "profiles": [{"targets": [docs_vocabulary.GLOSSARY]}],
                        "contract_adoptions": [],
                    }
                )
            )
            self.assertTrue(docs_vocabulary.vocabulary_findings(root))

    def test_common_scope_keeps_existing_local_identifiers(self) -> None:
        """Ownership comes from the file, not a renumbering of retained IDs."""
        self.assertEqual([], self.mutated("TERM-POLICY", "LOCAL-POLICY"))
        findings = self.mutated("TERM-POLICY", "LOCAL-ROLE")
        self.assertTrue(any("defined twice" in item for item in findings))
        findings = self.findings(
            GLOSSARY.replace("TERM-POLICY", "LOCAL-POLICY").replace(
                "| [Policies](../p.md) | 1.0.0 |",
                "| [Policies](../p.md) | None |",
                1,
            )
        )
        self.assertTrue(any("does not fit its table" in item for item in findings))

    def test_no_adoption_is_not_applicable_but_malformed_ledger_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            registry = root / docs_vocabulary.REGISTRY
            registry.parent.mkdir(parents=True)
            registry.write_text(json.dumps({"contract_adoptions": []}))
            self.assertEqual([], docs_vocabulary.vocabulary_findings(root))
            registry.write_text("[]")
            self.assertTrue(docs_vocabulary.vocabulary_findings(root))
            for value in (
                None,
                {},
                "",
                0,
                False,
                [{}],
                [None],
                [{"contract_id": False}],
            ):
                with self.subTest(value=value):
                    registry.write_text(json.dumps({"contract_adoptions": value}))
                    findings = docs_vocabulary.vocabulary_findings(root)
                    self.assertTrue(findings)
                    self.assertTrue(any("malformed" in item for item in findings))

    def findings(self, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            boundary = text.index("\n## Local ")
            for relative, content in (
                (docs_vocabulary.GLOSSARY, text[:boundary]),
                (docs_vocabulary.LOCAL_GLOSSARY, text[boundary:]),
            ):
                path = Path(directory) / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            return docs_vocabulary.vocabulary_findings(Path(directory))

    def mutated(self, old: str, new: str) -> list[str]:
        self.assertIn(old, GLOSSARY)
        return self.findings(GLOSSARY.replace(old, new, 1))

    def test_live_and_synthetic_glossaries_pass(self) -> None:
        self.assertEqual([], docs_vocabulary.vocabulary_findings(ROOT))
        self.assertEqual([], self.findings(GLOSSARY))

    def test_a_common_term_must_link_its_policy_owner(self) -> None:
        findings = self.mutated("[Profiles](../f.md)", "None")
        self.assertEqual(
            [
                f"{docs_vocabulary.GLOSSARY}: common term TERM-PROFILE must link its Policy Owner"
            ],
            findings,
        )
        # Only a local extension may name no owning policy yet.
        self.assertEqual([], self.mutated("[Roles](../r.md)", "None"))

    def test_common_rows_are_pinned_to_the_adopted_edition(self) -> None:
        live = (ROOT / docs_vocabulary.GLOSSARY).read_text(encoding="utf-8")
        registry = json.loads(
            (ROOT / docs_vocabulary.REGISTRY).read_text(encoding="utf-8")
        )
        record = next(
            r
            for r in registry["contract_adoptions"]
            if r["contract_id"] == "repository-vocabulary"
        )
        moved = live.replace(f"| {record['version']} |", "| 99.0.0 |")
        self.assertNotEqual(live, moved)
        withdrawn = {**record, "state": "withdrawn"}
        others = [
            r
            for r in registry["contract_adoptions"]
            if r["contract_id"] != "repository-vocabulary"
        ]
        for glossary, data, expected in (
            (moved, registry, "not the adopted"),
            (live, {**registry, "contract_adoptions": []}, "no adoption record"),
            (
                live,
                {**registry, "contract_adoptions": [*others, record, record]},
                "2 adoption records",
            ),
            (
                live,
                {**registry, "contract_adoptions": [*others, withdrawn]},
                "not adopted",
            ),
            (live, [], "malformed"),
            (live, {**registry, "contract_adoptions": None}, "malformed"),
        ):
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                for relative, text in (
                    (docs_vocabulary.GLOSSARY, glossary),
                    (
                        docs_vocabulary.LOCAL_GLOSSARY,
                        (ROOT / docs_vocabulary.LOCAL_GLOSSARY).read_text(
                            encoding="utf-8"
                        ),
                    ),
                    (docs_vocabulary.REGISTRY, json.dumps(data)),
                ):
                    (root / relative).parent.mkdir(parents=True, exist_ok=True)
                    (root / relative).write_text(text, encoding="utf-8")
                findings = " ".join(docs_vocabulary.vocabulary_findings(root))
                self.assertIn(expected, findings)

    def test_common_rows_equal_the_adopted_edition_snapshot(self) -> None:
        def run(edit) -> list[str]:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                snapshot = docs_vocabulary.snapshot_path(ROOT)
                for relative in (
                    docs_vocabulary.GLOSSARY,
                    docs_vocabulary.LOCAL_GLOSSARY,
                    docs_vocabulary.REGISTRY,
                    snapshot,
                ):
                    (root / relative).parent.mkdir(parents=True, exist_ok=True)
                    (root / relative).write_bytes((ROOT / relative).read_bytes())
                edit(root, snapshot)
                return docs_vocabulary.vocabulary_findings(root)

        self.assertEqual([], run(lambda root, snapshot: None))

        def reword(root: Path, snapshot: str) -> None:
            path = root / docs_vocabulary.GLOSSARY
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "| 공개 계약 | The observable",
                    "| 공개 계약 | An observable",
                    1,
                ),
                encoding="utf-8",
            )

        self.assertTrue(any("snapshot" in f for f in run(reword)))
        self.assertTrue(
            any("snapshot" in f for f in run(lambda root, s: (root / s).unlink()))
        )

        def reword_both(root: Path, snapshot: str) -> None:
            for relative in (docs_vocabulary.GLOSSARY, snapshot):
                path = root / relative
                text = path.read_text(encoding="utf-8")
                path.write_text(
                    text.replace("The observable promise", "An observable promise", 1),
                    encoding="utf-8",
                )

        self.assertTrue(any("digest" in f for f in run(reword_both)))

        def other_edition(root: Path, snapshot: str) -> None:
            path = root / snapshot
            text = path.read_text(encoding="utf-8")
            version = json.loads(text)["version"]
            path.write_text(
                text.replace(f'"version": "{version}"', '"version": "99.0.0"', 1),
                encoding="utf-8",
            )

        self.assertTrue(any("edition" in f for f in run(other_edition)))

    def test_absent_glossary_reports_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual([], docs_vocabulary.vocabulary_findings(Path(directory)))

    def test_empty_local_table_passes_and_empty_common_table_fails(self) -> None:
        start = GLOSSARY.index("| LOCAL-ROLE")
        end = GLOSSARY.index("\n## Maintenance")
        self.assertEqual([], self.findings(GLOSSARY[:start] + GLOSSARY[end:]))
        start = GLOSSARY.index("| TERM-POLICY")
        end = GLOSSARY.index("\n## Local Extensions")
        self.assertIn(
            "missing or empty", self.findings(GLOSSARY[:start] + GLOSSARY[end:])[0]
        )

    def test_each_conflict_reports_its_own_finding(self) -> None:
        cases = {
            "local redefines common": (
                "| LOCAL-ROLE | Role |",
                "| LOCAL-ROLE | POLICY |",
                "redefines `POLICY` from TERM-POLICY",
            ),
            "duplicate Term ID": (
                "| LOCAL-RUN | Validation profile |",
                "| LOCAL-ROLE | Validation profile |",
                "Term ID LOCAL-ROLE is defined twice",
            ),
            "wrong prefix": (
                "| TERM-POLICY |",
                "| OTHER-POLICY |",
                "OTHER-POLICY must start with TERM- or LOCAL-",
            ),
            "common namespace in local table": (
                "| LOCAL-ROLE |",
                "| TERM-ROLE |",
                "TERM-ROLE must start with LOCAL-",
            ),
            "malformed ID": ("| LOCAL-RUN |", "| LOCAL-run |", "LOCAL-run must start"),
            "mixed version": (
                "| [Profiles](../f.md) | 1.0.0 |",
                "| [Profiles](../f.md) | 1.0.1 |",
                "mix contract versions",
            ),
            "two-part common version": (
                "| [Policies](../p.md) | 1.0.0 |",
                "| [Policies](../p.md) | 1.0 |",
                "does not fit its table",
            ),
            "contract ID or label in the version": (
                "| [Policies](../p.md) | 1.0.0 |",
                "| [Policies](../p.md) | repository-vocabulary v1.0.0 |",
                "does not fit its table",
            ),
            "prerelease common version": (
                "| [Policies](../p.md) | 1.0.0 |",
                "| [Policies](../p.md) | 1.0.0-rc.1 |",
                "does not fit its table",
            ),
            "misplaced version": (
                "| [Roles](../r.md) | None |",
                "| [Roles](../r.md) | 1.0.0 |",
                "does not fit its table",
            ),
            "empty Korean": (
                "| Role | 역할 |",
                "| Role |  |",
                "LOCAL-ROLE needs a Korean term",
            ),
            "unknown Term ID": (
                "(TERM-PROFILE)",
                "(TERM-PROFILES)",
                "unknown TERM-PROFILES",
            ),
            "invented policy owner": (
                "[Policies](../p.md)",
                "a file",
                "a link or None",
            ),
            "short row": ("| A duty. | A Skill |", "| A duty. |", "needs seven cells"),
        }
        for name, (old, new, message) in cases.items():
            with self.subTest(case=name):
                findings = self.mutated(old, new)
                self.assertEqual(1, len(findings), findings)
                self.assertIn(message, findings[0])

    def test_missing_table_is_reported(self) -> None:
        findings = self.mutated("## Local Extensions", "## Local Terms")
        self.assertIn("Local Extensions table is missing", findings[0])

    def test_readiness_runs_the_check(self) -> None:
        source = (ROOT / "scripts/validation/readiness.py").read_text(encoding="utf-8")
        self.assertIn("docs_vocabulary.vocabulary_findings()", source)


class RegistryLanguageAndRetentionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        data = json.loads(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )
        cls.profiles = {profile["id"]: profile for profile in data["profiles"]}

    def test_stage_01_to_03_non_readme_markdown_is_english_first(self) -> None:
        for profile_id, profile in self.profiles.items():
            if (
                profile.get("layer") in ("requirements", "architecture", "specs")
                and "readme" not in profile_id
                and profile.get("prose_language") != "native"
            ):
                with self.subTest(profile=profile_id):
                    self.assertEqual("en-first", profile["prose_language"])

    def test_section_4_states_doc_06_and_owner_choice_stays_narrow(self) -> None:
        protocol = (
            ROOT / "docs/00.workspace/03.process/0002-documentation-protocol.md"
        ).read_text(encoding="utf-8")
        flat = " ".join(protocol.split())
        self.assertIn(
            "This rule is common to every repository that adopts these forms", flat
        )
        self.assertNotIn("choose the language of Requirement, Architecture", flat)
        owner_defined = {
            profile_id
            for profile_id, profile in self.profiles.items()
            if profile.get("prose_language") == "owner-defined"
        }
        # A Stage 98 tombstone records a removed body, which keeps its own
        # language as frozen evidence under DOC-06.
        allowed = {"reference:audit", "reference:research", "reference:data"}
        self.assertLessEqual(owner_defined, allowed | {"archive:tombstone"})

    def test_stage_and_category_readmes_stay_in_place(self) -> None:
        for profile_id in (
            "reference:readme-docs-stage",
            "reference:readme-package",
            "sdlc:readme-docs-stage",
            "operation:readme-package",
        ):
            with self.subTest(profile=profile_id):
                self.assertEqual(
                    "retain-in-place", self.profiles[profile_id]["retention_mode"]
                )


if __name__ == "__main__":
    unittest.main()
