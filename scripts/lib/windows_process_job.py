"""Guard Windows validation processes with an owned, kill-on-close Job Object."""

from __future__ import annotations

import ctypes
import os
import secrets
import subprocess
import time
from ctypes import wintypes
from pathlib import Path

if os.name != "nt":
    raise ImportError("Windows Job Objects require native Windows")

SOURCE_TREES = ()
_kernel = ctypes.WinDLL("kernel32", use_last_error=True)


class _BasicLimits(ctypes.Structure):
    _fields_ = [
        ("per_process_user_time", ctypes.c_longlong),
        ("per_job_user_time", ctypes.c_longlong),
        ("limit_flags", wintypes.DWORD),
        ("minimum_working_set", ctypes.c_size_t),
        ("maximum_working_set", ctypes.c_size_t),
        ("active_process_limit", wintypes.DWORD),
        ("affinity", ctypes.c_size_t),
        ("priority_class", wintypes.DWORD),
        ("scheduling_class", wintypes.DWORD),
    ]


class _IoCounters(ctypes.Structure):
    _fields_ = [
        (name, ctypes.c_ulonglong)
        for name in (
            "read_operations",
            "write_operations",
            "other_operations",
            "read_bytes",
            "write_bytes",
            "other_bytes",
        )
    ]


class _ExtendedLimits(ctypes.Structure):
    _fields_ = [
        ("basic", _BasicLimits),
        ("io", _IoCounters),
        ("process_memory", ctypes.c_size_t),
        ("job_memory", ctypes.c_size_t),
        ("peak_process_memory", ctypes.c_size_t),
        ("peak_job_memory", ctypes.c_size_t),
    ]


class _Accounting(ctypes.Structure):
    _fields_ = [
        ("total_user_time", ctypes.c_longlong),
        ("total_kernel_time", ctypes.c_longlong),
        ("period_user_time", ctypes.c_longlong),
        ("period_kernel_time", ctypes.c_longlong),
        ("page_faults", wintypes.DWORD),
        ("total_processes", wintypes.DWORD),
        ("active_processes", wintypes.DWORD),
        ("terminated_processes", wintypes.DWORD),
    ]


_kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
_kernel.CreateJobObjectW.restype = wintypes.HANDLE
_kernel.SetInformationJobObject.argtypes = [
    wintypes.HANDLE,
    ctypes.c_int,
    ctypes.c_void_p,
    wintypes.DWORD,
]
_kernel.SetInformationJobObject.restype = wintypes.BOOL
_kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
_kernel.AssignProcessToJobObject.restype = wintypes.BOOL
_kernel.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
_kernel.TerminateJobObject.restype = wintypes.BOOL
_kernel.QueryInformationJobObject.argtypes = [
    wintypes.HANDLE,
    ctypes.c_int,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.c_void_p,
]
_kernel.QueryInformationJobObject.restype = wintypes.BOOL
_kernel.CreateEventW.argtypes = [
    ctypes.c_void_p,
    wintypes.BOOL,
    wintypes.BOOL,
    wintypes.LPCWSTR,
]
_kernel.CreateEventW.restype = wintypes.HANDLE
_kernel.SetEvent.argtypes = [wintypes.HANDLE]
_kernel.SetEvent.restype = wintypes.BOOL
_kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
_kernel.WaitForSingleObject.restype = wintypes.DWORD
_kernel.CloseHandle.argtypes = [wintypes.HANDLE]
_kernel.CloseHandle.restype = wintypes.BOOL

_GATE = r"""
import ctypes, runpy, sys
from ctypes import wintypes
k = ctypes.WinDLL('kernel32', use_last_error=True)
k.OpenEventW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
k.OpenEventW.restype = wintypes.HANDLE
k.OpenJobObjectW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
k.OpenJobObjectW.restype = wintypes.HANDLE
k.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
k.WaitForSingleObject.restype = wintypes.DWORD
k.GetCurrentProcess.restype = wintypes.HANDLE
k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
k.IsProcessInJob.restype = wintypes.BOOL
k.CloseHandle.argtypes = [wintypes.HANDLE]
event = k.OpenEventW(0x00100000, False, sys.argv[1])
job = k.OpenJobObjectW(0x0004, False, sys.argv[2])
member = wintypes.BOOL()
if not event or not job or k.WaitForSingleObject(event, 15000) != 0:
    raise SystemExit(125)
if not k.IsProcessInJob(k.GetCurrentProcess(), job, ctypes.byref(member)) or not member.value:
    raise SystemExit(125)
k.CloseHandle(event)
k.CloseHandle(job)
"""

_BOOTSTRAP = (
    _GATE
    + r"""
sys.path.insert(0, sys.argv[3])
sys.argv = sys.argv[4:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""
)

_COMMAND_BOOTSTRAP = (
    _GATE
    + r"""
import subprocess
raise SystemExit(subprocess.call(sys.argv[3:]))
"""
)


def _stop_job(job) -> None:
    if not _kernel.TerminateJobObject(job, 1):
        raise OSError("Windows validation job could not be stopped")
    deadline = time.monotonic() + 10
    while True:
        info = _Accounting()
        if not _kernel.QueryInformationJobObject(
            job, 1, ctypes.byref(info), ctypes.sizeof(info), None
        ):
            raise OSError("Windows validation job state could not be inspected")
        if info.active_processes == 0:
            return
        if time.monotonic() >= deadline:
            raise OSError("Windows validation processes did not stop")
        time.sleep(0.05)


def run_python(
    python: Path, entry: Path, arguments: list[str], *, cwd: Path, env: dict
) -> int:
    """Start a gated Python child only after it has joined the owned job."""
    return _run_guarded(
        python,
        _BOOTSTRAP,
        [str(entry.parent), str(entry), *arguments],
        cwd=cwd,
        env=env,
    )


def run_command(
    python: Path,
    arguments: list[str],
    *,
    cwd: Path,
    env: dict,
    stdin,
    timeout: float | None = None,
    stdout=None,
    stderr=None,
) -> int:
    """Run an argv command and its descendants inside a gated owned job."""
    if not arguments:
        raise ValueError("validation command is empty")
    return _run_guarded(
        python,
        _COMMAND_BOOTSTRAP,
        arguments,
        cwd=cwd,
        env=env,
        stdin=stdin,
        timeout=timeout,
        stdout=stdout,
        stderr=stderr,
    )


def _run_guarded(
    python: Path,
    bootstrap: str,
    arguments: list[str],
    *,
    cwd: Path,
    env: dict,
    stdin=None,
    timeout: float | None = None,
    stdout=None,
    stderr=None,
) -> int:
    token = secrets.token_hex(24)
    job_name, event_name = f"Local\\ws-job-{token}", f"Local\\ws-gate-{token}"
    ctypes.set_last_error(0)
    job = _kernel.CreateJobObjectW(None, job_name)
    if not job or ctypes.get_last_error() == 183:
        if job:
            _kernel.CloseHandle(job)
        raise OSError("Windows validation job could not be created")
    event = None
    process = None
    try:
        limits = _ExtendedLimits()
        limits.basic.limit_flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not _kernel.SetInformationJobObject(
            job, 9, ctypes.byref(limits), ctypes.sizeof(limits)
        ):
            raise OSError("Windows validation job limits could not be set")
        ctypes.set_last_error(0)
        event = _kernel.CreateEventW(None, True, False, event_name)
        if not event or ctypes.get_last_error() == 183:
            raise OSError("Windows validation gate could not be created")
        process = subprocess.Popen(
            [
                str(python),
                "-I",
                "-B",
                "-X",
                "utf8",
                "-c",
                bootstrap,
                event_name,
                job_name,
                *arguments,
            ],
            cwd=cwd,
            env=env,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
        if not _kernel.AssignProcessToJobObject(job, int(process._handle)):
            raise OSError("Windows validation process could not join its job")
        if not _kernel.SetEvent(event):
            raise OSError("Windows validation gate could not be opened")
        return process.wait(timeout=timeout) if timeout is not None else process.wait()
    finally:
        try:
            if process is not None:
                _stop_job(job)
        finally:
            if event:
                _kernel.CloseHandle(event)
            _kernel.CloseHandle(job)
            if process is not None:
                if process.poll() is None:
                    try:
                        process.terminate()
                    except OSError:
                        if _kernel.WaitForSingleObject(int(process._handle), 0) != 0:
                            raise
                if _kernel.WaitForSingleObject(int(process._handle), 10000) != 0:
                    raise OSError("Windows validation process did not exit")
                process.wait(timeout=10)
