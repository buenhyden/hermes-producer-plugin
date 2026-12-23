#!/usr/bin/env python3
"""Unified tiered test and coverage runner for hermes-producer-plugin.

Provides a single source of truth for local development, pre-push guards,
and hosted Windows CI so test module lists and coverage `--include` scopes
never drift across scripts and workflows.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[2]

PURE_UNIT_TARGETS: tuple[str, ...] = (
    "test_build_review_bundle",
    "test_verify_review_bundle",
    "test_producer_transaction_recovery",
    "test_producer_transaction_journal",
    "test_reuse_licensing",
)

FAST_FS_TARGETS: tuple[str, ...] = (
    "test_verify_installed_producer",
    "test_windows_producer_filesystem",
    "test_install_producer_windows.SaclFixtureTests",
)

UNIT_TARGETS: tuple[str, ...] = (*PURE_UNIT_TARGETS, *FAST_FS_TARGETS)

NTFS_TARGETS: tuple[str, ...] = ("test_install_producer_windows.WindowsStagingTests",)

SACL_TARGETS: tuple[str, ...] = (
    "test_install_producer_windows.PrivilegedSaclCopyTests",
)

ALL_ROOT_MODULES: tuple[str, ...] = (
    "test_build_review_bundle",
    "test_verify_review_bundle",
    "test_verify_installed_producer",
    "test_windows_producer_filesystem",
    "test_producer_transaction_recovery",
    "test_producer_transaction_journal",
    "test_install_producer_windows",
    "test_reuse_licensing",
)

# Linux only; needs the packages of producer/attester/requirements.lock.
ATTESTER_SUITE = "tests/application/attester/run_linux_tests.py"

COVERAGE_INCLUDE_MODULES: tuple[str, ...] = (
    "build_review_bundle.py",
    "verify_review_bundle.py",
    "verify_installed_producer.py",
    "install_producer_windows.py",
    "windows_producer_filesystem.py",
    "producer_transaction_journal.py",
    "producer_transaction_recovery.py",
)


def _bash_executable() -> str:
    if os.name == "nt":
        git_bash = (
            Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
            / "Git/bin/bash.exe"
        )
        if git_bash.is_file():
            return str(git_bash)
    resolved = shutil.which("bash")
    if resolved:
        return resolved
    raise FileNotFoundError("bash executable not found for coverage threshold check")


def targets_for_tier(tier: str) -> tuple[str, ...]:
    if tier == "pure":
        return PURE_UNIT_TARGETS
    if tier == "fs":
        return FAST_FS_TARGETS
    if tier == "unit":
        return UNIT_TARGETS
    if tier == "ntfs":
        return NTFS_TARGETS
    if tier == "sacl":
        return SACL_TARGETS
    if tier == "all":
        return ALL_ROOT_MODULES
    raise ValueError(f"unsupported root test tier: {tier}")


def build_unittest_command(
    tier: str,
    *,
    python_exe: str = sys.executable,
    coverage: bool = False,
    verbose: bool = False,
) -> list[str]:
    targets = targets_for_tier(tier)
    if coverage:
        cmd = [
            python_exe,
            "-m",
            "coverage",
            "run",
            f"--include={','.join(COVERAGE_INCLUDE_MODULES)}",
            "-m",
            "unittest",
        ]
    else:
        cmd = [python_exe, "-m", "unittest"]
    if verbose:
        cmd.append("-v")
    cmd.extend(targets)
    return cmd


def build_bundle_command(
    *,
    scratch: Path,
    git_usr_bin: Path,
    python_exe: str = sys.executable,
) -> list[str]:
    return [
        python_exe,
        "-I",
        "-B",
        "-X",
        "utf8",
        str(ROOT / "tests/application/producer/run_windows_bundle_tests.py"),
        "--scratch",
        str(scratch),
        "--git-usr-bin",
        str(git_usr_bin),
    ]


def build_attester_command(python_exe: str = sys.executable) -> list[str]:
    return [python_exe, "-B", ATTESTER_SUITE]


def _run(cmd: list[str], *, env: dict[str, str], dry_run: bool) -> int:
    if dry_run:
        print("DRY-RUN:", " ".join(cmd))
        return 0
    return subprocess.run(cmd, cwd=ROOT, env=env, check=False).returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tier",
        choices=("pure", "fs", "unit", "ntfs", "sacl", "all", "bundle", "attester"),
        default="unit",
        help="Test tier to execute (default: unit; use pure for zero-NTFS logic tests)",
    )
    parser.add_argument(
        "--sacl",
        action="store_true",
        help="Set HERMES_REQUIRE_PRIVILEGED_NTFS=1 (implied for --tier sacl)",
    )
    parser.add_argument(
        "--coverage",
        action="store_true",
        help="Measure single-pass Cobertura line coverage across root Producer modules",
    )
    parser.add_argument(
        "--xml",
        default="coverage/producer-coverage.xml",
        help="Output path for Cobertura XML report when --coverage is set",
    )
    parser.add_argument(
        "--threshold",
        default="",
        help="Optional coverage percentage threshold enforced via .github/checks/check-coverage.sh",
    )
    parser.add_argument(
        "--scratch", type=Path, help="Disposable scratch dir (--tier bundle)"
    )
    parser.add_argument(
        "--git-usr-bin",
        type=Path,
        default=Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        / "Git/usr/bin",
        help="Git usr/bin directory providing openssl (--tier bundle)",
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    env = os.environ.copy()
    if args.sacl or args.tier == "sacl":
        env["HERMES_REQUIRE_PRIVILEGED_NTFS"] = "1"

    if args.tier == "bundle":
        if not args.scratch:
            parser.error("--tier bundle requires --scratch")
        cmd = build_bundle_command(
            scratch=args.scratch,
            git_usr_bin=args.git_usr_bin,
        )
        return _run(cmd, env=env, dry_run=args.dry_run)

    if args.tier == "attester":
        return _run(build_attester_command(), env=env, dry_run=args.dry_run)

    cmd = build_unittest_command(
        args.tier,
        coverage=args.coverage,
        verbose=args.verbose,
    )
    rc = _run(cmd, env=env, dry_run=args.dry_run)
    if rc != 0 or not args.coverage:
        return rc

    xml_path = Path(args.xml)
    if not args.dry_run:
        (ROOT / xml_path if not xml_path.is_absolute() else xml_path).parent.mkdir(
            parents=True, exist_ok=True
        )
    rc = _run(
        [sys.executable, "-m", "coverage", "xml", "-o", str(xml_path)],
        env=env,
        dry_run=args.dry_run,
    )
    if rc != 0:
        return rc
    rc = _run(
        [sys.executable, "-m", "coverage", "report", "-m"],
        env=env,
        dry_run=args.dry_run,
    )
    if rc != 0 or not args.threshold:
        return rc

    check_env = env.copy()
    check_env["COVERAGE_THRESHOLD"] = str(args.threshold)
    bash_exe = _bash_executable()
    return _run(
        [bash_exe, ".github/checks/check-coverage.sh", str(xml_path)],
        env=check_env,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    raise SystemExit(main())
