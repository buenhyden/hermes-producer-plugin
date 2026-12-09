"""Synthetic native intake checks; these do not prove native UI delivery."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.lib import request_brief

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/harness/native-request-brief.py"
PRIVATE = Path("_workspace/repo-support/dispatch/native-brief")
SOURCE_TREES = ()


def payload(**changes) -> dict:
    return {
        "hook_event_name": "UserPromptSubmit",
        "session_id": "synthetic-session",
        "turn_id": "turn-one",
        "prompt": "Synthetic private request body that must not be retained.",
        **changes,
    }


class NativeRequestTests(unittest.TestCase):
    def request(self, event=..., **changes) -> dict:
        return request_brief.native_request(
            payload() if event is ... else event,
            provider="codex",
            workspace_id="/synthetic/workspace",
            **changes,
        )

    def test_native_identity_preserves_the_existing_four_field_contract(self):
        event = payload()
        request = self.request(event)
        self.assertEqual(
            {"request_ref", "request_revision", "request_digest", "state"},
            set(request),
        )
        self.assertEqual(
            hashlib.sha256(event["prompt"].encode()).hexdigest(),
            request["request_digest"],
        )
        self.assertEqual("1", request["request_revision"])
        self.assertEqual("active", request["state"])
        self.assertNotIn(event["prompt"], json.dumps(request))
        self.assertEqual(request, self.request(event))

    def test_same_text_new_turn_and_other_bindings_get_distinct_identity(self):
        event = payload()
        original = self.request(event)
        variants = [
            self.request(payload(turn_id="turn-two")),
            self.request(payload(session_id="another-session")),
            request_brief.native_request(
                event, provider="claude", workspace_id="/synthetic/workspace"
            ),
            request_brief.native_request(
                event, provider="codex", workspace_id="/synthetic/other"
            ),
        ]
        for request in variants:
            self.assertNotEqual(original["request_ref"], request["request_ref"])
            self.assertEqual(original["request_digest"], request["request_digest"])

    def test_prompt_and_event_keys_work_and_missing_key_uses_fresh_delivery(self):
        no_turn = payload()
        del no_turn["turn_id"]
        for key in ("prompt_id", "event_id"):
            event = {**no_turn, key: "native-key"}
            self.assertEqual(self.request(event), self.request(event))
        self.assertNotEqual(
            self.request(no_turn)["request_ref"], self.request(no_turn)["request_ref"]
        )
        self.assertEqual(
            self.request(no_turn, delivery_nonce="delivery-one"),
            self.request(no_turn, delivery_nonce="delivery-one"),
        )

    def test_invalid_native_boundary_values_are_rejected(self):
        invalid = [
            None,
            [],
            {},
            payload(hook_event_name="Stop"),
            payload(session_id=""),
            payload(session_id=3),
            payload(prompt=None),
            payload(turn_id={}),
        ]
        for event in invalid:
            with self.subTest(event=event), self.assertRaises(ValueError):
                self.request(event)
        with self.assertRaises(ValueError):
            request_brief.native_request(
                payload(), provider="unknown", workspace_id="/synthetic"
            )


class NativeIntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "workspace"
        self.root.mkdir()
        self.env = {
            **os.environ,
            "HOME": str(self.base),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
        }
        subprocess.run(
            ["git", "init", "-q", str(self.root)],
            env=self.env,
            check=True,
            capture_output=True,
        )

    def run_hook(self, event=None, *, provider="codex"):
        event = payload() if event is None else event
        data = event if isinstance(event, bytes) else json.dumps(event).encode()
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "hook", "--provider", provider],
            input=data,
            cwd=self.root,
            env=self.env,
            capture_output=True,
            check=False,
            timeout=15,
        )

    def context(self, result):
        self.assertEqual(0, result.returncode, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(
            "UserPromptSubmit", output["hookSpecificOutput"]["hookEventName"]
        )
        context = output["hookSpecificOutput"]["additionalContext"]
        self.assertIn(".agents/prompts/agent-handoff.md", context)
        return context

    def current(self):
        files = list((self.root / PRIVATE).rglob("current-request.json"))
        self.assertEqual(1, len(files))
        return files[0]

    def assert_fallback(self, result):
        context = self.context(result)
        self.assertIn("explicit", context.lower())
        self.assertNotIn("current-request.json", context)
        self.assertNotIn("request_digest", context)
        self.assertNotIn(payload()["prompt"].encode(), result.stdout + result.stderr)

    def test_both_providers_emit_discovery_and_retain_only_private_identity(self):
        """Check delivered instructions; native display requires its own observation."""
        for provider in ("codex", "claude"):
            with self.subTest(provider=provider):
                result = self.run_hook(provider=provider)
                context = self.context(result)
                self.assertIn("discovered", context.lower())
                request = request_brief.native_request(
                    payload(), provider=provider, workspace_id=str(self.root.resolve())
                )
                self.assertIn(f"request_ref: {request['request_ref']}", context)
                message = (
                    "assistant text message"
                    if provider == "codex"
                    else "user-visible message (use SendUserMessage in CLI --brief mode; otherwise assistant text)"
                )
                self.assertIn(
                    f"current request_ref in a separate {message} before calling "
                    "the first write or edit tool",
                    context,
                )
                self.assertIn(
                    "Internal reasoning and tool arguments are not a user-visible briefing",
                    context,
                )
                self.assertNotIn(
                    payload()["prompt"].encode(), result.stdout + result.stderr
                )
        files = list((self.root / PRIVATE).rglob("current-request.json"))
        self.assertEqual(2, len(files))
        for file in files:
            request = json.loads(file.read_text())
            self.assertEqual(
                {"request_ref", "request_revision", "request_digest", "state"},
                set(request),
            )
            self.assertEqual(0o600, file.stat().st_mode & 0o777)
            self.assertEqual(0o700, file.parent.stat().st_mode & 0o777)
            self.assertIn("active", request.values())
        for file in (self.root / PRIVATE).rglob("*"):
            if file.is_file():
                self.assertNotIn(payload()["prompt"].encode(), file.read_bytes())

    def test_redelivery_new_turn_and_identity_conflict(self):
        self.context(self.run_hook())
        current = self.current()
        original = current.read_bytes()
        self.context(self.run_hook())
        self.assertEqual(original, current.read_bytes())
        self.context(self.run_hook(payload(turn_id="turn-two")))
        revised = current.read_bytes()
        before, after = json.loads(original), json.loads(revised)
        self.assertNotEqual(before["request_ref"], after["request_ref"])
        self.assertEqual(before["request_digest"], after["request_digest"])
        self.assert_fallback(
            self.run_hook(payload(turn_id="turn-two", prompt="conflicting body"))
        )
        self.assertEqual(revised, current.read_bytes())

    def test_missing_turn_never_deduplicates_by_text_or_transcript_stat(self):
        event = payload()
        del event["turn_id"]
        transcript = self.base / "unchanged-transcript"
        transcript.write_text("synthetic stat-only input")
        event["transcript_path"] = str(transcript)
        self.context(self.run_hook(event))
        current = self.current()
        before = json.loads(current.read_text())
        self.context(self.run_hook(event))
        self.assertNotEqual(
            before["request_ref"], json.loads(current.read_text())["request_ref"]
        )

    def test_redelivery_preserves_withdrawal_and_new_turn_is_independent(self):
        self.context(self.run_hook())
        current = self.current()
        original = json.loads(current.read_text())
        current.write_text(json.dumps({**original, "state": "withdrawn"}))
        self.context(self.run_hook())
        self.assertEqual("withdrawn", json.loads(current.read_text())["state"])
        self.context(self.run_hook(payload(turn_id="new-authorized-turn")))
        self.assertEqual("active", json.loads(current.read_text())["state"])

    def test_malformed_inputs_offer_current_explicit_intake_without_state(self):
        for data in (
            b"{",
            b"[]",
            (
                json.dumps(payload())[:-1] + ', "session_id": "another-session"}'
            ).encode(),
            json.dumps(payload(prompt=None)).encode(),
            b"x" * ((1 << 20) + 1),
        ):
            with self.subTest(data=data):
                self.assert_fallback(self.run_hook(data))
        self.assertFalse(list((self.root / PRIVATE).rglob("current-request.json")))

    def test_reported_subdirectory_is_allowed_but_outside_and_symlink_escape_are_not(
        self,
    ):
        inside = self.root / "inside"
        inside.mkdir()
        self.context(self.run_hook(payload(cwd=str(inside))))
        current = self.current()
        before = current.read_bytes()
        outside = self.base / "outside"
        outside.mkdir()
        escape = self.root / "escape"
        escape.symlink_to(outside, target_is_directory=True)
        for directory in (outside, escape):
            with self.subTest(directory=directory):
                self.assert_fallback(
                    self.run_hook(payload(turn_id="turn-two", cwd=str(directory)))
                )
                self.assertEqual(before, current.read_bytes())

    def test_unreadable_or_malformed_existing_state_is_not_silently_replaced(self):
        self.context(self.run_hook())
        current = self.current()
        current.write_text('{"malformed":')
        before = current.read_bytes()
        self.assert_fallback(self.run_hook(payload(turn_id="turn-two")))
        self.assertEqual(before, current.read_bytes())
        current.write_text(json.dumps({"untrusted": "synthetic"}))
        current.chmod(0o644)
        self.assert_fallback(self.run_hook(payload(turn_id="turn-two")))
        self.assertEqual({"untrusted": "synthetic"}, json.loads(current.read_text()))

    def test_symlink_directory_cannot_write_outside_the_workspace(self):
        parent = self.root / PRIVATE.parent
        parent.mkdir(parents=True)
        outside = self.base / "outside"
        outside.mkdir()
        (self.root / PRIVATE).symlink_to(outside, target_is_directory=True)
        self.assert_fallback(self.run_hook())
        self.assertEqual([], list(outside.iterdir()))

    def test_symlink_current_request_is_neither_followed_nor_replaced(self):
        self.context(self.run_hook())
        current = self.current()
        victim = self.base / "retained.json"
        victim.write_text("retained synthetic bytes")
        current.unlink()
        current.symlink_to(victim)
        self.assert_fallback(self.run_hook(payload(turn_id="turn-two")))
        self.assertTrue(current.is_symlink())
        self.assertEqual("retained synthetic bytes", victim.read_text())

    def test_fifo_and_hardlinked_current_state_are_rejected_without_reading(self):
        self.context(self.run_hook())
        current = self.current()
        current.unlink()
        os.mkfifo(current, mode=0o600)
        self.assert_fallback(self.run_hook(payload(turn_id="turn-two")))
        current.unlink()
        victim = self.base / "retained.json"
        victim.write_text("retained synthetic bytes")
        victim.chmod(0o600)
        os.link(victim, current)
        self.assert_fallback(self.run_hook(payload(turn_id="turn-two")))
        self.assertEqual("retained synthetic bytes", victim.read_text())

    def test_failed_atomic_replace_preserves_current_record_and_removes_temporary(self):
        self.assertTrue(SCRIPT.is_file(), "native intake adapter is required")
        spec = importlib.util.spec_from_file_location(
            "native_brief_atomic_test", SCRIPT
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.hook("codex", json.dumps(payload()).encode(), self.root)
        current = self.current()
        before = current.read_bytes()
        names = {file.name for file in current.parent.iterdir()}
        with (
            patch.object(
                module.os,
                "replace",
                side_effect=OSError("synthetic replacement failure"),
            ),
            self.assertRaises(OSError),
        ):
            module.hook(
                "codex", json.dumps(payload(turn_id="turn-two")).encode(), self.root
            )
        self.assertEqual(before, current.read_bytes())
        self.assertEqual(names, {file.name for file in current.parent.iterdir()})
