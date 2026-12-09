"""DOC-07: a repository path an operations procedure names in code exists."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
for path in (ROOT / "scripts/validation", ROOT / "scripts/lib"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import docs_links  # noqa: E402

RUNBOOK = """# Runbook

## Steps

1. Run `bash scripts/ws.sh validate` and read `docs/05.operations/README.md`.
2. Write the record to `docs/98.archive/03.resolved/` and check `host/etc/hosts`.

```bash
bash scripts/absent-in-fence.sh
```
"""


class OperationsPathSpanTests(unittest.TestCase):
    def findings(self, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ("scripts/ws.sh", "docs/05.operations/README.md"):
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                (root / relative).write_text("x\n", encoding="utf-8")
            runbook = root / "docs/05.operations/03.runbooks/0001-sample.md"
            runbook.parent.mkdir(parents=True, exist_ok=True)
            runbook.write_text(text, encoding="utf-8")
            return docs_links.operations_path_span_findings(root)

    def test_existing_archive_host_and_fenced_paths_pass(self) -> None:
        self.assertEqual([], self.findings(RUNBOOK))

    def test_missing_repository_path_is_reported(self) -> None:
        findings = self.findings(RUNBOOK.replace("scripts/ws.sh", "scripts/gone.sh"))
        self.assertEqual(1, len(findings))
        self.assertIn("scripts/gone.sh", findings[0])

    def test_live_operations_documents_pass(self) -> None:
        self.assertEqual([], docs_links.operations_path_span_findings(ROOT))


if __name__ == "__main__":
    unittest.main()
