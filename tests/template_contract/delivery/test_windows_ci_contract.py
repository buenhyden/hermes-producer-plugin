"""Windows Producer and portability checks must participate in the PR result."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


class WindowsCiContractTests(unittest.TestCase):
    def test_windows_checks_are_required_by_ci_result(self):
        workflow = yaml.safe_load(
            (ROOT / ".github/workflows/ci-global.yml").read_text(encoding="utf-8")
        )
        scope = workflow["jobs"]["pr-scope"]
        self.assertEqual(scope["runs-on"], "ubuntu-24.04")
        self.assertEqual(
            scope["outputs"],
            {
                "producer_required": "${{ steps.scope.outputs.producer_required }}",
                "portability_required": "${{ steps.scope.outputs.portability_required }}",
            },
        )
        scope_cmd = "\n".join(step.get("run", "") for step in scope["steps"])
        self.assertIn("PR Review Triage Summary", scope_cmd)
        self.assertIn("Locked-File Alert", scope_cmd)
        self.assertIn("is_non_code_size_path", scope_cmd)
        self.assertIn("root_governance_docs", scope_cmd)

        producer = workflow["jobs"]["windows-producer"]
        self.assertEqual(producer["runs-on"], "windows-2022")
        self.assertEqual(producer["timeout-minutes"], 20)
        self.assertEqual(producer["permissions"], {"contents": "read"})
        self.assertEqual(producer["needs"], "pr-scope")
        self.assertEqual(
            producer["if"],
            "${{ needs.pr-scope.result == 'success' && needs.pr-scope.outputs.producer_required == 'true' }}",
        )
        producer_cmd = "\n".join(step.get("run", "") for step in producer["steps"])
        self.assertNotIn(
            "scripts/setup/validation-env.py install --apply", producer_cmd
        )
        self.assertIn("scripts/qa/run-producer-tests.py", producer_cmd)
        self.assertIn("--tier all --sacl --coverage", producer_cmd)
        self.assertIn("coverage/producer-coverage.xml", producer_cmd)
        privileged = [
            step
            for step in producer["steps"]
            if step.get("name")
            == "Run Windows Producer tests with coverage and privileged SACL"
        ]
        self.assertEqual(len(privileged), 1)
        self.assertEqual(
            privileged[0].get("env"),
            {
                "HERMES_REQUIRE_PRIVILEGED_NTFS": "1",
                "PYTHONPATH": "${{ runner.temp }}\\cov-lib",
                "COVERAGE_THRESHOLD": "${{ vars.COVERAGE_THRESHOLD || '75' }}",
            },
        )
        self.assertNotIn("hy-home.docker", producer_cmd)
        self.assertIn("run_windows_bundle_tests.py", producer_cmd)
        setup = [
            step for step in producer["steps"] if step.get("name") == "Set up Python"
        ]
        self.assertEqual(len(setup), 1)
        self.assertEqual(setup[0]["with"]["python-version"], "3.12")
        runners = [
            step
            for step in producer["steps"]
            if "run_windows_bundle_tests.py" in step.get("run", "")
        ]
        self.assertEqual(len(runners), 1)

        attester = workflow["jobs"]["linux-attester"]
        self.assertEqual(attester["runs-on"], "ubuntu-24.04")
        self.assertEqual(attester["permissions"], {"contents": "read"})
        self.assertEqual(attester["if"], producer["if"])
        self.assertNotIn("secrets.", str(attester))
        attester_cmd = "\n".join(step.get("run", "") for step in attester["steps"])
        self.assertIn("--require-hashes", attester_cmd)
        self.assertIn("--tier attester", attester_cmd)

        portability = workflow["jobs"]["windows-portability"]
        self.assertEqual(portability["runs-on"], "windows-2022")
        self.assertEqual(portability["timeout-minutes"], 25)
        self.assertEqual(portability["permissions"], {"contents": "read"})
        self.assertEqual(portability["needs"], "pr-scope")
        self.assertEqual(
            portability["if"],
            "${{ needs.pr-scope.result == 'success' && needs.pr-scope.outputs.portability_required == 'true' }}",
        )
        port_cmd = "\n".join(step.get("run", "") for step in portability["steps"])
        self.assertIn("scripts/setup/validation-env.py install --apply", port_cmd)
        self.assertIn("windows-managed\\venv\\Scripts", port_cmd)
        self.assertIn("GITHUB_PATH", port_cmd)
        for mod in (
            "test_windows_python_runner",
            "test_validation_env_windows",
            "test_windows_installation_atomic",
            "test_windows_process_job",
            "test_security_contracts",
            "test_windows_ci_contract",
            "test_protected_branch_push",
            "test_native_push_guard.StdinTests",
            "test_ci_quality_declarations",
            "test_run_producer_tests",
            "test_portable_runtime",
        ):
            self.assertIn(mod, port_cmd)

        result = workflow["jobs"]["ci-result"]
        self.assertIn("pr-scope", result["needs"])
        self.assertIn("windows-producer", result["needs"])
        self.assertIn("linux-attester", result["needs"])
        self.assertIn("needs.linux-attester.result", str(result["steps"]))
        self.assertIn("windows-portability", result["needs"])
        self.assertIn("needs.windows-producer.result", str(result["steps"]))
        self.assertIn("needs.windows-portability.result", str(result["steps"]))
        self.assertIn("needs.pr-scope.outputs.producer_required", str(result["steps"]))
        self.assertIn(
            "needs.pr-scope.outputs.portability_required", str(result["steps"])
        )
