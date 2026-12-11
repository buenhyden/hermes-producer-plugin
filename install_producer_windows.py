"""Windows Producer staging, verification and transaction-switch candidate.

Copy destinations must be new entries under a trusted parent. Cooperative
quiescence is required; observations do not fence new directory entries.
Privileged SACL restoration and the complete release path remain unverified.
"""

from argparse import ArgumentParser
from contextlib import ExitStack, contextmanager
import ctypes
from ctypes import wintypes
from io import BytesIO
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from uuid import uuid4
from zipfile import ZipFile

from build_review_bundle import strict_object
from producer_transaction_journal import (
    PreparedJournal,
    classify_journal,
    encode_prepared_journal,
    read_journal,
    write_journal,
)
from verify_review_bundle import expected_members, verify_bundle
import windows_producer_filesystem as fs


def inspect_prepared_transaction(
    journal_parent, journal_name, journal_identity, confirmation, lock_payload
):
    """Inspect a confirmed intent and its current trees without mutating them.

    An absent directory is recognized only for an observed Windows file-not-
    found error. SACL or path inspection failures propagate. Returned state is
    a point-in-time observation, not authorization for a subsequent rename.
    """
    if type(lock_payload) is not bytes or len(lock_payload) > 256_000:
        raise ValueError("invalid_lock_payload")
    lock_digest = hashlib.sha256(lock_payload).hexdigest()
    journal = read_journal(
        journal_parent, journal_name, journal_identity, confirmation, lock_digest
    )
    if type(journal) is not PreparedJournal:
        raise ValueError("prepared_journal_required")
    try:
        lock = json.loads(lock_payload.decode("utf-8"), object_pairs_hook=strict_object)
        if not isinstance(lock, dict):
            raise ValueError("invalid_lock_payload")
        expected = expected_members(lock)
        names = tuple(sorted(path.split("/")[-1] for path in expected))
    except (UnicodeError, json.JSONDecodeError, TypeError, KeyError) as exc:
        raise ValueError("invalid_lock_payload") from exc
    original_layout = dict(journal.layout)
    candidate_layout = {"": names}
    parent = Path(journal.target_parent)

    def observe(name):
        try:
            identity = fs.identify_sibling_directory(parent, name)
        except OSError as exc:
            if getattr(exc, "winerror", None) == 2:
                return None
            raise
        if identity == journal.original.identity:
            layout = original_layout
        elif identity == journal.candidate.identity:
            with fs.pinned_tree(parent, name, candidate_layout) as observed:
                if observed != journal.candidate:
                    raise OSError("candidate_tree_changed")
                candidate_dir = parent / name
                with ExitStack() as stack:
                    budget = [0]
                    for path in (
                        candidate_dir,
                        *(candidate_dir / leaf for leaf in names),
                    ):
                        if fs._alternate_streams(stack, path, identity[0], budget):
                            raise OSError("candidate_unexpected_stream")
                    files = fs.win.read_regular_files_in_directory(
                        candidate_dir, names, max_bytes=1_100_000
                    )
                    for leaf, content in zip(names, files, strict=True):
                        size, digest = expected["research-report/" + leaf]
                        if (
                            len(content) != size
                            or hashlib.sha256(content).hexdigest() != digest
                        ):
                            raise OSError("candidate_lock_mismatch")
                    if (
                        fs.capture_copy_tree(
                            parent, name, candidate_layout, require_sacl=True
                        )
                        != journal.candidate_copy
                    ):
                        raise OSError("candidate_full_security_changed")
                    if fs.capture_tree(parent, name, candidate_layout) != observed:
                        raise OSError("candidate_changed_during_verification")
                return observed
        else:
            raise OSError("unexpected_transaction_directory_identity")
        return fs.capture_tree(parent, name, layout)

    target, backup, stage = (
        observe(name) for name in ("research-report", journal.backup, journal.stage)
    )
    if target == journal.original:
        original_name = "research-report"
    elif backup == journal.original:
        original_name = journal.backup
    else:
        return "conflict"
    external = fs.verify_backup_copy(
        parent,
        original_name,
        journal.external_parent,
        journal.external_name,
        original_layout,
    )
    return classify_journal(journal, target, backup, stage, external_verified=external)


def execute_prepared_transaction(
    journal_parent,
    journal_name,
    journal_identity,
    confirmation,
    lock_payload,
    action,
    *,
    maintenance_confirmed,
):
    """Execute one explicit, journal-verified switch under cooperative maintenance.

    The operator must stop competing processes. A failure after a rename leaves
    the journal and trees untouched for a separate inspection/recovery attempt.
    This function does not start or stop Hermes or establish journal trust.
    """
    if maintenance_confirmed is not True or action not in (
        "install",
        "rollback",
        "recover",
    ):
        raise ValueError("explicit_maintenance_and_action_required")
    if type(lock_payload) is not bytes or len(lock_payload) > 256_000:
        raise ValueError("invalid_lock_payload")
    with ExitStack() as stack:
        fs._pin_sibling(stack, journal_parent, journal_name, delete_access=False)
        lock_digest = hashlib.sha256(lock_payload).hexdigest()
        journal = read_journal(
            journal_parent, journal_name, journal_identity, confirmation, lock_digest
        )
        if type(journal) is not PreparedJournal:
            raise ValueError("prepared_journal_required")
        target_parent = Path(journal.target_parent)
        _lock_target(stack, target_parent)
        if (
            read_journal(
                journal_parent,
                journal_name,
                journal_identity,
                confirmation,
                lock_digest,
            )
            != journal
        ):
            raise OSError("journal_changed_during_lock")

        def state():
            return inspect_prepared_transaction(
                journal_parent,
                journal_name,
                journal_identity,
                confirmation,
                lock_payload,
            )

        initial = state()
        if action == "install":
            if (
                initial != "original_present"
                or fs.identify_sibling_directory(target_parent, journal.stage)
                != journal.candidate.identity
            ):
                raise OSError("install_state_conflict")
            fs.rename_sibling_directory(
                target_parent,
                "research-report",
                journal.backup,
                expected_identity=journal.original.identity,
            )
            if state() != "restore_original":
                raise OSError("install_interrupted_conflict")
            fs.rename_sibling_directory(
                target_parent,
                journal.stage,
                "research-report",
                expected_identity=journal.candidate.identity,
            )
            expected = "candidate_installed"
        else:
            if action == "rollback":
                if initial != "candidate_installed":
                    raise OSError("rollback_state_conflict")
                fs.rename_sibling_directory(
                    target_parent,
                    "research-report",
                    journal.stage,
                    expected_identity=journal.candidate.identity,
                )
                initial = state()
            if initial != "restore_original":
                raise OSError("recovery_state_conflict")
            fs.rename_sibling_directory(
                target_parent,
                journal.backup,
                "research-report",
                expected_identity=journal.original.identity,
            )
            expected = "original_present"
        if state() != expected:
            raise OSError("transaction_postcheck_conflict")
        return expected


def _lock_target(stack, parent):
    # All cooperating transactions for this plugin share the same lock.
    _, _, info = fs._pin_sibling(
        stack, parent.parent, parent.name, delete_access=False, allow_child_writes=True
    )
    kernel = fs.win._kernel
    handle = kernel.CreateFileW(
        "\\\\?\\" + str(parent / ".producer-operation.lock"),
        0xC0000000,
        0,
        None,
        4,
        fs.win._OPEN_FLAGS,
        None,
    )
    if handle in (None, fs.win._INVALID):
        raise ctypes.WinError(ctypes.get_last_error())
    stack.callback(kernel.CloseHandle, handle)
    file_info = fs.win._info(handle)
    if (
        kernel.GetFileType(handle) != 1
        or file_info.volume != info.volume
        or file_info.links != 1
        or file_info.size != 0
        or file_info.attributes & (fs.win._DIRECTORY | fs.win._REPARSE_POINT)
    ):
        raise OSError("unsafe_operation_lock")


def copy_verified_tree(
    source_parent,
    source_name,
    source_identity,
    destination_parent,
    destination_name,
    destination_parent_identity,
    layout,
):
    """Copy to a new directory in a trusted parent and verify the result.

    Requires cooperative quiescence and a token able to read and copy SACLs.
    A failure can leave partial files and must not trigger destination cleanup.
    This does not establish destination ACL trust or authorize installation.
    """
    if os.name != "nt":
        raise OSError("native_windows_required")
    if not isinstance(destination_name, str) or not re.fullmatch(
        r"producer-(?:copy|restore)-[0-9a-f]{32}", destination_name
    ):
        raise ValueError("invalid_copy_destination")
    for identity in (source_identity, destination_parent_identity):
        if (
            not isinstance(identity, tuple)
            or len(identity) != 3
            or any(type(value) is not int or value < 0 for value in identity)
        ):
            raise ValueError("invalid_copy_identity")
    source_parent, destination_parent = Path(source_parent), Path(destination_parent)
    source, destination = (
        source_parent / source_name,
        destination_parent / destination_name,
    )
    if (
        source == destination
        or source in destination.parents
        or destination in source.parents
    ):
        raise ValueError("overlapping_copy_paths")
    with ExitStack() as stack:
        _, _, source_info = fs._pin_sibling(
            stack, source_parent, source_name, delete_access=False
        )
        _, _, dest_parent_info = fs._pin_sibling(
            stack,
            destination_parent.parent,
            destination_parent.name,
            delete_access=False,
            allow_child_writes=True,
        )
        if (
            source_info.volume,
            source_info.index_hi,
            source_info.index_lo,
        ) != source_identity or (
            dest_parent_info.volume,
            dest_parent_info.index_hi,
            dest_parent_info.index_lo,
        ) != destination_parent_identity:
            raise OSError("copy_directory_identity_changed")
        try:
            destination.lstat()
        except FileNotFoundError as error:
            if error.winerror != 2:
                raise
        else:
            raise OSError("copy_destination_exists")
        with fs.pinned_tree(source_parent, source_name, layout) as original:
            if original.identity != source_identity:
                raise OSError("copy_source_identity_changed")
            source_evidence = fs.capture_copy_tree(
                source_parent, source_name, layout, require_sacl=True
            )
            kernel = fs.win._kernel
            kernel.GetSystemDirectoryW.argtypes = [wintypes.LPWSTR, wintypes.UINT]
            kernel.GetSystemDirectoryW.restype = wintypes.UINT
            system_directory = ctypes.create_unicode_buffer(32768)
            length = kernel.GetSystemDirectoryW(system_directory, len(system_directory))
            if not 0 < length < len(system_directory):
                raise ctypes.WinError(ctypes.get_last_error())
            command = [
                str(Path(system_directory.value) / "robocopy.exe"),
                str(source),
                str(destination),
                "/e",
                "/b",
                "/copyall",
                "/dcopy:DAT",
                "/xj",
                "/sl",
                "/r:0",
                "/w:0",
                "/np",
                "/nfl",
                "/ndl",
                "/njh",
                "/njs",
            ]
            result = subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=120,
                check=False,
            )
            if result.returncode not in (0, 1):
                raise OSError(f"backup_copy_failed_{result.returncode}")
            _, _, dest_info = fs._pin_sibling(
                stack, destination_parent, destination_name, delete_access=False
            )
            destination_identity = (
                dest_info.volume,
                dest_info.index_hi,
                dest_info.index_lo,
            )
            verified = fs.verify_backup_copy(
                source_parent, source_name, destination_parent, destination_name, layout
            )
            if (
                verified.original != original
                or verified.backup.identity != destination_identity
                or verified.copy != source_evidence
            ):
                raise OSError("backup_changed_during_copy")
            return verified


def _create_private_directory(parent, name):
    """Create a new directory with a protected user, SYSTEM and Administrators DACL.

    An account sharing the caller's SID and administrators retain access. This
    operation does not fence those accounts or authorize installation.
    """
    if os.name != "nt":
        raise OSError("native_windows_required")
    fs._validate_name(name)
    parent = Path(parent)
    if not parent.is_absolute() or ".." in parent.parts or len(parent.parts) < 3:
        raise ValueError("absolute_parent_required")
    kernel = fs.win._kernel
    api = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    api.OpenProcessToken.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.HANDLE),
    ]
    api.OpenProcessToken.restype = wintypes.BOOL
    api.GetTokenInformation.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    ]
    api.GetTokenInformation.restype = wintypes.BOOL
    api.ConvertSidToStringSidW.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_void_p),
    ]
    api.ConvertSidToStringSidW.restype = wintypes.BOOL
    api.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.c_void_p,
    ]
    api.ConvertStringSecurityDescriptorToSecurityDescriptorW.restype = wintypes.BOOL
    kernel.CreateDirectoryW.argtypes = [wintypes.LPCWSTR, ctypes.c_void_p]
    kernel.CreateDirectoryW.restype = wintypes.BOOL

    class SecurityAttributes(ctypes.Structure):
        _fields_ = [
            ("size", wintypes.DWORD),
            ("descriptor", ctypes.c_void_p),
            ("inherit", wintypes.BOOL),
        ]

    with ExitStack() as stack:
        fs._pin_sibling(stack, parent.parent, parent.name, delete_access=False)
        token = wintypes.HANDLE()
        if not api.OpenProcessToken(
            kernel.GetCurrentProcess(), 0x0008, ctypes.byref(token)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(kernel.CloseHandle, token)
        size = wintypes.DWORD()
        api.GetTokenInformation(token, 1, None, 0, ctypes.byref(size))
        if not 0 < size.value <= 65536:
            raise OSError("invalid_token_user_size")
        token_user = ctypes.create_string_buffer(size.value)
        if not api.GetTokenInformation(token, 1, token_user, size, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        sid_string = ctypes.c_void_p()
        if not api.ConvertSidToStringSidW(
            ctypes.c_void_p.from_buffer(token_user), ctypes.byref(sid_string)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(kernel.LocalFree, sid_string)
        sid = ctypes.wstring_at(sid_string)
        if not re.fullmatch(r"S-1-\d+(?:-\d+)+", sid):
            raise OSError("invalid_user_sid")
        sddl = f"O:{sid}D:P(A;OICI;FA;;;{sid})(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)"
        descriptor = ctypes.c_void_p()
        if not api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            sddl, 1, ctypes.byref(descriptor), None
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(kernel.LocalFree, descriptor)
        attributes = SecurityAttributes(
            ctypes.sizeof(SecurityAttributes), descriptor, False
        )
        if not kernel.CreateDirectoryW(
            "\\\\?\\" + str(parent / name), ctypes.byref(attributes)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        _, _, info = fs._pin_sibling(stack, parent, name, delete_access=False)
        return (info.volume, info.index_hi, info.index_lo)


def create_private_stage(parent, name):
    if not isinstance(name, str) or not re.fullmatch(
        r"producer-stage-[0-9a-f]{32}", name
    ):
        raise ValueError("invalid_stage_name")
    return _create_private_directory(parent, name)


def stage_review_bundle(parent, name, expected_identity, payload, lock):
    """Populate an existing caller-trusted stage, never touching the target.

    A failed operation may leave partial staging files; do not reuse or remove
    them without independent verification. A successful return does not
    authorize a rename or installation.
    """
    if not isinstance(name, str) or not re.fullmatch(
        r"producer-stage-[0-9a-f]{32}", name
    ):
        raise ValueError("invalid_stage_name")
    if (
        not isinstance(expected_identity, tuple)
        or len(expected_identity) != 3
        or any(type(value) is not int or value < 0 for value in expected_identity)
    ):
        raise ValueError("invalid_stage_identity")
    verify_bundle(payload, lock)
    expected = expected_members(lock)
    with ZipFile(BytesIO(payload)) as archive:
        members = {path.split("/")[-1]: archive.read(path) for path in expected}
    with ExitStack() as stack:
        parent, _, info = fs._pin_sibling(stack, parent, name, delete_access=False)
        if (info.volume, info.index_hi, info.index_lo) != expected_identity:
            raise OSError("stage_identity_changed")
        stage = parent / name
        with os.scandir(stage) as entries:
            if next(entries, None) is not None:
                raise OSError("stage_not_empty")
        for leaf, data in sorted(members.items()):
            descriptor = os.open(
                stage / leaf, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_BINARY, 0o600
            )
            with os.fdopen(descriptor, "wb") as output:
                output.write(data)
                output.flush()
                os.fsync(output.fileno())
        names = tuple(sorted(members))
        evidence = fs.capture_flat_tree(parent, name, names)
        files = fs.win.read_regular_files_in_directory(
            stage, names, max_bytes=1_100_000
        )
        for leaf, data in zip(names, files, strict=True):
            size, digest = expected["research-report/" + leaf]
            if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                raise OSError("stage_content_changed")
        if fs.capture_flat_tree(parent, name, names) != evidence:
            raise OSError("stage_changed_during_verification")
        return evidence


def prepare_transaction(
    home, backup_root, layout, bundle, lock_payload, *, maintenance_confirmed
):
    """Prepare a verified backup and journal without moving the installed tree."""
    if maintenance_confirmed is not True:
        raise ValueError("explicit_maintenance_required")
    if type(lock_payload) is not bytes or len(lock_payload) > 256_000:
        raise ValueError("invalid_lock_payload")
    lock = json.loads(lock_payload.decode("utf-8"), object_pairs_hook=strict_object)
    if not isinstance(lock, dict):
        raise ValueError("invalid_lock_payload")
    verify_bundle(bundle, lock)
    home, backup_root = Path(home), Path(backup_root)
    if (
        not home.is_absolute()
        or not backup_root.is_absolute()
        or home == backup_root
        or home in backup_root.parents
        or backup_root in home.parents
    ):
        raise ValueError("separate_absolute_backup_root_required")
    parent = home / "plugins"
    target = "research-report"
    # Prove SACL access and validate the explicit inventory before any writes.
    original = fs.capture_tree(parent, target, layout)
    original_copy = fs.capture_copy_tree(parent, target, layout, require_sacl=True)
    token = uuid4().hex
    stage, backup, external = (
        f"producer-{kind}-{token}" for kind in ("stage", "backup", "copy")
    )
    journal_name = f"producer-journal-{token}"
    with ExitStack() as stack:
        fs._pin_sibling(
            stack, backup_root.parent, backup_root.name, delete_access=False
        )
        _lock_target(stack, parent)
        journal_identity = _create_private_directory(backup_root, journal_name)
        journal_dir = backup_root / journal_name
        fs._pin_sibling(
            stack,
            backup_root,
            journal_name,
            delete_access=False,
            allow_child_writes=True,
        )
        verified = copy_verified_tree(
            parent,
            target,
            original.identity,
            journal_dir,
            external,
            journal_identity,
            layout,
        )
        if verified.original != original or verified.copy != original_copy:
            raise OSError("original_changed_during_preparation")
        stage_identity = create_private_stage(parent, stage)
        candidate = stage_review_bundle(parent, stage, stage_identity, bundle, lock)
        names = tuple(sorted(Path(name).name for name in expected_members(lock)))
        candidate_copy = fs.capture_copy_tree(
            parent, stage, {"": names}, require_sacl=True
        )
        payload = encode_prepared_journal(
            original,
            candidate,
            stage,
            backup,
            hashlib.sha256(lock_payload).hexdigest(),
            str(parent),
            str(journal_dir),
            external,
            verified,
            candidate_copy,
            tuple(
                sorted(
                    (relative, tuple(sorted(names)))
                    for relative, names in layout.items()
                )
            ),
        )
        confirmation = hashlib.sha256(payload).hexdigest()
        write_journal(
            backup_root, journal_name, journal_identity, payload, confirmation
        )
        if (
            inspect_prepared_transaction(
                backup_root, journal_name, journal_identity, confirmation, lock_payload
            )
            != "original_present"
        ):
            raise OSError("prepared_state_conflict")
        return {
            "status": "prepared",
            "journal_dir": str(journal_dir),
            "journal_identity": ":".join(map(str, journal_identity)),
            "confirmation": confirmation,
        }


@contextmanager
def _enable_security_privileges(*names):
    """Enable privileges already assigned to this maintenance process."""
    api = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL

    class Luid(ctypes.Structure):
        _fields_ = [("low", wintypes.DWORD), ("high", wintypes.LONG)]

    class LuidAndAttributes(ctypes.Structure):
        _fields_ = [("luid", Luid), ("attributes", wintypes.DWORD)]

    class TokenPrivileges(ctypes.Structure):
        _fields_ = [("count", wintypes.DWORD), ("privileges", LuidAndAttributes * 1)]

    api.OpenProcessToken.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.HANDLE),
    ]
    api.OpenProcessToken.restype = wintypes.BOOL
    api.LookupPrivilegeValueW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.LPCWSTR,
        ctypes.POINTER(Luid),
    ]
    api.LookupPrivilegeValueW.restype = wintypes.BOOL
    api.AdjustTokenPrivileges.argtypes = [
        wintypes.HANDLE,
        wintypes.BOOL,
        ctypes.POINTER(TokenPrivileges),
        wintypes.DWORD,
        ctypes.POINTER(TokenPrivileges),
        ctypes.POINTER(wintypes.DWORD),
    ]
    api.AdjustTokenPrivileges.restype = wintypes.BOOL

    def restore_privilege(token, previous):
        ctypes.set_last_error(0)
        if (
            not api.AdjustTokenPrivileges(
                token, False, ctypes.byref(previous), 0, None, None
            )
            or ctypes.get_last_error()
        ):
            raise ctypes.WinError(ctypes.get_last_error())

    with ExitStack() as stack:
        token = wintypes.HANDLE()
        if not api.OpenProcessToken(
            kernel.GetCurrentProcess(), 0x28, ctypes.byref(token)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(kernel.CloseHandle, token)
        for name in names:
            luid = Luid()
            if not api.LookupPrivilegeValueW(None, name, ctypes.byref(luid)):
                raise ctypes.WinError(ctypes.get_last_error())
            requested = TokenPrivileges(
                1, (LuidAndAttributes * 1)(LuidAndAttributes(luid, 2))
            )
            previous = TokenPrivileges()
            returned = wintypes.DWORD()
            ctypes.set_last_error(0)
            ok = api.AdjustTokenPrivileges(
                token,
                False,
                ctypes.byref(requested),
                ctypes.sizeof(previous),
                ctypes.byref(previous),
                ctypes.byref(returned),
            )
            error = ctypes.get_last_error()
            if previous.count:
                stack.callback(restore_privilege, token, previous)
            if not ok or error:
                raise OSError(f"maintenance_privilege_unavailable: {name} ({error})")
        yield


def main(argv=None):
    parser = ArgumentParser(
        description="Inspect or switch a prepared Windows Producer transaction."
    )
    parser.add_argument(
        "action", choices=("prepare", "verify", "install", "rollback", "recover")
    )
    parser.add_argument("--home", type=Path)
    parser.add_argument("--backup-root", type=Path)
    parser.add_argument(
        "--original-layout",
        type=Path,
        help="JSON mapping of relative directories to approved filenames",
    )
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--journal-dir", type=Path)
    parser.add_argument("--journal-identity", metavar="VOLUME:HI:LO")
    parser.add_argument("--confirmation", help="Independently retained journal SHA-256")
    parser.add_argument(
        "--lock", type=Path, required=True, help="Exact pinned source-lock file"
    )
    parser.add_argument(
        "--maintenance-confirmed",
        action="store_true",
        help="Confirm Hermes and other writers are stopped",
    )
    args = parser.parse_args(argv)
    if os.name != "nt":
        parser.exit(1, "transaction failed: native_windows_required\n")
    if args.action != "verify" and not args.maintenance_confirmed:
        parser.error("maintenance confirmation is required")
    preparation = (args.home, args.backup_root, args.original_layout, args.bundle)
    journal_args = (args.journal_dir, args.journal_identity, args.confirmation)
    if args.action == "prepare":
        if not all(preparation) or any(journal_args):
            parser.error(
                "prepare requires --home, --backup-root, --original-layout and --bundle"
            )
        try:
            read = fs.win.read_regular_file
            layout = json.loads(
                read(args.original_layout, max_bytes=16_384).decode("utf-8"),
                object_pairs_hook=strict_object,
            )
            if not isinstance(layout, dict) or any(
                not isinstance(names, list) for names in layout.values()
            ):
                raise ValueError("invalid_original_layout")
            bundle = read(args.bundle, max_bytes=22_000_000)
            lock = read(args.lock, max_bytes=256_000)
            with _enable_security_privileges(
                "SeSecurityPrivilege", "SeBackupPrivilege", "SeRestorePrivilege"
            ):
                result = prepare_transaction(
                    args.home,
                    args.backup_root,
                    {relative: tuple(names) for relative, names in layout.items()},
                    bundle,
                    lock,
                    maintenance_confirmed=True,
                )
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            parser.exit(1, f"transaction preparation failed: {exc}\n")
        print(json.dumps(result))
        return
    if not all(journal_args) or any(preparation):
        parser.error(
            "this action requires --journal-dir, --journal-identity and --confirmation"
        )
    if not re.fullmatch(r"[0-9]{1,10}:[0-9]{1,10}:[0-9]{1,10}", args.journal_identity):
        parser.error("invalid journal identity")
    identity = tuple(int(value) for value in args.journal_identity.split(":"))
    if any(value > 0xFFFFFFFF for value in identity):
        parser.error("invalid journal identity")
    if not re.fullmatch(r"[0-9a-f]{64}", args.confirmation):
        parser.error("invalid confirmation")
    try:
        payload = fs.win.read_regular_file(args.lock, max_bytes=256_000)
        inputs = (
            args.journal_dir.parent,
            args.journal_dir.name,
            identity,
            args.confirmation,
            payload,
        )
        with _enable_security_privileges("SeSecurityPrivilege"):
            if args.action == "verify":
                outcome = inspect_prepared_transaction(*inputs)
            else:
                outcome = execute_prepared_transaction(
                    *inputs, args.action, maintenance_confirmed=True
                )
        if outcome == "conflict":
            raise OSError("transaction_state_conflict")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"transaction failed: {exc}\n")
    print(json.dumps({"status": outcome, "loaded_process": "not_checked"}))


if __name__ == "__main__":
    main()
