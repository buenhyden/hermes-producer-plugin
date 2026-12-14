#!/usr/bin/env python3
"""Shared workspace path, publication, and diagnostic constants."""

from __future__ import annotations

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/lib"))

from diagnostic_secrets import (  # noqa: E402
    GITHUB_TOKEN_RE,
    contains_unredacted_credential,
)
from detect_secrets_policy import (  # noqa: E402
    DETECT_SECRETS_ARGS,
    DETECT_SECRETS_EXCLUDE,
    PRECOMMIT_GLOBAL_EXCLUDE,
)
from stack_discovery import active_stack_manifests, active_stack_roots  # noqa: E402

WORKSPACE_PREFIX = ".workspace"
REGISTERED_SUPPORT = {
    "analysis",
    "audit",
    "dispatch",
    "dry-run",
    "intelligence",
    "previews",
}
REGISTERED_DIAGNOSTICS = {"ci", "hooks", "validation"}
# The two branch roots the transient tree may carry, plus the one tracked
# file admitted at its root. `documentation-protocol.md` section 7 (Runtime
# output and context) states why a document declaring the tree transient is not
# itself transient content.
REGISTERED_BRANCH_ROOTS = {"repo-support", "diagnostics"}
WORKSPACE_INDEX_NAME = "README.md"
GENERIC_BOUNDARIES = {".workspace/*", ".workspace/**", ".workspace/**/"}
# The tree's README indexes are tracked documents, not command output, so no
# producer owns them and no ownership contract can be demanded of a file that
# names them. These are the targets of the `governance:readme-workspace`
# Registry profile; a contract test keeps the two lists equal.
WORKSPACE_INDEX_PATHS = frozenset(
    f"{WORKSPACE_PREFIX}/{path}{WORKSPACE_INDEX_NAME}"
    for path in (
        "",
        "diagnostics/",
        "diagnostics/ci/",
        "diagnostics/validation/",
        "repo-support/",
        "repo-support/analysis/",
        "repo-support/previews/",
    )
)
OWNERLESS_WORKSPACE_TOKENS = GENERIC_BOUNDARIES | WORKSPACE_INDEX_PATHS
STAGE00_ALLOWED_ENTRIES = frozenset(
    {
        "README.md",
        "evaluations",
        "governance",
        "knowledge",
        "prompts",
        "roles",
        "skills",
    }
)
WORKSPACE_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_\\])\.workspace"
    r"(?:/[A-Za-z0-9_.$*{}<>?()\-/]+)*/?"
    r"(?![A-Za-z0-9_-])"
)
WORKSPACE_START_RE = re.compile(
    rf"(?<![A-Za-z0-9_\\]){re.escape(WORKSPACE_PREFIX)}(?![A-Za-z0-9_-])"
)
PATH_LITERAL_QUOTES = frozenset({"'", '"', "`"})
SHELL_SUFFIXES = frozenset({".bash", ".sh", ".zsh"})
COMPLETE_LITERAL_SUFFIXES = SHELL_SUFFIXES | {".yaml", ".yml"}
UNQUOTED_PATH_DELIMITERS = frozenset(" \t\r\n,;:!?'\"`)]}>")
UNQUOTED_TRAILING_PUNCTUATION = ",;:!?\"'`.)]}>"
QUOTED_WORKSPACE_PREFIXES: dict[str, tuple[str, ...]] = {
    "scripts/qa/generate-sbom.sh": ("$REPO_ROOT/", "${REPO_ROOT}/"),
    "scripts/setup/lib/bootstrap-documents.sh": ("*/",),
    "scripts/setup/prepare-release-template.sh": (
        "$REPO_ROOT/",
        "${REPO_ROOT}/",
    ),
    ".github/workflows/release-template-pr.yml": (
        "bash scripts/ws.sh release-prep --output-dir ",
    ),
}
SECRET_NAME_RE = re.compile(
    r"(?:^\.env(?:[._-].+)?$|"
    r"^\.(?:netrc|npmrc|pypirc|ssh)(?:[._-].+)?$|"
    r"^\.(?:bash|zsh|fish)_history(?:[._-].+)?$|"
    r"(?:^|[._-])(?:credentials?|access[-_]?tokens?|auth(?:entication)?|"
    r"private[-_]?keys?|id_(?:rsa|dsa|ecdsa|ed25519)|"
    r"shell[-_]?history)(?:[._-]|$))",
    re.IGNORECASE,
)
PRIVATE_KEY_HEADER_RE = re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")
SECRET_CONTENT_PATTERNS = (
    re.compile(r"(?i)(?:postgres(?:ql)?|mysql|mongodb|redis)://(?P<value>[^\s\"'`]+)"),
)
BARE_ACCESS_KEY_RE = re.compile(r"(?:AKIA|ASIA)[A-Z0-9]{16}")
SUPPORT_NAME_RE = re.compile(
    r"(?:sbom|repo[_-]?map|architecture\.mmd|dispatch\.md)",
    re.IGNORECASE,
)
DIAGNOSTIC_NAME_RE = re.compile(
    r"(?:hook[-_]?errors|pre[-_]?compact|ci[-_]?failure|app[-_]?logs|"
    r"docker[-_]?logs|system[-_]?top|network[-_]?ports|git[-_]?history|"
    r"uncommitted[-_]?changes)",
    re.IGNORECASE,
)

PATH_REQUIREMENTS: dict[str, tuple[str, ...]] = {
    "scripts/docs/build-docs.sh": (".workspace/repo-support/previews/docs-site",),
    "mkdocs.yml": (".workspace/repo-support/previews/docs-site",),
    "scripts/harness/collect-context.sh": (".workspace/diagnostics/ci",),
    "scripts/qa/generate-sbom.sh": (".workspace/repo-support/audit",),
    "scripts/harness/dispatch-subagent.sh": (".workspace/repo-support/dispatch",),
    "scripts/harness/validate-handoff.py": (".workspace/repo-support/dispatch",),
    "scripts/harness/parallel-dispatch.py": (".workspace/repo-support/dispatch",),
    "scripts/harness/render-provider-projections.py": (
        ".workspace/repo-support/previews",
    ),
    "scripts/setup/prepare-release-template.sh": (".workspace/repo-support/previews",),
    "scripts/lib/release_projection.py": (
        ".workspace/repo-support/previews/release-template",
    ),
    ".github/workflows/ai-remediation.yml": (".workspace/diagnostics/ci",),
    ".github/workflows/release-template-pr.yml": (
        ".workspace/repo-support/previews/release-template",
    ),
    "docs/00.workspace/03.process/0001-ci-cd-workflow.md": (
        ".workspace/repo-support/previews/release-template",
    ),
    "docs/02.architecture/02.decisions/0002-provider-native-runtime-boundaries.md": (
        ".workspace/repo-support/dispatch/",
    ),
    "docs/05.operations/03.runbooks/0002-release-procedure.md": (
        ".workspace/repo-support/previews/release-template",
    ),
}

PATH_ALLOWED_PREFIXES: dict[str, tuple[str, ...]] = {
    "scripts/harness/folder-router-context.py": (
        ".workspace/diagnostics/hooks/folder-routers",
    ),
    ".agents/governance/provider-support.md": (
        ".workspace/diagnostics/hooks/folder-routers",
    ),
    "docs/02.architecture/02.decisions/0017-hook-delivered-folder-routers.md": (
        ".workspace/diagnostics/hooks/folder-routers",
    ),
    "scripts/docs/build-docs.sh": (".workspace/repo-support/previews/docs-site",),
    "mkdocs.yml": (".workspace/repo-support/previews/docs-site",),
    "scripts/harness/collect-context.sh": (".workspace/diagnostics/ci",),
    "scripts/harness/generate-repo-intelligence.py": (
        ".workspace/repo-support/intelligence/repository",
    ),
    "scripts/qa/generate-sbom.sh": (".workspace/repo-support/audit",),
    "scripts/harness/dispatch-subagent.sh": (".workspace/repo-support/dispatch",),
    "scripts/harness/validate-handoff.py": (".workspace/repo-support/dispatch",),
    "scripts/harness/native-request-brief.py": (
        ".workspace/repo-support/dispatch/native-brief",
    ),
    "scripts/harness/parallel-dispatch.py": (".workspace/repo-support/dispatch",),
    "scripts/harness/render-provider-projections.py": (
        ".workspace/repo-support/previews",
    ),
    "scripts/harness/correction-loop.py": (
        ".workspace/diagnostics/validation/correction-loop",
    ),
    "scripts/setup/prepare-release-template.sh": (".workspace/repo-support/previews",),
    "scripts/lib/release_projection.py": (
        ".workspace/repo-support/previews/release-template",
    ),
    ".github/workflows/ai-remediation.yml": (".workspace/diagnostics/ci",),
    ".github/workflows/release-template-pr.yml": (".workspace/repo-support/previews",),
    "docs/00.workspace/03.process/0001-ci-cd-workflow.md": (
        ".workspace/repo-support/previews",
    ),
    "docs/02.architecture/02.decisions/0002-provider-native-runtime-boundaries.md": (
        ".workspace/repo-support/dispatch",
    ),
    "docs/05.operations/03.runbooks/0002-release-procedure.md": (
        ".workspace/repo-support/previews",
    ),
    ".claude/README.md": (".workspace/diagnostics/hooks",),
    "docs/00.workspace/03.process/0002-documentation-protocol.md": (
        ".workspace/repo-support/intelligence/repository",
    ),
    ".agents/governance/harness-library.md": (".workspace/diagnostics/hooks",),
    ".agents/skills/governance-audit/SKILL.md": (
        ".workspace/repo-support/analysis/governance-audit",
        ".workspace/repo-support/previews",
    ),
    ".agents/skills/ops-sop/SKILL.md": (".workspace/repo-support/analysis/ops-sop",),
    ".agents/skills/research-brief/SKILL.md": (
        ".workspace/repo-support/analysis/research-brief",
    ),
    ".agents/skills/risk-report/SKILL.md": (
        ".workspace/repo-support/analysis/risk-report",
    ),
    "docs/05.operations/02.policies/0001-github-actions-scanner-suppression.md": (
        ".workspace/diagnostics/ci",
    ),
    "scripts/README.md": (
        ".workspace/repo-support/previews",
        ".workspace/repo-support/dispatch",
        ".workspace/diagnostics/hooks/folder-routers",
    ),
    ".agents/prompts/agent-handoff.md": (".workspace/repo-support/dispatch",),
    "scripts/validation/workflow_roles.py": (
        ".workspace/diagnostics/ci",
        ".workspace/repo-support/intelligence/repository",
        ".workspace/repo-support/previews",
    ),
    "scripts/validation/workflow_shape.py": (".workspace/diagnostics/ci",),
    "scripts/ws.sh": (".workspace/repo-support/previews",),
}
PYTHON_OUTPUT_CONTRACTS: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "scripts/harness/generate-repo-intelligence.py": (
        "OUT_DIR",
        "REPO_ROOT",
        (".workspace", "repo-support", "intelligence", "repository"),
    ),
}
