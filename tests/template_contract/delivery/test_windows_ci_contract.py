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
        self.assertIn("test_verify_review_bundle", command)
        self.assertIn("test_verify_installed_producer", command)
        self.assertIn("test_windows_producer_filesystem", command)
        self.assertIn("test_producer_transaction_recovery", command)
        self.assertIn("test_producer_transaction_journal", command)
        self.assertIn("test_install_producer_windows", command)
        privileged = [
            step
            for step in job["steps"]
            if step.get("name") == "Verify privileged SACL copy and restore"
        ]
        self.assertEqual(len(privileged), 1)
        self.assertEqual(set(privileged[0]), {"name", "env", "run"})
        self.assertEqual(
            privileged[0].get("env"), {"HERMES_REQUIRE_PRIVILEGED_NTFS": "1"}
        )
        self.assertEqual(
            privileged[0].get("run"),
            "python -m unittest test_install_producer_windows.PrivilegedSaclCopyTests",
        )
        self.assertIn("prepare_ci_shared.py", command)
        self.assertIn("run_windows_bundle_tests.py", command)
        setup = [step for step in job["steps"] if step.get("name") == "Set up Python"]
        self.assertEqual(len(setup), 1)
        self.assertEqual(setup[0]["with"]["python-version"], "3.12")
        runners = [
            step
            for step in job["steps"]
            if "run_windows_bundle_tests.py" in step.get("run", "")
        ]
        self.assertEqual(len(runners), 1)
        result = workflow["jobs"]["ci-result"]
        self.assertIn("windows-validation", result["needs"])
        self.assertIn("needs.windows-validation.result", str(result["steps"]))
