"""Deterministic skill discovery and boundary guard (A07-SKILLS / SPEC-0054).

Verifies that canonical `.agents/skills/*/SKILL.md` definitions remain the
single source of truth for Antigravity reuse, reject foreign provider-specific
switches copied into canonical frontmatter, map blueprint responsibilities to
existing canonical skills without duplication, and evaluate trigger/tool
boundaries cleanly.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SOURCE_TREES = ()

CONTRACT_REL_PATH = Path(".agents/governance/skill-discovery-contract.json")
FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
KEY_LINE_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$")


@dataclass(frozen=True)
class SkillFinding:
    code: str
    path: str
    message: str


@dataclass(frozen=True)
class TriggerDecision:
    matched: bool
    reason: str


def parse_skill_frontmatter(text: str) -> dict[str, str]:
    """Parse top-level YAML frontmatter keys from a SKILL.md document."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    result: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key_match = KEY_LINE_RE.match(raw_line)
        if key_match:
            key = key_match.group(1).strip()
            value = key_match.group(2).strip().strip('"').strip("'")
            result[key] = value
    return result


def load_skill_discovery_contract(repo_root: Path) -> dict[str, Any]:
    """Load the governed skill discovery contract JSON."""
    contract_path = repo_root / CONTRACT_REL_PATH
    return json.loads(contract_path.read_text(encoding="utf-8"))


def validate_skill_discovery(repo_root: Path) -> list[SkillFinding]:
    """Validate canonical skills against the 3-provider discovery contract."""
    findings: list[SkillFinding] = []
    contract = load_skill_discovery_contract(repo_root)
    canonical_root = repo_root / contract["canonical_root"]
    forbidden_keys = set(
        contract["providers"]["antigravity"].get("forbidden_foreign_keys", [])
    )

    if not canonical_root.is_dir():
        return [
            SkillFinding(
                code="MISSING_CANONICAL_ROOT",
                path=str(contract["canonical_root"]),
                message="Canonical skills directory does not exist.",
            )
        ]

    seen_names: dict[str, str] = {}
    canonical_dirs: set[str] = set()

    for skill_dir in sorted(canonical_root.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_md = skill_dir / "SKILL.md"
        rel = skill_md.relative_to(repo_root).as_posix()
        if not skill_md.is_file():
            findings.append(
                SkillFinding(
                    code="MISSING_SKILL_MD",
                    path=rel,
                    message="Skill directory is missing SKILL.md.",
                )
            )
            continue

        canonical_dirs.add(skill_dir.name)
        meta = parse_skill_frontmatter(skill_md.read_text(encoding="utf-8"))
        name = meta.get("name", "").strip()
        description = meta.get("description", "").strip()

        if not name or not description:
            findings.append(
                SkillFinding(
                    code="INVALID_FRONTMATTER",
                    path=rel,
                    message="SKILL.md must declare non-empty name and description.",
                )
            )
        elif name in seen_names:
            findings.append(
                SkillFinding(
                    code="DUPLICATE_SKILL_NAME",
                    path=rel,
                    message=f"Duplicate skill name '{name}' already declared in {seen_names[name]}.",
                )
            )
        else:
            seen_names[name] = rel

        for key in sorted(forbidden_keys):
            if key in meta:
                findings.append(
                    SkillFinding(
                        code="FOREIGN_PROVIDER_KEY",
                        path=rel,
                        message=f"Forbidden foreign provider key '{key}' in canonical SKILL.md.",
                    )
                )

    blueprint_mapping = contract.get("blueprint_mapping", {})
    for role_key, target_skill in sorted(blueprint_mapping.items()):
        if target_skill not in canonical_dirs:
            findings.append(
                SkillFinding(
                    code="MISSING_BLUEPRINT_OWNER",
                    path=CONTRACT_REL_PATH.as_posix(),
                    message=f"Blueprint '{role_key}' targets missing canonical skill '{target_skill}'.",
                )
            )

    return findings


def evaluate_skill_trigger(
    *,
    skill_name: str,
    positive_keywords: tuple[str, ...],
    required_tools: tuple[str, ...],
    query: str,
    available_tools: set[str],
) -> TriggerDecision:
    """Evaluate positive/negative trigger and required-tool preconditions."""
    missing = sorted(t for t in required_tools if t not in available_tools)
    if missing:
        return TriggerDecision(
            matched=False,
            reason=f"MISSING_REQUIRED_TOOL:{','.join(missing)}",
        )
    normalized = query.lower()
    if any(kw.lower() in normalized for kw in positive_keywords):
        return TriggerDecision(matched=True, reason=f"MATCHED:{skill_name}")
    return TriggerDecision(matched=False, reason="NEGATIVE_NON_TARGET")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    issues = validate_skill_discovery(root)
    if issues:
        for item in issues:
            print(f"[{item.code}] {item.path}: {item.message}")
        raise SystemExit(1)
    print("skill_discovery_guard: OK")
