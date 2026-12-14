#!/usr/bin/env python3
"""The root and provider router contracts that `root_router_contracts.py` checks.

Each entry names a router's H1, role line, Registry profile, required links,
per-section links and path routes, forbidden tokens and line budgets. This
module holds data only.
"""

from __future__ import annotations

ROUTER_SPECS = {
    "AGENTS.md": {
        "h1": "AGENTS.md",
        "role": "Common agent entrypoint for every provider.",
        "profile": "governance:agents-root",
        "links": (
            ".agents/governance/bootstrap.md",
            "docs/00.workspace/04.quality/0001-approval-boundaries.md",
            "docs/00.workspace/04.quality/0004-postflight.md",
            "docs/00.workspace/01.project/0001-standards.md",
            "docs/00.workspace/05.environment/0001-environment-readiness.md",
            ".agents/roles/README.md",
            ".agents/skills/README.md",
            ".claude/README.md",
            ".codex/README.md",
        ),
        "exact_links": True,
        "section_links": {
            "Scope": (
                ".agents/governance/bootstrap.md",
                "docs/00.workspace/04.quality/0001-approval-boundaries.md",
                "docs/00.workspace/01.project/0001-standards.md",
                ".agents/roles/README.md",
                ".agents/skills/README.md",
                ".claude/README.md",
                ".codex/README.md",
            ),
            "Verification": (
                "docs/00.workspace/04.quality/0004-postflight.md",
                "docs/00.workspace/05.environment/0001-environment-readiness.md",
            ),
        },
        # Every provider loads the common entry, so one provider's native
        # syntax belongs in that provider's surface, not here.
        "forbidden_tokens": (
            "spawn_agent",
            "agent_type",
            "fork_turns",
            ".codex/agents",
        ),
        "section_path_routes": {
            "Scope": ("docs/99.templates/registry.json",),
            "Verification": ("scripts/validation/cli.py",),
        },
        "max_lines": 90,
        "max_section_lines": 25,
    },
    "CLAUDE.md": {
        "h1": "CLAUDE.md",
        "role": "Thin Claude runtime shim.",
        "sections": ("Runtime Route",),
        "imports": (
            "AGENTS.md",
            ".agents/governance/bootstrap.md",
            "docs/00.workspace/04.quality/0001-approval-boundaries.md",
        ),
        "links": (
            ".claude/README.md",
            ".agents/governance/bootstrap.md",
            "docs/00.workspace/04.quality/0001-approval-boundaries.md",
            "docs/00.workspace/04.quality/0004-postflight.md",
            ".agents/roles/README.md",
            ".agents/skills/README.md",
        ),
        "exact_links": True,
        "section_links": {
            "Runtime Route": (
                ".claude/README.md",
                ".agents/governance/bootstrap.md",
                "docs/00.workspace/04.quality/0001-approval-boundaries.md",
                "docs/00.workspace/04.quality/0004-postflight.md",
                ".agents/roles/README.md",
                ".agents/skills/README.md",
            ),
        },
        "section_path_routes": {
            "Runtime Route": ("docs/99.templates/registry.json",),
        },
        "max_lines": 40,
        "max_section_lines": 20,
    },
}
