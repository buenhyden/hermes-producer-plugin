"""Fetch and verify the pinned public shared inputs for Windows CI."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[3]
SOURCE = "https://github.com/buenhyden/hy-home.docker.git"
WORKLOAD = "infra/07-workflow/n8n/workloads/hermes-blog-ingestion"


def main(target: Path) -> None:
    lock = json.loads((ROOT / "source-lock.json").read_text(encoding="utf-8"))
    commit = lock.get("source_commit", "")
    if (
        lock.get("source_repository") != SOURCE
        or lock.get("source_workload") != WORKLOAD
        or not re.fullmatch(r"[0-9a-f]{40}", commit)
    ):
        raise ValueError("invalid shared source authority")
    rows = [row for row in lock["files"] if row["kind"] == "shared"]
    if len(rows) != 8:
        raise ValueError("expected eight shared inputs")
    paths = [row["canonical_path"] for row in rows]
    if len({path.casefold() for path in paths}) != 8 or not all(
        re.fullmatch(r"publisher/[A-Za-z_][A-Za-z0-9_]*\.py", path) for path in paths
    ):
        raise ValueError("invalid shared input paths")
    local = [
        row for row in lock["files"] if "local_sha256" in row or "local_bytes" in row
    ]
    if (
        len(local) != 1
        or local[0].get("kind") != "producer"
        or local[0].get("canonical_path") != "hermes-plugin/tools.py"
    ):
        raise ValueError("invalid local compatibility pin")
    target.mkdir(parents=True, exist_ok=False)
    git_dir = target / "source"
    shared = target / "shared"
    shared.mkdir()
    env = {
        key: value for key, value in os.environ.items() if not key.startswith("GIT_")
    }
    env["GIT_TERMINAL_PROMPT"] = "0"
    subprocess.run(["git", "init", "--quiet", str(git_dir)], env=env, check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(git_dir),
            "-c",
            "credential.helper=",
            "-c",
            "credential.interactive=never",
            "fetch",
            "--depth=1",
            SOURCE,
            commit,
        ],
        env=env,
        check=True,
        timeout=300,
    )
    original = local[0]
    content = subprocess.check_output(
        [
            "git",
            "-C",
            str(git_dir),
            "show",
            f"FETCH_HEAD:{WORKLOAD}/{original['canonical_path']}",
        ],
        env=env,
        timeout=30,
    )
    if (
        len(content) != original["bytes"]
        or hashlib.sha256(content).hexdigest() != original["sha256"]
    ):
        raise ValueError("original producer digest mismatch")
    for row in rows:
        path = row["canonical_path"]
        content = subprocess.check_output(
            ["git", "-C", str(git_dir), "show", f"FETCH_HEAD:{WORKLOAD}/{path}"],
            env=env,
            timeout=30,
        )
        if (
            len(content) != row["bytes"]
            or hashlib.sha256(content).hexdigest() != row["sha256"]
        ):
            raise ValueError(f"shared input digest mismatch: {path}")
        (shared / PurePosixPath(path).name).write_bytes(content)
    print(f"Verified {len(rows)} pinned shared files.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: prepare_ci_shared.py NEW_TARGET")
    main(Path(sys.argv[1]))
