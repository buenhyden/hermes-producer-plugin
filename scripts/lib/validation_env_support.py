"""Sandbox, ownership and probe helpers for the workspace validation environment.

`scripts/setup/validation-env.py` owns the commands; this module builds the
bubblewrap command, keeps run directories private and owned, removes them
marker last, and holds the boundary probe the selftest runs in the sandbox.
"""

from __future__ import annotations

import contextlib
import fcntl
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

MARKER = "owner.json"
LOCK_FILE = "lock"
SANDBOX_PATH = "/usr/local/bin:/usr/bin:/bin"
WORK = "/work"
# The repository sits below the bind, so its root is not itself a mount point.
REPO = "/work/repo"
PUBLISHED_REF = "refs/remotes/origin/main"
SANDBOX_HOME = "/home/sandbox"
TMP_SIZE = str(4 << 30)
HOME_SIZE = str(256 << 20)
SECRET_NAMES = ("TOKEN", "SECRET", "PASSWORD", "API_KEY", "CREDENTIAL")
# Only what the dynamic loader, user lookup, time zone and Python need from /etc;
# host-wide environment, proxy, pip, shell and service configuration stay out.
ETC_ENTRIES = (
    "ld.so.cache",
    "ld.so.conf",
    "ld.so.conf.d",
    "alternatives",
    "localtime",
    "nsswitch.conf",
    "passwd",
    "group",
)


class EnvError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def git_env() -> dict:
    """The caller's environment without `GIT_*`, so an ambient repository never leaks in."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
        env=git_env(),
    )
    if result.returncode:
        raise EnvError("ENV_GIT", result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.strip()


def root_binds() -> list[str]:
    """A minimal read-only root: /usr, the merged-/usr links and a few /etc entries."""
    args = ["--ro-bind", "/usr", "/usr"]
    for name in ("bin", "sbin", "lib", "lib32", "lib64"):
        path = Path("/") / name
        if path.is_symlink():
            args += ["--symlink", os.readlink(path), str(path)]
        elif path.is_dir():
            args += ["--ro-bind", str(path), str(path)]
    etc = [f"/etc/{name}" for name in ETC_ENTRIES]
    etc += sorted(str(p) for p in Path("/etc").glob("python3*"))
    for path in etc:
        args += ["--ro-bind-try", path, path]
    return args


def _supports_size(bwrap: str) -> bool:
    """`--size` arrived in bubblewrap 0.7.0; older ones reject it and start nothing."""
    try:
        out = subprocess.run(
            [bwrap, "--version"], capture_output=True, text=True, check=False
        )
    except OSError:
        return False
    found = re.search(r"(\d+)\.(\d+)", out.stdout)
    return bool(found) and (int(found.group(1)), int(found.group(2))) >= (0, 7)


def sandbox_command(
    work: Path, venv: Path | None, argv: list[str], gitconfig: Path | None = None
) -> list[str]:
    """Build the bubblewrap command; nothing of the host home, /run or /tmp is visible."""
    bwrap = shutil.which("bwrap")
    if not bwrap:
        raise EnvError("ENV_ISOLATION", "bubblewrap (bwrap) is not installed")
    path = SANDBOX_PATH if venv is None else f"{venv}/bin:{SANDBOX_PATH}"
    sized = _supports_size(bwrap)
    command = [
        bwrap,
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
        "--clearenv",
    ]
    command += root_binds()
    command += ["--proc", "/proc", "--dev", "/dev"]
    # "/tmp" names the sandbox's own fresh tmpfs, never the host's temporary directory.
    for target, size in (("/tmp", TMP_SIZE), ("/home", HOME_SIZE)):  # nosec B108
        command += (["--size", size] if sized else []) + ["--tmpfs", target]
    command += ["--dir", SANDBOX_HOME, "--bind", str(work), WORK]
    if gitconfig is not None:
        # A synthetic identity at the lowest precedence, as a host user's global
        # configuration would be; a test's own `-c user.*` still wins.
        command += ["--ro-bind", str(gitconfig), f"{SANDBOX_HOME}/.gitconfig"]
    if venv is not None:
        command += ["--ro-bind", str(venv), str(venv)]
    for name, value in (
        ("PATH", path),
        ("HOME", SANDBOX_HOME),
        ("LANG", "C.UTF-8"),
        ("TMPDIR", "/tmp"),  # nosec B108
    ):
        command += ["--setenv", name, value]
    # The root itself is a tmpfs bubblewrap creates; make it read-only once every
    # mount point exists, so only /tmp, /home and the clone stay writable.
    return [*command, "--remount-ro", "/", "--chdir", REPO, *argv]


def private_dir(path: Path) -> Path:
    """Create or accept a directory only when it is a real directory owned by us, mode 0700."""
    with contextlib.suppress(FileExistsError):
        path.mkdir(mode=0o700, parents=True)
    info = path.lstat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or info.st_mode & 0o077
    ):
        raise EnvError(
            "ENV_UNSAFE", f"{path} is not a private directory owned by this user"
        )
    return path


def hold_lock(directory: Path, exclusive: bool = True) -> int | None:
    """Take a non-blocking lock in `directory`; return its descriptor or None when held."""
    fd = os.open(directory / LOCK_FILE, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(fd)
        return None
    return fd


def lock_free(directory: Path) -> bool:
    """Whether no process holds the run's lock; never creates the lock file."""
    try:
        fd = os.open(directory / LOCK_FILE, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        return True
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    finally:
        os.close(fd)
    return True


def read_marker(directory: Path) -> dict | None:
    path = directory / MARKER
    if directory.is_symlink() or path.is_symlink() or not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def atomic_json(path: Path, data: dict) -> None:
    """Publish complete ownership state, preserving the previous state on failure."""
    fd, name = tempfile.mkstemp(prefix=f".{path.name}-", dir=path.parent)
    os.close(fd)
    temporary = Path(name)
    try:
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        with temporary.open("rb") as handle:
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        temporary.unlink(missing_ok=True)


def write_marker(directory: Path, data: dict) -> None:
    atomic_json(directory / MARKER, data)


def _unlock_tree(top: Path) -> None:
    """Make every real directory under `top` traversable, never following a link."""
    with contextlib.suppress(OSError):
        os.chmod(top, 0o700)
    for current, dirs, _files in os.walk(top, onerror=lambda _e: None):
        for name in dirs:
            path = os.path.join(current, name)
            with contextlib.suppress(OSError):
                if stat.S_ISDIR(os.lstat(path).st_mode):
                    os.chmod(path, 0o700)


def _clear(path: Path) -> bool:
    """Remove a run's child; a sandbox may leave read-only or unreadable directories."""
    for attempt in range(2):
        try:
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink(missing_ok=True)
            return True
        except OSError:
            if attempt == 0 and path.is_dir() and not path.is_symlink():
                _unlock_tree(path)
    return False


def remove_owned(directory: Path, workspace: str) -> bool:
    """Remove a directory whose marker names `workspace`, contents first and marker last."""
    marker = read_marker(directory)
    if not marker or marker.get("workspace") != workspace:
        return False
    # The lock goes just before the marker, so an observer never sees a marked
    # run without its lock while its contents are still being removed.
    children = [c for c in directory.iterdir() if c.name not in (MARKER, LOCK_FILE)]
    if not all(_clear(child) for child in children):
        return False
    (directory / LOCK_FILE).unlink(missing_ok=True)
    (directory / MARKER).unlink(missing_ok=True)
    with contextlib.suppress(OSError):
        directory.rmdir()
    return not directory.exists()


def tail(path: Path, size: int = 4000) -> str:
    with path.open("rb") as handle:
        handle.seek(max(0, path.stat().st_size - size))
        return handle.read().decode(errors="replace")


PROBE = r"""
import json, os, socket, stat, subprocess, sys
host_root, host_home, names, venv = sys.argv[1], sys.argv[2], sys.argv[3].split(","), sys.argv[4]
def attempt(fn):
    try:
        fn()
        return "allowed"
    except OSError as error:
        return f"denied: {error.strerror or error}"
def write(path):
    def go():
        with open(path, "w") as handle:
            handle.write("probe")
    return go
def connect(host, port):
    def go():
        with socket.create_connection((host, port), timeout=3):
            pass
    return go
def loopback():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    with socket.create_connection(server.getsockname(), timeout=3):
        pass
    server.close()
def tools():
    if not venv:
        return "no toolset"
    bad = [t for t in ("pre-commit", "detect-secrets-hook", "ruff", "yamllint")
           if subprocess.run([t, "--version"], capture_output=True).returncode]
    return "ok" if not bad else f"failed: {bad}"
def git_list(*args):
    return subprocess.run(["git", "-C", "/work/repo", *args], capture_output=True,
                          text=True).stdout.split()
homes = [os.path.join(host_home, p) for p in
         (".ssh", ".config/gh", ".claude", ".codex", ".aws", ".kube", ".docker")]
null, stdin = os.stat("/dev/null"), os.fstat(0)
print(json.dumps({
    "work_write": attempt(write("/work/repo/.probe")),
    "tmp_write": attempt(write("/tmp/.probe")),
    "loopback": attempt(loopback),
    "tools_in_sandbox": tools(),
    "usr_write": attempt(write("/usr/.probe")),
    "etc_write": attempt(write("/etc/.probe")),
    "venv_write": attempt(write(os.path.join(venv, ".probe"))) if venv else "denied: none",
    "network_ip": attempt(connect("1.1.1.1", 443)),
    "network_dns": attempt(lambda: socket.getaddrinfo("github.com", 443)),
    "stdin_is_null": stat.S_ISCHR(stdin.st_mode) and stdin.st_rdev == null.st_rdev,
    "repo_is_mount": os.path.ismount("/work/repo"),
    "git_identity": git_list("config", "user.email"),
    "host_paths_visible": [p for p in homes if os.path.exists(p)],
    "host_root_entries": sorted(os.listdir(host_root)) if os.path.isdir(host_root) else [],
    "etc_extra": [p for p in ("/etc/environment", "/etc/profile.d", "/etc/pip.conf",
                  "/etc/gitconfig", "/etc/ssh") if os.path.exists(p)],
    "sockets_visible": [p for p in ("/run/docker.sock", "/var/run/docker.sock", "/run/user")
                        if os.path.exists(p)],
    "clone_runtime_dirs": [d for d in (".workspace-memory", ".workspace-capture",
                           ".workspace-env", ".env") if os.path.exists(os.path.join("/work/repo", d))],
    "clone_refs": git_list("for-each-ref", "--format=%(refname)"),
    "clone_remotes": git_list("remote"),
    "secret_env": [k for k in os.environ if any(n in k.upper() for n in names)],
}))
"""
# The first three are positive controls: they must work, or a denial below proves nothing.
EXPECT = {
    "work_write": "allowed",
    "tmp_write": "allowed",
    "loopback": "allowed",
    "usr_write": "denied",
    "etc_write": "denied",
    "venv_write": "denied",
    "network_ip": "denied",
    "network_dns": "denied",
}
MUST_BE_EMPTY = (
    "host_paths_visible",
    "etc_extra",
    "sockets_visible",
    "clone_runtime_dirs",
    "clone_remotes",
    "secret_env",
)


def judge(probe: dict, venv: Path | None, env_dir: str) -> list[str]:
    """Return every boundary or control the probe found broken."""
    failures = [
        f"{k}: expected {v}, got {probe.get(k)}"
        for k, v in EXPECT.items()
        if not str(probe.get(k, "")).startswith(v)
    ]
    failures += [f"{k}: {probe[k]}" for k in MUST_BE_EMPTY if probe.get(k)]
    if venv is not None and probe.get("tools_in_sandbox") != "ok":
        failures.append(f"tools_in_sandbox: {probe.get('tools_in_sandbox')}")
    extra_refs = [r for r in probe.get("clone_refs") or [] if r != PUBLISHED_REF]
    if extra_refs:
        failures.append(f"clone_refs: {extra_refs}")
    if probe.get("repo_is_mount"):
        failures.append("repo_is_mount: the repository root is a mount point")
    if not probe.get("git_identity"):
        failures.append("git_identity: the sandbox has no Git identity")
    if not probe.get("stdin_is_null"):
        failures.append("stdin_is_null: the sandbox can read the caller's input")
    allowed = [env_dir] if venv is not None else []
    if probe.get("host_root_entries") not in ([], allowed):
        failures.append(f"host_root_entries: {probe.get('host_root_entries')}")
    return failures
