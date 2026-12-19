"""Run the Producer's migrated Native Windows suite from a disposable source copy."""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

SUITE = Path(__file__).resolve().parent
REPOSITORY = SUITE.parents[2]


def _check_native_stack() -> None:
    with (SUITE / "test-stack.toml").open("rb") as source:
        stack = tomllib.load(source)["producer-tests"]
    if stack["framework"] != "unittest" or stack["source-lock"] != "source-lock.json":
        raise RuntimeError("unknown Producer test stack")
    if sys.platform != stack["platform"] or sys.version_info[:2] < tuple(
        stack["minimum-python"]
    ):
        minimum = ".".join(str(part) for part in stack["minimum-python"])
        raise RuntimeError(f"requires native Windows Python {minimum} or newer")


def _loopback_only(event: str, args: tuple) -> None:
    if event in {"socket.connect", "socket.bind", "socket.sendto"}:
        address = args[-1]
        host = address[0] if isinstance(address, tuple) and address else None
    elif event in {
        "socket.getaddrinfo",
        "socket.gethostbyname",
        "socket.gethostbyaddr",
    }:
        host = args[0]
    else:
        return
    try:
        local = isinstance(host, str) and ipaddress.ip_address(host).is_loopback
    except ValueError:
        local = False
    if not local:
        raise PermissionError("suite_parent_requires_literal_loopback")


def _test_ids(node):
    if isinstance(node, unittest.TestSuite):
        for child in node:
            yield from _test_ids(child)
    else:
        yield node.id()


def _child(root: Path) -> int:
    _check_native_stack()
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError("requires native Windows and python -I -B")
    home = Path(os.environ["HERMES_HOME"])
    temp = Path(tempfile.gettempdir())
    if (
        root.is_relative_to(REPOSITORY)
        or not home.is_relative_to(root)
        or not temp.is_relative_to(root)
    ):
        raise RuntimeError("non_disposable_suite_paths")
    if not shutil.which("openssl"):
        raise RuntimeError("openssl is required for the Native loopback TLS tests")
    sys.addaudithook(_loopback_only)
    sys.path.insert(0, str(SUITE))
    tests = unittest.defaultTestLoader.discover(str(SUITE), top_level_dir=str(SUITE))
    discovered = list(_test_ids(tests))
    if not discovered or len(set(discovered)) != len(discovered):
        raise RuntimeError("missing or duplicate discovered tests")
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    summary = {
        "native": sys.platform,
        "tests": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "expected_failures": len(result.expectedFailures),
        "unexpected_successes": len(result.unexpectedSuccesses),
        "discovered_ids": sorted(discovered),
        "scope": "isolated flat package; synthetic transport and loopback TLS only",
    }
    print(json.dumps(summary, sort_keys=True), flush=True)
    if result.skipped:
        print(
            "NOTE: Native bundle tests fail closed on skipped tests. "
            "On local Windows hosts, enable Developer Mode or run from an "
            "elevated shell so symlink/junction tests execute.",
            file=sys.stderr,
            flush=True,
        )
    return (
        0
        if result.wasSuccessful()
        and not result.skipped
        and not result.expectedFailures
        and result.testsRun == len(discovered)
        else 1
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shared-dir", type=Path)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--git-usr-bin", type=Path)
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args()
    if args.child:
        return _child(args.scratch)
    _check_native_stack()
    if not args.shared_dir or not args.git_usr_bin:
        parser.error(
            "requires Native Windows, verified shared directory and Git usr/bin"
        )
    # Caller names an existing disposable root. Never use the actual profile.
    outer = args.scratch.resolve(strict=True)
    if (
        outer != args.scratch
        or not outer.is_dir()
        or outer == Path.home()
        or outer.is_relative_to(REPOSITORY)
    ):
        parser.error(
            "use an absolute disposable scratch directory outside the checkout"
        )
    run = Path(tempfile.mkdtemp(prefix="rr-isolated-", dir=outer))

    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {"SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "USERNAME", "USERDOMAIN"}
    }
    # Retain OS executables without inheriting Git/Hermes/credential settings.
    env["PATH"] = os.pathsep.join(
        (
            str(Path(env["SYSTEMROOT"]) / "System32"),
            str(args.git_usr_bin.resolve(strict=True)),
        )
    )
    for name in (
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "LOCALAPPDATA",
        "TEMP",
        "TMP",
        "TMPDIR",
        "HERMES_HOME",
    ):
        child_dir = run / name.lower()
        child_dir.mkdir()
        env[name] = str(child_dir)
    env["RR_TEST_SHARED_DIR"] = str(args.shared_dir.resolve(strict=True))
    return subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-X",
            "utf8",
            str(Path(__file__).resolve()),
            "--child",
            "--scratch",
            str(run),
        ],
        cwd=run,
        env=env,
        check=False,
        stdin=subprocess.DEVNULL,
        timeout=180,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
