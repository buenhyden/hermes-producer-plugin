"""Contracts for the workspace session capture spool and collector.

Every case runs on a throwaway Git repository. Hooks append redacted lines and
never block or print; the collector stores each event once, records broken
lines, survives an interrupted run, and reports completeness from paired turns
rather than from a session end hook.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/harness/session-capture.py"
_SPEC = importlib.util.spec_from_file_location("session_capture", SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
sc = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = sc
_SPEC.loader.exec_module(sc)

ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.invalid",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.invalid",
    "PATH": "/usr/bin:/bin",
}


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        env={**ENV, "HOME": str(cwd)},
    )


class CaptureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.base = Path(self._temp.name)
        self.root = self.base / "main"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        (self.root / "a.md").write_text("a\n", encoding="utf-8")
        git(self.root, "add", "a.md")
        git(self.root, "commit", "-q", "-m", "init")
        self.dir = self.root / sc.CAPTURE_DIR

    def tearDown(self) -> None:
        self._temp.cleanup()

    def run_hook(self, provider: str, payload, cwd: Path | None = None):
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        return subprocess.run(
            [sys.executable, str(SCRIPT), "hook", "--provider", provider],
            input=data,
            capture_output=True,
            cwd=cwd or self.root,
            check=False,
            timeout=30,
        )

    def hook(self, provider: str, payload: dict) -> None:
        sc.hook(provider, json.dumps(payload).encode(), self.root)

    def prompt(self, session: str, turn: str, text: str, provider: str = "claude"):
        key = "prompt_id" if provider == "claude" else "turn_id"
        self.hook(
            provider,
            {
                "hook_event_name": "UserPromptSubmit",
                "session_id": session,
                key: turn,
                "prompt": text,
            },
        )

    def stop(self, session: str, turn: str, text: str = "done", provider="claude"):
        key = "prompt_id" if provider == "claude" else "turn_id"
        self.hook(
            provider,
            {
                "hook_event_name": "Stop",
                "session_id": session,
                key: turn,
                "last_assistant_message": text,
            },
        )

    def session(self, session: str, provider: str = "claude") -> dict:
        sc.collect(self.root)
        return next(
            s
            for s in sc.status(self.root)["sessions"]
            if s["session_id"] == session and s["provider"] == provider
        )

    def test_the_hook_prints_nothing_and_never_fails_the_session(self) -> None:
        good = self.run_hook(
            "claude",
            {"hook_event_name": "UserPromptSubmit", "session_id": "s", "prompt": "hi"},
        )
        self.assertEqual((0, b""), (good.returncode, good.stdout))
        for bad in (b"{not json", b"[]", json.dumps({"prompt": "x"}).encode()):
            with self.subTest(bad=bad):
                result = self.run_hook("codex", bad)
                self.assertEqual((0, b""), (result.returncode, result.stdout))
                self.assertIn(b"session capture degraded", result.stderr)
        outside = self.base / "plain"
        outside.mkdir()
        result = self.run_hook("claude", {"session_id": "s"}, cwd=outside)
        self.assertEqual((0, b""), (result.returncode, result.stdout))
        self.assertIn(b"CAPTURE_UNAVAILABLE", result.stderr)

    def test_source_snapshot_is_read_only_and_does_not_tighten_permissions(
        self,
    ) -> None:
        self.prompt("source-session", "one", "Public source fact")
        sc.collect(self.root)
        event = sc.show(self.root, "claude", "source-session")["records"][0]
        path = self.dir / sc.DB_NAME
        before = path.read_bytes()
        names = {item.name for item in self.dir.iterdir()}
        path.chmod(0o400)
        self.dir.chmod(0o500)
        try:
            self.assertIsNotNone(sc.source_snapshot(self.root, event["event_id"]))
            self.assertEqual(before, path.read_bytes())
            self.assertEqual(names, {item.name for item in self.dir.iterdir()})
            self.assertEqual(0o400, path.stat().st_mode & 0o777)
            self.assertEqual(0o500, self.dir.stat().st_mode & 0o777)
        finally:
            self.dir.chmod(0o700)
            path.chmod(0o600)

    def test_source_snapshot_refuses_a_symlinked_capture_directory(self) -> None:
        self.prompt("source-session", "one", "Foreign public dummy source")
        sc.collect(self.root)
        event = sc.show(self.root, "claude", "source-session")["records"][0]
        foreign = self.base / "foreign-capture"
        self.dir.rename(foreign)
        self.dir.symlink_to(foreign, target_is_directory=True)
        before = (foreign / sc.DB_NAME).read_bytes()
        with unittest.mock.patch.object(
            sc.sqlite3, "connect", wraps=sc.sqlite3.connect
        ) as connection:
            self.assertIsNone(sc.source_snapshot(self.root, event["event_id"]))
        connection.assert_not_called()
        self.assertEqual(before, (foreign / sc.DB_NAME).read_bytes())

    def test_source_snapshot_refuses_malformed_or_unreadable_database(self) -> None:
        self.prompt("source-session", "one", "Public source fact")
        sc.collect(self.root)
        event = sc.show(self.root, "claude", "source-session")["records"][0]
        path = self.dir / sc.DB_NAME
        valid = path.read_bytes()
        for case in ("malformed", "unreadable"):
            with self.subTest(case=case):
                path.write_bytes(
                    b"Malformed public SQLite fixture" if case == "malformed" else valid
                )
                if case == "unreadable":
                    path.chmod(0)
                try:
                    self.assertIsNone(sc.source_snapshot(self.root, event["event_id"]))
                finally:
                    path.chmod(0o600)
                self.assertEqual(
                    b"Malformed public SQLite fixture"
                    if case == "malformed"
                    else valid,
                    path.read_bytes(),
                )

    def test_secrets_are_redacted_before_the_spool_write(self) -> None:
        token = "ghp_" + "a" * 30
        # Synthetic values, split so repository secret scanners do not match them.
        header = "-----BEGIN RSA " + "PRIVATE KEY-----"
        key = f"{header}\nMIIabc\n-----END RSA " + "PRIVATE KEY-----"
        value = "hunter2-" + "synthetic"
        self.prompt("s", "p1", f'use pass{"word"}="{value}" {token}\n{key}')
        spool = (self.dir / sc.SPOOL).read_text(encoding="utf-8")
        for secret in (value, token, "MIIabc"):
            self.assertNotIn(secret, spool)
        sc.collect(self.root)
        (record,) = sc.show(self.root, "claude", "s")["records"]
        self.assertEqual(3, record["redactions"])
        self.assertEqual(f"capture:{record['event_id']}", record["reference"])

    def test_duplicates_collapse_but_repeated_turns_stay(self) -> None:
        self.prompt("s", "p1", "continue")
        self.prompt("s", "p1", "continue")
        self.prompt("s", "p2", "continue")
        totals = sc.collect(self.root)
        self.assertEqual((2, 1), (totals["stored"], totals["duplicate"]))

    def test_a_redelivered_marker_collapses_before_its_transcript_exists(self) -> None:
        start = {
            "hook_event_name": "PreCompact",
            "session_id": "s",
            "trigger": "auto",
            "transcript_path": str(self.base / "not-yet-written.jsonl"),
        }
        self.hook("claude", start)
        self.hook("claude", start)
        totals = sc.collect(self.root)
        self.assertEqual((1, 1), (totals["stored"], totals["duplicate"]))

    def test_each_oversized_input_leaves_its_own_marker(self) -> None:
        big = b"x" * (sc.MAX_INPUT + 1)
        for _ in range(2):
            self.assertEqual(0, self.run_hook("claude", big).returncode)
        self.assertEqual(2, sc.collect(self.root)["stored"])
        markers = sc.show(self.root, "claude", "unknown")["records"]
        self.assertEqual(["oversize_input"] * 2, [m["detail"] for m in markers])

    def test_configured_hook_commands_succeed_when_the_script_is_missing(self) -> None:
        # A checkout without the script must not turn exit 2 into a blocked prompt.
        empty = self.base / "empty"
        empty.mkdir()
        git(empty, "init", "-q")
        claude = json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]
        codex = json.loads((ROOT / ".codex/hooks.json").read_text())["hooks"]
        commands = {
            h["command"]
            for hooks in (claude, codex)
            for entries in hooks.values()
            for entry in entries
            for h in entry["hooks"]
            if "session-capture" in h["command"]
        }
        self.assertEqual(2, len(commands))
        for command in sorted(commands):
            with self.subTest(command=command):
                result = subprocess.run(
                    ["bash", "-c", command],
                    cwd=empty,
                    input="{}",
                    capture_output=True,
                    text=True,
                    env={**ENV, "HOME": str(empty), "CLAUDE_PROJECT_DIR": str(empty)},
                    timeout=30,
                    check=False,
                )
                self.assertEqual((0, ""), (result.returncode, result.stdout))

    def test_a_partial_line_inside_the_spool_does_not_eat_the_next_event(self) -> None:
        self.prompt("s", "p1", "first")
        with open(self.dir / sc.SPOOL, "ab") as spool:
            spool.write(b'{"v": 1, "provider": "cla')
        self.stop("s", "p1")
        totals = sc.collect(self.root)
        self.assertEqual((2, 1), (totals["stored"], totals["fragment"]))
        self.assertEqual("complete", self.session("s")["completeness"])

    def test_a_key_cut_by_the_text_limit_or_missing_its_footer_is_redacted(
        self,
    ) -> None:
        header = "-----BEGIN " + "PRIVATE KEY-----"
        for text in (
            "x" * (sc.MAX_TEXT_BYTES - 20) + header + "\nMIIsecretbody" * 10,
            f"see {header}\nMIIsecretbody\n",
        ):
            with self.subTest(size=len(text)):
                record = sc.event_record(
                    "claude",
                    {
                        "hook_event_name": "UserPromptSubmit",
                        "session_id": "s",
                        "prompt": text,
                    },
                    "w",
                )
                self.assertNotIn("MIIsecret", record["text"])

    def test_selected_text_is_capped_in_utf8_bytes_after_redaction(self) -> None:
        secret = "password=hunter2-" + "z" * 12  # pragma: allowlist secret; synthetic
        record = sc.event_record(
            "claude",
            {
                "hook_event_name": "UserPromptSubmit",
                "session_id": "s",
                "prompt": secret + " " + "가" * 10000,
            },
            "w",
        )
        self.assertTrue(record["truncated"])
        self.assertLessEqual(len(record["text"].encode("utf-8")), sc.MAX_TEXT_BYTES)
        self.assertNotIn("hunter2", record["text"])

    def test_only_failed_tool_calls_keep_a_redacted_capped_error(self) -> None:
        error = "Exit code 1\npassword=hunter2-" + "z" * 12 + "\n" + "가" * 10000
        for call in ("call-1", "call-2"):
            self.hook(
                "claude",
                {
                    "hook_event_name": "PostToolUseFailure",
                    "session_id": "s",
                    "prompt_id": "p1",  # two identical failures in one turn
                    "tool_name": "Bash",
                    "tool_use_id": call,
                    "tool_input": {"command": "false"},
                    "error": error,
                },
            )
        sc.collect(self.root)
        db = sc.connect(self.dir)
        rows = db.execute(
            "SELECT text, detail FROM event WHERE kind='PostToolUseFailure'"
        ).fetchall()
        db.close()
        self.assertEqual(2, len(rows))
        for text, detail in rows:
            self.assertEqual("Bash", detail)
            self.assertNotIn("hunter2", text)
            self.assertNotIn("false", text)
            self.assertLessEqual(len(text.encode("utf-8")), sc.MAX_TEXT_BYTES)
        settings = json.loads((ROOT / ".claude/settings.json").read_text())
        commands = [
            hook["command"]
            for entry in settings["hooks"]["PostToolUseFailure"]
            for hook in entry["hooks"]
        ]
        self.assertTrue(any("session-capture.py" in c for c in commands))
        # Successful tool output is never captured.
        self.assertFalse(
            any(
                "session-capture.py" in hook["command"]
                for entry in settings["hooks"].get("PostToolUse", [])
                for hook in entry["hooks"]
            )
        )

    def test_retention_expires_bodies_then_metadata_and_bounds_the_body_store(
        self,
    ) -> None:
        for turn in ("old", "aged", "new"):
            self.prompt("s", turn, f"keep {turn} text")
        sc.collect(self.root)
        db = sc.connect(self.dir)
        ids = dict(db.execute("SELECT turn, event_id FROM event").fetchall())
        moment = sc.datetime.now(sc.UTC)
        for turn, days in (("old", 91), ("aged", 31)):
            db.execute(
                "UPDATE event SET observed_at=? WHERE turn=?",
                ((moment - sc.timedelta(days=days)).isoformat(), turn),
            )
        db.close()
        sc.collect(self.root)
        db = sc.connect(self.dir)
        rows = {
            turn: (text, detail)
            for turn, text, detail in db.execute(
                "SELECT turn, text, detail FROM event"
            ).fetchall()
        }
        db.close()
        self.assertNotIn("old", rows)
        self.assertIsNone(rows["aged"][0])
        self.assertEqual(
            "content_expired", json.loads(rows["aged"][1])["content_state"]
        )
        self.assertEqual("keep new text", rows["new"][0])
        # An expired body is not a capture gap.
        self.stop("s", "aged")
        self.stop("s", "new")
        self.assertEqual([], self.session("s")["gaps"])
        db = sc.connect(self.dir)
        db.execute(
            "UPDATE event SET observed_at=? WHERE kind='Stop' AND turn='aged'",
            ((moment - sc.timedelta(days=31) + sc.timedelta(seconds=1)).isoformat(),),
        )
        db.close()
        sc.collect(self.root)
        self.assertEqual([], self.session("s")["gaps"])
        self.assertFalse(sc.status(self.root)["capture_degraded"])
        snapshot = sc.source_snapshot(self.root, ids["aged"])
        self.assertEqual("content_expired", snapshot["source_status"])
        self.prompt("s", "newer", "keep newer text")
        with unittest.mock.patch.object(sc, "BODY_QUOTA", len("keep newer text")):
            sc.collect(self.root)
        db = sc.connect(self.dir)
        bodies = dict(db.execute("SELECT turn, text FROM event").fetchall())
        db.close()
        self.assertIsNone(bodies["new"])
        self.assertEqual("keep newer text", bodies["newer"])

    def test_degraded_markers_raise_the_workspace_flag(self) -> None:
        self.assertEqual(
            0, self.run_hook("claude", b"x" * (sc.MAX_INPUT + 1)).returncode
        )
        sc.collect(self.root)
        self.assertTrue(sc.status(self.root)["capture_degraded"])

    def test_a_stop_without_its_answer_is_a_gap(self) -> None:
        self.prompt("s", "p1", "a")
        self.hook(
            "codex",
            {"hook_event_name": "Stop", "session_id": "x", "turn_id": "t"},
        )
        self.hook(
            "claude", {"hook_event_name": "Stop", "session_id": "s", "prompt_id": "p1"}
        )
        state = self.session("s")
        self.assertEqual(
            ("partial", ["stop_without_answer"]), (state["completeness"], state["gaps"])
        )

    def test_a_malformed_line_is_a_fragment_and_collection_continues(self) -> None:
        self.prompt("s", "p1", "a")
        line = json.loads((self.dir / sc.SPOOL).read_text(encoding="utf-8"))
        bad = [
            dict(line, event_id="b1", agent_id={"nested": 1}),
            {k: v for k, v in dict(line, event_id="b2").items() if k != "event"},
            dict(line, event_id="b3", event=None),
        ]
        with open(self.dir / sc.SPOOL, "a", encoding="utf-8") as spool:
            for record in bad:
                spool.write(json.dumps(record) + "\n")
        totals = sc.collect(self.root)
        self.assertEqual((1, 3), (totals["stored"], totals["fragment"]))
        self.assertEqual([], list(self.dir.glob("spool-*.jsonl")))

    def test_a_second_collector_reports_busy_instead_of_racing(self) -> None:
        self.prompt("s", "p1", "a")
        with sc.exclusive(self.dir, sc.COLLECT_LOCK, wait=0):
            self.assertEqual({"busy": True}, sc.collect(self.root))
        self.assertEqual(1, sc.collect(self.root)["stored"])

    def test_a_held_spool_lock_degrades_the_hook_instead_of_hanging(self) -> None:
        self.prompt("s", "p1", "a")
        with (
            sc.exclusive(self.dir, sc.LOCK, wait=0),
            self.assertRaises(sc.CaptureError) as raised,
        ):
            self.prompt("s", "p2", "b")
        self.assertEqual("CAPTURE_BUSY", raised.exception.code)

    def test_permissions_are_tightened_and_batch_symlinks_refused(self) -> None:
        self.dir.mkdir(mode=0o755)
        self.dir.chmod(0o755)
        self.prompt("s", "p1", "a")
        self.assertEqual(0o700, self.dir.stat().st_mode & 0o777)
        outside = self.base / "outside.jsonl"
        outside.write_text("{}\n", encoding="utf-8")
        (self.dir / "spool-00000000000000000000.jsonl").symlink_to(outside)
        sc.collect(self.root)
        self.assertTrue(outside.exists())
        self.assertIn("unsafe_batch", sc.status(self.root)["fragments"])

    def test_a_line_sqlite_cannot_bind_is_a_fragment(self) -> None:
        self.prompt("s", "p1", "a")
        line = json.loads((self.dir / sc.SPOOL).read_text(encoding="utf-8"))
        with open(self.dir / sc.SPOOL, "a", encoding="utf-8") as spool:
            spool.write(json.dumps(dict(line, event_id="big", redactions=2**70)) + "\n")
            spool.write(json.dumps(dict(line, event_id="sur", text="\ud800")) + "\n")
        totals = sc.collect(self.root)
        self.assertEqual((1, 2), (totals["stored"], totals["fragment"]))
        self.assertEqual([], list(self.dir.glob("spool-*.jsonl")))

    def test_a_transient_read_error_keeps_the_batch_for_later(self) -> None:
        self.prompt("s", "p1", "a")
        real = sc._open_file

        def failing(directory, name, flags):
            if name.startswith("spool-"):
                raise OSError(5, "EIO")
            return real(directory, name, flags)

        with (
            unittest.mock.patch.object(sc, "_open_file", failing),
            self.assertRaises(OSError),
        ):
            sc._collect(self.dir, str(self.root / ".git"))
        self.assertEqual([], list(self.dir.glob("unsafe-*")))
        self.assertEqual(1, sc.collect(self.root)["stored"])

    def test_the_detail_is_redacted_before_it_is_cut(self) -> None:
        token = "ghp_" + "b" * 40
        record = sc.event_record(
            "codex",
            {
                "hook_event_name": "SessionEnd",
                "session_id": "s",
                "reason": "x" * 50 + " " + token,
            },
            "w",
        )
        self.assertNotIn("ghp_bbbb", record["detail"])

    def test_a_partial_line_is_a_fragment_and_degrades_capture(self) -> None:
        self.prompt("s", "p1", "first")
        self.stop("s", "p1")
        with open(self.dir / sc.SPOOL, "ab") as spool:
            spool.write(b'{"v": 1, "provider": "cla')
        totals = sc.collect(self.root)
        self.assertEqual((2, 1), (totals["stored"], totals["fragment"]))
        state = sc.status(self.root)
        self.assertEqual({"partial_line": 1}, state["fragments"])
        self.assertTrue(state["capture_degraded"])

    def test_an_interrupted_collection_is_replayed_once(self) -> None:
        self.prompt("s", "p1", "first")
        self.stop("s", "p1")
        # The run stops after its commit but before removing the batch.
        with (
            unittest.mock.patch.object(Path, "unlink", side_effect=OSError("kill")),
            self.assertRaises(OSError),
        ):
            sc.collect(self.root)
        self.assertEqual(1, len(list(self.dir.glob("spool-*.jsonl"))))
        totals = sc.collect(self.root)
        self.assertEqual(
            (0, 2, 1), (totals["stored"], totals["duplicate"], totals["batches"])
        )
        self.assertEqual([], list(self.dir.glob("spool-*.jsonl")))
        self.assertEqual(2, self.session("s")["events"])

    def test_completeness_comes_from_paired_turns_not_the_end_hook(self) -> None:
        self.prompt("ok", "p1", "a")
        self.stop("ok", "p1")
        self.assertEqual("complete", self.session("ok")["completeness"])
        self.prompt("lost", "p1", "a")
        self.prompt("lost", "p2", "b")
        self.stop("lost", "p2")
        lost = self.session("lost")
        self.assertEqual(
            ("partial", ["turn_without_stop"]), (lost["completeness"], lost["gaps"])
        )
        self.prompt("open", "p1", "a")
        running = self.session("open")
        self.assertEqual(
            ("partial", True, []),
            (running["completeness"], running["in_progress"], running["gaps"]),
        )
        end = {"hook_event_name": "SessionEnd", "session_id": "open", "reason": "exit"}
        self.hook("claude", end)
        ended = self.session("open")
        self.assertEqual(
            ("partial", False), (ended["completeness"], ended["in_progress"])
        )
        self.hook("claude", {"hook_event_name": "SessionEnd", "session_id": "bare"})
        self.assertEqual("unavailable", self.session("bare")["completeness"])
        self.stop("orphan", "p9")
        self.assertEqual(["stop_without_prompt"], self.session("orphan")["gaps"])

    def test_codex_turns_pair_by_turn_id(self) -> None:
        self.prompt("c", "t1", "a", provider="codex")
        self.prompt("c", "t2", "b", provider="codex")
        self.stop("c", "t1", provider="codex")
        self.stop("c", "t2", provider="codex")
        self.assertEqual("complete", self.session("c", "codex")["completeness"])

    def test_a_full_spool_leaves_a_degraded_marker(self) -> None:
        with (
            unittest.mock.patch.object(sc, "SPOOL_LIMIT", 10),
            self.assertRaises(sc.CaptureError) as raised,
        ):
            self.prompt("s", "p1", "too large for the spool")
        self.assertEqual("CAPTURE_SPOOL_FULL", raised.exception.code)
        state = self.session("s")
        self.assertIn("capture_degraded:spool_full", state["gaps"])
        self.assertEqual("unavailable", state["completeness"])

    def test_withdrawal_deletes_text_and_refuses_later_events(self) -> None:
        self.prompt("s", "p1", "private plan")
        dry = sc.withdraw(self.root, "claude", "s", apply=False)
        self.assertEqual((1, False), (dry["texts"], dry["applied"]))
        sc.withdraw(self.root, "claude", "s", apply=True)
        self.assertIsNone(sc.show(self.root, "claude", "s")["records"][0]["text"])
        self.prompt("s", "p2", "after withdrawal")
        self.assertEqual(1, sc.collect(self.root)["refused"])
        self.assertEqual("withdrawn", self.session("s")["completeness"])
        self.assertNotIn(b"private plan", (self.dir / sc.DB_NAME).read_bytes())
        # Withdrawn text is not a capture gap.
        self.prompt("w", "p1", "a")
        self.stop("w", "p1")
        sc.withdraw(self.root, "claude", "w", apply=True)
        self.assertEqual([], self.session("w")["gaps"])
        self.assertFalse(sc.status(self.root)["capture_degraded"])

    def test_a_line_from_another_workspace_is_refused(self) -> None:
        self.prompt("s", "p1", "a")
        line = (self.dir / sc.SPOOL).read_text(encoding="utf-8")
        record = dict(json.loads(line), workspace="/elsewhere/.git", event_id="x" * 64)
        with open(self.dir / sc.SPOOL, "a", encoding="utf-8") as spool:
            spool.write(json.dumps(record) + "\n")
        totals = sc.collect(self.root)
        self.assertEqual((1, 1), (totals["stored"], totals["refused"]))

    def test_transcripts_are_checked_by_stat_only(self) -> None:
        transcript = self.base / "t.jsonl"
        transcript.write_text("x\n", encoding="utf-8")
        transcript.chmod(0)
        payload = {
            "hook_event_name": "UserPromptSubmit",
            "session_id": "s",
            "prompt_id": "p1",
            "prompt": "a",
            "transcript_path": str(transcript),
        }
        self.hook("claude", payload)
        # An unreadable transcript still reports: only its metadata is used.
        self.assertEqual("present", self.session("s")["transcript"])
        transcript.chmod(0o600)
        transcript.write_text("x\ny\n", encoding="utf-8")
        self.assertEqual("grew", self.session("s")["transcript"])
        transcript.write_text("", encoding="utf-8")
        self.assertEqual("shrunk", self.session("s")["transcript"])
        # Hold the old inode with a hard link so the new file cannot reuse it
        # while other processes create and remove files.
        os.link(transcript, self.base / "old-transcript")
        transcript.unlink()
        transcript.write_text("new\n", encoding="utf-8")
        self.assertEqual("replaced", self.session("s")["transcript"])
        transcript.unlink()
        self.assertEqual("missing", self.session("s")["transcript"])
        stop = {"hook_event_name": "Stop", "session_id": "n", "transcript_path": None}
        self.hook("codex", stop)
        self.assertEqual("none", self.session("n", "codex")["transcript"])

    def test_a_linked_worktree_shares_the_archive(self) -> None:
        linked = self.base / "linked"
        git(self.root, "worktree", "add", "-q", str(linked))
        payload = {
            "hook_event_name": "UserPromptSubmit",
            "session_id": "w",
            "prompt": "a",
        }
        sc.hook("codex", json.dumps(payload).encode(), linked)
        self.assertFalse((linked / sc.CAPTURE_DIR).exists())
        self.assertEqual(1, sc.collect(self.root)["stored"])

    def test_concurrent_hooks_write_whole_lines(self) -> None:
        def submit(index: int):
            return self.run_hook(
                "claude",
                {
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "c",
                    "prompt_id": f"p{index}",
                    "prompt": "x" * 2000,
                },
            )

        with ThreadPoolExecutor(8) as pool:
            results = list(pool.map(submit, range(16)))
        self.assertTrue(all(r.returncode == 0 and not r.stderr for r in results))
        totals = sc.collect(self.root)
        self.assertEqual((16, 0), (totals["stored"], totals["fragment"]))

    def test_the_archive_uses_the_contract_root_and_reports_a_legacy_one(self) -> None:
        contract = json.loads(
            (ROOT / ".agents/governance/shared-memory-contract.json").read_text()
        )
        self.assertEqual(contract["canonical_root"], sc.CAPTURE_DIR)
        self.prompt("s", "p1", "a")
        self.assertFalse(sc.status(self.root)["legacy_archive"])
        (self.root / ".workspace-capture").mkdir()
        self.assertTrue(sc.status(self.root)["legacy_archive"])

    def test_archive_files_are_private_and_refuse_symlinks(self) -> None:
        self.prompt("s", "p1", "a")
        sc.collect(self.root)
        self.assertEqual(0o700, self.dir.stat().st_mode & 0o777)
        for name in (sc.DB_NAME, sc.LOCK):
            self.assertEqual(0o600, (self.dir / name).stat().st_mode & 0o777, name)
        (self.dir / sc.SPOOL).symlink_to(self.base / "elsewhere.jsonl")
        with self.assertRaises(OSError):
            self.prompt("s", "p2", "b")
        self.assertFalse((self.base / "elsewhere.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
