"""3-provider quantile forecasting and safe operational logging (A10-FORECAST-OBSERVABILITY / SPEC-0057).

Extends observability for Codex, Claude, and Antigravity without replacing
existing `task_forecast.py` or `session-analysis.py`:
- Cumulative-probability duration quantiles (P30 <= P50 <= P80) with cold-start
  and low-sample uncertainty markers
- Generation fencing, expired-source exclusion, logical task_id deduplication,
  and separate tracking of failed/cancelled runs (never inserted as 0 duration)
- Strict operational log sanitizer rejecting raw prompts, responses, or secrets
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Literal

SOURCE_TREES = ()

ALLOWED_PROVIDERS = frozenset({"codex", "claude", "antigravity"})
FORBIDDEN_LOG_KEYS = frozenset(
    {"prompt", "response", "tool_payload", "raw_body", "api_key", "secret", "token"}
)


@dataclass(frozen=True)
class RunSample:
    task_id: str
    provider: str
    provider_surface: str
    generation: int
    status: Literal["completed", "failed", "cancelled"]
    active_seconds: float
    wall_seconds: float
    source_expires_at: str | None = None


@dataclass(frozen=True)
class QuantileForecast:
    provider: str
    provider_surface: str
    generation: int
    sample_count: int
    failed_or_cancelled_count: int
    cold_start: bool
    low_sample: bool
    p30_seconds: float | None
    p50_seconds: float | None
    p80_seconds: float | None
    method: str


def _parse_iso_utc(value: str | None) -> datetime | None:
    if not value:
        return None
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt.astimezone(timezone.utc) if dt.tzinfo else None


def _nist_quantile(sorted_values: list[float], p: float) -> float:
    """Compute linear-interpolated NIST percentile (p in [0, 1])."""
    n = len(sorted_values)
    if n == 1:
        return sorted_values[0]
    rank = p * (n + 1)
    if rank <= 1:
        return sorted_values[0]
    if rank >= n:
        return sorted_values[-1]
    lo = int(math.floor(rank)) - 1
    frac = rank - math.floor(rank)
    return sorted_values[lo] + frac * (sorted_values[lo + 1] - sorted_values[lo])


def compute_duration_quantiles(
    samples: list[RunSample],
    *,
    provider: str,
    provider_surface: str,
    current_generation: int,
    now_iso: str,
    cold_start_priors: tuple[float, float, float] | None = None,
) -> QuantileForecast:
    """Compute P30 <= P50 <= P80 completion quantiles for one provider surface."""
    if provider not in ALLOWED_PROVIDERS:
        raise ValueError(
            f"UNSUPPORTED_PROVIDER:{provider} (legacy gemini must not be re-tagged)"
        )
    now_utc = _parse_iso_utc(now_iso)
    if now_utc is None:
        raise ValueError("INVALID_NOW_ISO")

    dedup_completed: dict[str, float] = {}
    failed_or_cancelled = 0

    for sample in samples:
        if (
            sample.provider != provider
            or sample.provider_surface != provider_surface
            or sample.generation != current_generation
        ):
            continue
        if sample.source_expires_at is not None:
            exp = _parse_iso_utc(sample.source_expires_at)
            if exp is None or exp <= now_utc:
                continue
        if sample.status != "completed":
            failed_or_cancelled += 1
            continue
        if sample.wall_seconds <= 0:
            continue
        # Logical task_id deduplication: accumulate total wall time for resumed task
        dedup_completed[sample.task_id] = (
            dedup_completed.get(sample.task_id, 0.0) + sample.wall_seconds
        )

    durations = sorted(dedup_completed.values())
    count = len(durations)
    if count == 0:
        if cold_start_priors is not None:
            p30, p50, p80 = cold_start_priors
            if not (p30 <= p50 <= p80):
                raise ValueError("NON_MONOTONIC_PRIORS")
            return QuantileForecast(
                provider=provider,
                provider_surface=provider_surface,
                generation=current_generation,
                sample_count=0,
                failed_or_cancelled_count=failed_or_cancelled,
                cold_start=True,
                low_sample=True,
                p30_seconds=p30,
                p50_seconds=p50,
                p80_seconds=p80,
                method="cold_start_uncalibrated_prior",
            )
        return QuantileForecast(
            provider=provider,
            provider_surface=provider_surface,
            generation=current_generation,
            sample_count=0,
            failed_or_cancelled_count=failed_or_cancelled,
            cold_start=True,
            low_sample=True,
            p30_seconds=None,
            p50_seconds=None,
            p80_seconds=None,
            method="cold_start_no_samples",
        )

    p30 = round(_nist_quantile(durations, 0.30), 2)
    p50 = round(_nist_quantile(durations, 0.50), 2)
    p80 = round(_nist_quantile(durations, 0.80), 2)
    return QuantileForecast(
        provider=provider,
        provider_surface=provider_surface,
        generation=current_generation,
        sample_count=count,
        failed_or_cancelled_count=failed_or_cancelled,
        cold_start=False,
        low_sample=count < 5,
        p30_seconds=p30,
        p50_seconds=p50,
        p80_seconds=p80,
        method="nist_empirical_quantile",
    )


def build_operational_log_entry(fields: dict[str, Any]) -> dict[str, Any]:
    """Validate and emit a safe operational log record without raw payloads."""
    for key in fields:
        if key.lower() in FORBIDDEN_LOG_KEYS:
            raise ValueError(f"RAW_PAYLOAD_FORBIDDEN_IN_OPERATIONAL_LOG:{key}")

    provider = str(fields.get("provider", ""))
    if provider not in ALLOWED_PROVIDERS:
        raise ValueError(f"UNSUPPORTED_PROVIDER:{provider}")

    return {
        "workspace_id": str(fields.get("workspace_id", "unobserved")),
        "generation": int(fields["generation"]),
        "task_id": str(fields.get("task_id", "unobserved")),
        "provider": provider,
        "provider_surface": str(fields.get("provider_surface", "unobserved")),
        "session_id": str(fields.get("session_id", "unobserved")),
        "event_id": str(fields.get("event_id", "unobserved")),
        "span": str(fields.get("span", "unobserved")),
        "elapsed_ms": int(fields.get("elapsed_ms", 0)),
        "result": str(fields.get("result", "UNKNOWN")),
        "cost_usd": fields.get("cost_usd", "UNKNOWN"),
        "exit_code": fields.get("exit_code", "UNKNOWN"),
        "reason": str(fields.get("reason", "")),
        "source_expires_at": fields.get("source_expires_at"),
    }


if __name__ == "__main__":
    print("provider_observability: OK")
