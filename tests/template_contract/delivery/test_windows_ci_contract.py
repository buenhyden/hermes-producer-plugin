"""Windows portability checks must participate in the PR result."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


class WindowsCiContractTests(unittest.TestCase):
    def test_windows_checks_are_required_by_ci_result(self):
        workflow = yaml.safe_load(
            (ROOT / ".github/workflows/ci-global.yml").read_text(encoding="utf-8")
        )
        job = workflow["jobs"]["windows-validation"]
        self.assertEqual(job["runs-on"], "windows-2022")
        self.assertEqual(job["timeout-minutes"], 30)
        self.assertEqual(job["permissions"], {"contents": "read"})
        command = "\n".join(step.get("run", "") for step in job["steps"])
        self.assertIn("scripts/setup/validation-env.py install --apply", command)
        self.assertIn("windows-managed\\venv\\Scripts", command)
        self.assertIn("GITHUB_PATH", command)
        self.assertIn("test_windows_python_runner", command)
        self.assertIn("test_validation_env_windows", command)
        self.assertIn("test_windows_installation_atomic", command)
        self.assertIn("test_windows_process_job", command)
        self.assertIn("test_security_contracts", command)
        self.assertIn("test_build_review_bundle", command)
        self.assertIn("prepare_ci_shared.py", command)
        self.assertIn("run_windows_bundle_tests.py", command)
        self.assertIn("3.13", str(job["steps"]))
        result = workflow["jobs"]["ci-result"]
        self.assertIn("windows-validation", result["needs"])
        self.assertIn("needs.windows-validation.result", str(result["steps"]))
