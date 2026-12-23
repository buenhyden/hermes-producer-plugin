#!/usr/bin/env python3
"""Single governed detect-secrets configuration authority."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from collections.abc import Mapping
from typing import Any

DETECT_SECRETS_VERSION = "1.5.0"

# Rev 16 and the Windows compatibility fix: only these byte-exact inputs were reviewed.
# Whole-file pins authorize adjudicating the named findings, not skipping the
# scan. New bytes, paths or scanner rows are not approved.
_REVIEWED_SOURCE_LOCK = "source-lock.json"
_REVIEWED_JOB_MAP = "producer/hermes-plugin/tools.py"
_REVIEWED_PRODUCER_FILES = {
    _REVIEWED_SOURCE_LOCK: "sha256:3279f42b060e6cc5bda801da4c3384131ace095695bed5b38b12c26f808df8c7",
    _REVIEWED_JOB_MAP: "sha256:1ec94a4f76fa7bcb6d87d5481a719b511137fc61bb2e11b336a490fee428b298",
    "producer/publisher/candidates.py": "sha256:bafa5826fdfb9b739df4dff5d71f296698504ac17d1fb9964d1897a10617f995",
    "tests/application/attester/check-hermes-candidate.py": "sha256:957d047c77a3448d2ae6ed4cc61d88efc2705599d6f95f20d9d7e99510695714",
    "tests/application/attester/fixtures/attestation-v2.vectors.json": "sha256:aa17b3ba221a1df002a5ba4a851837accf0af6fca8c664ddccfb0d405ebe564a",
    "tests/application/attester/fixtures/companion-evidence-v1.json": "sha256:192760ee1e301bcc31a616260e6b18df6b2d15dd674d3aed97fe41478424e20d",
    "tests/application/attester/fixtures/synthetic-report.json": "sha256:2971ac9ae77612ca16334fe7b22de07ebfb7d367df21fa947b09d08305d50fbc",
}
_REVIEWED_LOCK_LINES = tuple(range(9, 105, 5))
_REVIEWED_JOB_LINES = (65, 66, 67)
FindingKey = tuple[int, str, str]
# Job identifiers, digests and the published synthetic vectors of attestation/2.
# Rows bind the hash, line and value. The validator and the fixtures keep the
# bytes they had in hy-home.docker, so they carry no marker.
_REVIEWED_FIXED_ROWS: dict[str, tuple[FindingKey, ...]] = {
    "producer/publisher/candidates.py": (
        (
            12,
            "Hex High Entropy String",
            "sha1:224e5a33fae0e14d89c9c8a85ed1b45896e5555c",
        ),
        (
            12,
            "Hex High Entropy String",
            "sha1:3709dd97131742ae13e3a07c53be0d57611162cf",
        ),
        (
            12,
            "Hex High Entropy String",
            "sha1:7215eb1b2b67de19110652038e7315198fcc8453",
        ),
        (
            16,
            "Hex High Entropy String",
            "sha1:441c0b1fb844d9618f4c8e2d965cceb3b857ac46",
        ),
    ),
    "tests/application/attester/check-hermes-candidate.py": (
        (
            23,
            "Hex High Entropy String",
            "sha1:3709dd97131742ae13e3a07c53be0d57611162cf",
        ),
        (
            24,
            "Hex High Entropy String",
            "sha1:224e5a33fae0e14d89c9c8a85ed1b45896e5555c",
        ),
        (
            25,
            "Hex High Entropy String",
            "sha1:7215eb1b2b67de19110652038e7315198fcc8453",
        ),
        (
            26,
            "Hex High Entropy String",
            "sha1:547881cfb86b3b963bd01638c25c18cf6c96e9c9",
        ),
    ),
    "tests/application/attester/fixtures/attestation-v2.vectors.json": (
        (5, "Hex High Entropy String", "sha1:71e6a7c0e9460040734aa347e7fc6fb63f334989"),
        (
            31,
            "Hex High Entropy String",
            "sha1:3e50e96cd509bc33da98849433290e1e0fe6b10c",
        ),
        (
            58,
            "Hex High Entropy String",
            "sha1:d4219f28684e561d6cf5a26bd1e58b4cb4f3ab86",
        ),
        (
            59,
            "Hex High Entropy String",
            "sha1:b8db7be4177c950b366ca5363c618e8bc34943d9",
        ),
        (
            65,
            "Hex High Entropy String",
            "sha1:7bd53bd1034b376b8cf9c97966eb289e99ab0934",
        ),
        (
            66,
            "Base64 High Entropy String",
            "sha1:26e1025f43c0abb2c8998bf791fc4555d6b47dee",
        ),
        (
            99,
            "Hex High Entropy String",
            "sha1:120d32d78278df535b6fb2f5618f49190b325a2b",
        ),
        (
            100,
            "Base64 High Entropy String",
            "sha1:e2f2330b5d5f89efb54516222bb912360c5035a4",
        ),
        (
            128,
            "Hex High Entropy String",
            "sha1:214765ad49c57331a7532873471b03f6aa5b7071",
        ),
        (
            129,
            "Base64 High Entropy String",
            "sha1:1676f2ea17bb6b7a5192e0a2dc4d0f0fe532a785",
        ),
        (
            151,
            "Hex High Entropy String",
            "sha1:0137b2a4d9cd2b56877df987d125c955ffbac9d0",
        ),
        (
            152,
            "Base64 High Entropy String",
            "sha1:71ecd294613e3ff431416731e18d08a7ad5b62a2",
        ),
        (
            176,
            "Hex High Entropy String",
            "sha1:8ae7d816449a8cf387b32e0133a05274e3a513d3",
        ),
        (
            177,
            "Base64 High Entropy String",
            "sha1:b83befb8a07825fbaaefa959b12b7c07ab113d3e",
        ),
        (
            204,
            "Base64 High Entropy String",
            "sha1:0fc33176af5cac75889c619a8685d3e130e111b7",
        ),
    ),
    "tests/application/attester/fixtures/companion-evidence-v1.json": (
        (9, "Hex High Entropy String", "sha1:c95761a2ff5d17c632696f7ee495776335ab29d2"),
        (
            18,
            "Hex High Entropy String",
            "sha1:97590af28a3682faabb0f9215263bb44c6133451",
        ),
        (
            32,
            "Hex High Entropy String",
            "sha1:9fd0011a1e448b7ff8aa4be7b78bc4c6de8fecec",
        ),
    ),
    "tests/application/attester/fixtures/synthetic-report.json": (
        (
            13,
            "Hex High Entropy String",
            "sha1:2080ecd85376ff22e014affda1c91a0e3980f0f1",
        ),
    ),
}


def _reviewed_lock_values(raw: bytes) -> dict[int, str]:
    pattern = re.compile(r'\s*"(?:sha256)": "([a-f0-9]{64})",?')
    return {
        line: match[1]
        for line, text in enumerate(raw.decode("utf-8").splitlines(), 1)
        if (match := pattern.fullmatch(text))
    }


def _reviewed_job_values(raw: bytes) -> dict[int, str]:
    for node in ast.parse(raw).body:
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Dict):
            continue
        if any(
            isinstance(target, ast.Name) and target.id == "_ALLOWED_JOBS"
            for target in node.targets
        ):
            return {
                key.lineno: key.value
                for key in node.value.keys
                if isinstance(key, ast.Constant)
                and isinstance(key.value, str)
                and re.fullmatch(r"[a-f0-9]{12}", key.value)
            }
    return {}


def reviewed_producer_findings(
    snapshots: Mapping[str, bytes],
) -> dict[str, frozenset[FindingKey]]:
    """Bind adjudication to reviewed bytes, path, line, detector and fingerprint."""
    result: dict[str, frozenset[FindingKey]] = {}
    for path, read_values, lines in (
        (_REVIEWED_SOURCE_LOCK, _reviewed_lock_values, _REVIEWED_LOCK_LINES),
        (_REVIEWED_JOB_MAP, _reviewed_job_values, _REVIEWED_JOB_LINES),
    ):
        raw = snapshots.get(path)
        if (
            raw is None
            or f"sha256:{hashlib.sha256(raw).hexdigest()}"
            != _REVIEWED_PRODUCER_FILES[path]
        ):
            continue
        values = read_values(raw)
        if tuple(values) != lines:
            raise ValueError("reviewed Producer finding locations do not match policy")
        result[path] = frozenset(
            # SHA-1 identifies the scanner result; SHA-256 pins the reviewed bytes.
            (
                line,
                "Hex High Entropy String",
                hashlib.sha1(value.encode("ascii"), usedforsecurity=False).hexdigest(),
            )
            for line, value in values.items()
        )
    for path, rows in _REVIEWED_FIXED_ROWS.items():
        raw = snapshots.get(path)
        if (
            raw is not None
            and f"sha256:{hashlib.sha256(raw).hexdigest()}"
            == _REVIEWED_PRODUCER_FILES[path]
        ):
            result[path] = frozenset(
                (line, detector, digest.removeprefix("sha1:"))
                for line, detector, digest in rows
            )
    return result


# The pre-commit selector intentionally omits provider-managed surfaces from
# generic hooks. Standalone repository secret validation is broader and uses
# its own cache/generated-only boundary below.
PRECOMMIT_GLOBAL_EXCLUDE = (
    r"(?x)^( \.claude($|/)| \.codex($|/)| \.git($|/)| "
    + r"\.history($|/)| \.mypy_cache($|/)| \.pytest_cache($|/)| "
    + r"\.ruff_cache($|/)| \.sisyphus($|/)| \.venv($|/)| "
    + r"coverage($|/)| dist($|/)| graphify-out($|/)| node_modules($|/)| "
    + r"storybook-static($|/) )"
)
STANDALONE_SECRET_SCAN_EXCLUDE = (
    r"(?x)^( \.git($|/)| \.history($|/)| \.mypy_cache($|/)| "
    + r"\.pytest_cache($|/)| \.ruff_cache($|/)| \.sisyphus($|/)| "
    + r"\.venv($|/)| coverage($|/)| dist($|/)| graphify-out($|/)| "
    + r"node_modules($|/)| storybook-static($|/) )"
)
DETECT_SECRETS_EXCLUDE = (
    r"^(uv\.lock|\.secrets\.baseline|\.gitleaks\.toml|\.env\.example)$"
)
DETECT_SECRETS_ARGS = (
    "--baseline",
    ".secrets.baseline",
)
DETECT_SECRETS_PLUGINS = {
    name: {"name": name}
    for name in (
        "ArtifactoryDetector",
        "AWSKeyDetector",
        "AzureStorageKeyDetector",
        "BasicAuthDetector",
        "CloudantDetector",
        "DiscordBotTokenDetector",
        "GitHubTokenDetector",
        "GitLabTokenDetector",
        "IbmCloudIamDetector",
        "IbmCosHmacDetector",
        "IPPublicDetector",
        "JwtTokenDetector",
        "MailchimpDetector",
        "NpmDetector",
        "OpenAIDetector",
        "PrivateKeyDetector",
        "PypiTokenDetector",
        "SendGridDetector",
        "SlackDetector",
        "SoftlayerDetector",
        "SquareOAuthDetector",
        "StripeDetector",
        "TelegramBotTokenDetector",
        "TwilioKeyDetector",
    )
}
DETECT_SECRETS_PLUGINS.update(
    {
        "Base64HighEntropyString": {
            "name": "Base64HighEntropyString",
            "limit": 4.5,
        },
        "HexHighEntropyString": {
            "name": "HexHighEntropyString",
            "limit": 3.0,
        },
        "KeywordDetector": {
            "name": "KeywordDetector",
            "keyword_exclude": "",
        },
    }
)
DETECT_SECRETS_FILTERS = {
    path: {"path": path}
    for path in (
        "detect_secrets.filters.allowlist.is_line_allowlisted",
        "detect_secrets.filters.heuristic.is_indirect_reference",
        "detect_secrets.filters.heuristic.is_likely_id_string",
        "detect_secrets.filters.heuristic.is_lock_file",
        "detect_secrets.filters.heuristic.is_not_alphanumeric_string",
        "detect_secrets.filters.heuristic.is_potential_uuid",
        "detect_secrets.filters.heuristic.is_prefixed_with_dollar_sign",
        "detect_secrets.filters.heuristic.is_sequential_string",
        "detect_secrets.filters.heuristic.is_swagger_file",
        "detect_secrets.filters.heuristic.is_templated_secret",
    )
}
DETECT_SECRETS_FILTERS.update(
    {
        # Exact public migration provenance values, verified against Git and
        # canonical raw-profile hashing; no other value is excluded.
        "detect_secrets.filters.regex.should_exclude_secret": {
            "path": "detect_secrets.filters.regex.should_exclude_secret",
            "pattern": [
                "\\A(?:"
                "1079b64631357f16b7ace73225fb04889d82ead7|"
                "adac1dc7248073a52cf515ff5be4399052448a15|"
                "547d2f191b7266c5cdc51ae2ebb104cf26dbe61b|"
                "f505073dfcc2a903af5f8cb6acc943ca0cab6b91f678923fee22e05c69fbdfbe|"
                "5c85b9f9fef637b07b3fa098205e062a75da1826|"
                "274d708511707ba0674ff81cd16023ce471750c2635d01cd08076d5840203a32|"
                "831163d6c008ef12fed144530369412fa9f4d09055c983a468187c6be5072f34|"
                "105c4f8d367263bd6900fb2abc87bfb893ffee1ecee44bc6272b9bbde3382ac3|"
                "a8d5ff0ff693f934bc0c209ac57e6f4a345a559d70f48334eeee88b7ec6153f6|"
                "e276ae8d454a99f025eececdf841d9262c4a98e20a1ce5be2f6c68a148dd4f10|"
                "a4d69e19d3ee3a2b657254a4d0378380fa94f06b89e1238b0324b5863d84e6a2|"
                "3e9304dee05e78781d766d30932359b4bad4a767fdb37159deaba8d5da746c24|"
                "20dd139f09e6b66ba7815f3736207652771605ba69923b62cccaf959b0b6bde8|"
                "abd0b0a2809457399f05ec8f050de652c6819e7ee8eb53552210492047ce8618)\\Z",
            ],
        },
        "detect_secrets.filters.common.is_baseline_file": {
            "path": "detect_secrets.filters.common.is_baseline_file",
            "filename": ".secrets.baseline",
        },
        "detect_secrets.filters.common.is_ignored_due_to_verification_policies": {
            "path": (
                "detect_secrets.filters.common.is_ignored_due_to_verification_policies"
            ),
            "min_level": 2,
        },
    }
)


def _exact_named_objects(
    value: object,
    *,
    identity_key: str,
    expected: dict[str, dict[str, Any]],
) -> bool:
    """Compare scanner settings semantically and reject duplicate names."""
    if not isinstance(value, list):
        return False
    actual: dict[str, dict[str, Any]] = {}
    for item in value:
        if not isinstance(item, dict):
            return False
        identity = item.get(identity_key)
        if not isinstance(identity, str) or identity in actual:
            return False
        actual[identity] = item
    return actual == expected


def baseline_configuration_is_governed(payload: object) -> bool:
    """Return whether a baseline uses the one governed scanner configuration."""
    return (
        isinstance(payload, dict)
        and payload.get("version") == DETECT_SECRETS_VERSION
        and _exact_named_objects(
            payload.get("plugins_used"),
            identity_key="name",
            expected=DETECT_SECRETS_PLUGINS,
        )
        and _exact_named_objects(
            payload.get("filters_used"),
            identity_key="path",
            expected=DETECT_SECRETS_FILTERS,
        )
    )


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_strict_json_bytes(raw: bytes) -> object:
    """Decode strict UTF-8 JSON while rejecting duplicates and constants."""

    def reject_constant(value: str) -> object:
        raise ValueError(f"non-finite JSON constant: {value}")

    return json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_unique_json_object,
        parse_constant=reject_constant,
    )


def validate_baseline_contract(payload: object) -> list[str]:
    """Validate the exact scanner configuration and an exception-free baseline."""
    if not isinstance(payload, dict):
        return ["baseline must be a JSON object"]

    errors: list[str] = []
    if set(payload) != {
        "version",
        "plugins_used",
        "filters_used",
        "results",
        "generated_at",
    }:
        errors.append("baseline top-level schema must be exact")
    if not baseline_configuration_is_governed(payload):
        errors.append("scanner configuration must be exact")
    generated_at = payload.get("generated_at")
    if (
        not isinstance(generated_at, str)
        or re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",
            generated_at,
        )
        is None
    ):
        errors.append("generated_at must be an RFC 3339 UTC timestamp")
    if payload.get("results") != {}:
        errors.append("baseline results must be empty")
    return sorted(errors)
