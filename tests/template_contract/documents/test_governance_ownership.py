"""Tests for WORKSPACE-GOVERNANCE-OWNERSHIP (1.0.0 / 1.0.1) validation."""

from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "validation"))
import docs_ownership  # noqa: E402


class GovernanceOwnershipTests(unittest.TestCase):
    def _base_doc(self, version: str = "1.0.1") -> dict:
        return {
            "contract_id": "WORKSPACE-GOVERNANCE-OWNERSHIP",
            "version": version,
            "entries": [
                {
                    "rule_id": "DOC-TEST",
                    "owner_role": "Docs Governance",
                    "scope": "workspace",
                    "status": "active",
                    "normative_owner": {
                        "path": "docs/policy.md",
                        "format": "markdown",
                    },
                    "value_owner": {
                        "path": "docs/contract.json",
                        "format": "json",
                        "pointer": "/version",
                    },
                    "consumers": [
                        {"path": "scripts/check.py", "format": "native"},
                    ],
                    "projections": [
                        {
                            "path": "docs/view.md",
                            "format": "markdown",
                            "generated_from": {
                                "path": "docs/contract.json",
                                "format": "json",
                                "pointer": "",
                            },
                            "generator": "scripts/gen.py",
                        }
                    ],
                }
            ],
        }

    def _populate_fixture(self, tmp: Path) -> None:
        (tmp / "docs").mkdir(parents=True, exist_ok=True)
        (tmp / "scripts").mkdir(parents=True, exist_ok=True)
        (tmp / "docs" / "policy.md").write_text("# Policy\n", encoding="utf-8")
        (tmp / "docs" / "view.md").write_text("# View\n", encoding="utf-8")
        (tmp / "docs" / "contract.json").write_text(
            json.dumps({"version": "1.0.1"}), encoding="utf-8"
        )
        (tmp / "scripts" / "check.py").write_text("# check\n", encoding="utf-8")
        (tmp / "scripts" / "gen.py").write_text("# gen\n", encoding="utf-8")

    def test_live_repository_passes_governance_ownership(self) -> None:
        self.assertEqual([], docs_ownership.findings(ROOT))

    def test_the_adopted_digest_is_that_of_the_schema_file(self) -> None:
        schema = ROOT / docs_ownership.SCHEMA_PATH
        value = json.loads(schema.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / docs_ownership.SCHEMA_PATH
            self.assertTrue(docs_ownership.schema_findings(Path(directory)))
            target.parent.mkdir(parents=True)
            target.write_text(json.dumps(value, indent=4), encoding="utf-8")
            self.assertEqual([], docs_ownership.schema_findings(Path(directory)))
            value["title"] = "changed"
            target.write_text(json.dumps(value), encoding="utf-8")
            self.assertIn(
                "digest differs", docs_ownership.schema_findings(Path(directory))[0]
            )
            # The command reports it, not only the helper.
            shutil.copy(ROOT / docs_ownership.OWNERSHIP_PATH, target.parent)
            self.assertIn("digest differs", docs_ownership.findings(Path(directory))[0])

    def test_reader_accepts_1_0_0_and_1_0_1_instances(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._populate_fixture(tmp)
            self.assertEqual(
                [],
                docs_ownership.validate_ownership_document(
                    self._base_doc("1.0.0"), tmp
                ),
            )
            self.assertEqual(
                [],
                docs_ownership.validate_ownership_document(
                    self._base_doc("1.0.1"), tmp
                ),
            )

    def test_rejects_invalid_workspace_relative_paths(self) -> None:
        bad_paths = [
            "",
            "/etc/passwd",
            "../outside.md",
            "docs/../outside.md",
            "C:/Windows/win.ini",
            "C:relative.md",
            r"\\server\share\file.md",
            "file:///etc/passwd",
            "docs/policy.md\n",
            "docs/pol\x00icy.md",
            r"docs\policy.md",
        ]
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._populate_fixture(tmp)
            for bad in bad_paths:
                with self.subTest(bad=bad):
                    doc = self._base_doc("1.0.1")
                    doc["entries"][0]["projections"][0]["generator"] = bad
                    errors = docs_ownership.validate_ownership_document(doc, tmp)
                    self.assertTrue(errors, f"expected rejection for {bad!r}")

    def test_allows_korean_spaces_and_dots_in_relative_paths(self) -> None:
        self.assertTrue(
            docs_ownership.is_valid_workspace_relative_path(
                "docs/문서 안내/v1.0.1 가이드.md"
            )
        )

    def test_rejects_duplicate_rule_ids_and_missing_active_target(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._populate_fixture(tmp)
            doc = self._base_doc("1.0.1")
            doc["entries"].append(copy.deepcopy(doc["entries"][0]))
            errors = docs_ownership.validate_ownership_document(doc, tmp)
            self.assertTrue(any("duplicate rule_id" in e for e in errors))

            doc2 = self._base_doc("1.0.1")
            doc2["entries"][0]["consumers"][0]["path"] = "scripts/missing.py"
            errors2 = docs_ownership.validate_ownership_document(doc2, tmp)
            self.assertTrue(any("does not exist" in e for e in errors2))

    def test_rejects_missing_json_pointer_on_active_target(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._populate_fixture(tmp)
            doc = self._base_doc("1.0.1")
            doc["entries"][0]["value_owner"]["pointer"] = "/nonexistent"
            errors = docs_ownership.validate_ownership_document(doc, tmp)
            self.assertTrue(any("JSON pointer" in e for e in errors))

    def test_a_json_pointer_follows_rfc_6901(self) -> None:
        document = {"l": ["a", "b"], "a/b": {"~": 1}, "": 2}
        for pointer in ("", "/l/0", "/l/1", "/a~1b/~0", "/"):
            with self.subTest(pointer=pointer):
                self.assertTrue(docs_ownership._resolve_json_pointer(document, pointer))
        for pointer in ("/l/-1", "/l/01", "/l/+1", "/l/1_0", "/l/ 1", "/l/٠", "/l/2"):
            with self.subTest(pointer=pointer):
                self.assertFalse(
                    docs_ownership._resolve_json_pointer(document, pointer)
                )

    def test_rejects_references_that_do_not_resolve(self) -> None:
        policy = {"path": "docs/policy.md", "format": "markdown"}
        contract = {"path": "docs/contract.json", "format": "json"}
        broken = {"path": "docs/broken.md", "format": "markdown"}
        cases = (
            ({**policy, "anchor": "policy"}, None),
            ({**policy, "anchor": "absent"}, "not found"),
            ({**broken, "anchor": "policy"}, "unreadable target"),
            ({**policy, "pointer": "/a"}, "needs a json target"),
            ({**contract, "anchor": "a"}, "needs a markdown target"),
            ({**contract, "pointer": "/~2"}, "invalid JSON pointer"),
        )
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._populate_fixture(tmp)
            (tmp / "docs/broken.md").write_bytes(b"# Policy\n\xff")
            for source, message in cases:
                with self.subTest(source=source):
                    doc = self._base_doc()
                    doc["entries"][0]["value_owner"] = source
                    errors = docs_ownership.validate_ownership_document(doc, tmp)
                    self.assertEqual(0 if message is None else 1, len(errors), errors)
                    self.assertIn(message or "", "".join(errors))

    def test_rejects_a_duplicate_json_key(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._populate_fixture(tmp)
            target = tmp / docs_ownership.OWNERSHIP_PATH
            target.parent.mkdir(parents=True)
            schema = tmp / docs_ownership.SCHEMA_PATH
            shutil.copy(ROOT / docs_ownership.SCHEMA_PATH, schema)
            text = json.dumps(self._base_doc())
            target.write_text(text, encoding="utf-8")
            self.assertEqual([], docs_ownership.findings(tmp))
            target.write_text(
                text.replace("{", '{"version": "1.0.0", ', 1), encoding="utf-8"
            )
            self.assertTrue(docs_ownership.findings(tmp))
            target.write_text(text, encoding="utf-8")
            contract = tmp / "docs/contract.json"
            contract.write_text('{"version": 1, "version": 2}', encoding="utf-8")
            self.assertTrue(docs_ownership.findings(tmp))
            contract.write_text('{"version": 1}', encoding="utf-8")
            text = schema.read_text(encoding="utf-8")
            schema.write_text(text.replace("{", '{"title": "x", ', 1), encoding="utf-8")
            self.assertTrue(docs_ownership.findings(tmp))


if __name__ == "__main__":
    unittest.main()
