"""Contract tests for A10-FORECAST-OBSERVABILITY (SPEC-0057)."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))

import provider_observability as po


class ProviderObservabilityTests(unittest.TestCase):
    def test_cold_start_post_p17_zero_samples(self) -> None:
        fc = po.compute_duration_quantiles(
            [],
            provider="antigravity",
            provider_surface="ide",
            current_generation=2,
            now_iso="2026-12-14T00:00:00Z",
            cold_start_priors=(60.0, 120.0, 240.0),
        )
        self.assertTrue(fc.cold_start)
        self.assertTrue(fc.low_sample)
        self.assertEqual(fc.sample_count, 0)
        self.assertEqual(fc.method, "cold_start_uncalibrated_prior")
        self.assertLessEqual(fc.p30_seconds or 0.0, fc.p50_seconds or 0.0)
        self.assertLessEqual(fc.p50_seconds or 0.0, fc.p80_seconds or 0.0)

    def test_quantiles_filter_generation_expiry_cancelled_and_dedup_task(self) -> None:
        samples = [
            # Valid completed tasks in gen 2
            po.RunSample("T1", "antigravity", "ide", 2, "completed", 30, 60),
            # Resumed turn for T1 -> combined into T1 (60 + 40 = 100), not separate sample
            po.RunSample("T1", "antigravity", "ide", 2, "completed", 20, 40),
            po.RunSample("T2", "antigravity", "ide", 2, "completed", 80, 120),
            po.RunSample("T3", "antigravity", "ide", 2, "completed", 100, 180),
            po.RunSample("T4", "antigravity", "ide", 2, "completed", 150, 240),
            po.RunSample("T5", "antigravity", "ide", 2, "completed", 200, 300),
            # Cancelled -> tracked separately, never inserted as 0 duration
            po.RunSample("T6", "antigravity", "ide", 2, "cancelled", 10, 15),
            # Old generation -> ignored
            po.RunSample("T7", "antigravity", "ide", 1, "completed", 5, 5),
            # Expired source -> ignored
            po.RunSample(
                "T8",
                "antigravity",
                "ide",
                2,
                "completed",
                5,
                5,
                source_expires_at="2026-12-01T00:00:00Z",
            ),
            # Different surface -> ignored
            po.RunSample("T9", "antigravity", "cli", 2, "completed", 5, 5),
        ]
        fc = po.compute_duration_quantiles(
            samples,
            provider="antigravity",
            provider_surface="ide",
            current_generation=2,
            now_iso="2026-12-14T00:00:00Z",
        )
        self.assertFalse(fc.cold_start)
        self.assertFalse(fc.low_sample)
        self.assertEqual(fc.sample_count, 5)
        self.assertEqual(fc.failed_or_cancelled_count, 1)
        self.assertIsNotNone(fc.p30_seconds)
        self.assertIsNotNone(fc.p50_seconds)
        self.assertIsNotNone(fc.p80_seconds)
        self.assertLessEqual(fc.p30_seconds, fc.p50_seconds)
        self.assertLessEqual(fc.p50_seconds, fc.p80_seconds)

    def test_rejects_legacy_gemini_retagging(self) -> None:
        with self.assertRaises(ValueError):
            po.compute_duration_quantiles(
                [],
                provider="gemini-cli",
                provider_surface="cli",
                current_generation=1,
                now_iso="2026-12-14T00:00:00Z",
            )

    def test_operational_log_blocks_raw_payload_and_keeps_unknown_cost(self) -> None:
        entry = po.build_operational_log_entry(
            {
                "workspace_id": "hermes-producer-plugin",
                "generation": 1,
                "task_id": "SPEC-0057-TSK-0001",
                "provider": "antigravity",
                "provider_surface": "ide",
                "elapsed_ms": 420,
                "result": "pass",
            }
        )
        self.assertEqual(entry["cost_usd"], "UNKNOWN")
        self.assertEqual(entry["exit_code"], "UNKNOWN")

        with self.assertRaises(ValueError):
            po.build_operational_log_entry(
                {
                    "generation": 1,
                    "provider": "antigravity",
                    "prompt": "raw user text must not be copied",
                }
            )

    def test_cli_self_check(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/lib/provider_observability.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
