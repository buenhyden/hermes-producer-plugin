"""Canonical transaction intent records and bounded Windows persistence.

The expected SHA-256 supplied to ``decode_journal`` must come from a separate,
trusted source. A checksum stored next to an attacker-writable journal alone
does not authenticate it. The caller must protect and retain that trust anchor.
"""

from dataclasses import asdict, dataclass
import hashlib
import hmac
import json
from pathlib import PureWindowsPath
import re

from build_review_bundle import strict_object
from producer_transaction_recovery import TreeEvidence, recovery_disposition


@dataclass(frozen=True)
class Journal:
    original: TreeEvidence
    candidate: TreeEvidence
    stage: str
    backup: str
    lock_digest: str


@dataclass(frozen=True)
class PreparedJournal:
    original: TreeEvidence
    candidate: TreeEvidence
    stage: str
    backup: str
    lock_digest: str
    target_parent: str
    external_parent: str
    external_name: str
    verified_backup: object
    candidate_copy: object
    layout: tuple


def _validate(journal):
    if type(journal) is not Journal:
        raise ValueError("invalid_journal")
    recovery_disposition(journal.original, journal.candidate, None, None, None)
    if (
        not isinstance(journal.stage, str)
        or not re.fullmatch(r"producer-stage-[0-9a-f]{32}", journal.stage)
        or not isinstance(journal.backup, str)
        or not re.fullmatch(r"producer-backup-[0-9a-f]{32}", journal.backup)
        or not isinstance(journal.lock_digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", journal.lock_digest)
    ):
        raise ValueError("invalid_journal")


def _bytes(journal):
    _validate(journal)
    data = {"schema": 1, "target": "research-report", **asdict(journal)}
    return json.dumps(
        data, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def encode_journal(original, candidate, stage, backup, lock_digest):
    return _bytes(Journal(original, candidate, stage, backup, lock_digest))


def _prepared_bytes(journal):
    from windows_producer_filesystem import (
        CopyEvidence,
        VerifiedBackup,
        _validate_name,
        win,
    )

    if type(journal) is not PreparedJournal:
        raise ValueError("invalid_prepared_journal")
    _validate(
        Journal(
            journal.original,
            journal.candidate,
            journal.stage,
            journal.backup,
            journal.lock_digest,
        )
    )
    evidence = journal.verified_backup
    if (
        type(evidence) is not VerifiedBackup
        or type(evidence.backup) is not TreeEvidence
        or type(evidence.copy) is not CopyEvidence
        or evidence.copy.sacl_verified is not True
        or type(journal.candidate_copy) is not CopyEvidence
        or journal.candidate_copy.sacl_verified is not True
        or evidence.original != journal.original
        or evidence.backup.identity
        in (journal.original.identity, journal.candidate.identity)
        or not isinstance(journal.external_name, str)
        or not re.fullmatch(r"producer-copy-[0-9a-f]{32}", journal.external_name)
    ):
        raise ValueError("invalid_backup_evidence")

    def parent(value):
        if not isinstance(value, str) or len(value) > 1000:
            raise ValueError("invalid_journal_path")
        path = PureWindowsPath(value)
        if (
            not re.fullmatch(r"[A-Za-z]:\\", path.anchor)
            or not path.is_absolute()
            or str(path) != value
            or len(path.parts) < 2
            or any(
                part in (".", "..")
                or part.endswith((".", " "))
                or any(ord(c) < 32 or c in '<>:"|?*' for c in part)
                or win._DEVICE.fullmatch(part.split(".", 1)[0].rstrip(" "))
                for part in path.parts[1:]
            )
        ):
            raise ValueError("invalid_journal_path")
        return path

    target = parent(journal.target_parent) / "research-report"
    external = parent(journal.external_parent) / journal.external_name
    if target == external or target in external.parents or external in target.parents:
        raise ValueError("overlapping_backup_path")
    if type(journal.layout) is not tuple or not 1 <= len(journal.layout) <= 20:
        raise ValueError("invalid_journal_layout")
    paths = {}
    for row in journal.layout:
        if (
            type(row) is not tuple
            or len(row) != 2
            or not isinstance(row[0], str)
            or type(row[1]) is not tuple
        ):
            raise ValueError("invalid_journal_layout")
        relative, names = row
        if relative in paths or len(relative.split("/")) > 8:
            raise ValueError("invalid_journal_layout")
        if relative:
            for part in relative.split("/"):
                _validate_name(part)
        for name in names:
            _validate_name(name)
            if not name.casefold().endswith((".py", ".yaml", ".pyc")):
                raise ValueError("invalid_journal_layout")
        paths[relative] = names
    if "" not in paths or not 1 <= sum(map(len, paths.values())) <= 200:
        raise ValueError("invalid_journal_layout")
    for relative, names in paths.items():
        if relative and "/".join(relative.split("/")[:-1]) not in paths:
            raise ValueError("invalid_journal_layout")
        children = [
            key.rsplit("/", 1)[-1]
            for key in paths
            if key and "/".join(key.split("/")[:-1]) == relative
        ]
        if len({entry.casefold() for entry in (*names, *children)}) != len(names) + len(
            children
        ):
            raise ValueError("invalid_journal_layout")
    data = {"schema": 4, "target": "research-report", **asdict(journal)}
    payload = json.dumps(
        data, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    if len(payload) > 16384:
        raise ValueError("journal_too_large")
    return payload


def encode_prepared_journal(
    original,
    candidate,
    stage,
    backup,
    lock_digest,
    target_parent,
    external_parent,
    external_name,
    verified_backup,
    candidate_copy,
    layout,
):
    """Bind backup observations to a separately retained confirmation digest.

    This only serializes evidence; it does not verify its origin, store the
    digest independently, establish durability or authorize a filesystem change.
    """
    return _prepared_bytes(
        PreparedJournal(
            original,
            candidate,
            stage,
            backup,
            lock_digest,
            target_parent,
            external_parent,
            external_name,
            verified_backup,
            candidate_copy,
            layout,
        )
    )


def classify_journal(journal, target, backup, stage, *, external_verified=None):
    """Classify verified observations against an already validated intent."""
    if type(journal) is PreparedJournal:
        _prepared_bytes(journal)
        if external_verified != journal.verified_backup:
            return "conflict"
    else:
        _validate(journal)
    return recovery_disposition(
        journal.original, journal.candidate, target, backup, stage
    )


def decode_journal(payload, trusted_digest):
    if (
        type(payload) is not bytes
        or len(payload) > 16384
        or not isinstance(trusted_digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", trusted_digest)
        or not hmac.compare_digest(hashlib.sha256(payload).hexdigest(), trusted_digest)
    ):
        raise ValueError("journal_digest_mismatch")
    try:
        data = json.loads(payload.decode("ascii"), object_pairs_hook=strict_object)
        if (
            not isinstance(data, dict)
            or set(data)
            != {
                "schema",
                "target",
                "original",
                "candidate",
                "stage",
                "backup",
                "lock_digest",
            }
            or type(data["schema"]) is not int
            or data["schema"] != 1
            or data["target"] != "research-report"
        ):
            raise ValueError("invalid_journal")

        def tree(item):
            if (
                not isinstance(item, dict)
                or set(item) != {"identity", "tree_digest", "security_digest"}
                or not isinstance(item["identity"], list)
            ):
                raise ValueError("invalid_journal")
            return TreeEvidence(
                tuple(item["identity"]), item["tree_digest"], item["security_digest"]
            )

        journal = Journal(
            tree(data["original"]),
            tree(data["candidate"]),
            data["stage"],
            data["backup"],
            data["lock_digest"],
        )
        if _bytes(journal) != payload:
            raise ValueError("noncanonical_journal")
        return journal
    except (
        UnicodeError,
        json.JSONDecodeError,
        RecursionError,
        TypeError,
        KeyError,
    ) as exc:
        raise ValueError("invalid_journal") from exc


def decode_prepared_journal(payload, trusted_digest):
    from windows_producer_filesystem import CopyEvidence, VerifiedBackup

    if (
        type(payload) is not bytes
        or len(payload) > 16384
        or not isinstance(trusted_digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", trusted_digest)
        or not hmac.compare_digest(hashlib.sha256(payload).hexdigest(), trusted_digest)
    ):
        raise ValueError("journal_digest_mismatch")
    try:
        data = json.loads(payload.decode("ascii"), object_pairs_hook=strict_object)
        if (
            not isinstance(data, dict)
            or set(data)
            != {
                "schema",
                "target",
                "original",
                "candidate",
                "stage",
                "backup",
                "lock_digest",
                "target_parent",
                "external_parent",
                "external_name",
                "verified_backup",
                "candidate_copy",
                "layout",
            }
            or type(data["schema"]) is not int
            or data["schema"] != 4
            or data["target"] != "research-report"
        ):
            raise ValueError("invalid_prepared_journal")

        def tree(item):
            if (
                not isinstance(item, dict)
                or set(item) != {"identity", "tree_digest", "security_digest"}
                or not isinstance(item["identity"], list)
            ):
                raise ValueError("invalid_prepared_journal")
            return TreeEvidence(
                tuple(item["identity"]), item["tree_digest"], item["security_digest"]
            )

        verified = data["verified_backup"]
        if not isinstance(verified, dict) or set(verified) != {
            "original",
            "backup",
            "copy",
        }:
            raise ValueError("invalid_prepared_journal")
        copy = verified["copy"]
        if not isinstance(copy, dict) or set(copy) != {
            "tree_digest",
            "security_digest",
            "sacl_verified",
        }:
            raise ValueError("invalid_prepared_journal")
        candidate_copy = data["candidate_copy"]
        if not isinstance(candidate_copy, dict) or set(candidate_copy) != {
            "tree_digest",
            "security_digest",
            "sacl_verified",
        }:
            raise ValueError("invalid_prepared_journal")
        layout = data["layout"]
        if not isinstance(layout, list) or any(
            not isinstance(row, list) or len(row) != 2 or not isinstance(row[1], list)
            for row in layout
        ):
            raise ValueError("invalid_prepared_journal")
        journal = PreparedJournal(
            tree(data["original"]),
            tree(data["candidate"]),
            data["stage"],
            data["backup"],
            data["lock_digest"],
            data["target_parent"],
            data["external_parent"],
            data["external_name"],
            VerifiedBackup(
                tree(verified["original"]),
                tree(verified["backup"]),
                CopyEvidence(**copy),
            ),
            CopyEvidence(**candidate_copy),
            tuple((row[0], tuple(row[1])) for row in layout),
        )
        if _prepared_bytes(journal) != payload:
            raise ValueError("noncanonical_journal")
        return journal
    except (
        UnicodeError,
        json.JSONDecodeError,
        RecursionError,
        TypeError,
        KeyError,
    ) as exc:
        raise ValueError("invalid_prepared_journal") from exc


def _decode_any_journal(payload, trusted_digest):
    try:
        return decode_journal(payload, trusted_digest)
    except ValueError:
        return decode_prepared_journal(payload, trusted_digest)


def write_journal(parent, directory, expected_identity, payload, trusted_digest):
    """Create and flush an intent in a caller-trusted NTFS directory.

    The digest must already be retained independently before this operation.
    This does not establish trust in the directory, flush its directory entry,
    or authorize any changes to an installed tree. A failed write may leave a
    partial intent, which must be retained and treated as a conflict.
    """
    _decode_any_journal(payload, trusted_digest)
    import ctypes
    from contextlib import ExitStack
    from ctypes import wintypes

    import windows_producer_filesystem as fs

    if (
        not isinstance(expected_identity, tuple)
        or len(expected_identity) != 3
        or any(type(value) is not int or value < 0 for value in expected_identity)
    ):
        raise ValueError("invalid_expected_identity")
    with ExitStack() as stack:
        parent, _, info = fs._pin_sibling(stack, parent, directory, delete_access=False)
        if (info.volume, info.index_hi, info.index_lo) != expected_identity:
            raise OSError("journal_directory_identity_changed")
        kernel = fs.win._kernel
        kernel.WriteFile.argtypes = [
            wintypes.HANDLE,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
            ctypes.c_void_p,
        ]
        kernel.WriteFile.restype = wintypes.BOOL
        kernel.FlushFileBuffers.argtypes = [wintypes.HANDLE]
        kernel.FlushFileBuffers.restype = wintypes.BOOL
        kernel.SetFilePointerEx.argtypes = [
            wintypes.HANDLE,
            ctypes.c_longlong,
            ctypes.POINTER(ctypes.c_longlong),
            wintypes.DWORD,
        ]
        kernel.SetFilePointerEx.restype = wintypes.BOOL
        handle = kernel.CreateFileW(
            "\\\\?\\" + str(parent / directory / "intent.json"),
            0xC0000000,  # GENERIC_READ | GENERIC_WRITE
            0,  # exclusive while writing
            None,
            1,  # CREATE_NEW, never replace
            0x80000000 | 0x00200000 | 0x80,  # WRITE_THROUGH | OPEN_REPARSE_POINT
            None,
        )
        if handle in (None, fs.win._INVALID):
            raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(kernel.CloseHandle, handle)
        file_info = fs.win._info(handle)
        if (
            file_info.volume != info.volume
            or file_info.links != 1
            or file_info.attributes & (fs.win._DIRECTORY | fs.win._REPARSE_POINT)
        ):
            raise OSError("unsafe_journal_file")
        buffer = ctypes.create_string_buffer(payload)
        written = wintypes.DWORD()
        if not kernel.WriteFile(
            handle, buffer, len(payload), ctypes.byref(written), None
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        if written.value != len(payload):
            raise OSError("incomplete_journal_write")
        if not kernel.FlushFileBuffers(handle):
            raise ctypes.WinError(ctypes.get_last_error())
        if fs.win._info(handle).size != len(payload):
            raise OSError("journal_size_changed")
        if not kernel.SetFilePointerEx(handle, 0, None, 0):
            raise ctypes.WinError(ctypes.get_last_error())
        read_buffer = ctypes.create_string_buffer(len(payload))
        read = wintypes.DWORD()
        if not kernel.ReadFile(
            handle, read_buffer, len(payload), ctypes.byref(read), None
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        if read.value != len(payload) or read_buffer.raw != payload:
            raise OSError("journal_readback_mismatch")


def read_journal(parent, directory, expected_identity, trusted_digest, lock_digest):
    """Read and authenticate an intent using independently retained evidence.

    The caller must establish trust in the directory and digest. Neither the
    existence nor contents of the journal alone authorize a recovery mutation.
    """
    from contextlib import ExitStack

    import windows_producer_filesystem as fs

    if (
        not isinstance(expected_identity, tuple)
        or len(expected_identity) != 3
        or any(type(value) is not int or value < 0 for value in expected_identity)
        or not isinstance(lock_digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", lock_digest)
    ):
        raise ValueError("invalid_recovery_trust_input")
    with ExitStack() as stack:
        parent, _, info = fs._pin_sibling(stack, parent, directory, delete_access=False)
        if (info.volume, info.index_hi, info.index_lo) != expected_identity:
            raise OSError("journal_directory_identity_changed")
        payload = fs.win.read_regular_file(
            parent / directory / "intent.json", max_bytes=16384
        )
        journal = _decode_any_journal(payload, trusted_digest)
        if not hmac.compare_digest(journal.lock_digest, lock_digest):
            raise ValueError("journal_lock_mismatch")
        return journal
