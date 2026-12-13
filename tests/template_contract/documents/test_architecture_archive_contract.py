#!/usr/bin/env python3
"""Verify A02B architecture, template-kind, archive, and reference contracts."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "scripts/lib") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts/lib"))

import architecture_archive  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _quality_doc(
    *,
    artifact_id: str = "WS-QUA-0001",
    include_failure_section: bool = True,
    extra_link: str = "",
) -> str:
    failure = (
        "\n#### Failure Handling and Exceptions\n\nHandle failures deterministically.\n"
        if include_failure_section
        else ""
    )
    return (
        "---\n"
        'title: "Sample Workspace Quality Standard"\n'
        'version: "1.0.0"\n'
        'type: "governance/workspace-quality"\n'
        'status: "draft"\n'
        'owner: "Docs Governance"\n'
        'updated: "2026-12-13"\n'
        'created: "2026-12-13"\n'
        f'artifact_id: "{artifact_id}"\n'
        'scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}\n'
        "---\n\n"
        "# Sample Workspace Quality Standard\n\n"
        "## 문서 개요\n\n"
        "### 목적과 독자\n\nMaintainers and agents.\n\n"
        "### 책임과 적용 범위\n\nWorkspace quality scope.\n\n"
        "## 내용 계약\n\n"
        "### 입력과 전제\n\nExisting contracts.\n\n"
        "### 본문과 규칙\n\n"
        "#### Quality Attributes and Risk Levels\n\nAttributes.\n\n"
        "#### Stage Verification Matrix\n\nMatrix.\n"
        f"{failure}\n"
        "## 적용과 확인\n\n"
        "### 적용 방법\n\nApply checks.\n\n"
        "### 확인 기준\n\nAll checks exit 0.\n\n"
        "## 관계와 출처\n\n"
        f"### 관련 문서\n\n{extra_link or 'None.'}\n\n"
        "### 외부 근거\n\nISO/IEC 25010.\n"
    )


class ArchitectureArchiveContractTests(unittest.TestCase):
    def _fixture_root(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        fixture = Path(tmp.name)
        for relative in (
            "docs/99.templates/registry.json",
            "docs/99.templates/01.contracts/architecture-archive-contract.json",
            "docs/99.templates/01.contracts/common-document-contract.json",
            "docs/99.templates/01.contracts/common-document-bindings.json",
        ):
            dest = fixture / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, dest)
        shutil.copytree(
            ROOT / "docs/99.templates/02.templates",
            fixture / "docs/99.templates/02.templates",
        )
        # Copy the recorded pre-P17 migration-exception files so the baseline
        # fixture starts with zero findings before injecting one violation.
        contract = architecture_archive.load_contract(ROOT)
        for rel in contract["migration_exceptions"]["unprefixed_documents"]:
            dest = fixture / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dest)
        for item in contract["migration_exceptions"]["references"]:
            for rel in (item["source"], item["target"]):
                dest = fixture / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, dest)
        return fixture

    def _run_cli(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/validation/documents.py"),
                "architecture-archive",
                "--root",
                str(root),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_live_repository_passes_architecture_archive_contract(self) -> None:
        self.assertEqual([], architecture_archive.findings(ROOT))
        result = self._run_cli(ROOT)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_counterexample_1_folder_prefix_mismatch_fails_nonzero(self) -> None:
        fixture = self._fixture_root()
        _write(
            fixture / "docs/00.workspace/04.quality/0001-wrong-prefix.md",
            _quality_doc(artifact_id="WS-PRC-0001"),
        )
        issues = architecture_archive.findings(fixture)
        self.assertTrue(
            any("ARCHIVE_CONTRACT_PREFIX" in item for item in issues), issues
        )
        result = self._run_cli(fixture)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("ARCHIVE_CONTRACT_PREFIX", result.stdout)

    def test_counterexample_2_missing_kind_required_h4_fails_nonzero(self) -> None:
        fixture = self._fixture_root()
        _write(
            fixture / "docs/00.workspace/04.quality/0001-missing-h4.md",
            _quality_doc(artifact_id="WS-QUA-0001", include_failure_section=False),
        )
        issues = architecture_archive.findings(fixture)
        self.assertTrue(
            any("ARCHIVE_CONTRACT_SECTION" in item for item in issues), issues
        )
        result = self._run_cli(fixture)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("ARCHIVE_CONTRACT_SECTION", result.stdout)

    def test_counterexample_3_missing_archive_metadata_fails_nonzero(self) -> None:
        fixture = self._fixture_root()
        _write(
            fixture / "docs/98.archive/01.superseded/0001-incomplete-archive.md",
            (
                "---\n"
                'title: "Incomplete Archive"\n'
                'version: "1.0.0"\n'
                'type: "governance/rule"\n'
                'status: "active"\n'
                'owner: "Docs Governance"\n'
                'updated: "2026-12-13"\n'
                'scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}\n'
                "---\n\n"
                "# Incomplete Archive\n"
            ),
        )
        issues = architecture_archive.findings(fixture)
        self.assertTrue(
            any("ARCHIVE_CONTRACT_METADATA" in item for item in issues), issues
        )
        result = self._run_cli(fixture)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("ARCHIVE_CONTRACT_METADATA", result.stdout)

    def test_counterexample_4_forbidden_persistent_reference_fails_nonzero(
        self,
    ) -> None:
        fixture = self._fixture_root()
        target = fixture / "docs/02.architecture/01.descriptions/0001-sample.md"
        _write(target, "# Sample Product Architecture\n")
        _write(
            fixture / "docs/00.workspace/04.quality/0001-bad-ref.md",
            _quality_doc(
                artifact_id="WS-QUA-0001",
                extra_link=(
                    "- [Forbidden Product AD]"
                    "(../../02.architecture/01.descriptions/0001-sample.md)"
                ),
            ),
        )
        issues = architecture_archive.findings(fixture)
        self.assertTrue(
            any("ARCHIVE_CONTRACT_REFERENCE" in item for item in issues), issues
        )
        result = self._run_cli(fixture)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("ARCHIVE_CONTRACT_REFERENCE", result.stdout)


if __name__ == "__main__":
    unittest.main()
