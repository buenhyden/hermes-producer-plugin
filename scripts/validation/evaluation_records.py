#!/usr/bin/env python3
"""Check the frozen evaluation records under `.agents/evaluations`.

Each JSON record names its `record_type`; every `version`, at any depth, is
SemVer under the document schema's grammar; every `*_sha256` value at any depth
is `sha256:<64 hex>` (or a map of such values); and each cross-record digest
names the raw bytes of a sibling record of the kind it cites (a rubric, a
dataset, a run, or the exact `supersedes.path`), so a cited record cannot change
under the records that cite it. The `governance:evaluation-record` profile
binds this. This check only reads.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/lib"))
from document_content import _valid_version  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

RECORDS = ".agents/evaluations"
# Cross-record key to the record_type suffix of the record it must name.
CROSS_RECORD = {
    "rubric_sha256": "_rubric",
    "dataset_sha256": "_dataset",
    "supersedes_dataset_sha256": "_dataset",
    "prior_run_sha256": "_run",
    "prior_blocked_record_sha256": "_run",
}
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")


def _walk(node, path: str):
    if isinstance(node, dict):
        for key, value in node.items():
            yield f"{path}.{key}" if path else key, key, value, node
            yield from _walk(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _walk(value, f"{path}[{index}]")


def findings(root: Path = ROOT) -> list[str]:
    paths = sorted((root / RECORDS).glob("*.json"))
    records: dict[str, dict] = {}
    problems: list[str] = []
    for path in paths:
        name = path.relative_to(root).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, ValueError) as error:
            problems.append(f"{name}: not valid JSON ({error})")
            continue
        if not isinstance(data, dict) or not str(data.get("record_type") or "").strip():
            problems.append(f"{name}: record_type is missing")
            continue
        records[name] = data
    by_digest = {
        "sha256:" + hashlib.sha256((root / name).read_bytes()).hexdigest(): name
        for name in records
    }
    for name, data in records.items():
        for where, key, value, parent in _walk(data, ""):
            if key == "version" and not (
                isinstance(value, str) and _valid_version(value)
            ):
                problems.append(f"{name}: {where} `{value}` is not SemVer")
            if not key.endswith("sha256"):
                continue
            values = value.values() if isinstance(value, dict) else [value]
            if not all(isinstance(v, str) and DIGEST.fullmatch(v) for v in values):
                problems.append(f"{name}: {where} is not sha256:<64 hex>")
                continue
            cited = by_digest.get(value) if isinstance(value, str) else None
            if key in CROSS_RECORD:
                kind = CROSS_RECORD[key]
                if cited is None or not records[cited]["record_type"].endswith(kind):
                    problems.append(f"{name}: {where} names no sibling *{kind} record")
            elif where.endswith("supersedes.sha256"):
                path = parent.get("path")
                target = f"{RECORDS}/{path}" if isinstance(path, str) else None
                if target not in records or cited != target:
                    problems.append(
                        f"{name}: {where} is not the bytes of a record at {path!r}"
                    )
    return problems


if __name__ == "__main__":
    problems = findings()
    for problem in problems:
        print(f"- {problem}")
    sys.exit(1 if problems else 0)
