"""Verify a review ZIP against the repository lock without extracting it."""

from argparse import ArgumentParser
import hashlib
from io import BytesIO
import json
from pathlib import Path
import stat
from zipfile import BadZipFile, ZIP_STORED, ZipFile

from build_review_bundle import PREFIX, lock_rows, read_regular, strict_object


def expected_members(lock):
    return {PREFIX + leaf: pin for leaf, pin in lock_rows(lock).items()}


def verify_bundle(payload, lock):
    expected = expected_members(lock)
    try:
        with ZipFile(BytesIO(payload)) as archive:
            entries = archive.infolist()
            if len(entries) != 20 or len({entry.filename for entry in entries}) != 20:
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
                "members": 20,
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        )
    )


if __name__ == "__main__":
    main()
