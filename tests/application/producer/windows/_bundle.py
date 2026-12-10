"""Build the exact flat test package from the Product source lock, never shell lists."""

from __future__ import annotations

import atexit
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[4]


def _load_builder():
    spec = importlib.util.spec_from_file_location(
        "_producer_review_assembly", SOURCE / "build_review_bundle.py"
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("review builder cannot be imported")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _build() -> Path:
    shared = Path(os.environ["RR_TEST_SHARED_DIR"])
    if not shared.is_absolute():
        raise ValueError("RR_TEST_SHARED_DIR must name an absolute pinned input root")
    builder = _load_builder()
    lock = json.loads(
        builder.read_regular(SOURCE / "source-lock.json", 256_000),
        object_pairs_hook=builder.strict_object,
    )
    members = builder.assemble(SOURCE, shared, lock)
    if len(members) != 19:
        raise ValueError("expected the full 19-member plugin package")
    staging = tempfile.TemporaryDirectory(prefix="rr locked bundle ")
    atexit.register(staging.cleanup)
    root = Path(staging.name)
    package = root / "research_report"
    package.mkdir()
    for name, payload in sorted(members.items()):
        archive_dir, separator, leaf = name.partition("/")
        if archive_dir != "research-report" or not separator or Path(leaf).name != leaf:
            raise ValueError("unexpected assembly member")
        (package / leaf).write_bytes(payload)
    return root


ROOT = _build()
SCRATCH = ROOT / "_tmp"
SCRATCH.mkdir()
os.environ["RR_BUNDLE"] = str(ROOT)
sys.path.insert(0, str(ROOT))
