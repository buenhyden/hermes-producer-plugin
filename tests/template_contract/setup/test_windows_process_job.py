"""Windows validation jobs gate execution and reap their process trees."""

import ctypes
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from ctypes import wintypes
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lib"))
if os.name == "nt":
    import windows_process_job


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class WindowsProcessJobTests(unittest.TestCase):
    def test_interrupt_stops_the_guarded_process_before_returning(self):
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.WaitForSingleObject.restype = wintypes.DWORD
        kernel.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        original_popen = subprocess.Popen
        handles = []
        with tempfile.TemporaryDirectory(
            prefix="job-interrupt-", dir=ROOT
        ) as directory:
            root = Path(directory)
            marker = root / "pid"
            entry = root / "child.py"
            entry.write_text(
                "import os,sys,time\nfrom pathlib import Path\n"
                "Path(sys.argv[1]).write_text(str(os.getpid()))\ntime.sleep(60)\n",
                encoding="utf-8",
            )

            def start(*args, **kwargs):
                process = original_popen(*args, **kwargs)
                original_wait = process.wait
                first = True

                def interrupted_wait(*wait_args, **wait_kwargs):
                    nonlocal first
                    if first:
                        first = False
                        deadline = time.monotonic() + 20
                        while not marker.exists() and time.monotonic() < deadline:
                            time.sleep(0.05)
                        self.assertTrue(marker.exists(), "guarded child did not start")
                        handle = kernel.OpenProcess(0x00100001, False, process.pid)
                        self.assertTrue(handle, "could not pin guarded child")
                        handles.append(handle)
                        raise KeyboardInterrupt
                    return original_wait(*wait_args, **wait_kwargs)

                process.wait = interrupted_wait
                return process

            try:
                with (
                    patch.object(
                        windows_process_job.subprocess, "Popen", side_effect=start
                    ),
                    patch.object(
                        windows_process_job,
                        "_stop_job",
                        wraps=windows_process_job._stop_job,
                    ) as stop_job,
                    self.assertRaises(KeyboardInterrupt),
                ):
                    windows_process_job.run_python(
                        Path(sys.executable),
                        entry,
                        [str(marker)],
                        cwd=ROOT,
                        env=os.environ.copy(),
                    )
                self.assertEqual(len(handles), 1)
                stop_job.assert_called_once()
                self.assertEqual(kernel.WaitForSingleObject(handles[0], 0), 0)
            finally:
                for handle in handles:
                    if kernel.WaitForSingleObject(handle, 0) != 0:
                        kernel.TerminateProcess(handle, 1)
                        kernel.WaitForSingleObject(handle, 10000)
                    kernel.CloseHandle(handle)

    def test_guarded_process_preserves_exit_status(self):
        with tempfile.TemporaryDirectory(prefix="job-exit-", dir=ROOT) as directory:
            root = Path(directory)
            entry = root / "child.py"
            entry.write_text("raise SystemExit(7)\n", encoding="utf-8")
            result = windows_process_job.run_python(
                Path(sys.executable), entry, [], cwd=root, env=os.environ.copy()
            )
            self.assertEqual(result, 7)

    def test_guarded_command_preserves_exit_and_closed_stdin(self):
        with tempfile.TemporaryDirectory(prefix="job-command-", dir=ROOT) as directory:
            root = Path(directory)
            with open(os.devnull, "rb") as stdin:
                result = windows_process_job.run_command(
                    Path(sys.executable),
                    [
                        sys.executable,
                        "-c",
                        "import sys; assert not sys.stdin.read(); raise SystemExit(9)",
                    ],
                    cwd=root,
                    env=os.environ.copy(),
                    stdin=stdin,
                )
            self.assertEqual(result, 9)

    def test_interrupted_guarded_command_reaps_child_and_grandchild(self):
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.WaitForSingleObject.restype = wintypes.DWORD
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        original_popen = subprocess.Popen
        handles = []
        with tempfile.TemporaryDirectory(
            prefix="job-command-tree-", dir=ROOT
        ) as directory:
            root = Path(directory)
            marker = root / "pids.json"
            code = (
                "import json,os,subprocess,sys,time\n"
                "from pathlib import Path\n"
                "p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)'])\n"
                "Path(sys.argv[1]).write_text(json.dumps([os.getpid(),p.pid]))\n"
                "time.sleep(60)\n"
            )

            def start(*args, **kwargs):
                process = original_popen(*args, **kwargs)
                original_wait = process.wait
                first = True

                def wait(*args, **kwargs):
                    nonlocal first
                    if first:
                        first = False
                        deadline = time.monotonic() + 20
                        while not marker.exists() and time.monotonic() < deadline:
                            time.sleep(0.05)
                        self.assertTrue(marker.exists(), "command did not start")
                        for pid in json.loads(marker.read_text(encoding="utf-8")):
                            handle = kernel.OpenProcess(0x00100000, False, pid)
                            self.assertTrue(handle)
                            handles.append(handle)
                        raise KeyboardInterrupt
                    return original_wait(*args, **kwargs)

                process.wait = wait
                return process

            try:
                with (
                    open(os.devnull, "rb") as stdin,
                    patch.object(
                        windows_process_job.subprocess, "Popen", side_effect=start
                    ),
                    self.assertRaises(KeyboardInterrupt),
                ):
                    windows_process_job.run_command(
                        Path(sys.executable),
                        [sys.executable, "-c", code, str(marker)],
                        cwd=ROOT,
                        env=os.environ.copy(),
                        stdin=stdin,
                    )
                self.assertEqual(len(handles), 2)
                for handle in handles:
                    self.assertEqual(kernel.WaitForSingleObject(handle, 10000), 0)
            finally:
                for handle in handles:
                    kernel.CloseHandle(handle)

    def test_gate_rejects_a_child_that_was_not_assigned(self):
        with tempfile.TemporaryDirectory(prefix="job-gate-", dir=ROOT) as directory:
            root = Path(directory)
            marker = root / "executed"
            entry = root / "child.py"
            entry.write_text(
                "from pathlib import Path\nPath('executed').touch()\n", encoding="utf-8"
            )
            with patch.object(
                windows_process_job._kernel,
                "AssignProcessToJobObject",
                return_value=True,
            ):
                result = windows_process_job.run_python(
                    Path(sys.executable), entry, [], cwd=root, env=os.environ.copy()
                )
            self.assertEqual(result, 125)
            self.assertFalse(marker.exists())

    def test_parent_termination_reaps_child_and_grandchild(self):
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.WaitForSingleObject.restype = wintypes.DWORD
        kernel.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        with tempfile.TemporaryDirectory(prefix="job-tree-", dir=ROOT) as directory:
            root = Path(directory)
            entry = root / "child.py"
            marker = root / "pids.json"
            entry.write_text(
                "import json,os,subprocess,sys,time\n"
                "from pathlib import Path\n"
                "child=subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)'])\n"
                "Path(sys.argv[1]).write_text(json.dumps([os.getpid(),child.pid]))\n"
                "time.sleep(60)\n",
                encoding="utf-8",
            )
            driver = (
                "import os,sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
                "import windows_process_job as j; "
                "raise SystemExit(j.run_python(Path(sys.executable),Path(sys.argv[2]),"
                "[sys.argv[3]],cwd=Path(sys.argv[4]),env=os.environ.copy()))"
            )
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    driver,
                    str(ROOT / "scripts/lib"),
                    str(entry),
                    str(marker),
                    str(ROOT),
                ],
                cwd=ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            handles = []
            try:
                deadline = time.monotonic() + 20
                pids = None
                while (
                    pids is None
                    and process.poll() is None
                    and time.monotonic() < deadline
                ):
                    try:
                        pids = json.loads(marker.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        pass
                    time.sleep(0.1)
                self.assertIsInstance(pids, list, "guarded process did not start")
                self.assertEqual(len(pids), 2)
                for pid in pids:
                    handle = kernel.OpenProcess(0x00100001, False, pid)
                    self.assertTrue(handle, "could not pin test process")
                    handles.append(handle)
                process.terminate()
                process.wait(timeout=10)
                for handle in handles:
                    self.assertEqual(kernel.WaitForSingleObject(handle, 10000), 0)
            finally:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=10)
                for handle in handles:
                    if kernel.WaitForSingleObject(handle, 0) != 0:
                        kernel.TerminateProcess(handle, 1)
                    kernel.CloseHandle(handle)
