"""Compare locked Producer files under an explicit Windows Hermes home, read-only."""

from argparse import ArgumentParser
import hashlib
import json
import os
from pathlib import Path
import sys

from build_review_bundle import read_regular, strict_object
from verify_review_bundle import expected_members

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts" / "lib"))
from windows_regular_file import read_regular_files_in_directory  # noqa: E402


def verify_installed(home, lock):
    if os.name != "nt":
        raise OSError("native_windows_required")
    home = Path(home)
    if not home.is_absolute() or ".." in home.parts:
        raise ValueError("absolute_hermes_home_required")
    expected = expected_members(lock)
    names = tuple(sorted(name.split("/")[-1] for name in expected))
    files = read_regular_files_in_directory(
        home / "plugins" / "research-report", names, max_bytes=1_100_000
    )
    for name, raw in zip(names, files, strict=True):
        size, digest = expected["research-report/" + name]
        if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("installed_file_mismatch: " + name)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--home", type=Path, required=True, help="Exact Windows Hermes home"
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    lock = json.loads(
        read_regular(root / "source-lock.json", 256_000),
        object_pairs_hook=strict_object,
    )
    try:
        verify_installed(args.home, lock)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"verification failed: {exc}\n")
    print(
        json.dumps(
            {
                "status": "locked_files_match",
                "members": 19,
                "loaded_process": "not_checked",
            }
        )
    )


if __name__ == "__main__":
    main()
