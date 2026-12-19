"""Windows-only, first-install path for the repository validation toolset."""

from __future__ import annotations

import hashlib
import json
import msvcrt
import os
import re
import stat
import subprocess
import sys
from contextlib import ExitStack, contextmanager
from pathlib import Path

import windows_regular_file as winfile
from windows_process_job import run_command, run_python

SOURCE_TREES = ()


def inspect_acl(path: Path) -> dict:
    """Report obvious untrusted write grants; never claim an ACL is safe."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return {"status": "absent"}
    except OSError:
        return {"status": "unknown", "reason": "toolset parent could not be inspected"}
    if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        return {"status": "unsafe", "reason": "toolset parent is not a real directory"}
    system_root = os.environ.get("SystemRoot")
    if not system_root:
        return {
            "status": "unknown",
            "reason": "Windows system directory is unavailable",
        }
    powershell = Path(system_root) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    script = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$acl = Get-Acl -LiteralPath $env:WS_VALIDATION_ACL_PATH
$owner = $acl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value
$current = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$trusted = @($current, 'S-1-5-18', 'S-1-5-32-544')
$writeMask = [long]0x500D0156
$broad = $false
foreach ($rule in $acl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier])) {
    if ($rule.AccessControlType -eq 'Allow' -and
        $trusted -notcontains $rule.IdentityReference.Value -and
        (([long]$rule.FileSystemRights -band $writeMask) -ne 0)) { $broad = $true }
}
@{owner_is_current = ($owner -eq $current); untrusted_write = $broad;
  inheritance_protected = $acl.AreAccessRulesProtected} | ConvertTo-Json -Compress
"""
    environment = {
        key: value
        for key, value in os.environ.items()
        if key.upper() in {"SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP"}
    }
    environment["WS_VALIDATION_ACL_PATH"] = str(path)
    try:
        result = subprocess.run(
            [str(powershell), "-NoProfile", "-NonInteractive", "-Command", script],
            env=environment,
            capture_output=True,
            encoding="utf-8",
            timeout=120,
            check=False,
        )
        if result.returncode:
            return {
                "status": "unknown",
                "reason": "ACL inspection process failed",
                "exit": result.returncode,
            }
        data = json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {"status": "unknown", "reason": "NTFS ACL inspection timed out"}
    except (OSError, UnicodeError, ValueError):
        data = None
    keys = ("owner_is_current", "untrusted_write", "inheritance_protected")
    if not isinstance(data, dict) or any(
        type(data.get(key)) is not bool for key in keys
    ):
        return {"status": "unknown", "reason": "NTFS ACL could not be inspected"}
    return {
        "status": "broad_write" if data["untrusted_write"] else "unverified",
        **data,
    }


class WindowsEnvError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _git_root() -> Path:
    environment = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    environment["GIT_NO_REPLACE_OBJECTS"] = "1"
    result = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True,
        encoding="utf-8",
        env=environment,
        timeout=30,
        check=False,
    )
    if result.returncode:
        raise WindowsEnvError("ENV_GIT", "Cannot identify the main worktree")
    return Path(result.stdout.strip()).parent.absolute()


def _pin(stack: ExitStack, path: Path, *, allow_child_writes: bool = False) -> None:
    if not path.is_absolute() or winfile._kernel.GetDriveTypeW(path.anchor) != 3:
        raise WindowsEnvError("ENV_UNSAFE", "A fixed local drive is required")
    current = Path(path.anchor)
    root_handle, root_info = winfile._open(
        stack, current, directory=True, allow_child_writes=allow_child_writes
    )
    filesystem = winfile.ct.create_unicode_buffer(32)
    if (
        not winfile._kernel.GetVolumeInformationByHandleW(
            root_handle, None, 0, None, None, None, filesystem, len(filesystem)
        )
        or filesystem.value != "NTFS"
    ):
        raise WindowsEnvError("ENV_UNSAFE", "An NTFS volume is required")
    for part in path.parts[1:]:
        current /= part
        _, info = winfile._open(
            stack, current, directory=True, allow_child_writes=allow_child_writes
        )
        if info.volume != root_info.volume:
            raise WindowsEnvError("ENV_UNSAFE", "Directory crosses a volume boundary")


def _make_private(path: Path) -> None:
    system_root = os.environ.get("SystemRoot")
    if not system_root:
        raise WindowsEnvError(
            "ENV_UNAVAILABLE", "Windows system directory is unavailable"
        )
    powershell = Path(system_root) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    script = r"""
$ErrorActionPreference = 'Stop'
$path = $env:WS_PRIVATE_TOOLSET
if (Test-Path -LiteralPath $path) { exit 3 }
$sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = New-Object System.Security.AccessControl.DirectorySecurity
$acl.SetOwner($sid)
$acl.SetAccessRuleProtection($true, $false)
foreach ($item in @($sid.Value, 'S-1-5-18', 'S-1-5-32-544')) {
    $principal = New-Object System.Security.Principal.SecurityIdentifier($item)
    $rule = New-Object System.Security.AccessControl.FileSystemAccessRule($principal, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
    $acl.AddAccessRule($rule)
}
[System.IO.Directory]::CreateDirectory($path, $acl) | Out-Null
"""
    environment = {
        k: v
        for k, v in os.environ.items()
        if k.upper() in {"SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP"}
    }
    environment["WS_PRIVATE_TOOLSET"] = str(path)
    result = subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-Command", script],
        env=environment,
        capture_output=True,
        timeout=120,
        check=False,
    )
    if result.returncode:
        raise WindowsEnvError(
            "ENV_UNSAFE", "Protected toolset directory was not created"
        )


def _lock(directory: Path, *, create: bool = True) -> int:
    path = directory / "lock"
    try:
        info = path.lstat()
    except FileNotFoundError:
        info = None
    if info is None and not create:
        raise WindowsEnvError("ENV_INCOMPLETE", "Toolset lock is missing")
    if info is not None and (
        path.is_symlink()
        or not path.is_file()
        or info.st_nlink != 1
        or getattr(info, "st_file_attributes", 0) & 0x400
    ):
        raise WindowsEnvError("ENV_UNSAFE", "Toolset lock is not a regular file")
    flags = os.O_RDWR | os.O_BINARY | (os.O_CREAT if create else 0)
    descriptor = os.open(path, flags, 0o600)
    try:
        if os.fstat(descriptor).st_size == 0:
            if not create:
                raise WindowsEnvError("ENV_INCOMPLETE", "Toolset lock is empty")
            os.write(descriptor, b"0")
        os.lseek(descriptor, 0, os.SEEK_SET)
        msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
    except (OSError, WindowsEnvError) as error:
        os.close(descriptor)
        if isinstance(error, WindowsEnvError):
            raise
        raise WindowsEnvError("ENV_BUSY", "The Windows toolset is in use") from error
    return descriptor


def _unlock(descriptor: int) -> None:
    try:
        os.lseek(descriptor, 0, os.SEEK_SET)
        msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
    finally:
        os.close(descriptor)


def _present(root: Path) -> bool:
    """Inspect absence only after pinning and validating its existing ancestors."""
    parent = root / ".workspace-env"
    with ExitStack() as stack:
        _pin(stack, root)
        try:
            parent.lstat()
        except FileNotFoundError:
            return False
        _pin(stack, parent)
        try:
            (parent / "windows-managed").lstat()
        except FileNotFoundError:
            return False
        return True


def _tools_ready(venv: Path, lockfile: Path) -> bool:
    python = venv / "Scripts/python.exe"
    try:
        info = python.lstat()
        if not python.is_file() or getattr(info, "st_file_attributes", 0) & 0x400:
            return False
        pins = {
            name.lower(): version
            for name, version in re.findall(
                r"(?m)^([A-Za-z0-9_.-]+)==([^\s]+)",
                lockfile.read_text(encoding="utf-8"),
            )
        }
        names = (
            "pre-commit",
            "detect-secrets",
            "jsonschema",
            "pyyaml",
            "ruff",
            "yamllint",
        )
        expected = {name: pins[name] for name in names}
        probe = (
            "import importlib.metadata as m,json; print(json.dumps({n:m.version(n) for n in "
            + repr(names)
            + "}))"
        )
        result = subprocess.run(
            [str(python), "-I", "-B", "-c", probe],
            capture_output=True,
            encoding="utf-8",
            timeout=60,
            check=False,
        )
        if result.returncode or json.loads(result.stdout) != expected:
            return False
        check = subprocess.run(
            [str(python), "-I", "-B", "-m", "pip", "check"],
            capture_output=True,
            timeout=60,
            check=False,
        )
        return check.returncode == 0
    except (OSError, KeyError, ValueError, subprocess.SubprocessError):
        return False


def _read_marker(path: Path) -> dict | None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if (
        path.is_symlink()
        or not path.is_file()
        or getattr(info, "st_file_attributes", 0) & 0x400
        or info.st_nlink != 1
        or info.st_size > 4096
    ):
        raise WindowsEnvError(
            "ENV_FOREIGN", "Toolset marker is not a safe regular file"
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as error:
        raise WindowsEnvError(
            "ENV_INCOMPLETE", "Toolset marker is incomplete"
        ) from error
    if not isinstance(data, dict):
        raise WindowsEnvError("ENV_INCOMPLETE", "Toolset marker is invalid")
    return data


def _publish_ready(path: Path, owner: str, digest: str) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump({"workspace": owner, "state": "ready", "lock_sha256": digest}, stream)
        stream.flush()
        os.fsync(stream.fileno())


def _install_payload(venv: Path, lockfile: Path) -> None:
    base = Path(getattr(sys, "_base_executable", sys.executable))
    made = run_command(
        base,
        [str(base), "-m", "venv", str(venv)],
        cwd=venv.parent,
        env=os.environ.copy(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=300,
    )
    if made:
        raise WindowsEnvError(
            "ENV_INSTALL", "Could not create the Windows virtual environment"
        )
    environment = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("PIP_")
        and k not in {"PYTHONHOME", "PYTHONPATH", "PYTHONUSERBASE"}
    }
    environment.update(
        PIP_CONFIG_FILE=os.devnull,
        PIP_NO_CACHE_DIR="1",
        PIP_DISABLE_PIP_VERSION_CHECK="1",
    )
    result = run_command(
        base,
        [
            str(venv / "Scripts/python.exe"),
            "-m",
            "pip",
            "install",
            "--require-hashes",
            "--no-deps",
            "--only-binary=:all:",
            "--no-input",
            "-r",
            str(lockfile),
        ],
        cwd=venv.parent,
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=900,
    )
    if result or not _tools_ready(venv, lockfile):
        raise WindowsEnvError(
            "ENV_INSTALL", "Locked Windows tool installation failed verification"
        )


@contextmanager
def _verified(root: Path, lockfile: Path, inspect_acl):
    directory = root / ".workspace-env" / "windows-managed"
    venv = directory / "venv"
    with ExitStack() as stack:
        _pin(stack, root)
        _pin(stack, lockfile.parent)
        winfile._open(stack, lockfile, directory=False)
        _pin(stack, directory)
        acl = inspect_acl(directory)
        if not (
            acl.get("owner_is_current") is True
            and acl.get("untrusted_write") is False
            and acl.get("inheritance_protected") is True
        ):
            raise WindowsEnvError(
                "ENV_UNSAFE", f"The Windows toolset ACL is not private: {acl}"
            )
        descriptor = _lock(directory, create=False)
        try:
            if _read_marker(directory / "transaction.json") is not None:
                raise WindowsEnvError(
                    "ENV_INCOMPLETE", "A Windows toolset transaction requires recovery"
                )
            try:
                (directory / "transaction.json.next").lstat()
            except FileNotFoundError:
                pass
            else:
                raise WindowsEnvError(
                    "ENV_INCOMPLETE", "A Windows toolset transaction requires recovery"
                )
            if _read_marker(directory / "removed.json") is not None:
                raise WindowsEnvError(
                    "ENV_INCOMPLETE", "Windows toolset installation requires recovery"
                )
            owner = hashlib.sha256(
                os.path.normcase(str(root)).encode("utf-8")
            ).hexdigest()
            digest = hashlib.sha256(lockfile.read_bytes()).hexdigest()
            marker = _read_marker(directory / "owner.json")
            ready = _read_marker(directory / "ready.json")
            if marker != {"workspace": owner, "state": "installing"}:
                raise WindowsEnvError(
                    "ENV_FOREIGN", "Existing directory is not an owned toolset"
                )
            if ready != {"workspace": owner, "state": "ready", "lock_sha256": digest}:
                raise WindowsEnvError(
                    "ENV_INCOMPLETE",
                    "Windows toolset is incomplete or has a stale lock",
                )
            _pin(stack, venv)
            if not _tools_ready(venv, lockfile):
                raise WindowsEnvError(
                    "ENV_INCOMPLETE", "Installed Windows tools failed verification"
                )
            _pin(stack, venv / "Scripts")
            winfile._open(stack, venv / "Scripts/python.exe", directory=False)
            yield venv, digest
        finally:
            _unlock(descriptor)


def status(lockfile: Path, inspect_acl) -> dict:
    """Inspect a managed toolset without creating files or modifying its state."""
    root = _git_root()
    directory = root / ".workspace-env" / "windows-managed"
    if not _present(root):
        return {"status": "absent", "path": str(directory / "venv")}
    try:
        with _verified(root, lockfile, inspect_acl) as (venv, digest):
            return {"status": "ready", "path": str(venv), "lock_sha256": digest}
    except WindowsEnvError as error:
        if error.code != "ENV_INCOMPLETE":
            raise
        from windows_toolset_lifecycle import _exists, _owned

        with _owned(lockfile) as (directory, owner):
            if _read_marker(directory / "removed.json") == {
                "workspace": owner,
                "state": "removed",
            } and not any(
                _exists(directory / name)
                for name in (
                    "venv",
                    "ready.json",
                    "transaction.json",
                    "transaction.json.next",
                )
            ):
                return {"status": "removed", "path": str(directory / "venv")}
        raise


def validate(lockfile: Path, inspect_acl, arguments: list[str]) -> int:
    """Keep an installed toolset pinned and locked while the local check runs."""
    root = _git_root()
    worktree = Path.cwd()
    if not _present(root):
        raise WindowsEnvError(
            "ENV_INCOMPLETE",
            "Windows managed toolset is not installed; run ws env install --apply",
        )
    with _verified(root, lockfile, inspect_acl) as (venv, _digest):
        environment = os.environ.copy()
        path_entries = [str(venv / "Scripts")]
        node_bin = root / ".workspace-env/node/node_modules/.bin"
        if node_bin.is_dir():
            path_entries.append(str(node_bin))
        environment["PATH"] = (
            os.pathsep.join(path_entries) + os.pathsep + environment.get("PATH", "")
        )
        entry = worktree / "scripts/validation/cli.py"
        return run_python(
            venv / "Scripts/python.exe", entry, arguments, cwd=worktree, env=environment
        )


def install(apply: bool, lockfile: Path, inspect_acl) -> dict:
    root = _git_root()
    parent = root / ".workspace-env"
    directory = parent / "windows-managed"
    venv = directory / "venv"
    digest = hashlib.sha256(lockfile.read_bytes()).hexdigest()
    if not apply:
        return {
            "action": "install",
            "path": str(venv),
            "applied": False,
            "lock_sha256": digest,
        }
    if sys.version_info[:2] != (3, 12):
        raise WindowsEnvError(
            "ENV_INTERPRETER", "Windows installation requires Python 3.12"
        )
    with ExitStack() as stack:
        _pin(stack, root, allow_child_writes=True)
        _pin(stack, lockfile.parent, allow_child_writes=True)
        winfile._open(stack, lockfile, directory=False)
        if hashlib.sha256(lockfile.read_bytes()).hexdigest() != digest:
            raise WindowsEnvError(
                "ENV_UNSAFE", "Toolset lock changed during inspection"
            )
        if not parent.exists():
            parent.mkdir()
        _pin(stack, parent, allow_child_writes=True)
        created = not directory.exists()
        if created:
            _make_private(directory)
        _pin(stack, directory, allow_child_writes=True)
        acl = inspect_acl(directory)
        if not (
            acl.get("owner_is_current") is True
            and acl.get("untrusted_write") is False
            and acl.get("inheritance_protected") is True
        ):
            raise WindowsEnvError(
                "ENV_UNSAFE", f"The Windows toolset ACL is not private: {acl}"
            )
        descriptor = _lock(directory)
        try:
            marker = directory / "owner.json"
            ready = directory / "ready.json"
            owner = hashlib.sha256(
                os.path.normcase(str(root)).encode("utf-8")
            ).hexdigest()
            if not created:
                data = _read_marker(marker)
                if data is None:
                    raise WindowsEnvError(
                        "ENV_FOREIGN", "Existing directory is not an owned toolset"
                    )
                if data.get("workspace") != owner or data.get("state") != "installing":
                    raise WindowsEnvError(
                        "ENV_FOREIGN", "Existing toolset belongs to another workspace"
                    )
                from windows_toolset_lifecycle import (
                    _remove_owned_file,
                    _remove_owned_tree,
                    _replace_ready,
                    recover_locked,
                )

                recover_locked(directory, owner, lockfile)
                expected = {"workspace": owner, "state": "ready", "lock_sha256": digest}
                proof = _read_marker(ready)
                recovered = False
                removed = _read_marker(directory / "removed.json")
                if removed not in (None, {"workspace": owner, "state": "removed"}):
                    raise WindowsEnvError(
                        "ENV_FOREIGN", "Toolset removal marker is invalid"
                    )
                if proof is None and removed is not None:
                    legacy = _read_marker(directory / "owner.json.new")
                    if legacy is not None:
                        if (
                            set(legacy) != {"workspace", "state", "lock_sha256"}
                            or legacy.get("workspace") != owner
                            or legacy.get("state") != "ready"
                            or not isinstance(legacy.get("lock_sha256"), str)
                            or len(legacy["lock_sha256"]) != 64
                            or any(
                                c not in "0123456789abcdef"
                                for c in legacy["lock_sha256"]
                            )
                        ):
                            raise WindowsEnvError(
                                "ENV_FOREIGN", "Legacy toolset marker is invalid"
                            )
                        _remove_owned_file(directory / "owner.json.new")
                if proof is None:
                    proof = _read_marker(directory / "owner.json.new")
                    recovered = proof == expected
                if proof is None:
                    for reserved in ("venv-backup", "venv-removed"):
                        if (directory / reserved).exists():
                            raise WindowsEnvError(
                                "ENV_FOREIGN", "Unexpected toolset recovery artifact"
                            )
                    _remove_owned_file(directory / "ready.json.next")
                    _remove_owned_tree(directory, "venv")
                    _install_payload(venv, lockfile)
                    _replace_ready(directory, owner, digest)
                    if removed is not None:
                        (directory / "removed.json").unlink()
                    return {
                        "action": "recover",
                        "path": str(venv),
                        "applied": True,
                        "lock_sha256": digest,
                    }
                if proof != expected:
                    raise WindowsEnvError(
                        "ENV_INCOMPLETE",
                        "Existing toolset needs manual recovery or update",
                    )
                _pin(stack, venv, allow_child_writes=True)
                if not _tools_ready(venv, lockfile):
                    raise WindowsEnvError(
                        "ENV_INCOMPLETE", "Installed Windows tools failed verification"
                    )
                if recovered:
                    _replace_ready(directory, owner, digest)
                removed = _read_marker(directory / "removed.json")
                if removed is not None:
                    if removed != {"workspace": owner, "state": "removed"}:
                        raise WindowsEnvError(
                            "ENV_FOREIGN", "Toolset removal marker is invalid"
                        )
                    (directory / "removed.json").unlink()
                return {
                    "action": "recover" if recovered else "none",
                    "path": str(venv),
                    "applied": True,
                    "lock_sha256": digest,
                }
            with marker.open("x", encoding="utf-8") as stream:
                json.dump({"workspace": owner, "state": "installing"}, stream)
            _install_payload(venv, lockfile)
            _pin(stack, venv, allow_child_writes=True)
            from windows_toolset_lifecycle import _replace_ready

            _replace_ready(directory, owner, digest)
            return {
                "action": "install",
                "path": str(venv),
                "applied": True,
                "lock_sha256": digest,
            }
        finally:
            _unlock(descriptor)


def dispatch(args, lockfile: Path) -> int:
    if args.command == "doctor":
        try:
            managed = status(lockfile, inspect_acl)
        except WindowsEnvError as error:
            managed = {"status": "unavailable", "reason": error.code}
        except (OSError, ValueError, subprocess.SubprocessError):
            managed = {"status": "unavailable", "reason": "ENV_UNAVAILABLE"}
        print(
            json.dumps(
                {
                    "toolset": {
                        "supported": True,
                        "operations": ["install", "update", "remove"],
                        "managed": managed,
                        "parent_acl": inspect_acl(Path.cwd() / ".workspace-env"),
                    },
                },
                indent=2,
            )
        )
        return 0
    if args.command not in {"install", "update", "remove", "_validate"}:
        print(
            json.dumps(
                {
                    "error": "ENV_UNSUPPORTED",
                    "message": "This managed Windows operation is not supported",
                }
            ),
            file=sys.stderr,
        )
        return 2
    try:
        if args.command == "install":
            print(json.dumps(install(args.apply, lockfile, inspect_acl), indent=2))
            return 0
        if args.command in {"update", "remove"}:
            from windows_toolset_lifecycle import operate

            print(json.dumps(operate(args.command, args.apply, lockfile), indent=2))
            return 0
        arguments = args.arguments
        if arguments and arguments[0] == "--":
            arguments = arguments[1:]
        return validate(lockfile, inspect_acl, arguments)
    except KeyboardInterrupt:
        print("CANCELLED: Windows validation stopped.", file=sys.stderr)
        return 130
    except WindowsEnvError as error:
        print(json.dumps({"error": error.code, "message": str(error)}), file=sys.stderr)
        return 2
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        allowed = {
            "_git_root",
            "_open",
            "_pin",
            "_make_private",
            "_lock",
            "_unlock",
            "_read_marker",
            "_publish_ready",
            "_replace_ready",
            "_install_payload",
            "_stop_job",
            "_run_guarded",
            "_remove_owned_file",
            "_remove_owned_tree",
            "recover_locked",
        }
        name = "external"
        frame = error.__traceback__
        while frame:
            candidate = frame.tb_frame.f_code.co_name
            if candidate in allowed:
                name = candidate
            frame = frame.tb_next
        detail = {
            "kind": type(error).__name__,
            "where": name,
        }
        for field in ("errno", "winerror"):
            value = getattr(error, field, None)
            if type(value) is int:
                detail[field] = value
        if isinstance(error, subprocess.TimeoutExpired) and type(error.timeout) in (
            int,
            float,
        ):
            detail["timeout_seconds"] = error.timeout
        print(
            json.dumps(
                {
                    "error": "ENV_UNAVAILABLE",
                    "message": "Windows toolset operation could not complete",
                    "detail": detail,
                }
            ),
            file=sys.stderr,
        )
        return 2
