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
# The exact members and the folder of `producer/` that holds each. The lock pins
# their bytes but cannot add or replace a member, so no Attester module fits in.
MEMBERS = {
    "__init__.py": "hermes-plugin",
    "operator_file.py": "hermes-plugin",
    "plugin.yaml": "hermes-plugin",
    "report_file.py": "hermes-plugin",
    "run_layout.py": "hermes-plugin",
    "source_transport.py": "hermes-plugin",
    "tools.py": "hermes-plugin",
    "webhook_transport.py": "hermes-plugin",
    "winproc.py": "hermes-plugin",
    "_private_records_nt.py": "publisher",
    "_private_records_posix.py": "publisher",
    "acl_policy.py": "publisher",
    "gateway_receipt.py": "publisher",
    "home.py": "publisher",
    "private_records.py": "publisher",
    "secret_file.py": "publisher",
    "source_check.py": "publisher",
    "source_collection.py": "publisher",
    "source_fetch.py": "publisher",
    "winfs.py": "publisher",
}
PREFIX = "research-report/"
LOCK_KEYS = {"schema", "status", "bundle_members", "files"}
MAX_MEMBER = 1_000_000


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


def lock_rows(lock):
    """Return {member: (bytes, sha256)} of a lock that names exactly MEMBERS."""
    if (
        type(lock) is not dict
        or set(lock) != LOCK_KEYS
        or type(lock["schema"]) is not int
        or lock["schema"] != 2
        or lock["status"] != "local_review_only"
        or lock["bundle_members"] != len(MEMBERS)
        or type(lock["files"]) is not list
    ):
        raise ValueError("invalid_review_lock")
    paths = {f"producer/{area}/{leaf}": leaf for leaf, area in MEMBERS.items()}
    rows = {}
    for row in lock["files"]:
        if type(row) is not dict or set(row) != {"path", "bytes", "sha256"}:
            raise ValueError("invalid_lock_row")
        path, size, digest = row["path"], row["bytes"], row["sha256"]
        if type(path) is not str or path not in paths:
            raise ValueError("unsupported_input_path")
        if paths[path] in rows:
            raise ValueError("duplicate_lock_member")
        if (
            type(size) is not int
            or not 0 <= size <= MAX_MEMBER
            or type(digest) is not str
            or not re.fullmatch(r"[0-9a-f]{64}", digest)
        ):
            raise ValueError("invalid_member_pin")
        rows[paths[path]] = (size, digest)
    if set(rows) != set(MEMBERS):
        raise ValueError("unexpected_member_count")
    return rows


def read_members(root):
    """Read the members from the source tree, refusing links and junctions."""
    members = {}
    for leaf, area in MEMBERS.items():
        folder = root / "producer" / area
        info = folder.lstat()
        if not stat.S_ISDIR(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & REPARSE
        ):
            raise ValueError("not_regular_source_directory")
        members[leaf] = read_regular(folder / leaf, MAX_MEMBER)
    return members


def make_lock(root):
    return {
        "schema": 2,
        "status": "local_review_only",
        "bundle_members": len(MEMBERS),
        "files": [
            {
                "path": f"producer/{MEMBERS[leaf]}/{leaf}",
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
            for leaf, raw in read_members(root).items()
        ],
    }


def assemble(root, lock):
    rows = lock_rows(lock)
    members = read_members(root)
    for leaf, raw in members.items():
        if (len(raw), hashlib.sha256(raw).hexdigest()) != rows[leaf]:
            raise ValueError("source_digest_mismatch: " + leaf)
    return {PREFIX + leaf: raw for leaf, raw in members.items()}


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
    p.add_argument("--out", type=Path, help="New scratch ZIP path outside the clone")
    p.add_argument(
        "--refresh-lock",
        action="store_true",
        help="Rewrite source-lock.json from the source tree and build nothing",
    )
    ns = p.parse_args()
    root = Path(__file__).resolve().parent
    if ns.refresh_lock == (ns.out is not None):
        p.error("give either --out or --refresh-lock")
    if ns.refresh_lock:
        text = json.dumps(make_lock(root), indent=2) + "\n"
        (root / "source-lock.json").write_text(text, encoding="utf-8", newline="\n")
        return
    target = ns.out.resolve()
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
    payload = archive_bytes(assemble(root, lock))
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
