"""Offline assembly of a review bundle; never installs, publishes, or fetches files."""

from argparse import ArgumentParser
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import stat
from zipfile import ZIP_STORED, ZipFile, ZipInfo


REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
RELEASE_PATH = re.compile(
    r"^(?P<origin>hermes-plugin|publisher)/(?P<leaf>[A-Za-z_][A-Za-z0-9_]*\.(?:py|yaml))$"
)


def strict_object(items):
    d = {}
    for k, v in items:
        if k in d:
            raise ValueError("duplicate_manifest_key")
        d[k] = v
    return d


def read_regular(path, limit):
    info = path.lstat()
    if (
        not stat.S_ISREG(info.st_mode)
        or (getattr(info, "st_file_attributes", 0) & REPARSE)
        or info.st_size > limit
    ):
        raise ValueError("not_regular_or_oversize")
    raw = path.read_bytes()
    if len(raw) != info.st_size:
        raise ValueError("unstable_input")
    return raw


def assemble(root, shared_dir, lock):
    if (
        lock.get("schema") != 1
        or lock.get("status") != "local_review_only"
        or not re.fullmatch(r"[a-f0-9]{40}", lock["source_commit"])
    ):
        raise ValueError("not_a_pinned_review_lock")
    members = {}
    seen = set()
    for row in lock["files"]:
        canonical = row["canonical_path"]
        m = RELEASE_PATH.fullmatch(canonical)
        kind = row["kind"]
        if (
            canonical == "deploy/research-submission-prompt.txt"
            and kind == "review_prompt"
        ):
            target = root / "prompt" / "research-submission-prompt.txt"
            leaf = None
        elif m and kind in {"producer", "shared"}:
            area, leaf = m.groups()
            key = leaf.casefold()
            if key in seen or (kind == "shared" and area != "publisher"):
                raise ValueError("shared_path_or_member_collision")
            seen.add(key)
            target = (
                shared_dir / leaf
                if kind == "shared"
                else root / "producer" / area / leaf
            )
        else:
            raise ValueError("unsupported_input_path")
        has_local_pin = "local_sha256" in row or "local_bytes" in row
        if has_local_pin and (
            kind != "producer"
            or not isinstance(row.get("local_sha256"), str)
            or not re.fullmatch(r"[a-f0-9]{64}", row["local_sha256"])
            or type(row.get("local_bytes")) is not int
            or not 0 <= row["local_bytes"] <= 1_000_000
        ):
            raise ValueError("invalid_local_producer_pin")
        parent = target.parent.lstat()
        if (
            not stat.S_ISDIR(parent.st_mode)
            or target.parent.is_symlink()
            or (getattr(parent, "st_file_attributes", 0) & REPARSE)
        ):
            raise ValueError("not_regular_source_directory")
        src = read_regular(target, 1_000_000)
        expected_hash = row["local_sha256"] if has_local_pin else row["sha256"]
        expected_bytes = row["local_bytes"] if has_local_pin else row["bytes"]
        if (
            hashlib.sha256(src).hexdigest() != expected_hash
            or len(src) != expected_bytes
        ):
            raise ValueError("source_digest_mismatch: " + canonical)
        patch_fields = {
            "patch_bytes",
            "patch_sha256",
            "assembled_bytes",
            "assembled_sha256",
        }
        if (
            kind == "shared"
            and canonical == "publisher/winfs.py"
            and not patch_fields.issubset(row)
        ):
            raise ValueError("invalid_shared_patch")
        if patch_fields.intersection(row):
            if (
                kind != "shared"
                or canonical != "publisher/winfs.py"
                or not patch_fields.issubset(row)
                or any(
                    type(row[name]) is not int or row[name] < 0
                    for name in ("patch_bytes", "assembled_bytes")
                )
                or any(
                    not isinstance(row[name], str)
                    or not re.fullmatch(r"[a-f0-9]{64}", row[name])
                    for name in ("patch_sha256", "assembled_sha256")
                )
            ):
                raise ValueError("invalid_shared_patch")
            patch = read_regular(
                root / "producer/patches/winfs_local_admin.py", 100_000
            )
            if (
                len(patch) != row["patch_bytes"]
                or hashlib.sha256(patch).hexdigest() != row["patch_sha256"]
            ):
                raise ValueError("shared_patch_digest_mismatch")
            src += patch
            if (
                len(src) != row["assembled_bytes"]
                or hashlib.sha256(src).hexdigest() != row["assembled_sha256"]
            ):
                raise ValueError("assembled_digest_mismatch")
        if leaf is not None:
            members["research-report/" + leaf] = src
    if not members or len(members) != lock["bundle_members"]:
        raise ValueError("unexpected_member_count")
    return members


def archive_bytes(members):
    dest = BytesIO()
    with ZipFile(dest, "w", compression=ZIP_STORED) as z:
        for name, data in sorted(members.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            z.writestr(info, data)
    return dest.getvalue()


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument(
        "--shared-dir",
        type=Path,
        required=True,
        help="Disposable directory with the pinned A shared blobs",
    )
    p.add_argument(
        "--out", type=Path, required=True, help="New scratch ZIP path outside the clone"
    )
    ns = p.parse_args()
    root = Path(__file__).resolve().parent
    target = ns.out.resolve()
    shared = ns.shared_dir.absolute()
    if (
        target.is_relative_to(root)
        or not target.name.endswith(".zip")
        or ns.out.is_symlink()
    ):
        p.error("output must be a new ZIP path outside the working tree")
    lock = json.loads(
        read_regular(root / "source-lock.json", 256_000),
        object_pairs_hook=strict_object,
    )
    payload = archive_bytes(assemble(root, shared, lock))
    with target.open("xb") as f:
        f.write(payload)
    print(
        json.dumps(
            {
                "members": lock["bundle_members"],
                "sha256": hashlib.sha256(payload).hexdigest(),
                "status": "local_review_only",
            }
        )
    )


if __name__ == "__main__":
    main()
