#!/usr/bin/env python3
"""Run a Task's work units as parallel workers under leases (Role Activation R15).

Each unit runs its command in a detached Git worktree and an owned systemd scope.
A unit starts only when its dependencies are accepted and it can lease every
owned path and named resource; overlapping units therefore run one after the
other, and each later one starts from the results accepted before it. A lease
carries a fencing token and an expiry: a worker still running at expiry is
stopped and its result is `stale`. A result that changes a path outside the
unit's owned paths, renames included, is `rejected`. A failed, rejected or
stale unit blocks only its dependents. Accepted results are applied, in
acceptance order, to a fresh integration worktree, where the integration
command runs once under the same host admission pool and hard CPU/memory limits.

The caller's tree is never changed: the integrated change is left as a patch
beside the run directory. Worktrees and owned scopes are removed when the
dispatcher exits or is cancelled (SIGTERM or SIGINT, exit 130); after a
dispatcher is killed outright, the next run recovers verified owned resources.
Unmarked or foreign state directories are preserved. Worktrees do not provide
filesystem or network access isolation; disk monitoring covers owned paths.
A unit with `provider` runs a native Claude Code or Codex worker instead of a
command (`provider_workers.py`), only while the briefed request, branch and
HEAD are current, and its result also needs provider success and verification.

Usage: parallel-dispatch.py run <run.json> [--repo DIR] [--state-dir DIR]
"""

from __future__ import annotations

import argparse
import fcntl
import graphlib
import itertools
import json
import math
import os
import posixpath
import re
import shutil
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import provider_workers as workers
from execution_resources import DEFAULT_BUDGET, Budget, Lease, _usage, binding
from execution_resources import pool_path, recover

DEFAULT_STATE = "_workspace/repo-support/dispatch/parallel"
EXIT_CANCELLED = 130
FAILED = {"failed", "rejected", "stale", "blocked", "cancelled"}
# A unit ID names a worktree directory, so it may not leave the run directory.
UNIT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
TAIL = 2000


class PlanError(ValueError):
    pass


def clean_env() -> dict:
    """The caller's environment without `GIT_*`, so no ambient index or repository leaks in."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git_raw(
    cwd: Path, *args: str, input: bytes | None = None, lease: Lease | None = None
) -> bytes:
    command = ["git", *args]
    if lease is None:
        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            input=input,
            env=clean_env(),
            timeout=30,
            check=False,
        )
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    else:
        code, stdout, stderr = lease.run(command, cwd, clean_env(), input)
    if code != 0:
        message = stderr.decode(errors="replace").strip()
        raise RuntimeError(f"git {' '.join(args)}: {message}")
    return stdout


def git(cwd: Path, *args: str, lease: Lease | None = None) -> str:
    return git_raw(cwd, *args, lease=lease).decode()


def bounded_number(value: object, name: str, maximum: int, integer=False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        raise PlanError(f"{name} must be finite and in (0, {maximum}]") from None
    if (
        isinstance(value, bool)
        or not math.isfinite(number)
        or not 0 < number <= maximum
        or (integer and not number.is_integer())
    ):
        raise PlanError(f"{name} must be finite and in (0, {maximum}]")
    return number


def load_plan(path: Path) -> dict:
    plan = json.loads(path.read_text(encoding="utf-8"))
    units = plan.get("units")
    if not isinstance(units, list) or not units:
        raise PlanError("units must be a non-empty list")
    ids = [u.get("id") for u in units]
    if len(set(ids)) != len(ids) or not all(
        isinstance(i, str) and UNIT_ID.fullmatch(i) and i != "integration" for i in ids
    ):
        raise PlanError(
            "unit IDs must be unique, match [A-Za-z0-9][A-Za-z0-9._-]{0,63}, "
            "and not be 'integration'"
        )
    for unit in units:
        command = unit.get("command")
        if "provider" not in unit and (not isinstance(command, list) or not command):
            raise PlanError(f"{unit['id']}: command must be a non-empty argument list")
        for dep in unit.setdefault("depends_on", []):
            if dep not in ids:
                raise PlanError(f"{unit['id']}: unknown dependency {dep}")
        paths = []
        for raw in unit.setdefault("owned_paths", []):
            norm = posixpath.normpath(raw)
            if norm.startswith(("/", "..")) or norm == ".":
                raise PlanError(f"{unit['id']}: owned path {raw} leaves the repository")
            paths.append(norm)
        unit["owned_paths"] = paths
        unit.setdefault("resources", [])
        workers.check_unit(unit)
        unit["timeout"] = bounded_number(unit.get("timeout", 3600), "timeout", 3600)
    try:
        order = list(
            graphlib.TopologicalSorter(
                {u["id"]: set(u["depends_on"]) for u in units}
            ).static_order()
        )
    except graphlib.CycleError as error:
        raise PlanError(f"dependency cycle: {' -> '.join(error.args[1])}") from None
    plan["order"] = order
    workers.check_plan(plan)
    plan["max_workers"] = int(
        bounded_number(plan.get("max_workers", 2), "max_workers", 2, integer=True)
    )
    plan["lease_seconds"] = bounded_number(
        plan.get("lease_seconds", 7200), "lease_seconds", 7200
    )
    plan["integration_timeout"] = bounded_number(
        plan.get("integration_timeout", 3600), "integration_timeout", 3600
    )
    return plan


def _under(path: str, owned: str) -> bool:
    return path == owned or path.startswith(owned + "/")


def overlaps(a: dict, b: dict) -> bool:
    """Units that share a resource or an owned path never run together."""
    if set(a["resources"]) & set(b["resources"]):
        return True
    return any(
        _under(p, q) or _under(q, p) for p in a["owned_paths"] for q in b["owned_paths"]
    )


class Leases:
    """Leases on owned paths and resources, each with a fencing token and expiry."""

    def __init__(self, seconds: float) -> None:
        self.seconds = seconds
        self.tokens = itertools.count(1)
        self.held: dict[str, dict] = {}

    @staticmethod
    def keys(unit: dict) -> list[str]:
        return (
            [f"path:{p}" for p in unit["owned_paths"]]
            + [f"resource:{r}" for r in unit["resources"]]
            + [f"unit:{unit['id']}"]
        )

    def acquire(self, unit: dict, running: list[dict]) -> int | None:
        if any(overlaps(unit, other) for other in running):
            return None
        token = next(self.tokens)
        expires = time.monotonic() + self.seconds
        for key in self.keys(unit):
            self.held[key] = {"unit": unit["id"], "token": token, "expires": expires}
        return token

    def valid(self, unit: dict, token: int) -> bool:
        now = time.monotonic()
        return all(
            (held := self.held.get(key)) is not None
            and held["unit"] == unit["id"]
            and held["token"] == token
            and now <= held["expires"]
            for key in self.keys(unit)
        )

    def release(self, unit: dict, token: int) -> None:
        for key in self.keys(unit):
            if self.held.get(key, {}).get("token") == token:
                del self.held[key]


def tail(path: Path, size: int = TAIL) -> str:
    try:
        with path.open("rb") as stream:
            stream.seek(max(0, stream.seek(0, os.SEEK_END) - size))
            return stream.read().decode(errors="replace")
    except OSError:
        return ""


def owned_run(repo: Path, run_dir: Path) -> bool:
    marker = run_dir / "_meta" / "owner.json"
    try:
        if (
            run_dir.is_symlink()
            or (run_dir / "_meta").is_symlink()
            or marker.is_symlink()
            or run_dir.stat().st_uid != os.getuid()
            or not marker.is_file()
            or marker.stat().st_uid != os.getuid()
        ):
            return False
        owner = json.loads(marker.read_text(encoding="utf-8"))
        token = owner["token"]
        return (
            owner.get("version") == 1
            and owner.get("kind") == "parallel-dispatch"
            and isinstance(token, str)
            and re.fullmatch(r"[0-9a-f]{32}", token) is not None
            and owner.get("run") == run_dir.name == f"run-{token}"
            and owner.get("path") == str(run_dir.resolve())
            and owner.get("workspace") == binding(repo)["workspace"]
        )
    except (OSError, ValueError, KeyError, TypeError):
        return False


def remove_worktree(repo: Path, path: Path) -> None:
    """Remove only the named owned worktree, never prune another run's metadata."""
    if path.is_symlink():
        path.unlink()
        return
    registered = git(repo, "worktree", "list", "--porcelain").splitlines()
    if f"worktree {path.resolve()}" in registered:
        git(repo, "worktree", "remove", "--force", str(path))
    if path.exists():
        shutil.rmtree(path)


def sweep(repo: Path, run_dir: Path) -> bool:
    """Recover verified resources before deleting this exact owned run."""
    if not owned_run(repo, run_dir):
        return False
    outcome = recover(pool_path(), binding(repo)["workspace"], owned_root=run_dir)
    if outcome["blocked"]:
        raise RuntimeError(f"owned resources remain unresolved in {run_dir}")
    for child in run_dir.iterdir():
        if child.is_dir() and child.name != "_meta":
            remove_worktree(repo, child)
    shutil.rmtree(run_dir)
    remaining = recover(pool_path(), binding(repo)["workspace"], owned_root=run_dir)
    if remaining["blocked"] or remaining.get("stopped"):
        raise RuntimeError(f"could not release recovered resources for {run_dir}")
    return True


class Dispatcher:
    def __init__(self, repo: Path, plan: dict, base: str, run_dir: Path) -> None:
        self.repo, self.plan, self.base, self.run_dir = repo, plan, base, run_dir
        self.units = {u["id"]: u for u in plan["units"]}
        self.leases = Leases(plan["lease_seconds"])
        self.report = {uid: {"state": "pending"} for uid in plan["order"]}
        self.accepted: list[str] = []
        self.patches: dict[str, bytes] = {}
        self.running: dict[str, dict] = {}
        self.reservations: dict[str, Lease] = {}
        self.workspace = binding(repo)["workspace"]
        self.cancelled = False
        self.setup_seconds = 0.0
        self.started = time.monotonic()
        # No unit ID can start with "_".
        self.meta = run_dir / "_meta"
        self.meta.mkdir(parents=True, exist_ok=True)

    def now(self) -> float:
        return round(time.monotonic() - self.started, 3)

    def inside(self, path: Path) -> bool:
        return path.resolve().parent == self.run_dir.resolve()

    def worktree(self, name: str, patches: list[str]) -> tuple[Path, str]:
        """A detached worktree at base with the given results staged."""
        t0 = time.monotonic()
        path = self.run_dir / name
        if not self.inside(path):
            raise RuntimeError(f"worktree {name} would leave the run directory")
        try:
            git(
                self.repo,
                "worktree",
                "add",
                "--detach",
                "--quiet",
                str(path),
                self.base,
                lease=self.reservations[name],
            )
            for uid in patches:
                if self.patches[uid]:
                    git_raw(
                        path,
                        "apply",
                        "--index",
                        "--binary",
                        "-",
                        input=self.patches[uid],
                        lease=self.reservations[name],
                    )
            return path, git(path, "write-tree", lease=self.reservations[name]).strip()
        finally:
            self.setup_seconds += time.monotonic() - t0

    def remove(self, path: Path) -> None:
        if not self.inside(path):
            return
        remove_worktree(self.repo, path)

    def reserve(self, name: str, timeout: float, budget: dict | None = None) -> None:
        self.reservations[name] = Lease.reserve(
            pool_path(),
            self.workspace,
            [
                self.run_dir / name,
                self.meta / f"{name}.log",
                self.meta / f"{name}.prompt",
            ],
            timeout,
            Budget(**{**DEFAULT_BUDGET.__dict__, **(budget or {})}),
        )

    def retire(self, name: str) -> None:
        lease = self.reservations.get(name)
        if lease is None:
            return
        if not lease.stop():
            raise RuntimeError(f"could not confirm {name}'s owned processes stopped")
        self.remove(self.run_dir / name)
        (self.meta / f"{name}.log").unlink(missing_ok=True)
        (self.meta / f"{name}.prompt").unlink(missing_ok=True)
        if not lease.release():
            raise RuntimeError(f"could not release {name}'s resource reservation")
        del self.reservations[name]

    def spawn(
        self, name: str, command: list[str], cwd: Path, env: dict, stdin=None
    ) -> subprocess.Popen:
        """Launch through the pre-recorded shared reservation and owned hard limits."""
        env = dict(env, PARALLEL_RUN=self.run_dir.name)
        with open(self.meta / f"{name}.log", "wb") as log:
            process = self.reservations[name].spawn(
                command,
                cwd=cwd,
                env=env,
                stdin=subprocess.DEVNULL if stdin is None else stdin,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        return process

    def halt(self, name: str, process: subprocess.Popen) -> None:
        """Stop verified owned descendants while retaining capacity through collection."""
        if not self.reservations[name].stop():
            raise RuntimeError(f"could not confirm {name}'s owned processes stopped")
        process.wait()

    def start(self, unit: dict, token: int) -> None:
        uid = unit["id"]
        entry = self.report[uid]
        entry.update(token=token, started=self.now())
        provider = unit.get("provider")
        private = self.repo / Path(DEFAULT_STATE).parent
        stale = provider and workers.stale_reason(
            self.repo, self.plan, self.base, git, private
        )
        if stale:
            self.leases.release(unit, token)
            entry.update(state="failed", reason=f"brief stale: {stale}")
            return
        session = None
        try:
            self.reserve(uid, unit["timeout"], unit["budget"])
            path, start_tree = self.worktree(uid, list(self.accepted))
            env = dict(
                workers.env() if provider else clean_env(),
                PARALLEL_UNIT=uid,
                PARALLEL_TOKEN=str(token),
                PARALLEL_BASE=self.base,
            )
            if provider:
                session = workers.new_session(unit)
                prompt = self.meta / f"{uid}.prompt"
                prompt.write_text(workers.prompt(unit), encoding="utf-8")
                with prompt.open("rb") as stdin:
                    process = self.spawn(
                        uid, workers.argv(unit, session, path), path, env, stdin
                    )
            else:
                process = self.spawn(uid, unit["command"], path, env)
        except (OSError, RuntimeError) as error:
            self.retire(uid)
            self.leases.release(unit, token)
            entry.update(
                state="failed", reason=f"could not start: {error}", finished=self.now()
            )
            return
        self.running[uid] = {
            "unit": unit,
            "token": token,
            "process": process,
            "path": path,
            "start_tree": start_tree,
            "session": session,
            "t0": time.monotonic(),
        }
        entry["state"] = "running"

    def finish(self, uid: str, state: str, reason: str | None = None) -> None:
        job = self.running.pop(uid)
        self.halt(uid, job["process"])
        entry = self.report[uid]
        entry.update(
            finished=self.now(),
            state=state,
            run_seconds=round(time.monotonic() - job["t0"], 3),
        )
        if reason:
            entry["reason"] = reason
        try:
            if "provider" in job["unit"]:  # also for a failed or stopped worker
                log, size = workers.read_log(self.meta / f"{uid}.log")
                entry["provider"] = workers.result(
                    job["unit"], log, job["session"], size
                )
            if state == "returned":
                self.collect(uid, job)
        except (OSError, RuntimeError) as error:
            entry.update(state="failed", reason=f"could not collect: {error}")
        finally:
            if entry["state"] != "accepted":
                entry["output_tail"] = tail(self.meta / f"{uid}.log")
            self.leases.release(job["unit"], job["token"])
            self.retire(uid)

    def collect(self, uid: str, job: dict) -> None:
        """Judge a returned result: fencing token first, then ownership."""
        entry, unit, path = self.report[uid], job["unit"], job["path"]
        if not self.leases.valid(unit, job["token"]):
            entry.update(
                state="stale", reason="lease expired before the result returned"
            )
            return
        lease = self.reservations[uid]
        if "provider" in unit and not entry["provider"]["ok"]:
            entry.update(state="failed", reason="the provider reported no success")
            return
        git(path, "add", "-A", lease=lease)
        end_tree = git(path, "write-tree", lease=lease).strip()
        names = git_raw(
            path,
            "diff",
            "--no-renames",
            "--no-ext-diff",
            "-z",
            "--name-only",
            job["start_tree"],
            end_tree,
            lease=lease,
        )
        changed = [n.decode(errors="replace") for n in names.split(b"\0") if n]
        outside = [
            p for p in changed if not any(_under(p, o) for o in unit["owned_paths"])
        ]
        entry["changed"] = changed
        if outside:
            entry.update(
                state="rejected",
                reason="wrote outside owned paths: " + ", ".join(outside),
            )
            return
        # Worker-authored files run here, so they get the worker's environment.
        entry["verification"], ok = workers.verify(
            unit,
            lambda command: lease.run(
                command, path, workers.env(check=True), cancelled=lambda: self.cancelled
            ),
        )
        if not ok:
            entry.update(state="failed", reason="unit verification failed")
            return
        self.patches[uid] = git_raw(
            path,
            "diff",
            "--no-renames",
            "--no-ext-diff",
            "--src-prefix=a/",
            "--dst-prefix=b/",
            "--binary",
            job["start_tree"],
            end_tree,
            lease=lease,
        )
        self.accepted.append(uid)
        entry["state"] = "accepted"

    def step(self) -> None:
        for uid, job in list(self.running.items()):
            code = job["process"].poll()
            if code is None and not self.leases.valid(job["unit"], job["token"]):
                self.finish(uid, "stale", "lease expired while the worker ran")
            elif code is None and time.monotonic() - job["t0"] > job["unit"]["timeout"]:
                self.finish(uid, "failed", "technical timeout")
            elif code is not None:
                failure = self.reservations[uid].failure_reason
                self.finish(
                    uid,
                    "returned" if code == 0 and not failure else "failed",
                    failure or (None if code == 0 else f"exit {code}"),
                )
        for uid in self.plan["order"]:
            unit = self.units[uid]
            if self.report[uid]["state"] != "pending":
                continue
            if any(self.report[d]["state"] in FAILED for d in unit["depends_on"]):
                self.report[uid].update(
                    state="blocked", reason="a dependency did not succeed"
                )
                continue
            ready = all(
                self.report[d]["state"] == "accepted" for d in unit["depends_on"]
            )
            if not ready or len(self.running) >= self.plan["max_workers"]:
                continue
            token = self.leases.acquire(
                unit, [j["unit"] for j in self.running.values()]
            )
            if token is not None:
                self.start(unit, token)

    def integrate(self) -> dict:
        t0 = time.monotonic()
        result: dict = {"applied": list(self.accepted)}
        if self.plan.get("integration_owner"):
            result["owner"] = self.plan["integration_owner"]

        def done(**fields) -> dict:
            return result | fields | {"seconds": round(time.monotonic() - t0, 3)}

        try:
            self.reserve("integration", self.plan["integration_timeout"])
            path, tree = self.worktree("integration", list(self.accepted))
        except (OSError, RuntimeError) as error:
            self.retire("integration")
            return done(state="conflict", reason=str(error))
        try:
            result["tree"] = tree
            patch = git_raw(
                path,
                "diff",
                "--cached",
                "--no-renames",
                "--no-ext-diff",
                "--src-prefix=a/",
                "--dst-prefix=b/",
                "--binary",
                self.base,
                lease=self.reservations["integration"],
            )
            patch_file = self.run_dir.parent / f"{self.run_dir.name}.patch"
            try:
                reservation = self.reservations["integration"].state
                if (
                    len(patch) + _usage(reservation["owned_paths"])
                    > reservation["budget"]["disk_bytes"]
                ):
                    raise RuntimeError(
                        "owned disk limit exceeded before patch transfer"
                    )
                pending = path / f".parallel-patch-{uuid.uuid4().hex}.pending"
                with pending.open("xb") as output:
                    output.write(patch)
                    output.flush()
                    os.fsync(output.fileno())
                os.replace(pending, patch_file)
            except (OSError, RuntimeError) as error:
                return done(state="failed", reason=f"could not publish patch: {error}")
            result["patch"] = str(patch_file)
            command = self.plan.get("integration")
            if not command:
                return done(state="not-run")
            try:
                process = self.spawn("integration", command, path, clean_env())
            except (OSError, RuntimeError) as error:
                return done(state="failed", reason=f"could not start: {error}")
            log = self.meta / "integration.log"
            while process.poll() is None:
                if self.cancelled:
                    self.halt("integration", process)
                    return done(state="cancelled")
                if time.monotonic() - t0 > self.plan["integration_timeout"]:
                    self.halt("integration", process)
                    return done(
                        state="failed",
                        reason="technical timeout",
                        output_tail=tail(log),
                    )
                time.sleep(0.05)
            self.halt("integration", process)
            code = process.returncode
            failure = self.reservations["integration"].failure_reason
            if code == 0 and not failure:
                return done(state="passed", exit=0)
            return done(
                state="failed",
                exit=code,
                reason=failure or f"exit {code}",
                output_tail=tail(log),
            )
        finally:
            self.retire("integration")

    def run(self) -> dict:
        while not self.cancelled and (
            self.running or any(e["state"] == "pending" for e in self.report.values())
        ):
            self.step()
            time.sleep(0.05)
        if self.cancelled:
            integration = {"state": "cancelled", "applied": []}
        else:
            integration = self.integrate()
        if self.cancelled:
            for uid in list(self.running):
                self.finish(uid, "cancelled", "the run was cancelled")
            for entry in self.report.values():
                if entry["state"] == "pending":
                    entry.update(state="cancelled", reason="the run was cancelled")
        return {
            "base": self.base,
            "units": self.report,
            "integration": integration,
            "timing": {
                "wall_seconds": self.now(),
                "serial_run_seconds": round(
                    sum(e.get("run_seconds", 0) for e in self.report.values()), 3
                ),
                "setup_seconds": round(self.setup_seconds, 3),
                "integration_seconds": integration.get("seconds", 0),
            },
        }

    def cleanup(self) -> None:
        for name in list(self.reservations):
            self.retire(name)
        sweep(self.repo, self.run_dir)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run")
    run.add_argument("plan", type=Path)
    run.add_argument("--repo", type=Path, default=Path.cwd())
    run.add_argument("--state-dir", type=Path)
    args = parser.parse_args(argv)
    try:
        plan = load_plan(args.plan)
        repo = Path(git(args.repo, "rev-parse", "--show-toplevel").strip())
        base = git(
            repo,
            "rev-parse",
            "--verify",
            "--end-of-options",
            f"{plan.get('base', 'HEAD')}^{{commit}}",
        ).strip()
    except (
        PlanError,
        ValueError,
        OSError,
        RuntimeError,
        subprocess.TimeoutExpired,
    ) as error:
        print(json.dumps({"error": str(error)}))
        return 2
    state = (args.state_dir or repo / DEFAULT_STATE).resolve()
    state.mkdir(parents=True, exist_ok=True)
    # One dispatcher per lease store, so two runs never grant the same lease.
    lock = os.fdopen(
        os.open(state / ".lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "w"
    )
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        print(json.dumps({"error": "another dispatcher holds this lease store"}))
        return 2
    leftovers = [d for d in state.glob("run-*") if d.is_dir()]
    recovered, preserved = [], []
    try:
        for leftover in leftovers:
            (recovered if sweep(repo, leftover) else preserved).append(str(leftover))
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        lock.close()
        print(
            json.dumps(
                {
                    "error": str(error),
                    "preserved": [str(p) for p in leftovers if p.exists()],
                }
            )
        )
        return 2
    token = uuid.uuid4().hex
    run_dir = state / f"run-{token}"
    run_dir.mkdir(mode=0o700)
    meta = run_dir / "_meta"
    meta.mkdir(mode=0o700)
    owner = {
        "version": 1,
        "kind": "parallel-dispatch",
        "workspace": binding(repo)["workspace"],
        "path": str(run_dir.resolve()),
        "run": run_dir.name,
        "token": token,
    }
    with (meta / "owner.tmp").open("x", encoding="utf-8") as marker:
        json.dump(owner, marker)
        marker.flush()
        os.fsync(marker.fileno())
    os.replace(meta / "owner.tmp", meta / "owner.json")
    dispatcher = Dispatcher(repo, plan, base, run_dir)

    def cancel(_signum, _frame) -> None:
        dispatcher.cancelled = True

    signal.signal(signal.SIGTERM, cancel)
    signal.signal(signal.SIGINT, cancel)
    try:
        report = dispatcher.run()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        report = {"error": str(error)}
    finally:
        try:
            dispatcher.cleanup()
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            report = {"error": str(error), "preserved": [str(run_dir)]}
        finally:
            lock.close()
    report["recovered"] = len(recovered)
    report["preserved"] = preserved + report.get("preserved", [])
    print(json.dumps(report, indent=2))
    if "error" in report:
        return 2
    if dispatcher.cancelled:
        return EXIT_CANCELLED
    accepted = all(e["state"] == "accepted" for e in report["units"].values())
    passed = report["integration"]["state"] in {"passed", "not-run"}
    return 0 if accepted and passed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
