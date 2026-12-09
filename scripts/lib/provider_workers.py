"""Native Claude Code and Codex worker adapters for the parallel dispatcher.

Each adapter maps a Work Unit onto the installed CLI's own headless options:
prompt on stdin, a bounded tool or sandbox surface, a session identity, a
JSONL event stream on stdout and its usage. Only options the installed CLIs
document are used (Claude Code 2.1.331 `-p`, Codex 0.171.0 `exec`); neither
has a turn limit, so time, the owned scope and Claude's spend cap bound a run.
"""

from __future__ import annotations

import json
import math
import os
import re
import stat
import subprocess
import uuid
from dataclasses import asdict
from pathlib import Path

from execution_resources import DEFAULT_BUDGET
from request_brief import _current_request

SOURCE_TREES = ()
PROVIDERS = ("claude", "codex")
MAX_SPEND_USD = 1.0
EXCERPT = 500
MAX_LOG = 1 << 20
HEAD_LOG = 64 << 10
MAX_REQUEST = 4096
FULL_ID = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")
# Auth, locale and the user systemd/D-Bus route that systemd-run needs; every
# other parent variable, provider session markers included, stays out.
ENV_ALLOW = (
    "PATH",
    "HOME",
    "USER",
    "LOGNAME",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "TMPDIR",
    "XDG_RUNTIME_DIR",
    "DBUS_SESSION_BUS_ADDRESS",
    "CLAUDE_CONFIG_DIR",
    "CODEX_HOME",
    "ANTHROPIC_API_KEY",
    "OPENAI_API_KEY",
)
CLAUDE_TOOLS = "Read,Glob,Grep,Edit,Write"


class ContractError(ValueError):
    pass


def _texts(value: object, name: str, unit: str) -> list:
    if (
        not isinstance(value, list)
        or not value
        or not all(isinstance(v, str) and v.strip() for v in value)
    ):
        raise ContractError(f"{unit}: {name} must be a non-empty list of text")
    return value


def check_unit(unit: dict) -> None:
    """A unit may narrow its budget; a provider unit carries the D12 contract."""
    uid = unit["id"]
    budget = unit.setdefault("budget", {})
    if not isinstance(budget, dict) or not set(budget) <= set(asdict(DEFAULT_BUDGET)):
        raise ContractError(f"{uid}: budget names only cpu, memory_bytes, disk_bytes")
    checks = unit.setdefault("verification", [])
    if not isinstance(checks, list):
        raise ContractError(f"{uid}: verification must list argv checks")
    for check in checks:
        _texts(check, "each verification argv", uid)
    try:
        json.dumps(unit, ensure_ascii=False).encode("utf-8")
    except (TypeError, UnicodeEncodeError) as error:
        raise ContractError(f"{uid}: unit is not encodable text: {error}") from None
    if "provider" not in unit:
        return
    spec = unit["provider"]
    if not isinstance(spec, dict) or spec.get("name") not in PROVIDERS:
        raise ContractError(f"{uid}: provider.name must be one of {PROVIDERS}")
    if not isinstance(spec.get("model"), str) or not spec["model"].strip():
        raise ContractError(f"{uid}: provider.model must name a model")
    if spec["name"] == "claude":
        spend = spec.get("max_budget_usd")
        if (
            isinstance(spend, bool)
            or not isinstance(spend, (int, float))
            or not math.isfinite(spend)
            or not 0 < spend <= MAX_SPEND_USD
        ):
            raise ContractError(
                f"{uid}: provider.max_budget_usd must be in (0, {MAX_SPEND_USD}]"
            )
    if not isinstance(unit.get("goal"), str) or not unit["goal"].strip():
        raise ContractError(f"{uid}: goal must state the unit's outcome")
    _texts(unit.get("inputs"), "inputs", uid)
    if not unit["owned_paths"]:
        raise ContractError(f"{uid}: a provider unit must own at least one path")
    if not unit["verification"]:
        raise ContractError(f"{uid}: verification must list argv checks")


def check_plan(plan: dict) -> None:
    if not any("provider" in u for u in plan["units"]):
        return
    request = plan.get("request")
    if not isinstance(request, dict) or set(request) != {
        "path",
        "request_ref",
        "request_digest",
    }:
        raise ContractError("request must give path, request_ref and request_digest")
    for name, value in (
        ("integration_owner", plan.get("integration_owner")),
        ("branch", plan.get("branch")),
        *((f"request.{k}", v) for k, v in request.items()),
    ):
        if not isinstance(value, str) or not value.strip() or "\0" in value:
            raise ContractError(f"a plan with provider units needs text {name}")
    # The brief was made at one commit; "HEAD" would follow a moved branch.
    if not FULL_ID.fullmatch(str(plan.get("base"))):
        raise ContractError("a plan with provider units pins base to a full commit")


def stale_reason(repo: Path, plan: dict, base: str, git, private: Path) -> str | None:
    """P08 freshness at spawn: the current request, branch and HEAD are unchanged."""
    request = plan["request"]
    parts = request["request_ref"].split(":")
    if len(parts) != 4 or not re.fullmatch(r"[0-9a-f]{64}", parts[2]):
        return "request_ref does not name a native request binding"
    # Only the canonical record the native hook keeps for this binding counts.
    path = private / "native-brief" / parts[2] / "current-request.json"
    if repo / request["path"] != path:
        return "request path is not the canonical current-request record"
    try:
        if path.parent.is_symlink() or path.parent.parent.is_symlink():
            raise ValueError("request state directory is a symlink")
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
        with os.fdopen(os.open(path, flags), "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError("current request record is not a regular file")
            data = stream.read(MAX_REQUEST + 1)
        if len(data) > MAX_REQUEST:
            raise ValueError("current request record exceeds its bound")
        current = _current_request(json.loads(data))
    except (OSError, ValueError) as error:
        return f"current request unavailable: {error}"
    if (current["request_ref"], current["request_digest"]) != (
        request["request_ref"],
        request["request_digest"],
    ):
        return "the current request changed after the plan was briefed"
    try:
        branch = git(repo, "symbolic-ref", "--quiet", "--short", "HEAD").strip()
        head = git(repo, "rev-parse", "HEAD").strip()
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        return f"caller state unavailable: {error}"
    if branch != plan["branch"] or head != base:
        return "the caller's branch or HEAD moved after the plan was briefed"
    return None


def prompt(unit: dict) -> str:
    owned = "\n".join(f"- {p}" for p in unit["owned_paths"])
    inputs = "\n".join(f"- {p}" for p in unit["inputs"])
    return (
        f"You are worker {unit['id']} in a governed parallel run.\n\n"
        f"Goal: {unit['goal']}\n\nRead only what you need from:\n{inputs}\n\n"
        f"You may create or change only these paths:\n{owned}\n\n"
        "Do not run commands, commit, or touch any other file; a change outside "
        "the owned paths rejects the whole result. Finish with one short sentence "
        "stating what you changed.\n"
    )


def argv(unit: dict, session: str | None, cwd: Path) -> list[str]:
    spec = unit["provider"]
    if spec["name"] == "claude":
        return [
            "claude",
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            "--restricted",
            "--strict-mcp-config",
            "--no-session-persistence",
            "--permission-mode",
            "acceptEdits",
            # The available set; --restricted also ignores settings files and
            # hooks. acceptEdits covers edits inside the worktree only.
            "--tools",
            CLAUDE_TOOLS,
            "--session-id",
            str(session),
            "--model",
            spec["model"],
            "--max-budget-usd",
            f"{spec['max_budget_usd']:g}",
        ]
    return [
        "codex",
        "exec",
        "--json",
        "--ephemeral",
        "--ignore-user-config",
        "--ignore-rules",
        "--sandbox",
        "workspace-write",
        # Keep /tmp (the admission pool) and $TMPDIR out of the writable roots.
        "--config",
        "sandbox_workspace_write.exclude_slash_tmp=true",
        "--config",
        "sandbox_workspace_write.exclude_tmpdir_env_var=true",
        "--cd",
        str(cwd),
        "--model",
        spec["model"],
        "-",
    ]


def verify(unit: dict, run) -> tuple[list, bool]:
    """Run the unit's own checks in its worktree; keep a failing check's tail."""
    checks = []
    for command in unit.get("verification", []):
        code, out, err = run(command)
        checks.append({"argv": command, "exit": code})
        if code != 0:
            checks[-1]["output_tail"] = (out + err)[-EXCERPT * 4 :].decode(
                errors="replace"
            )
            return checks, False
    return checks, True


def env(check: bool = False) -> dict:
    """The worker's environment; a unit check also loses provider credentials."""
    drop = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CLAUDE_CONFIG_DIR", "CODEX_HOME")
    allowed = [k for k in ENV_ALLOW if not (check and k in drop)]
    return {k: os.environ[k] for k in allowed if k in os.environ}


def read_log(path: Path) -> tuple[bytes, int]:
    """The stream's head and last MAX_LOG bytes, so init events survive a long run."""
    with path.open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        if size <= MAX_LOG + HEAD_LOG:
            return stream.read(), size
        head = stream.read(HEAD_LOG)
        stream.seek(size - MAX_LOG)
        return head.rsplit(b"\n", 1)[0] + b"\n" + stream.read(), size


def new_session(unit: dict) -> str | None:
    """Claude takes the caller's session UUID; Codex reports its own thread."""
    return str(uuid.uuid4()) if unit["provider"]["name"] == "claude" else None


def _events(log: bytes) -> list[dict]:
    events = []
    for line in log.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def result(
    unit: dict, log: bytes | str, session: str | None, size: int | None = None
) -> dict:
    """Session, outcome, usage and cost from the provider's own event stream."""
    try:
        return _result(unit, log, session) | {"output_bytes": size or len(log)}
    except (TypeError, AttributeError, ValueError, RecursionError) as error:
        return {"name": unit["provider"]["name"], "ok": False, "error": str(error)}


def _result(unit: dict, log: bytes | str, session: str | None) -> dict:
    name = unit["provider"]["name"]
    events = _events(log)
    out = {
        "name": name,
        "model": unit["provider"]["model"],
        "session": session,
        "output_bytes": len(log),
        "ok": False,
    }
    if name == "claude":
        init = next(
            (
                e
                for e in events
                if (e.get("type"), e.get("subtype")) == ("system", "init")
            ),
            {},
        )
        final = next((e for e in reversed(events) if e.get("type") == "result"), None)
        out["tools"] = init.get("tools")
        if final is not None:
            out.update(
                session=final.get("session_id", session),
                ok=final.get("subtype") == "success" and not final.get("is_error"),
                turns=final.get("num_turns"),
                cost_usd=final.get("total_cost_usd"),
                usage=final.get("usage"),
                message=str(final.get("result", ""))[:EXCERPT],
            )
        return out
    thread = next((e for e in events if e.get("type") == "thread.started"), {})
    usage: dict = {}
    for event in events:
        if event.get("type") == "turn.completed" and isinstance(
            event.get("usage"), dict
        ):
            for key, value in event["usage"].items():
                if isinstance(value, int):
                    usage[key] = usage.get(key, 0) + value
    failed = [e for e in events if e.get("type") in ("turn.failed", "error")]
    messages = [
        str(e["item"].get("text") or "")
        for e in events
        if e.get("type") == "item.completed"
        and isinstance(e.get("item"), dict)
        and e["item"].get("type") == "agent_message"
    ]
    out.update(
        session=thread.get("thread_id"),
        ok=bool(usage) and not failed,
        usage=usage or None,
        cost_usd=None,
        message=(messages[-1] if messages else "")[:EXCERPT],
    )
    if failed:
        out["error"] = json.dumps(failed[-1])[:EXCERPT]
    return out
