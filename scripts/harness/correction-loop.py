#!/usr/bin/env python3
"""Apply the stated correction-loop stopping conditions to the iterations it runs.

`.agents/governance/harness-library.md` states when a correction loop must stop:
on a second identical failure identity, on stagnation, and on cancellation.
This helper observes the iterations that pass through it and also applies a
correction count only when the caller explicitly requests one.

Its reach is exactly the iterations it runs. It starts nothing, schedules
nothing, tracks no other session, and bounds no provider's own agent loop. It
writes only under the ignored support tree; the owning Spec Task remains the
record of the loop's outcome, and this state file is a projection of it.
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ("scripts", "tests")

ROOT = Path(__file__).resolve().parents[2]
STATE_ROOT = ROOT / "_workspace/diagnostics/validation/correction-loop"
MAX_STATE_BYTES = 1024 * 1024
STATE_HEADROOM = 4096

# Reaching a limit is a recorded outcome, never a lifecycle transition.
EXIT_RESOLVED = 0
EXIT_CONTINUE = 1
EXIT_STOPPED = 2
EXIT_USAGE = 3

# Failure identity is the diagnostic code with its path where the check emits
# one, and otherwise the normalized first error line. Two shapes are recognised
# because the repository's checks emit both.
KEYED_DIAGNOSTIC = re.compile(
    r'code="(?P<code>[A-Z][A-Z0-9_]*)"(?:\s+path="(?P<path>[^"]*)")?'
)
BRACKET_DIAGNOSTIC = re.compile(r"^\s*\[(?P<code>[A-Z][A-Z0-9_]*)\]\s*(?P<rest>.*)$")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _git(args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def normalize_line(line: str) -> str:
    """Strip decoration and absolute paths so the same failure compares equal.

    A check may name a file absolutely or relative to the repository root, and
    the same defect must produce one identity either way. Both forms are reduced
    to the bare repository-relative path, including the `./` prefix that would
    otherwise keep them distinct.
    """

    text = ANSI.sub("", line).replace(str(ROOT) + "/", "").replace(str(ROOT), "")
    tokens = [
        token[2:] if token.startswith("./") and len(token) > 2 else token
        for token in text.split()
    ]
    return " ".join(token for token in tokens if token)


def failure_identity(output: str) -> str:
    """Return the identity used to detect that a failure repeated.

    A diagnostic code with its path is preferred because it survives wording
    changes. Falling back to the first error line keeps the identity defined for
    a check that emits no code, which is where an unbounded loop would otherwise
    hide.
    """

    for raw in output.splitlines():
        line = normalize_line(raw)
        if not line:
            continue
        keyed = KEYED_DIAGNOSTIC.search(line)
        if keyed:
            path = keyed.group("path") or ""
            return _bounded_identity(f"{keyed.group('code')}@{path}")
        bracket = BRACKET_DIAGNOSTIC.match(line)
        if bracket:
            rest = bracket.group("rest")
            path = rest.split(":", 1)[0].strip() if ":" in rest else ""
            return _bounded_identity(f"{bracket.group('code')}@{path}")
    for raw in output.splitlines():
        line = normalize_line(raw)
        if line:
            return _bounded_identity(f"line:{line}")
    return "line:<no output>"


def _bounded_identity(identity: str) -> str:
    encoded = identity.encode()
    if len(encoded) <= 512:
        return identity
    digest = hashlib.sha256(encoded).hexdigest()
    prefix = encoded[:240].decode("utf-8", errors="ignore")
    return f"{prefix}...sha256:{digest}"


def _digest_paths(paths: list[str]) -> str:
    """Hash a path list together with the current content of each path."""

    digest = hashlib.sha256()
    for relative in sorted(paths):
        if Path(relative).is_absolute() or ".." in Path(relative).parts:
            raise ValueError(f"path escapes the repository: {relative!r}")
        digest.update(relative.encode())
        digest.update(b"\0")
        candidate = ROOT / relative
        if (
            not candidate.resolve(strict=False).is_relative_to(ROOT.resolve())
            and not candidate.is_symlink()
        ):
            raise ValueError(f"path resolves outside the repository: {relative!r}")
        try:
            if candidate.is_symlink():
                digest.update(os.readlink(candidate).encode())
            elif candidate.is_file():
                digest.update(hashlib.sha256(candidate.read_bytes()).digest())
            else:
                digest.update(b"<absent-or-directory>")
        except OSError as exc:
            digest.update(f"<unreadable:{exc.errno}>".encode())
        digest.update(b"\n")
    return digest.hexdigest()


def change_set_digest() -> str:
    """Signature of the working tree's current change set against HEAD."""

    porcelain = _git(["status", "--porcelain=v1", "-uall"])
    paths: list[str] = []
    for line in porcelain.splitlines():
        if len(line) < 4:
            continue
        entry = line[3:]
        # A rename records "old -> new"; the destination is the current content.
        if " -> " in entry:
            entry = entry.split(" -> ", 1)[1]
        paths.append(entry.strip().strip('"'))
    return hashlib.sha256(
        (porcelain + "\n" + _digest_paths(paths)).encode("utf-8")
    ).hexdigest()


def guard_digest(guards: list[str]) -> str:
    """Signature of the paths the caller declared as check definitions."""

    if not guards:
        return ""
    tracked: list[str] = []
    for guard in guards:
        if Path(guard).is_absolute() or ".." in Path(guard).parts:
            raise ValueError(f"guard escapes the repository: {guard!r}")
        listed = _git(["ls-files", "--", guard]).splitlines()
        tracked.extend(entry for entry in listed if entry)
        if not listed:
            tracked.append(guard)
    return _digest_paths(tracked)


def state_path(loop: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", loop):
        raise ValueError(f"loop name is not a safe single segment: {loop!r}")
    return STATE_ROOT / f"{loop}.json"


def candidate_digest() -> str:
    """Bind an automatic observation to HEAD and the current working candidate."""

    head = _git(["rev-parse", "HEAD"]).strip()
    return hashlib.sha256(f"{head}\0{change_set_digest()}".encode()).hexdigest()


def _safe_state_path(path: Path) -> None:
    """Reject linked state directories/files in the trusted local support tree."""

    for component in (*reversed(path.parents), path):
        if component.is_symlink():
            raise ValueError(f"linked loop state path is unsafe: {component}")


@contextlib.contextmanager
def state_lock(loop: str):
    path = state_path(loop)
    path.parent.mkdir(parents=True, exist_ok=True)
    _safe_state_path(path.parent)
    lock_path = path.with_suffix(".lock")
    _safe_state_path(lock_path)
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(lock_path, flags, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("loop lock is not a regular file")
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def load_state(loop: str) -> dict | None:
    path = state_path(loop)
    _safe_state_path(path)
    if not path.is_file():
        return None
    if path.stat().st_size > MAX_STATE_BYTES:
        raise ValueError("loop state exceeds the supported size")
    state = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or state.get("loop") != loop:
        raise ValueError("loop state identity is invalid")
    for key, expected in (
        ("task", str),
        ("check", str),
        ("guards", list),
        ("iterations", list),
        ("resets", list),
    ):
        if not isinstance(state.get(key), expected):
            raise TypeError(f"loop state field {key} is invalid")
    if state.get("stopped") is not None and not isinstance(state["stopped"], dict):
        raise ValueError("loop stopped state is invalid")
    if (
        not isinstance(state.get("generation", 0), int)
        or state.get("generation", 0) < 0
    ):
        raise ValueError("loop generation is invalid")
    return state


def save_state(state: dict) -> None:
    path = state_path(state["loop"])
    path.parent.mkdir(parents=True, exist_ok=True)
    _safe_state_path(path)
    encoded = (json.dumps(state, indent=2) + "\n").encode()
    if len(encoded) > MAX_STATE_BYTES:
        raise ValueError("loop state capacity reached; prior state preserved")
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.stem}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def new_state(
    loop: str,
    task: str,
    check: str,
    guards: list[str],
    maximum: int | None,
    initial_guard_digest: str | None = None,
) -> dict:
    return {
        "loop": loop,
        "task": task,
        "check": check,
        "guards": guards,
        "max_corrections": maximum,
        "limit_source": "explicit" if maximum is not None else "none",
        "created": _now(),
        "run_id": uuid.uuid4().hex,
        "generation": 0,
        "candidate": None,
        "candidate_mode": "auto",
        "in_flight": None,
        "handoff_claim": None,
        "guard_digest": initial_guard_digest
        if initial_guard_digest is not None
        else guard_digest(guards),
        "iterations": [],
        "resets": [],
        "stopped": None,
    }


def stop(state: dict, reason: str, detail: str) -> dict:
    state["stopped"] = {"reason": reason, "detail": detail, "at": _now()}
    return state


def report(state: dict, decision: str, reason: str, detail: str) -> None:
    """Print the decision the caller acts on, and where its record belongs."""

    print(f"loop={state['loop']} task={state['task']}")
    print(f"decision={decision} reason={reason}")
    print(f"detail={detail}")
    print(
        f"corrections_used={len(state['iterations'])} "
        f"max_corrections={state['max_corrections']}"
    )
    if not state["guards"]:
        print(
            "guards=none; no check-definition path is protected in this loop, "
            "so a weakened check would not be detected here"
        )
    else:
        print(f"guards={','.join(state['guards'])}")
    if state["resets"]:
        print(f"resets={len(state['resets'])} (a reset is recorded, never silent)")
    if decision == "stop":
        print(
            "Record this outcome in the owning Spec Task with the last failure "
            "and the next action; this state file is a projection, not the record."
        )


def observe(args: argparse.Namespace) -> int:
    candidate = args.candidate or candidate_digest()
    initial_guard_digest = guard_digest(args.guard) if args.guard else ""
    with state_lock(args.loop):
        state = load_state(args.loop)
        if state is None:
            state = new_state(
                args.loop,
                args.task,
                args.check,
                args.guard,
                args.max_corrections,
                initial_guard_digest,
            )
        elif state["task"] != args.task:
            raise ValueError("the owning Task differs from the recorded loop")
        if state.get("in_flight"):
            report(
                state,
                "stop",
                "claim-busy",
                "another observer owns this loop generation",
            )
            return EXIT_STOPPED
        if state["check"] != args.check:
            if not state["stopped"]:
                stop(state, "check-changed", f"recorded check was {state['check']!r}")
                state["generation"] = state.get("generation", 0) + 1
                state["in_flight"] = None
                state["handoff_claim"] = None
                save_state(state)
            report(
                state,
                "stop",
                "check-changed",
                "the observed check is not the recorded one",
            )
            return EXIT_STOPPED
        if state["stopped"]:
            stopped = state["stopped"]
            report(
                state,
                "stop",
                "already-stopped",
                f"loop stopped at {stopped['at']} for {stopped['reason']}: {stopped['detail']}",
            )
            return EXIT_STOPPED
        if state.get("candidate_mode") == "explicit" and args.candidate != state.get(
            "candidate"
        ):
            raise ValueError("the recorded explicit candidate changed")
        if "limit_source" not in state:
            state["limit_source"] = (
                "legacy-default" if state["max_corrections"] == 3 else "explicit"
            )
        if args.max_corrections is not None:
            if (
                state["limit_source"] == "explicit"
                and state["max_corrections"] != args.max_corrections
            ):
                raise ValueError("the recorded explicit correction limit changed")
            state["max_corrections"] = args.max_corrections
            state["limit_source"] = "explicit"
        elif state["limit_source"] == "legacy-default":
            state["max_corrections"] = None
            state["limit_source"] = "none"
        state["run_id"] = state.get("run_id") or uuid.uuid4().hex
        state["generation"] = state.get("generation", 0) + 1
        state["candidate"] = candidate
        state["candidate_mode"] = "explicit" if args.candidate else "auto"
        state["handoff_claim"] = None
        claim = {
            "owner": uuid.uuid4().hex,
            "run_id": state["run_id"],
            "generation": state["generation"],
            "task": args.task,
            "candidate": candidate,
        }
        state["in_flight"] = claim
        if (
            len((json.dumps(state, indent=2) + "\n").encode())
            > MAX_STATE_BYTES - STATE_HEADROOM
        ):
            state["in_flight"] = None
            stop(
                state, "state-capacity", "loop state capacity reached before the check"
            )
            save_state(state)
            report(state, "stop", "state-capacity", state["stopped"]["detail"])
            return EXIT_STOPPED
        save_state(state)

    # The potentially long check and all Git reads run without the state lock.
    if state["guards"] and guard_digest(state["guards"]) != state["guard_digest"]:
        return _publish_observation(args.loop, claim, None, "guarded-path-changed")
    try:
        completed = subprocess.run(  # nosec B602 - operator-supplied check command
            args.check,
            shell=True,
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
    except KeyboardInterrupt:
        return _publish_observation(args.loop, claim, None, "cancelled")
    if state["guards"] and guard_digest(state["guards"]) != state["guard_digest"]:
        return _publish_observation(args.loop, claim, None, "guarded-path-changed")
    digest = change_set_digest() if completed.returncode else None
    current_candidate = args.candidate or candidate_digest()
    return _publish_observation(
        args.loop, claim, completed, None, digest, current_candidate
    )


def _publish_observation(
    loop: str,
    claim: dict,
    completed: subprocess.CompletedProcess | None,
    forced_stop: str | None,
    digest: str | None = None,
    current_candidate: str | None = None,
) -> int:
    with state_lock(loop):
        state = load_state(loop)
        if state is None or state.get("in_flight") != claim or state.get("stopped"):
            if state is not None:
                report(
                    state,
                    "stop",
                    "stale-claim",
                    "a newer cancellation, reset, or claim owns this loop",
                )
            return EXIT_STOPPED
        state["in_flight"] = None
        added_iteration = False
        if forced_stop == "guarded-path-changed":
            stop(
                state,
                forced_stop,
                "a declared check-definition path changed during the loop",
            )
        elif current_candidate is not None and current_candidate != claim["candidate"]:
            stop(
                state,
                "candidate-changed",
                "the working candidate changed while the check ran",
            )
        elif forced_stop == "cancelled":
            stop(state, forced_stop, "interrupted while running the check")
        elif completed is not None and completed.returncode == 0:
            stop(state, "resolved", "the check passed")
        else:
            assert completed is not None and digest is not None
            identity = failure_identity(completed.stdout + completed.stderr)
            previous = state["iterations"][-1] if state["iterations"] else None
            state["iterations"].append(
                {
                    "n": len(state["iterations"]) + 1,
                    "at": _now(),
                    "exit": completed.returncode,
                    "failure_identity": identity,
                    "change_set": digest,
                }
            )
            added_iteration = True
            if previous and previous["failure_identity"] == identity:
                stop(state, "repeated-failure", f"identity {identity} occurred twice")
            elif previous and previous["change_set"] == digest:
                stop(
                    state,
                    "stagnation",
                    "the change set did not move between iterations",
                )
            elif (
                state["max_corrections"] is not None
                and len(state["iterations"]) >= state["max_corrections"]
            ):
                stop(
                    state,
                    "iteration-limit",
                    f"{state['max_corrections']} corrections attempted; last failure {identity}",
                )
        if (
            len((json.dumps(state, indent=2) + "\n").encode())
            > MAX_STATE_BYTES - STATE_HEADROOM
        ):
            last_identity = (
                state["iterations"][-1]["failure_identity"]
                if added_iteration
                else "none"
            )
            if added_iteration:
                state["iterations"].pop()
            stop(
                state,
                "state-capacity",
                f"loop state capacity reached; last failure {last_identity}",
            )
        save_state(state)
        if state["stopped"]:
            reason = state["stopped"]["reason"]
            report(state, "stop", reason, state["stopped"]["detail"])
            return EXIT_RESOLVED if reason == "resolved" else EXIT_STOPPED
        report(
            state,
            "continue",
            "failing",
            f"last failure {state['iterations'][-1]['failure_identity']}",
        )
        return EXIT_CONTINUE


def cancel(args: argparse.Namespace) -> int:
    with state_lock(args.loop):
        state = load_state(args.loop)
        if state is None:
            print(f"no loop state for {args.loop}", file=sys.stderr)
            return EXIT_USAGE
        _check_binding(state, args, mutation=True)
        if not state["stopped"]:
            stop(state, "cancelled", args.reason)
            state["generation"] = state.get("generation", 0) + 1
            state["in_flight"] = None
            state["handoff_claim"] = None
            save_state(state)
        report(state, "stop", state["stopped"]["reason"], state["stopped"]["detail"])
        return EXIT_STOPPED


def reset(args: argparse.Namespace) -> int:
    before = load_state(args.loop)
    current_guard = guard_digest(before["guards"]) if before else None
    with state_lock(args.loop):
        state = load_state(args.loop)
        if state is None:
            print(f"no loop state for {args.loop}", file=sys.stderr)
            return EXIT_USAGE
        _check_binding(state, args, mutation=True)
        if (
            before is None
            or state["guards"] != before["guards"]
            or state.get("generation", 0) != before.get("generation", 0)
        ):
            raise ValueError("the loop state changed during reset")
        state["resets"].append(
            {
                "at": _now(),
                "reason": args.reason,
                "cleared": state["stopped"],
                "corrections_used": len(state["iterations"]),
                "iterations": list(state["iterations"]),
            }
        )
        state["iterations"] = []
        state["stopped"] = None
        state["guard_digest"] = current_guard
        state["generation"] = state.get("generation", 0) + 1
        state["run_id"] = uuid.uuid4().hex
        state["in_flight"] = None
        state["handoff_claim"] = None
        save_state(state)
        report(state, "continue", "reset", args.reason)
        return EXIT_CONTINUE


def _check_binding(
    state: dict, args: argparse.Namespace, mutation: bool = False
) -> None:
    if args.task is not None and args.task != state["task"]:
        raise ValueError("the owning Task differs from the recorded loop")
    if args.candidate is not None and args.candidate != state.get("candidate"):
        raise ValueError("the candidate differs from the recorded loop")
    if (
        mutation
        and state.get("candidate_mode") == "explicit"
        and (args.task is None or args.candidate is None)
    ):
        raise ValueError("explicit candidate state requires --task and --candidate")


def claim_handoff(args: argparse.Namespace) -> int:
    """Atomically give one owner token the current finalized observation."""

    if not args.task or not args.candidate or not args.owner:
        raise ValueError("handoff claim requires --task, --candidate, and --owner")
    if len(args.owner) > 128 or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._:-]*", args.owner
    ):
        raise ValueError("handoff owner token is invalid")
    with state_lock(args.loop):
        state = load_state(args.loop)
        if state is None:
            raise ValueError("no loop state to claim")
        _check_binding(state, args, mutation=True)
        if state.get("in_flight"):
            report(state, "stop", "claim-busy", "observation has not finalized")
            return EXIT_STOPPED
        if not state["iterations"] and not state["stopped"]:
            report(
                state,
                "stop",
                "no-observation",
                "no observation finalized in this generation",
            )
            return EXIT_STOPPED
        target = {
            "owner": args.owner,
            "run_id": state.get("run_id"),
            "generation": state.get("generation", 0),
            "task": args.task,
            "candidate": args.candidate,
        }
        existing = state.get("handoff_claim")
        if existing is not None and existing != target:
            report(
                state, "stop", "handoff-claimed", "another owner holds this generation"
            )
            return EXIT_STOPPED
        if existing is None:
            state["handoff_claim"] = target
            save_state(state)
        report(state, "continue", "handoff-claimed", f"owner {args.owner}")
        return EXIT_CONTINUE


def status(args: argparse.Namespace) -> int:
    with state_lock(args.loop):
        state = load_state(args.loop)
    if state is None:
        print(f"no loop state for {args.loop}", file=sys.stderr)
        return EXIT_USAGE
    _check_binding(state, args)
    if state["stopped"]:
        report(state, "stop", state["stopped"]["reason"], state["stopped"]["detail"])
        return EXIT_STOPPED
    last = (
        state["iterations"][-1]["failure_identity"] if state["iterations"] else "none"
    )
    report(state, "continue", "open", f"last failure {last}")
    return EXIT_CONTINUE


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser(
        "observe", help="run the named check and decide continue or stop"
    )
    run.add_argument("--check", required=True, help="the check command to run")
    run.add_argument("--candidate", help="explicit identifier of this exact candidate")
    run.add_argument(
        "--task", required=True, help="the owning Spec Task that records the outcome"
    )
    run.add_argument(
        "--loop", default="default", help="loop name; one state file per loop"
    )
    run.add_argument(
        "--guard",
        action="append",
        default=[],
        help="a path whose change ends the loop; declare the check's own definition here",
    )
    run.add_argument(
        "--max-corrections",
        type=int,
        help="optional caller-selected correction limit; no count limit by default",
    )
    run.set_defaults(handler=observe)

    for name, handler, needs_reason in (
        ("cancel", cancel, True),
        ("reset", reset, True),
        ("status", status, False),
    ):
        node = sub.add_parser(name)
        node.add_argument("--loop", default="default")
        node.add_argument("--task")
        node.add_argument("--candidate")
        if needs_reason:
            node.add_argument("--reason", required=True)
        node.set_defaults(handler=handler)
    handoff = sub.add_parser(
        "claim", help="claim one finalized observation for handoff"
    )
    handoff.add_argument("--loop", default="default")
    handoff.add_argument("--task", required=True)
    handoff.add_argument("--candidate", required=True)
    handoff.add_argument(
        "--owner", required=True, help="stable token for idempotent retries"
    )
    handoff.set_defaults(handler=claim_handoff)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    maximum = getattr(args, "max_corrections", None)
    if maximum is not None and maximum < 1:
        print("max-corrections must be at least 1", file=sys.stderr)
        return EXIT_USAGE
    try:
        return args.handler(args)
    except (ValueError, TypeError, RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    raise SystemExit(main())
