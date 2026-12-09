"""GOV-06: adoption-state views are derived from the Registry ledger."""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "scripts/validation") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts/validation"))

import docs_ledger  # noqa: E402

_SPEC = importlib.util.spec_from_file_location(
    "derive_adoption_view", ROOT / "scripts/docs/derive-adoption-view.py"
)
derive_view = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(derive_view)


class AdoptionLedgerTests(unittest.TestCase):
    def copy(self, directory: str) -> Path:
        root = Path(directory)
        for relative in (
            docs_ledger.REGISTRY,
            docs_ledger.README,
            docs_ledger.PROTOCOL,
        ):
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, root / relative)
        return root

    def test_generator_rewrites_only_the_physical_common_view(self) -> None:
        from scripts.lib.common_document import is_enveloped, wrap_document

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / docs_ledger.README
            path.parent.mkdir(parents=True)
            data = {
                "contract_adoptions": [
                    {
                        "contract_id": "Fixture-Core",
                        "version": "1.0.0",
                        "state": "adopted",
                        "approved_at": "2026-11-20",
                        "scope": ["fixture"],
                    }
                ]
            }
            (root / docs_ledger.REGISTRY).write_text(json.dumps(data))
            source = wrap_document(
                '---\ntitle: "Catalog"\nversion: "1.0.0"\ntype: "common/readme"\n'
                'status: "active"\nowner: "Docs Governance"\nupdated: "2026-11-20"\n---\n'
                "# Catalog\n\n## Usage\n\n### Checks\n\n"
                "#### Adopted Contracts\n\n| Old | View |\n| --- | --- |\n| Stale | Row |\n\n"
                "#### After\n\nPreserve this source text.\n",
                kind="readme",
                scope={"subject": "Fixture catalog", "layer": "template"},
            )
            path.write_text(source)
            derive_view.derive(root)
            updated = path.read_text()
            self.assertTrue(is_enveloped(updated))
            self.assertIn("###### Adopted Contracts\n", updated)
            self.assertIn(
                "| Fixture-Core | 1.0.0 | adopted | 2026-11-20 | 1 |", updated
            )
            self.assertNotIn("| Stale | Row |", updated)
            self.assertEqual(
                source.split("###### Adopted Contracts", 1)[0],
                updated.split("###### Adopted Contracts", 1)[0],
            )
            self.assertEqual(
                source.split("###### After", 1)[1], updated.split("###### After", 1)[1]
            )

    def test_live_views_match_the_ledger(self) -> None:
        self.assertEqual([], docs_ledger.ledger_findings(ROOT))

    def test_an_absent_ledger_or_view_fails(self) -> None:
        for relative in (
            docs_ledger.REGISTRY,
            docs_ledger.README,
            docs_ledger.PROTOCOL,
        ):
            with self.subTest(missing=relative), tempfile.TemporaryDirectory() as d:
                root = self.copy(d)
                (root / relative).unlink()
                findings = docs_ledger.ledger_findings(root)
                self.assertTrue(any(f.startswith(relative) for f in findings))

    def test_section_5_text_outside_section_5_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            protocol = root / docs_ledger.PROTOCOL
            text = protocol.read_text(encoding="utf-8")
            heading = "######" if docs_ledger.is_enveloped(text) else "####"
            start = text.index(heading + " 5.")
            end = text.index("\n" + heading + " ", start + 1)
            body = text[text.index("\n", start) : end]
            moved = (
                text[:start]
                + text[start : text.index("\n", start)]
                + "\n\nNone.\n"
                + text[end:]
            )
            moved = moved.replace(heading + " 1.", body + "\n\n" + heading + " 1.", 1)
            protocol.write_text(moved, encoding="utf-8")
            findings = " ".join(docs_ledger.ledger_findings(root))
            self.assertIn("section 5 does not state", findings)
            self.assertIn("section 5 does not record", findings)

    def append(self, root: Path, addition: str) -> list[str]:
        readme = root / docs_ledger.README
        readme.write_text(readme.read_text(encoding="utf-8") + addition, "utf-8")
        return docs_ledger.ledger_findings(root)

    def test_another_objects_equal_number_is_not_an_edition_copy(self) -> None:
        for addition in (
            "\nA parser at 1.0.0 and schema_version 7.0.0 are unrelated.\n",
            "\nREADME-SURFACE-FORM-1 profiles are projected with a parser at 1.0.0.\n",
            "\nThe `template_definition` field arrived in the v14.6 package.\n",
            "\nIt reads QA-STAGES-1, 7.0.0 Tasks and jsonschema 4.10.3.\n",
            "\nSee QA-STAGES-1 (3.2) and TemplateDefinition: 7.0.0 fields.\n",
        ):
            with self.subTest(addition=addition), tempfile.TemporaryDirectory() as d:
                self.assertEqual([], self.append(self.copy(d), addition))

    def test_any_edition_beside_its_contract_fails(self) -> None:
        for addition in (
            "\nQA-STAGES-1 1.1.0 applies.\n",
            "\nREADME-SURFACE-FORM-1 2.0.0 applies.\n",
            "\nRepository Vocabulary v14.5.1 applies.\n",
            "\nEdition 1.0.0 of QA-STAGES-1 applies.\n",
            "\n`QA-STAGES-1` `1.1.0` applies.\n",
            "\n[QA-STAGES-1](x.md) 1.1.0 applies.\n",
        ):
            with self.subTest(addition=addition), tempfile.TemporaryDirectory() as d:
                findings = self.append(self.copy(d), addition)
                self.assertTrue(any("copied outside" in f for f in findings))

    def test_retain_in_place_and_contradicting_stages_fail(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            registry = root / docs_ledger.REGISTRY
            data = json.loads(registry.read_text(encoding="utf-8"))
            guide = next(p for p in data["profiles"] if p["id"] == "operation:guide")
            guide["retention_mode"] = "retain-in-place"
            registry.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(
                any("retain-in-place" in f for f in docs_ledger.ledger_findings(root))
            )
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            protocol = root / docs_ledger.PROTOCOL
            text = protocol.read_text(encoding="utf-8")
            heading = "######" if docs_ledger.is_enveloped(text) else "####"
            start = text.index(heading + " 5.")
            end = text.index("\n", start)
            protocol.write_text(
                text[: end + 1]
                + "\nA `git-history-only` profile (Stages 01 and 05) also applies.\n"
                + text[end + 1 :],
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "which the ledger does not" in f
                    for f in docs_ledger.ledger_findings(root)
                )
            )

    def test_an_empty_exception_or_malformed_ledger_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            registry = root / docs_ledger.REGISTRY
            data = json.loads(registry.read_text(encoding="utf-8"))
            next(
                r
                for r in data["contract_adoptions"]
                if r["contract_id"] == "workspace-document-role-design"
            )["exceptions"] = [docs_ledger.EXTENSION_ID]
            data["profiles"].append({"targets": []})
            registry.write_text(json.dumps(data), encoding="utf-8")
            findings = " ".join(docs_ledger.ledger_findings(root))
            self.assertIn("retention-move-frozen-body exception", findings)
            registry.write_text("[]", encoding="utf-8")
            self.assertIn("malformed", docs_ledger.ledger_findings(root)[0])
            registry.write_text("{not json", encoding="utf-8")
            self.assertIn("not valid JSON", docs_ledger.ledger_findings(root)[0])

    def test_a_hand_edited_view_fails_and_is_regenerated(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            readme = root / docs_ledger.README
            text = readme.read_text(encoding="utf-8")
            edited = text.replace(
                "| QA-STAGES-1 | 1.0.0 | approved |",
                "| QA-STAGES-1 | 1.0.0 | adopted |",
            )
            self.assertNotEqual(text, edited)
            readme.write_text(edited, encoding="utf-8")
            self.assertIn(
                "differs from the Registry", docs_ledger.ledger_findings(root)[0]
            )
            derive_view.derive(root)
            self.assertEqual([], docs_ledger.ledger_findings(root))

    def test_a_ledger_only_change_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            registry = root / docs_ledger.REGISTRY
            data = json.loads(registry.read_text(encoding="utf-8"))
            pending = next(
                r for r in data["contract_adoptions"] if r["state"] != "adopted"
            )
            pending["state"] = "adopted"
            registry.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(docs_ledger.ledger_findings(root))

    def test_an_edition_copied_into_prose_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            readme = root / docs_ledger.README
            readme.write_text(
                readme.read_text(encoding="utf-8") + "\nQA-STAGES-1 1.0.0 applies.\n",
                encoding="utf-8",
            )
            self.assertTrue(
                any("copied outside" in f for f in docs_ledger.ledger_findings(root))
            )

    def test_display_names_and_second_tables_are_caught(self) -> None:
        for name, addition in {
            "display name": "\nRepository Vocabulary v14.5 applies.\n",
            "markup": "\n**QA-STAGES-1** (1.0.0) applies.\n",
            "lowercase": "\nqa-stages-1 v1.0.0 applies.\n",
            "second table": "\n| QA-STAGES-1 | 2.0.0 | adopted |\n",
            "second view": "\n#### Adopted Contracts\n\n| x |\n",
        }.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = self.copy(directory)
                readme = root / docs_ledger.README
                readme.write_text(
                    readme.read_text(encoding="utf-8") + addition, encoding="utf-8"
                )
                self.assertTrue(docs_ledger.ledger_findings(root))

    def test_a_section_5_only_change_fails(self) -> None:
        for name, (old, new) in {
            "stages": ("profile (Stages 01, 02 and 05)", "profile (Stage 05 only)"),
            "extension": (docs_ledger.EXTENSION_SENTENCE, "A sentence"),
            "readme": (docs_ledger.README_RETENTION_SENTENCE, "A sentence"),
        }.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as directory:
                root = self.copy(directory)
                protocol = root / docs_ledger.PROTOCOL
                text = protocol.read_text(encoding="utf-8")
                wrapped = r"\s+".join(map(re.escape, old.split()))
                changed = re.sub(wrapped, new, text, count=1)
                self.assertNotEqual(text, changed)
                protocol.write_text(changed, encoding="utf-8")
                self.assertTrue(docs_ledger.ledger_findings(root))

    def test_the_extension_record_and_standing_modes_are_required(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            registry = root / docs_ledger.REGISTRY
            data = json.loads(registry.read_text(encoding="utf-8"))
            next(
                r
                for r in data["contract_adoptions"]
                if r["contract_id"] == "workspace-document-role-design"
            )["exceptions"] = []
            next(p for p in data["profiles"] if p["id"] == "sdlc:readme-docs-stage")[
                "retention_mode"
            ] = "git-history-only"
            registry.write_text(json.dumps(data), encoding="utf-8")
            findings = " ".join(docs_ledger.ledger_findings(root))
            self.assertIn("retention-move-frozen-body exception", findings)
            self.assertIn("standing README", findings)

    def test_a_retention_mode_against_section_5_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy(directory)
            registry = root / docs_ledger.REGISTRY
            data = json.loads(registry.read_text(encoding="utf-8"))
            guide = next(p for p in data["profiles"] if p["id"] == "operation:guide")
            guide["retention_mode"] = "git-history-only"
            registry.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(
                any("section 5" in f for f in docs_ledger.ledger_findings(root))
            )

    def test_readiness_runs_the_check(self) -> None:
        source = (ROOT / "scripts/validation/readiness.py").read_text(encoding="utf-8")
        self.assertIn("docs_ledger.ledger_findings()", source)


if __name__ == "__main__":
    unittest.main()
