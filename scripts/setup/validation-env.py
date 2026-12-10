#!/usr/bin/env python3
"""Manage the workspace-owned validation toolset.

`doctor` reports the host, the workspace
toolset and owned runs; it changes nothing. `install`, `update` and `remove`
manage one virtual environment in the Git-ignored `.workspace-env/` of the
main worktree from the committed hash lock, only with `--apply`; they never
touch global, user-site or shell configuration. On Linux, `cleanup` recovers
owned run directories left by earlier isolated validation executions.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import platform
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
if os.name != "nt":
    from execution_resources import (
        HOST_BUDGET,
        MAX_RUNS,
        ResourceError,
        binding,
        pool_path,
        recover,
    )
    from validation_env_support import (
        EnvError,
        git,
        hold_lock,
        lock_free,
        private_dir,
        read_marker,
        remove_owned,
        write_marker,
    )

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ENV_DIR = ".workspace-env"
VENV = "venv"
LOCK = Path(__file__).with_name("validation-env.lock")
TOOLS = ("pre-commit", "detect-secrets-hook", "ruff", "yamllint")
INSTALL_TIMEOUT = 900
SIGNALS = tuple(
    getattr(signal, name)
    for name in ("SIGTERM", "SIGINT", "SIGHUP")
    if hasattr(signal, name)
)


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main_root(cwd: Path) -> Path:
    common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(common).parent


def workspace_id(root: Path) -> str:
    return hashlib.sha256(str(root).encode()).hexdigest()[:12]


def runs_base() -> Path:
    base = os.environ.get("VALIDATION_ENV_RUNS") or tempfile.gettempdir()
    return Path(base) / f"project-template-env-{os.getuid()}"


class _Stop(Exception):
    pass


def _raise_stop(*_: object) -> None:
    raise _Stop


@contextlib.contextmanager
def _stoppable():
    """Turn termination signals into `_Stop` so cleanup runs; restore them afterwards."""
    # A signal the caller ignores, such as SIGHUP under nohup, stays ignored.
    active = [s for s in SIGNALS if signal.getsignal(s) is not signal.SIG_IGN]
    previous = {s: signal.signal(s, _raise_stop) for s in active}
    try:
        yield
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


@contextlib.contextmanager
def _shielded():
    """Hold termination signals while removal runs, so a second signal cannot strand it."""
    blocked = signal.pthread_sigmask(signal.SIG_BLOCK, SIGNALS)
    try:
        yield
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, blocked)


# --- workspace toolset -------------------------------------------------------


def venv_path(root: Path) -> Path:
    return root / ENV_DIR / VENV


def _tool_versions(venv: Path) -> dict:
    versions: dict = {}
    probe = "import importlib.metadata as m; print(m.version('PyYAML'), m.version('jsonschema'))"
    checks = [(t, [str(venv / "bin" / t), "--version"]) for t in TOOLS]
    checks.append(("yaml jsonschema", [str(venv / "bin" / "python"), "-c", probe]))
    for name, argv in checks:
        try:
            result = subprocess.run(
                argv, capture_output=True, text=True, timeout=60, check=False
            )
        except OSError:
            # A script whose interpreter is gone cannot run: the tool is missing.
            versions[name] = None
            continue
        lines = (result.stdout or result.stderr).strip().splitlines()
        versions[name] = lines[-1] if result.returncode == 0 and lines else None
    return versions


def env_state(root: Path) -> dict:
    venv = venv_path(root)
    marker = read_marker(venv) if venv.is_dir() else None
    owned = bool(marker and marker.get("workspace") == workspace_id(root))
    lock = _sha256(LOCK)
    tools = _tool_versions(venv) if owned else {}
    healthy = bool(tools) and all(v is not None for v in tools.values())
    return {
        "path": str(venv),
        "installed": owned,
        "foreign": venv.exists() and not owned,
        "lock_sha256": lock,
        "matches_lock": bool(
            owned and healthy and marker and marker.get("lock_sha256") == lock
        ),
        "installed_at": marker.get("installed_at") if owned and marker else None,
        "tools": tools,
    }


def _pip_env() -> dict:
    """Ignore user pip configuration and caches so nothing outside the venv changes."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("PIP_")}
    env.update(
        PIP_CONFIG_FILE=os.devnull,
        PIP_NO_CACHE_DIR="1",
        PIP_DISABLE_PIP_VERSION_CHECK="1",
    )
    env.pop("PYTHONUSERBASE", None)
    return env


def _base_interpreter() -> Path:
    """Build the Linux toolset using a system interpreter under /usr."""
    base = Path(getattr(sys, "_base_executable", sys.executable)).resolve()
    if not base.is_relative_to("/usr"):
        raise EnvError(
            "ENV_INTERPRETER", f"{base} is outside /usr; run with the system python3"
        )
    return base


def _recover(root: Path) -> None:
    """Restore an owned leftover of an install that was killed before its rollback.

    Called only under the toolset lock. Leftovers are dropped only once a
    complete venv of this workspace is in place, so the last good copy is
    never lost.
    """
    base, venv = root / ENV_DIR, venv_path(root)
    mine = workspace_id(root)
    leftovers = sorted(base.glob(f"{VENV}.old-*"), key=lambda p: p.stat().st_mtime)
    ours = [p for p in leftovers if (read_marker(p) or {}).get("workspace") == mine]
    if not ours:
        return
    current = read_marker(venv) if venv.is_dir() and not venv.is_symlink() else None
    complete = bool(
        current and current.get("workspace") == mine and current.get("lock_sha256")
    )
    if not complete:
        if venv.is_symlink():
            return
        # An owned leftover proves our install was interrupted: the partial venv,
        # even one killed before its marker was written, is ours to discard.
        if current is None or current.get("workspace") == mine:
            shutil.rmtree(venv, ignore_errors=True)
        if venv.exists():
            return
        ours.pop().rename(venv)
    for path in ours:
        shutil.rmtree(path, ignore_errors=True)


def install(cwd: Path, apply: bool, update: bool = False) -> dict:
    root = main_root(cwd)
    if not apply:
        return _install(root, False, update)
    held = hold_lock(private_dir(root / ENV_DIR))
    if held is None:
        raise EnvError("ENV_BUSY", "a run or another install is using the toolset")
    try:
        if recover(pool_path(), workspace_id(root))["blocked"]:
            raise EnvError("ENV_BUSY", "owned execution resources have not stopped")
        _recover(root)
        return _install(root, True, update)
    finally:
        os.close(held)


def _install(root: Path, apply: bool, update: bool) -> dict:
    state = env_state(root)
    if state["foreign"]:
        raise EnvError(
            "ENV_FOREIGN", f"{state['path']} exists but this workspace does not own it"
        )
    if state["matches_lock"] and not update:
        return {"action": "none", "reason": "installed from the current lock", **state}
    plan = {
        "action": "update" if state["installed"] else "install",
        "path": state["path"],
        "lock": str(LOCK),
        "lock_sha256": state["lock_sha256"],
        "applied": apply,
    }
    if not apply:
        return plan
    python = _base_interpreter()
    owner = {"workspace": workspace_id(root), "root": str(root)}
    # A virtual environment is not relocatable: its scripts name its own path.
    # Build it in place and keep the previous one aside until the new one works.
    stage, old = venv_path(root), root / ENV_DIR / f"{VENV}.old-{secrets.token_hex(4)}"
    done = staged = False
    try:
        with _stoppable():
            if stage.exists():
                stage.rename(old)
            # Owned before anything is built, so a kill at any point stays recoverable;
            # it matches the lock only once pip and the tool check have finished.
            stage.mkdir(mode=0o700)
            staged = True
            write_marker(stage, owner)
            made = subprocess.run([str(python), "-m", "venv", str(stage)], capture_output=True,
                                  text=True, timeout=300, check=False)  # fmt: skip
            if made.returncode:
                raise EnvError(
                    "ENV_INSTALL", made.stderr.strip()[-2000:] or "venv failed"
                )
            result = subprocess.run(
                [str(stage / "bin" / "python"), "-m", "pip", "install", "--require-hashes",
                 "--no-deps", "--only-binary=:all:", "--no-input", "-r", str(LOCK)],
                env=_pip_env(), capture_output=True, text=True, timeout=INSTALL_TIMEOUT,
                check=False,
            )  # fmt: skip
            if result.returncode:
                raise EnvError(
                    "ENV_INSTALL", (result.stderr or result.stdout).strip()[-2000:]
                )
            missing = [t for t, v in _tool_versions(stage).items() if v is None]
            if missing:
                raise EnvError(
                    "ENV_INSTALL", f"installed toolset lacks {', '.join(missing)}"
                )
            write_marker(stage, {**owner, "lock_sha256": state["lock_sha256"],
                                 "installed_at": _now(), "python": platform.python_version()})  # fmt: skip
            done = True
    except _Stop:
        raise EnvError(
            "ENV_STOPPED", "the install was stopped; the previous toolset was kept"
        ) from None
    finally:
        with _shielded():
            if done:
                shutil.rmtree(old, ignore_errors=True)
            else:
                # Only a stage this install created is discarded; a stop before the
                # rename leaves the previous venv where it was.
                if staged:
                    shutil.rmtree(stage, ignore_errors=True)
                if old.exists() and not stage.exists():
                    old.rename(stage)
    return {**plan, **env_state(root)}


def remove(cwd: Path, apply: bool) -> dict:
    root = main_root(cwd)
    state = env_state(root)
    if state["foreign"]:
        raise EnvError(
            "ENV_FOREIGN", f"{state['path']} exists but this workspace does not own it"
        )
    plan = {"action": "remove" if state["installed"] else "none", "path": state["path"],
            "applied": apply}  # fmt: skip
    if apply and state["installed"]:
        held = hold_lock(root / ENV_DIR)
        if held is None:
            raise EnvError("ENV_BUSY", "a run or an install is using the toolset")
        try:
            if recover(pool_path(), workspace_id(root))["blocked"]:
                raise EnvError("ENV_BUSY", "owned execution resources have not stopped")
            shutil.rmtree(venv_path(root))
            for leftover in (root / ENV_DIR).glob(f"{VENV}.old-*"):
                if (read_marker(leftover) or {}).get("workspace") == workspace_id(root):
                    shutil.rmtree(leftover)
        finally:
            os.close(held)
        with contextlib.suppress(OSError):
            (root / ENV_DIR / "lock").unlink()
            (root / ENV_DIR).rmdir()
    return plan


# --- runs --------------------------------------------------------------------


def owned_runs(root: Path) -> list[dict]:
    base = runs_base()
    found: list[dict] = []
    if not base.is_dir() or base.is_symlink():
        return found
    for directory in sorted(base.iterdir()):
        if directory == pool_path():
            continue
        marker = read_marker(directory) if directory.is_dir() else None
        if not marker:
            found.append({"run": directory.name, "owner": None, "state": "unmarked"})
            continue
        if marker.get("workspace") != workspace_id(root):
            found.append({"run": directory.name, "owner": "other", "state": "foreign"})
            continue
        # The lock describes the caller; resource recovery separately verifies children.
        state = "orphan" if lock_free(directory) else "running"
        found.append({"run": directory.name, "owner": "this", "state": state,
                      "created_at": marker.get("created_at")})  # fmt: skip
    return found


def cleanup(cwd: Path, apply: bool) -> dict:
    """Remove this workspace's orphaned runs; never an unmarked or foreign directory."""
    root = main_root(cwd)
    recovery = (
        recover(pool_path(), workspace_id(root), owned_root=runs_base())
        if apply
        else {"blocked_paths": []}
    )
    runs = owned_runs(root)
    orphans = [r["run"] for r in runs if r["state"] == "orphan"]
    removed = []
    for name in orphans if apply else []:
        directory = runs_base() / name
        if any(Path(p).is_relative_to(directory) for p in recovery["blocked_paths"]):
            continue
        held = hold_lock(directory)
        if held is None:
            continue
        try:
            if remove_owned(directory, workspace_id(root)):
                removed.append(name)
        finally:
            os.close(held)
    if apply:
        recovery["after_cleanup"] = recover(
            pool_path(), workspace_id(root), owned_root=runs_base()
        )
    return {
        "runs": runs,
        "orphans": orphans,
        "removed": removed,
        "applied": apply,
        "resource_recovery": recovery,
    }


def doctor(cwd: Path) -> dict:
    root = main_root(cwd)
    meminfo: dict[str, int] = {}
    with contextlib.suppress(OSError, ValueError):
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, value = line.split(":", 1)
            meminfo[key] = int(value.split()[0])
    os_name = None
    with contextlib.suppress(OSError):
        os_name = platform.freedesktop_os_release().get("PRETTY_NAME")
    usage = shutil.disk_usage(root)
    return {
        "workspace": {"root": str(root), "id": workspace_id(root), **binding(cwd)},
        "host": {
            "os": os_name,
            "kernel": platform.release(),
            "arch": platform.machine(),
            "cpus": os.cpu_count(),
            "memory_gib": round(meminfo.get("MemTotal", 0) / 2**20, 1),
            "available_gib": round(meminfo.get("MemAvailable", 0) / 2**20, 1),
            "disk_free_gib": round(usage.free / 2**30, 1),
            "python": platform.python_version(),
        },
        "container_runtime": {"docker": shutil.which("docker"), "used": False},
        "toolset": env_state(root),
        "runs": owned_runs(root),
        "resources": {
            "pool": str(pool_path()),
            "aggregate": {
                "cpu": HOST_BUDGET.cpu,
                "memory_bytes": HOST_BUDGET.memory_bytes,
                "disk_bytes": HOST_BUDGET.disk_bytes,
                "max_runs": MAX_RUNS,
            },
            "disk_enforcement": "owned-path-monitor",
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor")
    for name in ("install", "update", "remove", "cleanup"):
        commands.add_parser(name).add_argument("--apply", action="store_true")
    commands.add_parser("_validate", add_help=False).add_argument(
        "arguments", nargs=argparse.REMAINDER
    )
    args = parser.parse_args(argv)
    if os.name == "nt":
        from windows_validation_env import dispatch

        return dispatch(args, LOCK)
    if args.command == "_validate":
        print("ERROR: native Windows validation route is unavailable", file=sys.stderr)
        return 2
    cwd = Path.cwd()
    try:
        if args.command == "doctor":
            result, code = doctor(cwd), 0
        elif args.command in ("install", "update"):
            result, code = install(cwd, args.apply, args.command == "update"), 0
        elif args.command == "remove":
            result, code = remove(cwd, args.apply), 0
        elif args.command == "cleanup":
            result, code = cleanup(cwd, args.apply), 0
    except (EnvError, ResourceError) as error:
        print(json.dumps({"error": error.code, "message": str(error)}), file=sys.stderr)
        return 2
    except (OSError, subprocess.SubprocessError) as error:
        print(
            json.dumps({"error": "ENV_UNAVAILABLE", "message": str(error)}),
            file=sys.stderr,
        )
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
