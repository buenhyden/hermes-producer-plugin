"""Windows Producer and portability checks must participate in the PR result."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))

import repo_metadata  # noqa: E402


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

    def run_scope(self, before: dict[str, str], after: dict[str, str]) -> str:
        """Run the workflow's own triage script on one change of a new repository."""
        workflow = yaml.safe_load(
            (ROOT / ".github/workflows/ci-global.yml").read_text(encoding="utf-8")
        )
        step = next(
            step
            for step in workflow["jobs"]["pr-scope"]["steps"]
            if step.get("id") == "scope"
        )
        script = step["run"].split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
        # An inherited GIT_DIR would send these commits to another repository.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp, "repo")
            root.mkdir()

            def git(*args: str) -> str:
                return subprocess.run(
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid"]
                    + ["-c", "core.hooksPath=", "-c", "commit.gpgsign=false", *args],
                    cwd=root,
                    env=env,
                    check=True,
                    capture_output=True,
                    text=True,
                ).stdout.strip()

            def commit(files: dict[str, str]) -> str:
                for name, content in files.items():
                    (root / name).parent.mkdir(parents=True, exist_ok=True)
                    (root / name).write_text(content, encoding="utf-8")
                git("add", "-A")
                git("commit", "-qm", "change")
                return git("rev-parse", "HEAD")

            git("init", "-q")
            base = commit(before)
            for name in before.keys() - after.keys():
                (root / name).unlink()
            head = commit(after)
            output, summary = Path(tmp, "output"), Path(tmp, "summary")
            subprocess.run(
                [sys.executable, "-", base, head, str(output)],
                input=script,
                cwd=root,
                env={**env, "GITHUB_STEP_SUMMARY": str(summary), "PYTHONUTF8": "1"},
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            return output.read_text("utf-8") + summary.read_text("utf-8")

    def test_scope_reports_a_locked_file_that_is_moved_away(self):
        for locked in ("source-lock.json", "producer/publisher/trust.py"):
            with self.subTest(locked=locked):
                content = "locked content\n" * 20
                text = self.run_scope({locked: content}, {"docs/moved.md": content})
                self.assertIn(f"touched `{locked}`", text)
                self.assertIn("§4):** `high`", text)
                self.assertIn("producer_required=true", text)

    def test_scope_rates_permission_and_release_files_high(self):
        for path in (
            ".agents/hooks.json",
            ".claude/hooks/git-delivery-guard.py",
            ".claude/settings.json",
            ".codex/config.toml",
            ".codex/hooks.json",
            ".github/CODEOWNERS",
            "scripts/setup/versioned-release.py",
        ):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())
                text = self.run_scope({path: "a\n"}, {path: "b\n"})
                self.assertIn("§4):** `high`", text)

    def test_scope_keeps_a_file_name_inside_its_code_span(self):
        text = self.run_scope(
            {"a": "a\n"}, {"a": "a\n", "producer/x`\u202e[y](z).md": "b\n"}
        )
        self.assertIn("touched `producer/x??[y](z).md` —", text)

    def test_scope_counts_a_non_ascii_document_as_a_document(self):
        text = self.run_scope({"a": "a\n"}, {"a": "a\n", "docs/한글.md": "b\n" * 9})
        self.assertIn("0 code LOC, +9 docs/lock LOC", text)

    def test_each_product_and_lock_path_needs_an_owner_line(self):
        section = (ROOT / ".github/CODEOWNERS").read_text(encoding="utf-8")
        section = section.split("# Producer product", 1)[1].split("\n\n", 1)[0]
        paths = [line.split()[0] for line in section.splitlines()[1:]]
        paths.remove("test_*.py")  # SPEC-0066 does not list the root tests.
        self.assertEqual([], repo_metadata.validate_codeowners())
        original = Path.read_text
        for path in paths:

            def without(self: Path, *args: object, **kwargs: object) -> str:
                text = original(self, *args, **kwargs)
                if self.name != "CODEOWNERS":
                    return text
                lines = text.splitlines(keepends=True)
                return "".join(x for x in lines if x.split()[:1] != [path])

            with self.subTest(path=path), patch.object(Path, "read_text", without):
                errors = repo_metadata.validate_codeowners()
                self.assertTrue(any(f"`{path}`" in error for error in errors), errors)

    def test_owner_check_fails_without_a_readable_identity(self):
        with patch.object(repo_metadata, "load_identity", side_effect=ValueError("x")):
            errors = repo_metadata.validate_codeowners()
        self.assertTrue(any("identity" in error for error in errors), errors)

    def test_a_later_catch_all_owner_line_is_rejected(self):
        original = Path.read_text
        for rule in ("* @other", "*", "**", "/** @other", "/**/* @other", "*/**"):

            def with_line(self: Path, *args: object, **kwargs: object) -> str:
                text = original(self, *args, **kwargs)
                if self.name != "CODEOWNERS":
                    return text
                return f"{text}\n{rule}\n"

            with (
                self.subTest(rule=rule),
                patch.object(Path, "read_text", with_line),
            ):
                errors = repo_metadata.validate_codeowners()
                self.assertTrue(any("catch-all" in error for error in errors), errors)
