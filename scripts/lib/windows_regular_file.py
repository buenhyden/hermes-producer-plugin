"""Read a single-link regular file on a fixed Windows NTFS volume."""

from __future__ import annotations

from contextlib import ExitStack
import ctypes as ct
from ctypes import wintypes as wt
import errno
import os
from pathlib import Path
import re


class _FileInfo(ct.Structure):
    _fields_ = [
        ("attributes", wt.DWORD),
        ("created", wt.FILETIME),
        ("accessed", wt.FILETIME),
        ("written", wt.FILETIME),
        ("volume", wt.DWORD),
        ("size_hi", wt.DWORD),
        ("size_lo", wt.DWORD),
        ("links", wt.DWORD),
        ("index_hi", wt.DWORD),
        ("index_lo", wt.DWORD),
    ]

    @property
    def size(self) -> int:
        return (self.size_hi << 32) | self.size_lo

    def fingerprint(self) -> tuple[int, ...]:
        return (
            self.volume,
            self.index_hi,
            self.index_lo,
            self.attributes,
            self.links,
            self.size,
            self.written.dwHighDateTime,
            self.written.dwLowDateTime,
        )


_DIRECTORY = 0x10
_REPARSE_POINT = 0x400
_OPEN_FLAGS = 0x02000000 | 0x00200000  # BACKUP_SEMANTICS | OPEN_REPARSE_POINT
_INVALID = ct.c_void_p(-1).value
_DEVICE = re.compile(
    r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³])\Z", re.I
)

if os.name == "nt":
    _kernel = ct.WinDLL("kernel32", use_last_error=True)
    _kernel.CreateFileW.argtypes = [
        wt.LPCWSTR,
        wt.DWORD,
        wt.DWORD,
        ct.c_void_p,
        wt.DWORD,
        wt.DWORD,
        wt.HANDLE,
    ]
    _kernel.CreateFileW.restype = wt.HANDLE
    _kernel.CloseHandle.argtypes = [wt.HANDLE]
    _kernel.CloseHandle.restype = wt.BOOL
    _kernel.GetFileType.argtypes = [wt.HANDLE]
    _kernel.GetFileType.restype = wt.DWORD
    _kernel.GetFileInformationByHandle.argtypes = [wt.HANDLE, ct.POINTER(_FileInfo)]
    _kernel.GetFileInformationByHandle.restype = wt.BOOL
    _kernel.GetDriveTypeW.argtypes = [wt.LPCWSTR]
    _kernel.GetDriveTypeW.restype = wt.UINT
    _kernel.GetVolumeInformationByHandleW.argtypes = [
        wt.HANDLE,
        wt.LPWSTR,
        wt.DWORD,
        ct.POINTER(wt.DWORD),
        ct.POINTER(wt.DWORD),
        ct.POINTER(wt.DWORD),
        wt.LPWSTR,
        wt.DWORD,
    ]
    _kernel.GetVolumeInformationByHandleW.restype = wt.BOOL
    _kernel.ReadFile.argtypes = [
        wt.HANDLE,
        ct.c_void_p,
        wt.DWORD,
        ct.POINTER(wt.DWORD),
        ct.c_void_p,
    ]
    _kernel.ReadFile.restype = wt.BOOL


def _refused(path: Path, reason: str) -> OSError:
    return OSError(errno.EINVAL, reason, os.fspath(path))


def _info(handle: int) -> _FileInfo:
    info = _FileInfo()
    if not _kernel.GetFileInformationByHandle(handle, ct.byref(info)):
        raise ct.WinError(ct.get_last_error())
    return info


def _open(
    stack: ExitStack, path: Path, *, directory: bool, allow_child_writes: bool = False
) -> tuple[int, _FileInfo]:
    # Data access enforces the share mode. Never share deletion; the lifecycle
    # route may share directory writes only while it separately verifies ACLs.
    access = (
        0x81 if directory else 0x80000000
    )  # LIST_DIRECTORY|READ_ATTRIBUTES / GENERIC_READ
    handle = _kernel.CreateFileW(
        "\\\\?\\" + str(path),
        access,
        3 if directory and allow_child_writes else 1,
        None,
        3,
        _OPEN_FLAGS,
        None,
    )
    if handle in (_INVALID, None):
        error = ct.get_last_error()
        if error == 2 and not directory:  # only a missing leaf is ordinary absence
            raise FileNotFoundError(
                errno.ENOENT, "file does not exist", os.fspath(path)
            )
        raise _refused(
            path,
            f"cannot open pinned {'directory' if directory else 'file'} (WinError {error})",
        )
    stack.callback(_kernel.CloseHandle, handle)
    info = _info(handle)
    if (
        _kernel.GetFileType(handle) != 1  # FILE_TYPE_DISK
        or info.attributes & _REPARSE_POINT
        or bool(info.attributes & _DIRECTORY) != directory
        or (not directory and info.links != 1)
    ):
        raise _refused(
            path, "expected an unredirected directory or a single-link regular file"
        )
    return handle, info


def read_regular_file(path: Path, *, max_bytes: int | None = None) -> bytes:
    """Reject reparse points, ambiguous paths, mounts, and conflicting writers."""
    if os.name != "nt":
        raise NotImplementedError("Windows Native is required")
    if ".." in path.parts:
        raise _refused(path, "parent traversal is not permitted")
    path = path.absolute()
    if (
        re.fullmatch(r"[A-Za-z]:\\", path.anchor) is None
        or len(path.parts) < 2
        or _kernel.GetDriveTypeW(path.anchor) != 3  # DRIVE_FIXED
        or any(
            part.endswith((".", " "))
            or any(ord(char) < 32 or char in '<>:"|?*' for char in part)
            or _DEVICE.fullmatch(part.split(".", 1)[0].rstrip(" "))
            for part in path.parts[1:]
        )
    ):
        raise _refused(path, "expected an ordinary fixed-drive path")

    with ExitStack() as stack:
        current = Path(path.anchor)
        root_handle, root_info = _open(stack, current, directory=True)
        filesystem = ct.create_unicode_buffer(32)
        if not _kernel.GetVolumeInformationByHandleW(
            root_handle, None, 0, None, None, None, filesystem, len(filesystem)
        ):
            raise ct.WinError(ct.get_last_error())
        if filesystem.value != "NTFS":
            raise _refused(path, "expected an NTFS volume")
        for part in path.parts[1:-1]:
            current /= part
            _, info = _open(stack, current, directory=True)
            if info.volume != root_info.volume:
                raise _refused(path, "file path crosses a volume boundary")
        handle, before = _open(stack, current / path.name, directory=False)
        if before.volume != root_info.volume:
            raise _refused(path, "file path crosses a volume boundary")
        if max_bytes is not None and before.size > max_bytes:
            raise _refused(path, "file exceeds its read limit")
        content = bytearray()
        buffer = ct.create_string_buffer(65536)
        count = wt.DWORD()
        while len(content) <= before.size:
            amount = min(len(buffer), before.size + 1 - len(content))
            if not _kernel.ReadFile(handle, buffer, amount, ct.byref(count), None):
                error = ct.get_last_error()
                if error == 38:  # ERROR_HANDLE_EOF
                    break
                raise ct.WinError(error)
            if not count.value:
                break
            content.extend(buffer[: count.value])
        if (
            len(content) != before.size
            or before.fingerprint() != _info(handle).fingerprint()
        ):
            raise _refused(path, "file changed while being read")
        return bytes(content)


def read_regular_files_in_directory(
    directory: Path, names: tuple[str, ...], *, max_bytes: int
) -> tuple[bytes, ...]:
    """Keep every parent pinned while inspecting several single-link files."""
    if os.name != "nt":
        raise NotImplementedError("Windows Native is required")
    if ".." in directory.parts:
        raise _refused(directory, "parent traversal is not permitted")
    directory = directory.absolute()
    if any(not name or Path(name).name != name for name in names):
        raise _refused(directory, "expected single-component file names")
    with ExitStack() as stack:
        current = Path(directory.anchor)
        _, root_info = _open(stack, current, directory=True)
        for part in directory.parts[1:]:
            current /= part
            _, info = _open(stack, current, directory=True)
            if info.volume != root_info.volume:
                raise _refused(directory, "directory crosses a volume boundary")
        pinned = []
        for name in names:
            handle, info = _open(stack, current / name, directory=False)
            if info.volume != root_info.volume:
                raise _refused(directory, "file crosses a volume boundary")
            pinned.append((handle, info))
        contents = tuple(
            read_regular_file(current / name, max_bytes=max_bytes) for name in names
        )
        if any(
            before.fingerprint() != _info(handle).fingerprint()
            for handle, before in pinned
        ):
            raise _refused(directory, "file changed while being read")
        return contents
