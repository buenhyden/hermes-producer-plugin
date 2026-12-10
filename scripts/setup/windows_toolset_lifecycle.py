"""Recoverable lifecycle operations for an owned Windows validation toolset."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import sys
from contextlib import ExitStack, contextmanager
from pathlib import Path

import windows_validation_env as env

SOURCE_TREES = ()
_HASH = re.compile(r"[a-f0-9]{64}\Z")


def _directory_exists(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise env.WindowsEnvError("ENV_UNSAFE", "Toolset directory is redirected")
    return True


def _exists(path: Path) -> bool:
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def _write_exclusive(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, sort_keys=True)
        stream.flush()
        os.fsync(stream.fileno())


def _remove_owned_file(path: Path) -> None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or getattr(info, "st_file_attributes", 0) & 0x400
    ):
        raise env.WindowsEnvError(
            "ENV_UNSAFE", "Toolset marker is not a single-link regular file"
        )
    path.unlink()


def _remove_owned_tree(directory: Path, name: str) -> None:
    if name not in {"venv", "venv-backup", "venv-removed"}:
        raise env.WindowsEnvError("ENV_UNSAFE", "Unexpected toolset cleanup target")
    target = directory / name
    try:
        root = target.lstat()
    except FileNotFoundError:
        return
    if not stat.S_ISDIR(root.st_mode) or getattr(root, "st_file_attributes", 0) & 0x400:
        raise env.WindowsEnvError("ENV_UNSAFE", "Toolset cleanup target is redirected")
    for current, directories, files in os.walk(target, followlinks=False):
        for child in (*directories, *files):
            info = (Path(current) / child).lstat()
            if getattr(info, "st_file_attributes", 0) & 0x400 or (
                stat.S_ISREG(info.st_mode) and info.st_nlink != 1
            ):
                raise env.WindowsEnvError(
                    "ENV_UNSAFE", "Toolset contains a link or redirected path"
                )
            if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
                raise env.WindowsEnvError(
                    "ENV_UNSAFE", "Toolset contains an unsafe node"
                )
    shutil.rmtree(target)


def _ready(directory: Path, owner: str) -> dict | None:
    ready = env._read_marker(directory / "ready.json")
    if ready is not None and (
        set(ready) != {"workspace", "state", "lock_sha256"}
        or ready.get("workspace") != owner
        or ready.get("state") != "ready"
        or not isinstance(ready.get("lock_sha256"), str)
        or not _HASH.fullmatch(ready["lock_sha256"])
    ):
        raise env.WindowsEnvError("ENV_FOREIGN", "Toolset ready marker is invalid")
    return ready


def _replace_ready(directory: Path, owner: str, digest: str) -> None:
    pending = directory / "ready.json.next"
    _remove_owned_file(pending)
    _write_exclusive(
        pending, {"workspace": owner, "state": "ready", "lock_sha256": digest}
    )
    os.replace(pending, directory / "ready.json")


def recover_locked(directory: Path, owner: str, lockfile: Path) -> None:
    journal_path = directory / "transaction.json"
    journal = env._read_marker(journal_path)
    if journal is None:
        _remove_owned_file(directory / "transaction.json.next")
        return
    if (
        set(journal) != {"workspace", "action", "previous", "target"}
        or journal.get("workspace") != owner
        or journal.get("action") not in {"update", "remove"}
        or not isinstance(journal.get("previous"), str)
        or not _HASH.fullmatch(journal["previous"])
        or not isinstance(journal.get("target"), str)
        or not _HASH.fullmatch(journal["target"])
    ):
        raise env.WindowsEnvError(
            "ENV_FOREIGN", "Toolset transaction marker is invalid"
        )
    ready = _ready(directory, owner)
    venv, backup = directory / "venv", directory / "venv-backup"
    if journal["action"] == "update":
        if ready and ready["lock_sha256"] == journal["target"]:
            if (
                not _directory_exists(venv)
                or hashlib.sha256(lockfile.read_bytes()).hexdigest()
                != journal["target"]
                or not env._tools_ready(venv, lockfile)
            ):
                raise env.WindowsEnvError(
                    "ENV_INCOMPLETE",
                    "Updated toolset requires its exact lock for recovery",
                )
            _remove_owned_tree(directory, "venv-backup")
        elif ready and ready["lock_sha256"] == journal["previous"]:
            if _directory_exists(backup):
                _remove_owned_tree(directory, "venv")
                os.rename(backup, venv)
            elif not _directory_exists(venv):
                raise env.WindowsEnvError(
                    "ENV_INCOMPLETE", "Toolset backup is unavailable"
                )
        else:
            raise env.WindowsEnvError(
                "ENV_INCOMPLETE", "Toolset transaction state is ambiguous"
            )
        pending = directory / "ready.json.next"
        _remove_owned_file(pending)
    else:
        removed = directory / "venv-removed"
        venv_exists, removed_exists = (
            _directory_exists(venv),
            _directory_exists(removed),
        )
        if venv_exists and removed_exists:
            raise env.WindowsEnvError(
                "ENV_INCOMPLETE", "Toolset removal state is ambiguous"
            )
        if venv_exists:
            os.rename(venv, removed)
        _remove_owned_tree(directory, "venv-removed")
        if ready is not None:
            (directory / "ready.json").unlink()
        marker = directory / "removed.json"
        existing = env._read_marker(marker)
        expected = {"workspace": owner, "state": "removed"}
        if existing is None:
            _write_exclusive(marker, expected)
        elif existing != expected:
            raise env.WindowsEnvError(
                "ENV_FOREIGN", "Toolset removal marker is invalid"
            )
    journal_path.unlink()


@contextmanager
def _owned(lockfile: Path):
    root = env._git_root()
    directory = root / ".workspace-env" / "windows-managed"
    if not env._present(root):
        raise env.WindowsEnvError("ENV_INCOMPLETE", "Windows toolset is not installed")
    with ExitStack() as stack:
        env._pin(stack, directory, allow_child_writes=True)
        env._pin(stack, lockfile.parent, allow_child_writes=True)
        env.winfile._open(stack, lockfile, directory=False)
        acl = env.inspect_acl(directory)
        if not (
            acl.get("owner_is_current") is True
            and acl.get("untrusted_write") is False
            and acl.get("inheritance_protected") is True
        ):
            raise env.WindowsEnvError(
                "ENV_UNSAFE", "The Windows toolset ACL is not private"
            )
        descriptor = env._lock(directory, create=False)
        try:
            owner = hashlib.sha256(
                os.path.normcase(str(root)).encode("utf-8")
            ).hexdigest()
            if env._read_marker(directory / "owner.json") != {
                "workspace": owner,
                "state": "installing",
            }:
                raise env.WindowsEnvError(
                    "ENV_FOREIGN", "Existing directory is not an owned toolset"
                )
            yield directory, owner
        finally:
            env._unlock(descriptor)


def operate(action: str, apply: bool, lockfile: Path) -> dict:
    if action not in {"update", "remove"}:
        raise ValueError("unknown lifecycle operation")
    if action == "update" and apply and sys.version_info[:2] != (3, 12):
        raise env.WindowsEnvError(
            "ENV_INTERPRETER", "Windows update requires Python 3.12"
        )
    with _owned(lockfile) as (directory, owner):
        journal = env._read_marker(directory / "transaction.json")
        if journal is not None or _exists(directory / "transaction.json.next"):
            if not apply:
                return {
                    "action": "recover",
                    "applied": False,
                    "path": str(directory / "venv"),
                }
            recover_locked(directory, owner, lockfile)
        ready = _ready(directory, owner)
        if ready is None:
            if action == "remove" and env._read_marker(directory / "removed.json") == {
                "workspace": owner,
                "state": "removed",
            }:
                return {
                    "action": "none",
                    "applied": apply,
                    "path": str(directory / "venv"),
                }
            raise env.WindowsEnvError("ENV_INCOMPLETE", "Toolset is not ready")
        digest = hashlib.sha256(lockfile.read_bytes()).hexdigest()
        if action == "update" and ready["lock_sha256"] == digest:
            return {"action": "none", "applied": apply, "path": str(directory / "venv")}
        for reserved in (
            "venv-backup",
            "venv-removed",
            "ready.json.next",
            "removed.json",
        ):
            if _exists(directory / reserved):
                raise env.WindowsEnvError(
                    "ENV_FOREIGN", "Unexpected toolset recovery artifact"
                )
        if not _directory_exists(directory / "venv"):
            raise env.WindowsEnvError(
                "ENV_INCOMPLETE", "Toolset environment is missing"
            )
        if not apply:
            return {"action": action, "applied": False, "path": str(directory / "venv")}
        journal = {
            "workspace": owner,
            "action": action,
            "previous": ready["lock_sha256"],
            "target": digest,
        }
        pending = directory / "transaction.json.next"
        _write_exclusive(pending, journal)
        os.replace(pending, directory / "transaction.json")
        try:
            if action == "update":
                os.rename(directory / "venv", directory / "venv-backup")
                env._install_payload(directory / "venv", lockfile)
                _replace_ready(directory, owner, digest)
            recover_locked(directory, owner, lockfile)
        except BaseException:
            recover_locked(directory, owner, lockfile)
            raise
        return {"action": action, "applied": True, "path": str(directory / "venv")}
