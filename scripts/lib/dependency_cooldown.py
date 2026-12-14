"""Dependency cooldown and bot/runner boundary evaluator (A09-RUNNERS-BOTS / SPEC-0056).

Implements D08 section 3-5 deterministic rules:
- General patch/minor 7d, major >= 14d, verified security advisory 0d (immediate review,
  never auto-merge), explicit unexpired trusted allowlist 1-3d (default 2d)
- Rejects untrusted release timestamps (OCI image.created, PR created_at, future/missing)
  and digest changes reusing an old tag's release timestamp
- Rejects actor-string-only trust for bot PRs (dependabot[bot], github-actions[bot], renovate)
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal

SOURCE_TREES = ()

POLICY_REL_PATH = Path(".github/dependency-policy.json")
UNTRUSTED_TIMESTAMP_SOURCES = frozenset(
    {"oci_image_created_annotation", "pr_created_at", "pr_rebased_at", "unknown"}
)


@dataclass(frozen=True)
class TrustedEntry:
    ecosystem: str
    package: str
    allowed_update_types: tuple[str, ...]
    owner: str
    reason: str
    expires_at: str
    days: int = 2


@dataclass(frozen=True)
class CooldownDecision:
    classification: str
    required_days: int
    decision: Literal["ALLOW_REVIEW", "WAIT_COOLDOWN", "BLOCK_UNVERIFIED"]
    auto_merge_allowed: bool
    timestamp_status: str
    reason: str


@dataclass(frozen=True)
class BotTrustDecision:
    allowed: bool
    reason: str


def load_dependency_policy(repo_root: Path) -> dict[str, Any]:
    """Load `.github/dependency-policy.json`."""
    return json.loads((repo_root / POLICY_REL_PATH).read_text(encoding="utf-8"))


def _parse_iso_utc(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    return dt.astimezone(timezone.utc)


def _find_trusted_entry(
    entries: list[TrustedEntry],
    *,
    ecosystem: str,
    package: str,
    update_type: str,
    now_utc: datetime,
    allowed_days: set[int],
) -> TrustedEntry | None:
    for entry in entries:
        if entry.ecosystem != ecosystem or entry.package != package:
            continue
        if "*" in entry.package:
            continue
        if update_type not in entry.allowed_update_types:
            continue
        if entry.days not in allowed_days:
            continue
        if not entry.owner or not entry.reason:
            continue
        exp = _parse_iso_utc(entry.expires_at)
        if exp is None or exp <= now_utc:
            continue
        return entry
    return None


def evaluate_cooldown(
    *,
    policy: dict[str, Any],
    ecosystem: str,
    package: str,
    update_type: Literal["patch", "minor", "major", "digest"],
    observed_at: str,
    released_at: str | None,
    timestamp_source: str,
    verified_advisory_id: str | None = None,
    verified_fixed_version: bool = False,
    digest_changed_on_same_tag: bool = False,
    trusted_entries: list[TrustedEntry] | None = None,
) -> CooldownDecision:
    """Evaluate D08 cooldown priority and timestamp/digest integrity."""
    now_utc = _parse_iso_utc(observed_at)
    if now_utc is None:
        return CooldownDecision(
            classification="invalid",
            required_days=int(policy["major_days"]),
            decision="BLOCK_UNVERIFIED",
            auto_merge_allowed=False,
            timestamp_status="invalid_observed_at",
            reason="observed_at must be a valid timezone-aware ISO timestamp.",
        )

    # Priority 1: verified advisory + exact fixed version/digest -> 0d immediate review
    if verified_advisory_id and verified_fixed_version:
        return CooldownDecision(
            classification="security_fix",
            required_days=int(policy["security_days"]),
            decision="ALLOW_REVIEW",
            auto_merge_allowed=False,
            timestamp_status="security_override",
            reason="Verified advisory fixed version qualifies for 0-day immediate review (auto-merge forbidden).",
        )

    if digest_changed_on_same_tag:
        return CooldownDecision(
            classification=update_type,
            required_days=int(policy["minor_days"]),
            decision="BLOCK_UNVERIFIED",
            auto_merge_allowed=False,
            timestamp_status="digest_mutated",
            reason="Artifact digest changed on same tag/version; cannot reuse prior release timestamp.",
        )

    if timestamp_source in UNTRUSTED_TIMESTAMP_SOURCES:
        return CooldownDecision(
            classification=update_type,
            required_days=int(policy["minor_days"]),
            decision="BLOCK_UNVERIFIED",
            auto_merge_allowed=False,
            timestamp_status="untrusted_source",
            reason=f"Timestamp source '{timestamp_source}' cannot certify release age.",
        )

    rel_utc = _parse_iso_utc(released_at)
    if rel_utc is None or rel_utc > now_utc:
        return CooldownDecision(
            classification=update_type,
            required_days=int(policy["minor_days"]),
            decision="BLOCK_UNVERIFIED",
            auto_merge_allowed=False,
            timestamp_status="missing_or_future",
            reason="Missing, malformed, or future release timestamp.",
        )

    # Priority 2: major >= 14d (trusted allowlist cannot reduce major)
    if update_type == "major":
        req_days = int(policy["major_days"])
        classification = "major"
    else:
        allowed_days = set(int(d) for d in policy["trusted_allowed_days"])
        entry = _find_trusted_entry(
            trusted_entries or [],
            ecosystem=ecosystem,
            package=package,
            update_type=update_type,
            now_utc=now_utc,
            allowed_days=allowed_days,
        )
        if entry is not None and update_type in ("patch", "minor"):
            req_days = entry.days
            classification = "trusted_patch_minor"
        else:
            req_days = int(policy["minor_days"])
            classification = f"standard_{update_type}"

    not_before = rel_utc + timedelta(days=req_days)
    if now_utc < not_before:
        return CooldownDecision(
            classification=classification,
            required_days=req_days,
            decision="WAIT_COOLDOWN",
            auto_merge_allowed=False,
            timestamp_status="verified",
            reason=f"Release age below required {req_days}d cooldown (not_before={not_before.isoformat()}).",
        )
    return CooldownDecision(
        classification=classification,
        required_days=req_days,
        decision="ALLOW_REVIEW",
        auto_merge_allowed=False,
        timestamp_status="verified",
        reason=f"Release age satisfies {req_days}d cooldown; standard review and required checks still apply.",
    )


def verify_bot_actor_boundary(
    *,
    actor: str,
    is_fork: bool,
    requests_secrets: bool,
    required_checks_passed: bool,
) -> BotTrustDecision:
    """Enforce D08 bot trust boundaries: actor name never bypasses checks or fork secret rules."""
    if is_fork and requests_secrets:
        return BotTrustDecision(
            allowed=False,
            reason=f"Fork candidate from '{actor}' must not receive repository secrets.",
        )
    if not required_checks_passed:
        return BotTrustDecision(
            allowed=False,
            reason=f"Actor '{actor}' cannot bypass required checks or owner review.",
        )
    return BotTrustDecision(
        allowed=True,
        reason="Bot candidate passed required checks without fork secret exposure.",
    )


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    policy = load_dependency_policy(root)
    assert policy["schema_version"] == "1.0.0"
    print("dependency_cooldown: OK")
