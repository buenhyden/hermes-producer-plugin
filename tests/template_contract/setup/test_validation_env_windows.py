"""Validation environment CLI and native Windows toolset contracts."""

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/setup/validation-env.py"
sys.path[:0] = [str(ROOT / "scripts/lib"), str(SCRIPT.parent)]


class ValidationEnvCliTests(unittest.TestCase):
    def test_retired_isolation_commands_are_not_offered(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("selftest", result.stdout)
        self.assertNotIn(",run,", result.stdout)
        for command in ("run", "selftest"):
            with self.subTest(command=command):
                retired = subprocess.run(
                    [sys.executable, str(SCRIPT), command],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=False,
                )
                self.assertEqual(retired.returncode, 2)
                self.assertIn("invalid choice", retired.stderr)


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class WindowsValidationEnvTests(unittest.TestCase):
    def test_acl_inspection_has_bounded_hosted_runner_timeout(self):
        import windows_validation_env as module

        response = json.dumps(
            {
                "owner_is_current": True,
                "untrusted_write": False,
                "inheritance_protected": True,
            }
        )
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(
                module.subprocess,
                "run",
                return_value=subprocess.CompletedProcess([], 0, stdout=response),
            ) as run,
        ):
            self.assertEqual(
                module.inspect_acl(Path(directory))["status"], "unverified"
            )
        self.assertEqual(run.call_args.kwargs["timeout"], 120)

        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(
                module.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired(["sensitive command"], 120),
            ),
        ):
            result = module.inspect_acl(Path(directory))
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["reason"], "NTFS ACL inspection timed out")

    def test_private_directory_creation_has_bounded_hosted_runner_timeout(self):
        import windows_validation_env as module

        with patch.object(
            module.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)
        ) as run:
            module._make_private(Path("toolset"))
        self.assertEqual(run.call_args.kwargs["timeout"], 120)

    def test_unavailable_error_reports_codes_without_sensitive_text(self):
        import windows_validation_env as module

        output = io.StringIO()
        error = PermissionError(13, "sensitive path or command")
        with (
            patch.object(module, "install", side_effect=error),
            patch("sys.stderr", output),
        ):
            self.assertEqual(
                module.dispatch(
                    SimpleNamespace(command="install", apply=True), Path("lock")
                ),
                2,
            )
        result = json.loads(output.getvalue())
        self.assertEqual(result["detail"]["errno"], 13)
        self.assertNotIn("sensitive", output.getvalue())

        output = io.StringIO()
        error = subprocess.TimeoutExpired(["sensitive command"], 30)
        with (
            patch.object(module, "install", side_effect=error),
            patch("sys.stderr", output),
        ):
            self.assertEqual(
                module.dispatch(
                    SimpleNamespace(command="install", apply=True), Path("lock")
                ),
                2,
            )
        self.assertEqual(json.loads(output.getvalue())["detail"]["timeout_seconds"], 30)
        self.assertNotIn("sensitive", output.getvalue())

    def test_acl_diagnostic_recognizes_a_protected_directory(self):
        spec = importlib.util.spec_from_file_location(
            "windows_validation_acl", SCRIPT.parent / "windows_validation_env.py"
        )
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        powershell = (
            Path(os.environ["SystemRoot"])
            / "System32/WindowsPowerShell/v1.0/powershell.exe"
        )
        script = r"""
$ErrorActionPreference = 'Stop'
$sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = New-Object System.Security.AccessControl.DirectorySecurity
$acl.SetOwner($sid)
$acl.SetAccessRuleProtection($true, $false)
foreach ($item in @($sid.Value, 'S-1-5-18', 'S-1-5-32-544')) {
    $principal = New-Object System.Security.Principal.SecurityIdentifier($item)
    $rule = New-Object System.Security.AccessControl.FileSystemAccessRule($principal, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
    $acl.AddAccessRule($rule)
}
if ($env:WS_TEST_BROAD -eq '1') {
    $principal = New-Object System.Security.Principal.SecurityIdentifier('S-1-5-11')
    $rule = New-Object System.Security.AccessControl.FileSystemAccessRule($principal, 'Modify', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
    $acl.AddAccessRule($rule)
}
[System.IO.Directory]::CreateDirectory($env:WS_TEST_ACL_PATH, $acl) | Out-Null
"""
        with tempfile.TemporaryDirectory() as directory:
            for broad in (False, True):
                with self.subTest(broad=broad):
                    path = Path(directory) / str(broad)
                    env = {
                        **os.environ,
                        "WS_TEST_ACL_PATH": str(path),
                        "WS_TEST_BROAD": str(int(broad)),
                    }
                    subprocess.run(
                        [
                            str(powershell),
                            "-NoProfile",
                            "-NonInteractive",
                            "-Command",
                            script,
                        ],
                        env=env,
                        capture_output=True,
                        check=True,
                    )
                    report = module.inspect_acl(path)
                    self.assertEqual(
                        report["status"], "broad_write" if broad else "unverified"
                    )
                    self.assertTrue(report["owner_is_current"])
                    self.assertTrue(report["inheritance_protected"])
                    self.assertEqual(report["untrusted_write"], broad)

    def test_acl_diagnostic_never_treats_uninspected_parent_as_safe(self):
        spec = importlib.util.spec_from_file_location(
            "windows_validation_env_test", SCRIPT.parent / "windows_validation_env.py"
        )
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            for output, expected in (
                (
                    '{"owner_is_current":true,"untrusted_write":true,"inheritance_protected":false}',
                    "broad_write",
                ),
                (
                    '{"owner_is_current":true,"untrusted_write":false,"inheritance_protected":true}',
                    "unverified",
                ),
                ("invalid JSON", "unknown"),
            ):
                with (
                    self.subTest(expected=expected),
                    patch.object(
                        module.subprocess,
                        "run",
                        return_value=SimpleNamespace(returncode=0, stdout=output),
                    ),
                    patch.dict(module.os.environ, {"SystemRoot": r"C:\Windows"}),
                ):
                    self.assertEqual(module.inspect_acl(path)["status"], expected)

    def test_doctor_reports_toolset_status(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "doctor"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertIn(
            report["toolset"]["parent_acl"]["status"],
            {"absent", "unsafe", "unknown", "broad_write", "unverified"},
        )

    def test_install_does_not_touch_existing_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            existing = root / ".workspace-env" / "venv" / "owner.json"
            existing.parent.mkdir(parents=True)
            existing.write_bytes(b"existing environment")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "install", "--apply"],
                cwd=root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stderr)["error"], "ENV_GIT")
            self.assertEqual(existing.read_bytes(), b"existing environment")

    def test_install_preview_does_not_create_a_toolset(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(
                ["git", "init", "-q", str(root)], capture_output=True, check=True
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "install"],
                cwd=root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(json.loads(result.stdout)["applied"])
            self.assertFalse((root / ".workspace-env").exists())

    def test_install_rejects_existing_untrusted_toolset(self):
        with tempfile.TemporaryDirectory(
            prefix="foreign-install-", dir=ROOT
        ) as directory:
            root = Path(directory)
            subprocess.run(
                ["git", "init", "-q", str(root)], capture_output=True, check=True
            )
            existing = root / ".workspace-env" / "windows-managed" / "sentinel"
            existing.parent.mkdir(parents=True)
            existing.write_bytes(b"foreign data")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "install", "--apply"],
                cwd=root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn(
                json.loads(result.stderr)["error"],
                {"ENV_UNSAFE", "ENV_FOREIGN", "ENV_UNAVAILABLE"},
            )
            self.assertEqual(existing.read_bytes(), b"foreign data")

    def test_update_remove_and_cleanup_do_not_touch_existing_environment(self):
        for command in ("update", "remove", "cleanup"):
            with (
                self.subTest(command=command),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                existing = root / ".workspace-env" / "venv" / "owner.json"
                existing.parent.mkdir(parents=True)
                existing.write_bytes(b"existing environment")
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), command, "--apply"],
                    cwd=root,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=False,
                )
                self.assertEqual(result.returncode, 2)
                self.assertEqual(
                    json.loads(result.stderr)["error"],
                    "ENV_UNSUPPORTED" if command == "cleanup" else "ENV_GIT",
                )
                self.assertEqual(existing.read_bytes(), b"existing environment")
