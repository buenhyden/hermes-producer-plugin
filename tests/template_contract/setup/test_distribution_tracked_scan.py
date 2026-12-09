"""In a Git checkout, the strict scan reads only files the release carries."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
import workspace_distribution  # noqa: E402

HOME = "/" + "home/maintainer/"


class TrackedScanTests(unittest.TestCase):
    def _checkout_with_current_ignore(self, directory: str) -> Path:
        root = Path(directory)
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        (root / ".gitignore").write_bytes((ROOT / ".gitignore").read_bytes())
        return root

    def test_carried_claude_agent_memory_is_rejected_by_strict_scan(self) -> None:
        for memory_root in ("agent-memory", "agent-memory-local"):
            for filename in ("MEMORY.md", "notes.txt"):
                with self.subTest(memory_root=memory_root, filename=filename):
                    with tempfile.TemporaryDirectory() as directory:
                        root = self._checkout_with_current_ignore(directory)
                        relative = f".claude/{memory_root}/role/{filename}"
                        path = root / relative
                        path.parent.mkdir(parents=True)
                        path.write_text("Synthetic agent note\n", encoding="utf-8")
                        subprocess.run(
                            ["git", "add", "-f", "--", relative],
                            cwd=root,
                            check=True,
                        )
                        self.assertEqual(
                            [
                                f"Shared-memory runtime path in release skeleton: {relative}"
                            ],
                            workspace_distribution._maintainer_content_errors(root),
                        )

    def test_untracked_claude_agent_memory_is_ignored_by_current_rules(self) -> None:
        for memory_root in ("agent-memory", "agent-memory-local"):
            with self.subTest(memory_root=memory_root):
                with tempfile.TemporaryDirectory() as directory:
                    root = self._checkout_with_current_ignore(directory)
                    relative = f".claude/{memory_root}/role/MEMORY.md"
                    path = root / relative
                    path.parent.mkdir(parents=True)
                    path.write_text("Synthetic agent note\n", encoding="utf-8")
                    ignored = subprocess.run(
                        ["git", "check-ignore", "-q", "--", relative],
                        cwd=root,
                        check=False,
                    )
                    self.assertEqual(0, ignored.returncode, relative)
                    self.assertEqual(
                        [], workspace_distribution._maintainer_content_errors(root)
                    )

    def test_nearby_provider_paths_stay_allowed_and_shared_memory_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._checkout_with_current_ignore(directory)
            for relative in (
                ".claude/agents/worker.md",
                ".claude/agent-memory-copy/role/MEMORY.md",
                ".claude/agent-memory-locality/role/notes.txt",
                ".codex/agent-memory/role/MEMORY.md",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("Ordinary synthetic content\n", encoding="utf-8")
            self.assertEqual(
                [], workspace_distribution._maintainer_content_errors(root)
            )

            relative = ".workspace-memory/role/MEMORY.md"
            path = root / relative
            path.parent.mkdir(parents=True)
            path.write_text("Synthetic shared memory\n", encoding="utf-8")
            subprocess.run(["git", "add", "-f", "--", relative], cwd=root, check=True)
            self.assertEqual(
                [f"Shared-memory runtime path in release skeleton: {relative}"],
                workspace_distribution._maintainer_content_errors(root),
            )

            capture = ".workspace-capture/spool.jsonl"
            (root / capture).parent.mkdir()
            (root / capture).write_text("{}\n", encoding="utf-8")
            subprocess.run(["git", "add", "-f", "--", capture], cwd=root, check=True)
            self.assertIn(
                f"Shared-memory runtime path in release skeleton: {capture}",
                workspace_distribution._maintainer_content_errors(root),
            )

    def test_ignored_cache_is_skipped_and_carried_files_are_scanned(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
            (root / "__pycache__").mkdir()
            (root / "__pycache__/x.pyc").write_bytes(f"{HOME}cache".encode())
            self.assertEqual(
                [], workspace_distribution._maintainer_content_errors(root)
            )
            memory = root / "data/memory.sqlite3"
            memory.parent.mkdir()
            memory.write_bytes(b"")
            self.assertEqual(
                ["Shared-memory runtime path in release skeleton: data/memory.sqlite3"],
                workspace_distribution._maintainer_content_errors(root),
            )
            memory.unlink()
            for name in ("tracked.txt", "untracked.txt"):
                with self.subTest(name=name):
                    path = root / name
                    path.write_text(f"cd {HOME}repo\n", encoding="utf-8")
                    if name == "tracked.txt":
                        subprocess.run(["git", "add", name], cwd=root, check=True)
                    errors = workspace_distribution._maintainer_content_errors(root)
                    self.assertEqual(
                        [f"Absolute home path in release skeleton: {name}"], errors
                    )
                    subprocess.run(
                        ["git", "rm", "-q", "--cached", "--ignore-unmatch", name],
                        cwd=root,
                        check=True,
                    )
                    path.unlink()

    def test_encoded_home_path_and_evaluation_records_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self._checkout_with_current_ignore(directory)
            readme = root / ".agents/evaluations/README.md"
            readme.parent.mkdir(parents=True)
            readme.write_text("Evaluation surface\n", encoding="utf-8")
            self.assertEqual(
                [], workspace_distribution._maintainer_content_errors(root)
            )
            record = root / ".agents/evaluations/sample-runs.json"
            record.write_text('{"session_id": "synthetic"}\n', encoding="utf-8")
            nested = root / ".agents/evaluations/runs/nested.json"
            nested.parent.mkdir()
            nested.write_text("{}\n", encoding="utf-8")
            scratch = root / "notes.txt"
            scratch.write_text(
                "/tmp/claude-1000/-" + "home-maintainer-repo/scratch\n",
                encoding="utf-8",
            )
            # A project at the home root ends the encoded path at a slash.
            (root / "home-root.txt").write_text(
                "/tmp/claude-1000/-" + "home-maintainer/scratch\n",
                encoding="utf-8",
            )
            self.assertEqual(
                [
                    "Absolute home path in release skeleton: home-root.txt",
                    "Absolute home path in release skeleton: notes.txt",
                    "Dev evaluation record in release skeleton: "
                    ".agents/evaluations/runs/nested.json",
                    "Dev evaluation record in release skeleton: "
                    ".agents/evaluations/sample-runs.json",
                ],
                sorted(workspace_distribution._maintainer_content_errors(root)),
            )


if __name__ == "__main__":
    unittest.main()
