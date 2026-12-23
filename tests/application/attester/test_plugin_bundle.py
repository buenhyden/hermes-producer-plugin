"""The Hermes plugin release is explicit, self-contained, and fail closed."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WORKLOAD = Path(__file__).resolve().parents[3] / "producer"
PLUGIN = WORKLOAD / "hermes-plugin"
PUBLISHER = WORKLOAD / "publisher"
PLUGIN_FILES = (
    "__init__.py",
    "operator_file.py",
    "plugin.yaml",
    "report_file.py",
    "run_layout.py",
    "source_transport.py",
    "tools.py",
    "webhook_transport.py",
    "winproc.py",
)
SHARED_FILES = (
    "_private_records_nt.py",
    "_private_records_posix.py",
    "acl_policy.py",
    "gateway_receipt.py",
    "home.py",
    "private_records.py",
    "secret_file.py",
    "source_check.py",
    "source_collection.py",
    "source_fetch.py",
    "winfs.py",
)


def copy_bundle(root, *, missing=None):
    package = root / "research_report"
    package.mkdir(parents=True)
    for name in PLUGIN_FILES:
        if name != missing:
            shutil.copyfile(PLUGIN / name, package / name)
    for name in SHARED_FILES:
        if name != missing:
            shutil.copyfile(PUBLISHER / name, package / name)
    return package


class PluginBundleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def run_isolated(self, code):
        return subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                f"import sys; sys.path.insert(0, {str(self.root)!r}); {code}",
            ],
            capture_output=True,
            check=False,
            text=True,
        )

    def test_full_bundle_imports_and_registers_both_tools(self):
        package = copy_bundle(self.root)
        expected = {
            name: hashlib.sha256(
                ((PLUGIN if name in PLUGIN_FILES else PUBLISHER) / name).read_bytes()
            ).hexdigest()
            for name in (*PLUGIN_FILES, *SHARED_FILES)
        }
        actual = {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in package.iterdir()
        }
        self.assertEqual(actual, expected)
        code = (
            "import research_report as plugin; "
            "C=type('C',(),{'register_tool':lambda s,**k: print(k['name'])}); "
            "plugin.register(C())"
        )
        result = self.run_isolated(code)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["collect_research_source", "submit_research_report"],
        )

    def test_missing_shared_module_is_rejected_in_isolated_bundle(self):
        copy_bundle(self.root, missing="source_collection.py")
        result = self.run_isolated(
            "import research_report.tools as tools; tools._modules()"
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("source_collection", result.stderr)

    def test_flat_bundle_supervisor_starts_isolated_child(self):
        copy_bundle(self.root / "with-hyphen")
        result = self.run_isolated(
            f"import sys; sys.path.insert(0, {str(self.root / 'with-hyphen')!r}); "
            "import json; import research_report.source_transport as t; "
            "v=json.loads(t._run('https://127.0.0.1/')); print(v['reason'])"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(result.stdout.strip(), {"address", "dns"})

    def test_bundle_list_matches_plugin_folder(self):
        present = sorted(p.name for p in PLUGIN.iterdir() if p.is_file())
        self.assertEqual(present, sorted(PLUGIN_FILES))

    def test_bundle_list_matches_the_release_builder(self):
        sys.path.insert(0, str(WORKLOAD.parent))
        from build_review_bundle import MEMBERS

        self.assertEqual(
            MEMBERS,
            {name: "hermes-plugin" for name in PLUGIN_FILES}
            | {name: "publisher" for name in SHARED_FILES},
        )


if __name__ == "__main__":
    unittest.main()
