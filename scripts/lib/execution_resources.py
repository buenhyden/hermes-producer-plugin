"""Shared admission and gated, owned systemd scopes for existing execution callers.

The private child entrypoints supervise an existing argv; they are not a public
runner. Disk monitoring covers named owned paths, not arbitrary host writes.
"""

from __future__ import annotations

import contextlib

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None
import hashlib
import json
import math
import os
import secrets
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from validation_env_support import EnvError, atomic_json, private_dir
from workspace_platform import DEFAULT_KILL_SIGNAL, acquire_file_lock, release_file_lock

SOURCE_TREES = ()
TOKEN_ENV = "WORKSPACE_EXECUTION_TOKEN"
MAX_RUNS = 2


class ResourceError(RuntimeError):
    def __init__(self, message: str, code: str = "RESOURCE_LIMIT") -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Budget:
    cpu: float = 1
    memory_bytes: int = 4 << 30
    disk_bytes: int = 2 << 30


DEFAULT_BUDGET = Budget()
HOST_BUDGET = Budget(2, 8 << 30, 4 << 30)


def validate_timeout(timeout: float) -> None:
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or not math.isfinite(timeout)
        or not 0 < timeout <= 3600
    ):
        raise ResourceError(
            "execution timeout must be finite and within (0, 3600] seconds"
        )


def pool_path() -> Path:
    # Placement overrides must never create another production capacity pool.
    if hasattr(os, "getuid"):
        return Path("/tmp") / f"project-template-env-{os.getuid()}" / "admission"  # nosec B108
    import tempfile

    return Path(tempfile.gettempdir()) / "project-template-env" / "admission"


def binding(cwd: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def query(*args):
        return subprocess.check_output(
            ["git", "-C", str(cwd), "rev-parse", *args], env=env, text=True
        ).strip()

    root = str(Path(query("--path-format=absolute", "--git-common-dir")).parent)
    return {
        "root": root,
        "workspace": hashlib.sha256(root.encode()).hexdigest()[:12],
        "binding": query("--show-toplevel"),
    }


def _identity(pid: int) -> dict | None:
    try:
        parts = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        return None if parts[0] == "Z" else {"pid": pid, "start": f"{boot}:{parts[19]}"}
    except (OSError, IndexError, ValueError):
        return None


def _alive(identity: dict | None) -> bool:
    return bool(identity and _identity(identity["pid"]) == identity)


def signal_identity(identity: dict | None, sig: int = DEFAULT_KILL_SIGNAL) -> bool:
    """Pin the process before checking its birth; a recycled numeric PID is never signalled."""
    if identity is None:
        return True
    try:
        fd = os.pidfd_open(identity["pid"], 0)
    except ProcessLookupError:
        return True
    except (OSError, AttributeError):
        return False
    try:
        birth = {"pid": identity["pid"], "start": identity["start"]}
        if _identity(identity["pid"]) != birth:
            return True
        if "owner_token" in identity:
            environ = Path(f"/proc/{identity['pid']}/environ").read_bytes().split(b"\0")
            if f"{TOKEN_ENV}={identity['owner_token']}".encode() not in environ:
                return True
        if "owner_cgroup" in identity:
            groups = Path(f"/proc/{identity['pid']}/cgroup").read_text().splitlines()
            group = next(line[3:] for line in groups if line.startswith("0::"))
            if not Path(group).is_relative_to(identity["owner_cgroup"]):
                return True
        signal.pidfd_send_signal(fd, sig, None, 0)
        return True
    except ProcessLookupError:
        return True
    except (OSError, AttributeError, StopIteration):
        return False
    finally:
        os.close(fd)


def _token_processes(token: str) -> list[dict]:
    found = []
    for path in Path("/proc").glob("[0-9]*/environ"):
        try:
            if f"{TOKEN_ENV}={token}".encode() in path.read_bytes().split(b"\0"):
                identity = _identity(int(path.parent.name))
                if identity:
                    found.append(identity | {"owner_token": token})
        except OSError:
            continue
    return found


@contextlib.contextmanager
def _store(pool: Path):
    try:
        if pool == pool_path():
            private_dir(pool.parent)
        private_dir(pool)
        flags = os.O_RDWR | os.O_CREAT
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(pool / "lock", flags, 0o600)
    except (OSError, EnvError) as error:
        raise ResourceError(str(error), "RESOURCE_UNSAFE") from error
    try:
        acquire_file_lock(fd, exclusive=True, blocking=True)
        path = pool / "state.json"
        if path.is_symlink():
            raise ResourceError(
                "admission state must not be a symlink", "RESOURCE_UNSAFE"
            )
        try:
            state = json.loads(path.read_text()) if path.exists() else {"leases": {}}
            if not isinstance(state.get("leases"), dict):
                raise TypeError("invalid lease store")
        except (OSError, ValueError, TypeError, AttributeError) as error:
            raise ResourceError(
                "admission state is unreadable", "RESOURCE_UNSAFE"
            ) from error
        previous_tokens = set(state["leases"])
        yield state
        atomic_json(path, state)
        for token in previous_tokens - state["leases"].keys():
            (pool / f"{token}.outcome.json").unlink(missing_ok=True)
    finally:
        os.close(fd)


def require_limits() -> None:
    if not hasattr(os, "pidfd_open") or not hasattr(signal, "pidfd_send_signal"):
        raise ResourceError(
            "identity-bound process signalling is unavailable", "RESOURCE_RUNTIME"
        )
    if not shutil.which("systemd-run") or not shutil.which("systemctl"):
        raise ResourceError(
            "user systemd hard CPU/memory enforcement is unavailable",
            "RESOURCE_RUNTIME",
        )
    result = subprocess.run(
        ["systemctl", "--user", "show", "--property=Version"],
        capture_output=True,
        timeout=10,
        check=False,
    )
    if result.returncode:
        raise ResourceError(
            "user systemd manager is unavailable; execution refused", "RESOURCE_RUNTIME"
        )


def verify_limits(budget: dict) -> None:
    """Read the current scope's enforced cgroup-v2 controls before starting work."""
    try:
        groups = Path("/proc/self/cgroup").read_text().splitlines()
        group = next(line[3:] for line in groups if line.startswith("0::"))
        if ".." in Path(group).parts:
            raise ValueError("cgroup path is outside the mounted hierarchy")
        directory = Path("/sys/fs/cgroup") / group.lstrip("/")
        quota, period = (directory / "cpu.max").read_text().strip().split()
        memory = (directory / "memory.max").read_text().strip()
        if quota == "max" or memory == "max":
            raise ValueError("required controller is unbounded")
        cpu_quota, cpu_period, memory_limit = int(quota), int(period), int(memory)
        if (
            cpu_quota <= 0
            or cpu_period <= 0
            or not 0 < cpu_quota / cpu_period <= budget["cpu"]
            or not 0 < memory_limit <= budget["memory_bytes"]
        ):
            raise ValueError("effective controller exceeds the reservation")
    except (OSError, ValueError, ZeroDivisionError, StopIteration) as error:
        raise ResourceError(
            "hard CPU/memory controls are not verified", "RESOURCE_RUNTIME"
        ) from error


def _scope_processes(expected_unit: str | None) -> list[dict]:
    if expected_unit is None:
        return []
    try:
        group = next(
            line[3:]
            for line in Path("/proc/self/cgroup").read_text().splitlines()
            if line.startswith("0::")
        )
        directory = Path("/sys/fs/cgroup") / group.lstrip("/")
        if ".." in Path(group).parts or directory.name != expected_unit:
            raise ResourceError("current cgroup is not the owned execution unit")
        files = [directory / "cgroup.procs", *directory.rglob("*/cgroup.procs")]
        pids = {int(raw) for path in files for raw in path.read_text().split()}
        return [
            identity | {"owner_cgroup": group}
            for pid in pids
            if pid != os.getpid() and (identity := _identity(pid))
        ]
    except (OSError, ValueError, StopIteration) as error:
        raise ResourceError("owned cgroup cleanup cannot be verified") from error


def unit_state(unit: str | None, description: str) -> str:
    if not unit:
        return "dead"
    try:
        result = subprocess.run(
            [
                "systemctl",
                "--user",
                "show",
                unit,
                "--property=LoadState,ActiveState,Description",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        fields = dict(
            line.split("=", 1) for line in result.stdout.splitlines() if "=" in line
        )
        if fields.get("LoadState") == "not-found":
            return "dead"
        if result.returncode or fields.get("Description") != description:
            return "unknown"
        return "dead" if fields.get("ActiveState") in {"inactive", "failed"} else "live"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _stop_owned(record: dict) -> bool:
    state = unit_state(record.get("unit"), record["description"])
    if state == "unknown":
        return False
    if state == "live":
        try:
            subprocess.run(
                ["systemctl", "--user", "stop", record["unit"]],
                capture_output=True,
                timeout=15,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return False
    identities = _token_processes(record["token"])
    current = record.get("current")
    if _alive(current):
        identities.append(current)
    for identity in identities:
        if not signal_identity(identity):
            return False
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        if not _token_processes(record["token"]) and not _alive(current):
            return unit_state(record.get("unit"), record["description"]) == "dead"
        time.sleep(0.05)
    return False


def _usage(paths: list[str]) -> int:
    def unreadable(error):
        if not isinstance(error, FileNotFoundError):
            raise error

    size = 0
    try:
        for raw in paths:
            path = Path(raw)
            if path.is_symlink() or not path.exists():
                continue
            if path.is_file():
                size += path.stat().st_size
                continue
            for directory, _dirs, files in os.walk(
                path, followlinks=False, onerror=unreadable
            ):
                for name in files:
                    item = Path(directory) / name
                    with contextlib.suppress(FileNotFoundError):
                        if not item.is_symlink():
                            size += item.stat().st_size
    except OSError as error:
        raise ResourceError(
            "owned disk measurement failed", "RESOURCE_MEASUREMENT"
        ) from error
    return size


def _recover(
    state: dict, workspace: str | None = None, owned_root: Path | None = None
) -> dict:
    result = {"recovered": [], "stopped": [], "blocked": [], "blocked_paths": []}
    for token, record in list(state["leases"].items()):
        if workspace is not None and record["workspace"] != workspace:
            continue
        if owned_root is not None and not any(
            Path(p).is_relative_to(owned_root) for p in record["owned_paths"]
        ):
            continue
        creator_alive = _alive(record["creator"])
        if (not creator_alive or record["status"] == "retained") and _stop_owned(
            record
        ):
            if any(
                Path(p).exists() or Path(p).is_symlink() for p in record["owned_paths"]
            ):
                state["leases"][token] = record | {
                    "status": "retained" if creator_alive else "stopped"
                }
                result["stopped"].append(token)
            else:
                del state["leases"][token]
                result["recovered"].append(token)
        else:
            result["blocked"].append(token)
            result["blocked_paths"].extend(record["owned_paths"])
    return result


def recover(pool: Path, workspace: str, owned_root: Path | None = None) -> dict:
    with _store(pool) as state:
        return _recover(state, workspace, owned_root)


class Lease:
    def __init__(self, pool: Path, token: str):
        self.pool, self.token = pool, token
        self.state_path = pool / "state.json"
        self.process: subprocess.Popen | None = None

    @property
    def state(self) -> dict:
        with _store(self.pool) as state:
            return dict(state["leases"].get(self.token, {}))

    @classmethod
    def reserve(
        cls,
        pool: Path,
        workspace: str,
        owned_paths: list[Path],
        timeout: float,
        budget: Budget = DEFAULT_BUDGET,
    ):
        validate_timeout(timeout)
        if not isinstance(budget, Budget):
            raise ResourceError("execution budget must be a Budget")
        values = asdict(budget)
        for key, value in values.items():
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or (key != "cpu" and not isinstance(value, int))
                or not math.isfinite(value)
                or not 0 < value <= asdict(DEFAULT_BUDGET)[key]
            ):
                raise ResourceError(f"invalid execution budget: {key}")
        creator = _identity(os.getpid())
        if creator is None:  # no /proc: recovery would reclaim the live lease
            raise ResourceError(
                "process identity is unavailable; reservation refused",
                "RESOURCE_RUNTIME",
            )
        token = secrets.token_hex(12)
        with _store(pool) as state:
            _recover(state, workspace)
            held = list(state["leases"].values())
            if len(held) >= MAX_RUNS or any(
                sum(r["budget"][key] for r in held) + value > asdict(HOST_BUDGET)[key]
                for key, value in values.items()
            ):
                raise ResourceError(
                    "aggregate execution capacity is reserved", "RESOURCE_BUSY"
                )
            state["leases"][token] = {
                "token": token,
                "workspace": workspace,
                "creator": creator,
                "description": f"Template execution {token}",
                "owned_paths": [str(p.absolute()) for p in owned_paths],
                "budget": values,
                "timeout": timeout,
                "created_monotonic": time.monotonic(),
                "phase": 0,
                "unit": None,
                "current": None,
                "status": "reserved",
            }
        return cls(pool, token)

    @property
    def failure_reason(self) -> str | None:
        try:
            receipt = json.loads((self.pool / f"{self.token}.outcome.json").read_text())
            return (
                receipt.get("reason")
                if receipt.get("phase") == self.state.get("phase")
                else None
            )
        except (OSError, ValueError):
            return None

    def spawn(
        self,
        argv: list[str],
        cwd: Path,
        env: dict | None = None,
        stdin=subprocess.DEVNULL,
        stdout=None,
        stderr=subprocess.STDOUT,
    ) -> subprocess.Popen:
        require_limits()
        if self.process is not None:
            self.process.poll()
        record = self.state
        if unit_state(
            record.get("unit"), record["description"]
        ) != "dead" or _token_processes(self.token):
            raise ResourceError("previous owned phase has not stopped", "RESOURCE_BUSY")
        remaining = record["timeout"] - (time.monotonic() - record["created_monotonic"])
        if remaining <= 0:
            raise ResourceError(
                "execution reservation exceeded its timeout", "RESOURCE_TIMEOUT"
            )
        with _store(self.pool) as state:
            record = dict(state["leases"][self.token])
            record.update(phase=record["phase"] + 1, current=None, status="intent")
            record["unit"] = f"project-template-{self.token}-{record['phase']}.scope"
            state["leases"][self.token] = record
        limits = [
            f"CPUQuota={record['budget']['cpu'] * 100:g}%",
            f"MemoryMax={record['budget']['memory_bytes']}",
            "TasksMax=512",
            f"RuntimeMaxSec={math.ceil(remaining)}",
        ]
        supervisor = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--supervise",
            str(self.pool),
            self.token,
            str(record["phase"]),
            json.dumps(argv),
            str(cwd),
            str(record["created_monotonic"] + record["timeout"]),
        ]
        command = [
            "systemd-run",
            "--user",
            "--scope",
            "--quiet",
            "--collect",
            f"--unit={record['unit']}",
            f"--description={record['description']}",
        ]
        command += [arg for limit in limits for arg in ("-p", limit)] + supervisor
        read, write = os.pipe()
        process = None
        try:
            process = subprocess.Popen(
                [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    "--gate",
                    str(read),
                    json.dumps(command),
                ],
                pass_fds=(read,),
                start_new_session=True,
                cwd=cwd,
                env=dict(os.environ if env is None else env, **{TOKEN_ENV: self.token}),
                stdin=stdin,
                stdout=stdout,
                stderr=stderr,
            )
            identity = _identity(process.pid)
            if identity is None:
                raise ResourceError(
                    "child birth identity is unavailable; gate remains closed",
                    "RESOURCE_RUNTIME",
                )
            with _store(self.pool) as state:
                state["leases"][self.token] = record | {
                    "current": identity,
                    "status": "bound",
                }
            os.write(write, b"1")
            self.process = process
            return process
        finally:
            os.close(read)
            os.close(write)
            if process is not None and self.process is None:
                process.wait(timeout=10)

    def run(self, argv, cwd, env, input=None, cancelled=lambda: False):
        """One short phase in the owned scope; a cancel stops it at once."""
        process = self.spawn(
            argv,
            cwd=cwd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        pending = input
        while True:
            try:
                stdout, stderr = process.communicate(pending, timeout=0.2)
                break
            except subprocess.TimeoutExpired:
                pending = None
                if cancelled():
                    self.stop()
                    process.communicate()
                    raise ResourceError("cancelled", "RESOURCE_CANCELLED") from None
        if not self.stop():
            raise ResourceError("could not confirm owned processes stopped")
        if self.failure_reason:
            raise ResourceError(self.failure_reason)
        return process.returncode, stdout, stderr

    def poll(self):
        return self.process.poll() if self.process else None

    def wait(self):
        return self.process.wait() if self.process else None

    def stop(self) -> bool:
        record = self.state
        stopped = not record or _stop_owned(record)
        if self.process is not None:
            self.process.poll()
        return stopped

    def release(self) -> bool:
        if self.process is not None:
            self.process.poll()
        with _store(self.pool) as state:
            record = state["leases"].get(self.token)
            if record and (
                unit_state(record.get("unit"), record["description"]) != "dead"
                or _token_processes(self.token)
                or _alive(record.get("current"))
            ):
                return False
            if record and any(
                Path(p).exists() or Path(p).is_symlink() for p in record["owned_paths"]
            ):
                state["leases"][self.token] = record | {"status": "retained"}
                return False
            state["leases"].pop(self.token, None)
        (self.pool / f"{self.token}.outcome.json").unlink(missing_ok=True)
        return True


def _supervise(args: list[str]) -> int:
    pool, token, phase, raw_argv, cwd, timeout = args
    lease = Lease(Path(pool), token)
    record = lease.state
    deadline = float(timeout)
    receipt = Path(pool) / f"{token}.outcome.json"
    try:
        verify_limits(record["budget"])
        if _usage(record["owned_paths"]) > record["budget"]["disk_bytes"]:
            raise ResourceError("owned disk limit exceeded")
        if time.monotonic() >= deadline:
            raise ResourceError("technical timeout", "RESOURCE_TIMEOUT")
    except ResourceError as error:
        atomic_json(
            receipt,
            {
                "phase": int(phase),
                "reason": f"prelaunch denied: {error}",
                "status": "prelaunch-denied",
            },
        )
        return 126
    process = subprocess.Popen(json.loads(raw_argv), cwd=cwd, start_new_session=True)
    payload_identity = _identity(process.pid)
    reason = None
    try:
        while process.poll() is None:
            if time.monotonic() >= deadline:
                reason = "technical timeout"
                break
            if _usage(record["owned_paths"]) > record["budget"]["disk_bytes"]:
                reason = "owned disk limit exceeded"
                break
            time.sleep(0.05)
        if (
            reason is None
            and _usage(record["owned_paths"]) > record["budget"]["disk_bytes"]
        ):
            reason = "owned disk limit exceeded"
    except ResourceError as error:
        reason = str(error)
    finally:
        stopped = signal_identity(payload_identity)
        try:
            for identity in _scope_processes(record.get("unit")):
                stopped = signal_identity(identity) and stopped
        except ResourceError:
            stopped = False
        if not stopped:
            reason = "owned resource cleanup could not be verified"
        process.wait()
    atomic_json(receipt, {"phase": int(phase), "reason": reason})
    return (
        (124 if reason == "technical timeout" else 125)
        if reason
        else process.returncode
    )


if __name__ == "__main__":
    if sys.argv[1] == "--gate":
        gate = int(sys.argv[2])
        allowed = os.read(gate, 1)
        os.close(gate)
        if allowed:
            payload = json.loads(sys.argv[3])
            # Structured internal argv uses no shell; exec preserves the bound PID.
            os.execvpe(payload[0], payload, os.environ)  # nosec B606
        sys.exit(126)
    sys.exit(_supervise(sys.argv[2:]))
