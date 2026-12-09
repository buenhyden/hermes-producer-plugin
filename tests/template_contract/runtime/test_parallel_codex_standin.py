"""A Codex provider unit end to end, with a stand-in `codex` first on PATH.

Not a native observation: the stand-in only reproduces the JSONL shape.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/harness/parallel-dispatch.py"
sys.path.insert(0, str(ROOT / "scripts/lib"))


def runtime_unavailable() -> str | None:
    from execution_resources import ResourceError, require_limits

    try:
        require_limits()
    except (ResourceError, OSError, subprocess.SubprocessError) as error:
        return str(error)
    return None


RUNTIME_UNAVAILABLE = runtime_unavailable()

FAKE_CODEX = """#!{python}
import json, pathlib, sys
prompt = sys.stdin.read()
pathlib.Path({argv_out!r}).write_text(json.dumps(sys.argv))
pathlib.Path("owned.txt").write_text(prompt.splitlines()[0] + "\\n")
events = (
    {{"type": "thread.started", "thread_id": "thread-fixture"}},
    {{"type": "item.completed",
      "item": {{"type": "agent_message", "text": "wrote owned.txt"}}}},
    {{"type": "turn.completed", "usage": {{"input_tokens": 10, "output_tokens": 5}}}},
)
for event in events:
    print(json.dumps(event))
"""

REQUEST_REF = f"native:codex:{'f' * 64}:1"
REQUEST_DIGEST = "0" * 64
REQUEST_PATH = (
    f"_workspace/repo-support/dispatch/native-brief/{'f' * 64}/current-request.json"
)


@unittest.skipIf(
    RUNTIME_UNAVAILABLE, f"hard-limit runtime unavailable: {RUNTIME_UNAVAILABLE}"
)
class ProviderCodexStandInTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.repo, self.state = base / "repo", base / "state"
        self.repo.mkdir()
        self.git("init", "-q")
        for args in (
            ("config", "user.email", "t@example.invalid"),
            ("config", "user.name", "t"),
            ("config", "commit.gpgsign", "false"),
            ("config", "core.autocrlf", "false"),
        ):
            self.git(*args)
        (self.repo / "seed.txt").write_text("seed\n", encoding="utf-8")
        (self.repo / ".gitignore").write_text("_workspace/\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "seed")

        request = self.repo / REQUEST_PATH
        request.parent.mkdir(parents=True)
        request.write_text(
            json.dumps(
                {
                    "request_ref": REQUEST_REF,
                    "request_revision": "1",
                    "request_digest": REQUEST_DIGEST,
                    "state": "active",
                }
            ),
            encoding="utf-8",
        )

        self.bin_dir = base / "bin"
        self.bin_dir.mkdir()
        self.argv_out = base / "codex-argv.json"
        fake = self.bin_dir / "codex"
        fake.write_text(
            FAKE_CODEX.format(python=sys.executable, argv_out=str(self.argv_out)),
            encoding="utf-8",
        )
        fake.chmod(0o755)

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.repo, check=True, capture_output=True, text=True
        ).stdout

    def plan(self) -> dict:
        return {
            "base": self.git("rev-parse", "HEAD").strip(),
            "branch": self.git("symbolic-ref", "--short", "HEAD").strip(),
            "integration_owner": "platform-engineer",
            "request": {
                "path": REQUEST_PATH,
                "request_ref": REQUEST_REF,
                "request_digest": REQUEST_DIGEST,
            },
            "units": [
                {
                    "id": "W",
                    "provider": {"name": "codex", "model": "fixture-model"},
                    "goal": "write owned.txt",
                    "inputs": ["seed.txt"],
                    "owned_paths": ["owned.txt"],
                    "verification": [["test", "-s", "owned.txt"]],
                    "timeout": 60,
                }
            ],
        }

    def dispatch(self) -> tuple[int, dict]:
        path = self.state.parent / "run.json"
        path.write_text(json.dumps(self.plan()), encoding="utf-8")
        env = dict(os.environ, PATH=f"{self.bin_dir}:{os.environ['PATH']}")
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "run",
                str(path),
                "--repo",
                str(self.repo),
                "--state-dir",
                str(self.state),
            ],
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
            check=False,
        )
        return result.returncode, json.loads(result.stdout)

    def test_a_codex_worker_is_accepted_with_its_thread_and_usage(self) -> None:
        code, report = self.dispatch()
        self.assertEqual(code, 0, report)
        unit = report["units"]["W"]
        self.assertEqual(unit["state"], "accepted")
        self.assertEqual(unit["changed"], ["owned.txt"])
        provider = unit["provider"]
        self.assertEqual(provider["session"], "thread-fixture")
        self.assertEqual(provider["usage"], {"input_tokens": 10, "output_tokens": 5})
        self.assertIsNone(provider["cost_usd"])
        argv = json.loads(self.argv_out.read_text())
        self.assertEqual(argv[argv.index("--sandbox") + 1], "workspace-write")
        self.assertIn("sandbox_workspace_write.exclude_slash_tmp=true", argv)
