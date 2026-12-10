"""The Producer CI input fetch rejects unpinned or corrupted shared bytes."""

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location(
    "producer_ci_inputs", ROOT / "tests/application/producer/prepare_ci_shared.py"
)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class ProducerCiInputsTests(unittest.TestCase):
    def test_fetch_pins_source_and_verifies_each_blob(self):
        payload = b"synthetic shared input\n"
        lock = {
            "source_repository": module.SOURCE,
            "source_workload": module.WORKLOAD,
            "source_commit": "a" * 40,
            "files": [
                {
                    "kind": "shared",
                    "canonical_path": f"publisher/file_{i}.py",
                    "bytes": len(payload),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                }
                for i in range(8)
            ]
            + [
                {
                    "kind": "producer",
                    "canonical_path": "hermes-plugin/tools.py",
                    "bytes": len(payload),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "local_bytes": 1,
                    "local_sha256": "a" * 64,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "source-lock.json").write_text(json.dumps(lock), encoding="utf-8")
            with (
                patch.object(module, "ROOT", root),
                patch.object(module.subprocess, "run") as run,
                patch.object(module.subprocess, "check_output", return_value=payload),
            ):
                module.main(root / "good")
                self.assertEqual(len(list((root / "good/shared").iterdir())), 8)
                self.assertIn(lock["source_commit"], run.call_args_list[1].args[0])
                with (
                    patch.object(
                        module.subprocess, "check_output", return_value=b"bad"
                    ),
                    self.assertRaisesRegex(ValueError, "digest mismatch"),
                ):
                    module.main(root / "bad")

    def test_untrusted_source_is_rejected_before_fetch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "source-lock.json").write_text(
                json.dumps({"source_repository": "https://example.invalid"}),
                encoding="utf-8",
            )
            with (
                patch.object(module, "ROOT", root),
                self.assertRaisesRegex(ValueError, "authority"),
            ):
                module.main(root / "inputs")
            self.assertFalse((root / "inputs").exists())

    def test_case_colliding_paths_are_rejected_before_fetch(self):
        paths = [f"publisher/file_{i}.py" for i in range(7)]
        paths.append("publisher/FILE_0.py")
        lock = {
            "source_repository": module.SOURCE,
            "source_workload": module.WORKLOAD,
            "source_commit": "a" * 40,
            "files": [{"kind": "shared", "canonical_path": path} for path in paths],
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "source-lock.json").write_text(json.dumps(lock), encoding="utf-8")
            with (
                patch.object(module, "ROOT", root),
                self.assertRaisesRegex(ValueError, "paths"),
            ):
                module.main(root / "inputs")
            self.assertFalse((root / "inputs").exists())
