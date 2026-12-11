"""Verify a review ZIP against the repository lock without extracting it."""

from argparse import ArgumentParser
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import stat
from zipfile import BadZipFile, ZIP_STORED, ZipFile

from build_review_bundle import RELEASE_PATH, read_regular, strict_object


def expected_members(lock):
    if (
        type(lock.get("schema")) is not int
        or lock.get("schema") != 1
        or lock.get("status") != "local_review_only"
        or not isinstance(lock.get("source_commit"), str)
        or not re.fullmatch(r"[0-9a-f]{40}", lock["source_commit"])
        or lock.get("bundle_members") != 19
        or not isinstance(lock.get("files"), list)
    ):
        raise ValueError("invalid_review_lock")
    expected = {}
    kinds = {"producer": 0, "shared": 0, "review_prompt": 0}
    for row in lock["files"]:
        if not isinstance(row, dict):
            raise ValueError("invalid_lock_row")
        kind = row.get("kind")
        canonical = row.get("canonical_path")
        if (
            not isinstance(kind, str)
            or kind not in kinds
            or not isinstance(canonical, str)
        ):
            raise ValueError("invalid_lock_row")
        kinds[kind] += 1
        if kind == "review_prompt":
            if canonical != "deploy/research-submission-prompt.txt":
                raise ValueError("invalid_prompt")
            continue
        match = RELEASE_PATH.fullmatch(canonical)
        if not match or (kind == "shared" and match.group("origin") != "publisher"):
            raise ValueError("invalid_member_path")
        local_fields = {"local_bytes", "local_sha256"}
        assembled_fields = {"assembled_bytes", "assembled_sha256"}
        if (
            local_fields.intersection(row)
            and (kind != "producer" or not local_fields.issubset(row))
        ) or (
            assembled_fields.intersection(row)
            and (kind != "shared" or not assembled_fields.issubset(row))
        ):
            raise ValueError("invalid_member_pin")
        if (
            canonical == "publisher/winfs.py"
            and kind == "shared"
            and not assembled_fields.issubset(row)
        ):
            raise ValueError("invalid_member_pin")
        name = "research-report/" + match.group("leaf")
        if name.casefold() in (item.casefold() for item in expected):
            raise ValueError("duplicate_lock_member")
        prefix = (
            "assembled"
            if kind == "shared" and "assembled_sha256" in row
            else "local"
            if kind == "producer" and "local_sha256" in row
            else None
        )
        digest = row.get(f"{prefix}_sha256" if prefix else "sha256")
        size = row.get(f"{prefix}_bytes" if prefix else "bytes")
        if (
            not isinstance(digest, str)
            or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or type(size) is not int
            or not 0 <= size <= 1_100_000
        ):
            raise ValueError("invalid_member_pin")
        expected[name] = (size, digest)
    if kinds != {"producer": 11, "shared": 8, "review_prompt": 1}:
        raise ValueError("invalid_member_count")
    return expected


def verify_bundle(payload, lock):
    expected = expected_members(lock)
    try:
        with ZipFile(BytesIO(payload)) as archive:
            entries = archive.infolist()
            if len(entries) != 19 or len({entry.filename for entry in entries}) != 19:
                raise ValueError("unexpected_archive_members")
            if {entry.filename for entry in entries} != set(expected):
                raise ValueError("unexpected_archive_members")
            for entry in entries:
                size, digest = expected[entry.filename]
                if (
                    entry.is_dir()
                    or entry.orig_filename != entry.filename
                    or entry.flag_bits & 1
                    or entry.compress_type != ZIP_STORED
                    or entry.file_size != size
                    or entry.create_system != 3
                    or not stat.S_ISREG(entry.external_attr >> 16)
                ):
                    raise ValueError("invalid_archive_member")
                with archive.open(entry) as stream:
                    data = stream.read(size + 1)
                if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                    raise ValueError("member_digest_mismatch")
    except (BadZipFile, EOFError, RuntimeError) as exc:
        raise ValueError("invalid_archive") from exc


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Review ZIP to verify")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    lock = json.loads(
        read_regular(root / "source-lock.json", 256_000),
        object_pairs_hook=strict_object,
    )
    payload = read_regular(args.archive, 22_000_000)
    verify_bundle(payload, lock)
    print(
        json.dumps(
            {
                "status": "local_review_only",
                "members": 19,
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        )
    )


if __name__ == "__main__":
    main()
