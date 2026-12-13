"""Three-OS declarative scheduler adapter (systemd user, LaunchAgent, Task Scheduler).

Never auto-registers or modifies host schedulers on import or clone; provides
explicit plan/render/status helpers with a workspace ownership marker so only
workspace-managed jobs are targeted.
"""

from __future__ import annotations

import json
import plistlib
import shlex
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

try:
    from .workspace_platform import scheduler_backend
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    from workspace_platform import scheduler_backend

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

OWNERSHIP_MARKER = "hermes-workspace-managed"


@dataclass(frozen=True)
class ScheduleSpec:
    workspace_id: str
    generation: int
    job_id: str
    executable: str
    args: tuple[str, ...]
    working_dir: str
    interval_minutes: int
    timezone: str = "Asia/Seoul"
    timeout_seconds: int = 300
    status_path: str = ""
    lock_path: str = ""

    def validate(self) -> None:
        if not self.workspace_id or not self.job_id or not self.executable:
            raise ValueError("workspace_id, job_id, and executable are required")
        if self.generation < 1:
            raise ValueError("generation must be >= 1")
        if self.interval_minutes < 1 or self.timeout_seconds < 1:
            raise ValueError("interval_minutes and timeout_seconds must be positive")

    def owned_name(self) -> str:
        return f"{OWNERSHIP_MARKER}-{self.workspace_id}-{self.job_id}"


def render_schedule(
    spec: ScheduleSpec, *, backend: str | None = None
) -> dict[str, object]:
    """Render OS-specific scheduler artifacts without touching the host OS."""
    spec.validate()
    target = backend or scheduler_backend()
    owned = spec.owned_name()
    argv = [spec.executable, *spec.args]
    if target == "systemd-user":
        exec_line = " ".join(shlex.quote(part) for part in argv)
        service = (
            "[Unit]\n"
            f"Description={owned} (generation {spec.generation})\n\n"
            "[Service]\n"
            "Type=oneshot\n"
            f"WorkingDirectory={spec.working_dir}\n"
            f"Environment=TZ={spec.timezone}\n"
            f"TimeoutStartSec={spec.timeout_seconds}\n"
            f"ExecStart={exec_line}\n"
        )
        timer = (
            "[Unit]\n"
            f"Description=Timer for {owned}\n\n"
            "[Timer]\n"
            f"OnUnitActiveSec={spec.interval_minutes}m\n"
            "Persistent=true\n\n"
            "[Install]\n"
            "WantedBy=timers.target\n"
        )
        return {
            "backend": target,
            "owned_name": owned,
            "ownership_marker": OWNERSHIP_MARKER,
            "files": {f"{owned}.service": service, f"{owned}.timer": timer},
        }
    if target == "launchd-agent":
        label = f"local.{owned.replace('_', '-')}"
        payload = {
            "Label": label,
            "ProgramArguments": argv,
            "WorkingDirectory": spec.working_dir,
            "StartInterval": spec.interval_minutes * 60,
            "EnvironmentVariables": {
                "TZ": spec.timezone,
                "WORKSPACE_GENERATION": str(spec.generation),
                "WORKSPACE_OWNER_MARKER": OWNERSHIP_MARKER,
            },
            "RunAtLoad": False,
        }
        return {
            "backend": target,
            "owned_name": label,
            "ownership_marker": OWNERSHIP_MARKER,
            "files": {f"{label}.plist": plistlib.dumps(payload).decode("utf-8")},
        }
    if target == "windows-task-scheduler":
        task_name = f"\\{OWNERSHIP_MARKER}\\{spec.workspace_id}\\{spec.job_id}"
        command = subprocess.list2cmdline(argv)
        return {
            "backend": target,
            "owned_name": task_name,
            "ownership_marker": OWNERSHIP_MARKER,
            "create_argv": [
                "schtasks.exe",
                "/Create",
                "/SC",
                "MINUTE",
                "/MO",
                str(spec.interval_minutes),
                "/TN",
                task_name,
                "/TR",
                command,
                "/F",
            ],
            "delete_argv": ["schtasks.exe", "/Delete", "/TN", task_name, "/F"],
            "query_argv": ["schtasks.exe", "/Query", "/TN", task_name, "/FO", "LIST"],
        }
    raise ValueError(f"unsupported scheduler backend: {target!r}")


def plan_schedule(
    spec: ScheduleSpec, *, backend: str | None = None
) -> dict[str, object]:
    """Return a non-mutating JSON-serializable schedule plan."""
    rendered = render_schedule(spec, backend=backend)
    return {
        "action": "plan",
        "auto_registered": False,
        "spec": asdict(spec),
        "rendered": rendered,
    }


def write_plan(
    spec: ScheduleSpec, output_path: Path, *, backend: str | None = None
) -> Path:
    """Write a declarative plan JSON file without registering any OS scheduler job."""
    plan = plan_schedule(spec, backend=backend)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return output_path
