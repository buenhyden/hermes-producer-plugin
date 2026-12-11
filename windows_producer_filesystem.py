"""Windows directory rename primitive for a future Producer transaction.

This is not an installer. The caller must establish quiescence, inventory and
recovery; an exception after the rename may mean the rename already happened.
"""

from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts" / "lib"))
import windows_regular_file as win  # noqa: E402
from producer_transaction_recovery import TreeEvidence  # noqa: E402


def _validate_name(name):
    if (
        not isinstance(name, str)
        or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}", name)
        or name.endswith(".")
        or win._DEVICE.fullmatch(name.split(".", 1)[0])
    ):
        raise ValueError("invalid_directory_name")


def _pin_sibling(stack, parent, name, *, delete_access, allow_child_writes=False):
    if os.name != "nt":
        raise OSError("native_windows_required")
    parent = Path(parent)
    if not parent.is_absolute() or ".." in parent.parts or len(parent.parts) < 2:
        raise ValueError("absolute_parent_required")
    _validate_name(name)
    if re.fullmatch(r"[A-Za-z]:\\", parent.anchor) is None:
        raise ValueError("fixed_drive_required")
    if any(
        part.endswith((".", " "))
        or any(ord(char) < 32 or char in '<>:"|?*' for char in part)
        or win._DEVICE.fullmatch(part.split(".", 1)[0].rstrip(" "))
        for part in parent.parts[1:]
    ):
        raise ValueError("invalid_parent_path")

    kernel = win._kernel
    if kernel.GetDriveTypeW(parent.anchor) != 3:
        raise ValueError("fixed_drive_required")
    current = Path(parent.anchor)
    root_handle, root_info = win._open(stack, current, directory=True)
    filesystem = ctypes.create_unicode_buffer(32)
    if not kernel.GetVolumeInformationByHandleW(
        root_handle, None, 0, None, None, None, filesystem, len(filesystem)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    if filesystem.value != "NTFS":
        raise ValueError("ntfs_required")
    for part in parent.parts[1:]:
        current /= part
        _, info = win._open(
            stack, current, directory=True, allow_child_writes=current == parent
        )
        if info.volume != root_info.volume:
            raise ValueError("volume_boundary")
    handle = kernel.CreateFileW(
        "\\\\?\\" + str(parent / name),
        0x20081 | (0x10000 if delete_access else 0),  # READ_CONTROL | directory read
        3
        if allow_child_writes
        else 1,  # Share reads and optionally writes, never deletion.
        None,
        3,  # OPEN_EXISTING
        win._OPEN_FLAGS,
        None,
    )
    if handle in (None, win._INVALID):
        raise ctypes.WinError(ctypes.get_last_error())
    stack.callback(kernel.CloseHandle, handle)
    info = win._info(handle)
    if (
        kernel.GetFileType(handle) != 1
        or info.volume != root_info.volume
        or info.attributes & win._REPARSE_POINT
        or not info.attributes & win._DIRECTORY
    ):
        raise win._refused(parent / name, "unsafe_source_directory")
    return parent, handle, info


def identify_sibling_directory(parent, name):
    """Return the identity of a pinned NTFS directory, without changing it."""
    with ExitStack() as stack:
        _, _, info = _pin_sibling(stack, parent, name, delete_access=False)
        return (info.volume, info.index_hi, info.index_lo)


def _full_descriptor_fingerprint(descriptor):
    """Hash the Windows SDDL identity, access and audit policy."""
    if len(descriptor) < 20:
        raise OSError("invalid_security_descriptor")
    revision, manager, flags, _, _, sacl, dacl = struct.unpack_from(
        "<BBH4I", descriptor
    )
    if revision != 1 or not flags & 0x8000:
        raise OSError("invalid_security_descriptor")
    api = ctypes.WinDLL("advapi32", use_last_error=True)
    api.ConvertSecurityDescriptorToStringSecurityDescriptorW.argtypes = [
        ctypes.c_void_p,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(wintypes.DWORD),
    ]
    api.ConvertSecurityDescriptorToStringSecurityDescriptorW.restype = wintypes.BOOL
    pointer = ctypes.c_void_p()
    size = wintypes.DWORD()
    if not api.ConvertSecurityDescriptorToStringSecurityDescriptorW(
        ctypes.create_string_buffer(descriptor),
        1,
        15,
        ctypes.byref(pointer),
        ctypes.byref(size),
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if not pointer.value or not 1 < size.value <= 65536:
            raise OSError("invalid_security_descriptor")
        evidence = (
            ctypes.wstring_at(pointer, size.value - 1),
            flags
            & 0x7FD4,  # Preserve controls other than layout and default provenance.
            manager if flags & 0x4000 else None,
            bool(sacl),
            bool(dacl),
        )
    finally:
        win._kernel.LocalFree.argtypes = [ctypes.c_void_p]
        win._kernel.LocalFree.restype = ctypes.c_void_p
        win._kernel.LocalFree(pointer)
    return hashlib.sha256(
        json.dumps(evidence, separators=(",", ":")).encode()
    ).hexdigest()


def _security_digest(handle):
    """Hash the owner, group and DACL read from an open Windows handle."""
    api = ctypes.WinDLL("advapi32", use_last_error=True)
    api.GetSecurityInfo.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
    ]
    api.GetSecurityInfo.restype = wintypes.DWORD
    api.GetSecurityDescriptorLength.argtypes = [ctypes.c_void_p]
    api.GetSecurityDescriptorLength.restype = wintypes.DWORD
    win._kernel.LocalFree.argtypes = [ctypes.c_void_p]
    win._kernel.LocalFree.restype = ctypes.c_void_p
    owner, group, dacl, descriptor = (ctypes.c_void_p() for _ in range(4))
    status = api.GetSecurityInfo(
        handle,
        1,
        7,
        ctypes.byref(owner),
        ctypes.byref(group),
        ctypes.byref(dacl),
        None,
        ctypes.byref(descriptor),
    )
    if status:
        raise ctypes.WinError(status)
    try:
        if not descriptor.value:
            raise OSError("invalid_security_descriptor")
        length = api.GetSecurityDescriptorLength(descriptor)
        if not 0 < length <= 65536:
            raise OSError("invalid_security_descriptor")
        return hashlib.sha256(ctypes.string_at(descriptor, length)).hexdigest()
    finally:
        win._kernel.LocalFree(descriptor)


def _full_security_digest(stack, path, expected):
    """Read the complete descriptor while the validated NTFS entry is pinned."""
    kernel = win._kernel
    absolute = "\\\\?\\" + str(path)
    handle = kernel.CreateFileW(
        absolute,
        0x01020080,  # ACCESS_SYSTEM_SECURITY | READ_CONTROL | READ_ATTRIBUTES
        1,
        None,
        3,
        win._OPEN_FLAGS,
        None,
    )
    if handle in (None, win._INVALID):
        raise ctypes.WinError(ctypes.get_last_error())
    stack.callback(kernel.CloseHandle, handle)
    current = win._info(handle)
    if current.fingerprint() != expected.fingerprint():
        raise win._refused(path, "security_object_changed")
    api = ctypes.WinDLL("advapi32", use_last_error=True)
    api.GetFileSecurityW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    ]
    api.GetFileSecurityW.restype = wintypes.BOOL
    size = wintypes.DWORD()
    # Without a buffer, the only expected result is ERROR_INSUFFICIENT_BUFFER.
    if api.GetFileSecurityW(absolute, 15, None, 0, ctypes.byref(size)):
        raise OSError("invalid_security_descriptor")
    error = ctypes.get_last_error()
    if error != 122:
        raise ctypes.WinError(error)
    if not 20 <= size.value <= 65536:
        raise OSError("invalid_security_descriptor")
    descriptor = ctypes.create_string_buffer(size.value)
    if not api.GetFileSecurityW(
        absolute, 15, descriptor, len(descriptor), ctypes.byref(size)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    if current.fingerprint() != win._info(handle).fingerprint():
        raise win._refused(path, "security_object_changed")
    return _full_descriptor_fingerprint(descriptor.raw)


def _alternate_streams(stack, path, volume, budget):
    """Read bounded named NTFS data streams; caller pins the base entry."""

    class StreamData(ctypes.Structure):
        _fields_ = [("size", ctypes.c_longlong), ("name", ctypes.c_wchar * 296)]

    kernel = win._kernel
    kernel.FindFirstStreamW.argtypes = [
        wintypes.LPCWSTR,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]
    kernel.FindFirstStreamW.restype = wintypes.HANDLE
    kernel.FindNextStreamW.argtypes = [wintypes.HANDLE, ctypes.c_void_p]
    kernel.FindNextStreamW.restype = wintypes.BOOL
    kernel.FindClose.argtypes = [wintypes.HANDLE]
    kernel.FindClose.restype = wintypes.BOOL

    def enumerate_names():
        data = StreamData()
        handle = kernel.FindFirstStreamW(
            "\\\\?\\" + str(path), 0, ctypes.byref(data), 0
        )
        if handle in (None, win._INVALID):
            error = ctypes.get_last_error()
            if error == 38:  # a directory may have no data streams
                return []
            raise ctypes.WinError(error)
        try:
            found = []
            while True:
                if data.name != "::$DATA":
                    if (
                        not re.fullmatch(r":[^:\\/]{1,255}:\$DATA", data.name)
                        or not 0 <= data.size <= 10_000_000
                    ):
                        raise win._refused(path, "unsupported_alternate_stream")
                    found.append((data.name, data.size))
                    if len(found) > 32:
                        raise win._refused(path, "too_many_alternate_streams")
                if not kernel.FindNextStreamW(handle, ctypes.byref(data)):
                    error = ctypes.get_last_error()
                    if error != 38:
                        raise ctypes.WinError(error)
                    return sorted(found)
        finally:
            kernel.FindClose(handle)

    names = enumerate_names()
    result = []
    for name, size in names:
        budget[0] += size
        if budget[0] > 100_000_000:
            raise win._refused(path, "alternate_streams_too_large")
        stream_path = Path(str(path) + name[:-6])
        handle, info = win._open(stack, stream_path, directory=False)
        if info.volume != volume or info.size != size:
            raise win._refused(stream_path, "alternate_stream_changed")
        data = bytearray()
        buffer = ctypes.create_string_buffer(65536)
        count = wintypes.DWORD()
        while len(data) <= size:
            amount = min(len(buffer), size + 1 - len(data))
            if not kernel.ReadFile(handle, buffer, amount, ctypes.byref(count), None):
                raise ctypes.WinError(ctypes.get_last_error())
            if not count.value:
                break
            data.extend(buffer[: count.value])
        if len(data) != size or info.fingerprint() != win._info(handle).fingerprint():
            raise win._refused(stream_path, "alternate_stream_changed")
        result.append((name, size, hashlib.sha256(data).hexdigest()))
    if names != enumerate_names():
        raise win._refused(path, "alternate_stream_list_changed")
    return result


def capture_flat_tree(parent, name, names):
    """Fingerprint an exact flat NTFS tree; caller must separately fence writers."""
    return capture_tree(parent, name, {"": names})


@dataclass(frozen=True)
class CopyEvidence:
    """Content and security comparison only; never a directory identity."""

    tree_digest: str
    security_digest: str
    sacl_verified: bool = False

    def __post_init__(self):
        if type(self.sacl_verified) is not bool or any(
            not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)
            for value in (self.tree_digest, self.security_digest)
        ):
            raise ValueError("invalid_copy_evidence")


@dataclass(frozen=True)
class VerifiedBackup:
    """Point-in-time evidence; this does not authorize a switch or prove durability."""

    original: TreeEvidence
    backup: TreeEvidence
    copy: CopyEvidence


def verify_backup_copy(source_parent, source_name, backup_parent, backup_name, layout):
    """Compare distinct NTFS trees, requiring accessible SACLs on every entry."""
    original = capture_tree(source_parent, source_name, layout)
    backup = capture_tree(backup_parent, backup_name, layout)
    if original.identity == backup.identity:
        raise ValueError("backup_same_as_original")
    original_copy = capture_copy_tree(
        source_parent, source_name, layout, require_sacl=True
    )
    backup_copy = capture_copy_tree(
        backup_parent, backup_name, layout, require_sacl=True
    )
    if original_copy != backup_copy:
        reason = (
            "content_or_streams"
            if original_copy.tree_digest != backup_copy.tree_digest
            else "security"
        )
        raise OSError(f"backup_content_or_security_mismatch: {reason}")
    if (
        capture_tree(source_parent, source_name, layout) != original
        or capture_tree(backup_parent, backup_name, layout) != backup
        or capture_copy_tree(source_parent, source_name, layout, require_sacl=True)
        != original_copy
        or capture_copy_tree(backup_parent, backup_name, layout, require_sacl=True)
        != backup_copy
    ):
        raise OSError("backup_changed_during_verification")
    return VerifiedBackup(original, backup, original_copy)


def capture_copy_tree(parent, name, layout, *, require_sacl=False):
    """Capture identity-independent evidence for comparing a separate copy.

    Includes SACL only when explicitly required and accessible. It does not
    prove the copy is durable or recoverable.
    """
    if type(require_sacl) is not bool:
        raise ValueError("invalid_sacl_requirement")
    with pinned_tree(
        parent, name, layout, _copy_evidence=True, _require_sacl=require_sacl
    ) as evidence:
        return evidence


def capture_tree(parent, name, layout):
    """Capture a point-in-time fingerprint of an explicitly enumerated tree."""
    with pinned_tree(parent, name, layout) as evidence:
        return evidence


@contextmanager
def pinned_tree(parent, name, layout, *, _copy_evidence=False, _require_sacl=False):
    """Fingerprint a tree and keep its existing entries pinned during the context.

    Only owner, group and DACL are covered. Inspection failures raise and must
    never be treated as absence. Pinning files rejects existing and new data
    writers, but does not prevent creation of new directory entries. Handles
    close when the context exits, and directory pins prevent this module's
    rename primitive from running concurrently with the context.
    """
    if not isinstance(layout, dict) or "" not in layout or not 1 <= len(layout) <= 20:
        raise ValueError("invalid_tree_layout")
    children = {relative: [] for relative in layout}
    for relative, names in layout.items():
        if not isinstance(relative, str) or not isinstance(names, tuple):
            raise ValueError("invalid_tree_layout")
        if relative:
            parts = relative.split("/")
            if len(parts) > 8:
                raise ValueError("invalid_tree_layout")
            for part in parts:
                _validate_name(part)
            owner = "/".join(parts[:-1])
            if owner not in children:
                raise ValueError("invalid_tree_layout")
            children[owner].append(parts[-1])
        for leaf in names:
            _validate_name(leaf)
            if not leaf.casefold().endswith((".py", ".yaml", ".pyc")):
                raise ValueError("sensitive_tree_input")
    if not 1 <= sum(len(names) for names in layout.values()) <= 200:
        raise ValueError("invalid_tree_layout")
    for relative, names in layout.items():
        entries = (*names, *children[relative])
        if len({entry.casefold() for entry in entries}) != len(entries):
            raise ValueError("duplicate_tree_entry")
    with ExitStack() as stack:
        parent, directory, root = _pin_sibling(stack, parent, name, delete_access=False)
        path = parent / name
        directories = [("", path, directory, root, _security_digest(directory))]
        for relative in sorted(
            (item for item in layout if item), key=lambda item: (item.count("/"), item)
        ):
            parts = relative.split("/")
            container = path.joinpath(*parts[:-1])
            _, handle, info = _pin_sibling(
                stack, container, parts[-1], delete_access=False
            )
            if info.volume != root.volume:
                raise win._refused(container, "volume_boundary")
            directories.append(
                (
                    relative,
                    container / parts[-1],
                    handle,
                    info,
                    _security_digest(handle),
                )
            )
        for relative, directory_path, _, _, _ in directories:
            expected = set((*layout[relative], *children[relative]))
            if {entry.name for entry in os.scandir(directory_path)} != expected:
                raise win._refused(directory_path, "unexpected_tree_entries")
        pinned = []
        for relative, directory_path, _, _, _ in directories:
            for leaf in sorted(layout[relative]):
                handle, info = win._open(stack, directory_path / leaf, directory=False)
                if info.volume != root.volume or info.size > 10_000_000:
                    raise win._refused(directory_path / leaf, "unsafe_tree_file")
                file_path = f"{relative}/{leaf}" if relative else leaf
                pinned.append(
                    (
                        file_path,
                        directory_path / leaf,
                        handle,
                        info,
                        _security_digest(handle),
                    )
                )
        if sum(info.size for _, _, _, info, _ in pinned) > 100_000_000:
            raise win._refused(path, "tree_too_large")
        tree = [
            (relative, info.volume, info.index_hi, info.index_lo, info.attributes)
            for relative, _, _, info, _ in directories
        ]
        copy_tree = [
            (relative, info.attributes) for relative, _, _, info, _ in directories
        ]

        def selected_security(path, info, descriptor):
            if _require_sacl:
                return _full_security_digest(stack, path, info)
            return descriptor

        security = [
            (relative, selected_security(path, info, descriptor))
            for relative, path, _, info, descriptor in directories
        ]
        stream_budget = [0]
        for relative, directory_path, _, _, _ in directories:
            streams = _alternate_streams(
                stack, directory_path, root.volume, stream_budget
            )
            tree.append((relative, "alternate_streams", streams))
            copy_tree.append((relative, "alternate_streams", streams))
        for relative, file_path, handle, before, descriptor in pinned:
            data = bytearray()
            buffer = ctypes.create_string_buffer(65536)
            count = wintypes.DWORD()
            while len(data) <= before.size:
                amount = min(len(buffer), before.size + 1 - len(data))
                if not win._kernel.ReadFile(
                    handle, buffer, amount, ctypes.byref(count), None
                ):
                    raise ctypes.WinError(ctypes.get_last_error())
                if not count.value:
                    break
                data.extend(buffer[: count.value])
            if (
                len(data) != before.size
                or before.fingerprint() != win._info(handle).fingerprint()
            ):
                raise win._refused(file_path, "tree_file_changed")
            tree.append(
                (
                    relative,
                    before.volume,
                    before.index_hi,
                    before.index_lo,
                    before.attributes,
                    before.size,
                    hashlib.sha256(data).hexdigest(),
                )
            )
            copy_tree.append(
                (
                    relative,
                    before.attributes,
                    before.size,
                    hashlib.sha256(data).hexdigest(),
                )
            )
            streams = _alternate_streams(stack, file_path, root.volume, stream_budget)
            tree.append((relative, "alternate_streams", streams))
            copy_tree.append((relative, "alternate_streams", streams))
            security.append(
                (relative, selected_security(file_path, before, descriptor))
            )
        if any(
            {entry.name for entry in os.scandir(directory_path)}
            != set((*layout[relative], *children[relative]))
            or info.fingerprint() != win._info(handle).fingerprint()
            or descriptor != _security_digest(handle)
            for relative, directory_path, handle, info, descriptor in directories
        ) or any(
            descriptor != _security_digest(handle)
            or info.fingerprint() != win._info(handle).fingerprint()
            for _, _, handle, info, descriptor in pinned
        ):
            raise win._refused(path, "tree_changed_during_inspection")

        if _require_sacl:
            actual = [
                (relative, _full_security_digest(stack, directory_path, info))
                for relative, directory_path, _, info, _ in directories
            ] + [
                (relative, _full_security_digest(stack, file_path, info))
                for relative, file_path, _, info, _ in pinned
            ]
            if actual != security:
                raise win._refused(path, "sacl_changed_during_inspection")

        def digest(value):
            encoded = json.dumps(value, separators=(",", ":"), ensure_ascii=True)
            return hashlib.sha256(encoded.encode("ascii")).hexdigest()

        if _copy_evidence:
            yield CopyEvidence(digest(copy_tree), digest(security), _require_sacl)
        else:
            yield TreeEvidence(
                (root.volume, root.index_hi, root.index_lo),
                digest(tree),
                digest(security),
            )


def rename_sibling_directory(parent, source, destination, *, expected_identity):
    """Rename a previously identified directory without replacing an entry."""
    _validate_name(source)
    _validate_name(destination)
    if source.casefold() == destination.casefold():
        raise ValueError("destination_equals_source")
    if (
        not isinstance(expected_identity, tuple)
        or len(expected_identity) != 3
        or any(type(value) is not int or value < 0 for value in expected_identity)
    ):
        raise ValueError("invalid_expected_identity")
    with ExitStack() as stack:
        parent, handle, before = _pin_sibling(stack, parent, source, delete_access=True)
        if (before.volume, before.index_hi, before.index_lo) != expected_identity:
            raise win._refused(parent / source, "source_identity_changed")
        kernel = win._kernel
        kernel.SetFileInformationByHandle.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        kernel.SetFileInformationByHandle.restype = wintypes.BOOL
        target = "\\\\?\\" + str(parent / destination)
        target_bytes = len(target.encode("utf-16-le"))

        class RenameInfo(ctypes.Structure):
            _fields_ = [
                ("replace", wintypes.BOOLEAN),
                ("root", wintypes.HANDLE),
                ("length", wintypes.DWORD),
                ("name", ctypes.c_wchar * (target_bytes // 2 + 1)),
            ]

        info = RenameInfo(False, None, target_bytes, target)
        if not kernel.SetFileInformationByHandle(
            handle, 3, ctypes.byref(info), ctypes.sizeof(info)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        after = win._info(handle)
        if (before.volume, before.index_hi, before.index_lo) != (
            after.volume,
            after.index_hi,
            after.index_lo,
        ):
            raise OSError("renamed_directory_identity_changed")
