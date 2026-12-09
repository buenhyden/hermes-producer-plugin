"""Cancellation and claim races must preserve the current loop decision."""

from __future__ import annotations

import subprocess
import threading
import unittest
from unittest import mock

from tests.template_contract.runtime.test_correction_loop import LoopStateTestCase, loop


class LoopClaimTests(LoopStateTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.enterContext(
            mock.patch.object(
                loop, "candidate_digest", return_value="stable", create=True
            )
        )

    def _in_flight(self):
        started = threading.Event()
        release = threading.Event()
        self.addCleanup(release.set)
        outcomes: list[int] = []

        def run(*args, **kwargs):
            started.set()
            if not release.wait(5):
                raise AssertionError("synthetic check was not released")
            return subprocess.CompletedProcess(
                args=args, returncode=0, stdout="ok", stderr=""
            )

        def observe():
            outcomes.append(self.observe("synthetic-check", candidate="candidate-1"))

        patch = mock.patch.object(loop.subprocess, "run", side_effect=run)
        patch.start()
        self.addCleanup(patch.stop)
        worker = threading.Thread(target=observe, daemon=True)
        worker.start()
        self.assertTrue(started.wait(5))
        return worker, release, outcomes

    def test_cancel_during_check_wins_over_late_success(self) -> None:
        worker, release, outcomes = self._in_flight()
        try:
            self.assertEqual(
                loop.EXIT_STOPPED,
                loop.main(
                    [
                        "cancel",
                        "--task",
                        "SPEC-0087-TSK-0004",
                        "--candidate",
                        "candidate-1",
                        "--reason",
                        "operator stopped",
                    ]
                ),
            )
        finally:
            release.set()
            worker.join(5)
        self.assertFalse(worker.is_alive())
        self.assertEqual([loop.EXIT_STOPPED], outcomes)
        self.assertEqual("cancelled", self.state()["stopped"]["reason"])
        self.assertEqual([], self.state()["iterations"])

    def test_cancel_keeps_prior_failed_iteration(self) -> None:
        failure = subprocess.CompletedProcess(
            args="synthetic-check",
            returncode=1,
            stdout="[CHECK] fixture: failed\n",
            stderr="",
        )
        with mock.patch.object(loop.subprocess, "run", return_value=failure):
            self.assertEqual(
                loop.EXIT_CONTINUE,
                self.observe("synthetic-check", candidate="candidate-1"),
            )
        self.assertEqual(1, len(self.state()["iterations"]))
        self.assertEqual(
            loop.EXIT_STOPPED,
            loop.main(
                [
                    "cancel",
                    "--task",
                    "SPEC-0087-TSK-0004",
                    "--candidate",
                    "candidate-1",
                    "--reason",
                    "operator stopped",
                ]
            ),
        )
        self.assertEqual("cancelled", self.state()["stopped"]["reason"])
        self.assertEqual(
            "CHECK@fixture", self.state()["iterations"][0]["failure_identity"]
        )

    def test_reset_during_check_drops_stale_success(self) -> None:
        worker, release, outcomes = self._in_flight()
        try:
            self.assertEqual(
                loop.EXIT_CONTINUE,
                loop.main(
                    [
                        "reset",
                        "--task",
                        "SPEC-0087-TSK-0004",
                        "--candidate",
                        "candidate-1",
                        "--reason",
                        "new hypothesis",
                    ]
                ),
            )
        finally:
            release.set()
            worker.join(5)
        self.assertFalse(worker.is_alive())
        self.assertEqual([loop.EXIT_STOPPED], outcomes)
        self.assertIsNone(self.state()["stopped"])
        self.assertEqual([], self.state()["iterations"])
        self.assertEqual(1, len(self.state()["resets"]))

    def test_two_observers_claim_one_check_execution(self) -> None:
        worker, release, outcomes = self._in_flight()
        try:
            second = self.observe("synthetic-check", candidate="candidate-1")
            self.assertEqual(loop.EXIT_STOPPED, second)
        finally:
            release.set()
            worker.join(5)
        self.assertFalse(worker.is_alive())
        self.assertEqual([loop.EXIT_RESOLVED], outcomes)
        self.assertEqual("resolved", self.state()["stopped"]["reason"])

    def test_task_and_candidate_mismatch_cannot_cancel_claim(self) -> None:
        worker, release, outcomes = self._in_flight()
        try:
            for task, candidate in (
                ("SPEC-0087-TSK-9999", "candidate-1"),
                ("SPEC-0087-TSK-0004", "candidate-other"),
            ):
                result = loop.main(
                    [
                        "cancel",
                        "--task",
                        task,
                        "--candidate",
                        candidate,
                        "--reason",
                        "wrong owner",
                    ]
                )
                self.assertEqual(loop.EXIT_USAGE, result)
                self.assertIsNone(self.state()["stopped"])
        finally:
            release.set()
            worker.join(5)
        self.assertEqual([loop.EXIT_RESOLVED], outcomes)

    def test_guard_edit_during_explicit_candidate_check_stops_success(self) -> None:
        guard = ["unchanged"]

        def finish_after_guard_change(*args, **kwargs):
            guard[0] = "changed"
            return subprocess.CompletedProcess(
                args=args, returncode=0, stdout="ok", stderr=""
            )

        with (
            mock.patch.object(loop, "guard_digest", side_effect=lambda _: guard[0]),
            mock.patch.object(
                loop.subprocess, "run", side_effect=finish_after_guard_change
            ),
        ):
            outcome = self.observe(
                "synthetic-check", candidate="candidate-1", guard="scripts/validation"
            )
        self.assertEqual(loop.EXIT_STOPPED, outcome)
        self.assertEqual("guarded-path-changed", self.state()["stopped"]["reason"])

    def test_oversized_uncoded_failure_keeps_state_operable(self) -> None:
        failure = subprocess.CompletedProcess(
            args="synthetic-check",
            returncode=1,
            stdout="E" * (1024 * 1024 + 256),
            stderr="",
        )
        with mock.patch.object(loop.subprocess, "run", return_value=failure):
            self.assertIn(
                self.observe("synthetic-check", candidate="candidate-1"),
                {loop.EXIT_CONTINUE, loop.EXIT_STOPPED},
            )
        state = self.state()
        self.assertLessEqual(
            (self.tmp / "state/default.json").stat().st_size, 1024 * 1024
        )
        if state["iterations"]:
            identity = state["iterations"][-1]["failure_identity"]
            self.assertLessEqual(len(identity.encode("utf-8")), 1024)
        self.assertIn(
            loop.main(
                ["status", "--task", "SPEC-0087-TSK-0004", "--candidate", "candidate-1"]
            ),
            {loop.EXIT_CONTINUE, loop.EXIT_STOPPED},
        )
        self.assertEqual(
            loop.EXIT_STOPPED,
            loop.main(
                [
                    "cancel",
                    "--task",
                    "SPEC-0087-TSK-0004",
                    "--candidate",
                    "candidate-1",
                    "--reason",
                    "bounded stop",
                ]
            ),
        )

    def test_one_handoff_owner_per_generation_with_idempotent_retry(self) -> None:
        failure = subprocess.CompletedProcess(
            args="synthetic-check",
            returncode=1,
            stdout="[CHECK] fixture: failed\n",
            stderr="",
        )
        with mock.patch.object(loop.subprocess, "run", return_value=failure):
            self.assertEqual(
                loop.EXIT_CONTINUE,
                self.observe("synthetic-check", candidate="candidate-1"),
            )
        generation = self.state()["generation"]

        def claim(
            owner: str,
            *,
            task: str = "SPEC-0087-TSK-0004",
            candidate: str = "candidate-1",
        ) -> int:
            return loop.main(
                ["claim", "--task", task, "--candidate", candidate, "--owner", owner]
            )

        self.assertEqual(loop.EXIT_CONTINUE, claim("worker-a"))
        self.assertEqual("worker-a", self.state()["handoff_claim"]["owner"])
        self.assertEqual(loop.EXIT_CONTINUE, claim("worker-a"))
        self.assertEqual(loop.EXIT_STOPPED, claim("worker-b"))
        self.assertEqual(loop.EXIT_USAGE, claim("worker-a", task="SPEC-0087-TSK-9999"))
        self.assertEqual(
            loop.EXIT_USAGE, claim("worker-a", candidate="candidate-other")
        )
        self.assertEqual(
            loop.EXIT_CONTINUE,
            loop.main(
                [
                    "reset",
                    "--task",
                    "SPEC-0087-TSK-0004",
                    "--candidate",
                    "candidate-1",
                    "--reason",
                    "new generation",
                ]
            ),
        )
        self.assertGreater(self.state()["generation"], generation)
        self.assertEqual(loop.EXIT_STOPPED, claim("worker-b"))
        self.assertEqual(
            "CHECK@fixture",
            self.state()["resets"][0]["iterations"][0]["failure_identity"],
        )
        with mock.patch.object(loop.subprocess, "run", return_value=failure):
            self.assertEqual(
                loop.EXIT_CONTINUE,
                self.observe("synthetic-check", candidate="candidate-1"),
            )
        self.assertEqual(loop.EXIT_CONTINUE, claim("worker-b"))
        self.assertEqual("worker-b", self.state()["handoff_claim"]["owner"])


if __name__ == "__main__":
    unittest.main()
