"""Conservative, read-only impact selection for the opt-in changed profile."""

from __future__ import annotations

import fnmatch
import os
import re
import stat
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import profiles
from workspace_constants import WORKSPACE_PREFIX

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from document_path_binding import _posix_glob_match  # noqa: E402
from index_snapshot import (  # noqa: E402
    ImpactError,
    cleanup_temporary_directory,
    _clone_index,
    _git,
    _raw_index_checkout,
    index_tree,
    _refs,
)
from git_lineage import unborn_head  # noqa: E402
from pending_merge_parent import merge_marker  # noqa: E402
from registry_parsing import load_registry_structure  # noqa: E402
from stack_discovery import (  # noqa: E402
    active_application_manifests,
    active_stack_manifests,
    is_dockerfile,
)
from task_proof import _origin_github_repository  # noqa: E402
from test_impact import affected_test_modules  # noqa: E402
from archive_invocation import close_revision_checkers  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = (
    "scripts",
    "tests",
)

DOCUMENT_MEMBERS = (
    "document-contract-all",
    "cross-links",
    # Broader plans already run this guarantee through doc-readiness.
    "document-relations",
    "lifecycle-corpus",
    "lifecycle-transitions",
)
# These two policy documents have a known commit-time document and router
# impact. Other authority, executable, registry and unknown changes stay broad.
MAPPED_POLICY_DOCUMENTS = frozenset(
    {
        "docs/00.workspace/03.process/0003-git-workflow.md",
        "docs/00.workspace/05.environment/0001-environment-readiness.md",
    }
)
# Commit and PR validation answer corpus and static-contract questions. The
# implementation regression suite belongs to authoring acceptance.
# Keep the set derived from the canonical full profile, so a new static leaf
# cannot silently escape the conservative route.
DEFERRED_MEMBERS = frozenset(
    {
        "contract-tests",
        "document-lifecycle-tests",
        "secret-scan",
        "dependency-audit",
    }
)
STAGES = frozenset({"author", "commit", "pr"})
AFFECTED_REGRESSION = "affected-contract-tests"


@dataclass(frozen=True)
class ToolRequirement:
    name: str
    kind: str
    version: str | None = None


@dataclass(frozen=True)
class ImpactPlan:
    base: str
    resolved_base: str | None
    input: str
    changed_paths: tuple[str, ...]
    members: tuple[str, ...]
    reasons: tuple[str, ...]
    fallback: bool
    fallback_profile: str | None
    required_tools: tuple[ToolRequirement, ...]
    stage: str = "author"
    ordinary_document_only: bool = False
    candidate: str | None = None
    application_required: bool = False
    affected_tests: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return {
            "base": self.base,
            "resolved_base": self.resolved_base,
            "input": self.input,
            "changed_paths": list(self.changed_paths),
            "members": list(self.members),
            "reasons": list(self.reasons),
            "fallback": self.fallback,
            "fallback_profile": self.fallback_profile,
            "required_tools": [
                {
                    "name": tool.name,
                    "class": tool.kind,
                    **({"version": tool.version} if tool.version is not None else {}),
                }
                for tool in self.required_tools
            ],
            "stage": self.stage,
            "ordinary_document_only": self.ordinary_document_only,
            "candidate": self.candidate,
            "application_required": self.application_required,
            "affected_tests": list(self.affected_tests),
        }


def index_candidate(root: Path) -> str:
    """Return a complete stage-zero tree identity without changing the index."""
    entries = _git(root, "ls-files", "--stage", "-z")
    if entries is None:
        raise ImpactError("Git index inventory unavailable")
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        try:
            metadata, path = entry.split(b"\t", 1)
            mode, oid, stage = metadata.split(b" ")
        except ValueError as exc:
            raise ImpactError("Git index entry malformed") from exc
        if stage != b"0" or mode not in {b"100644", b"100755"} or not path:
            raise ImpactError("Git index contains an unmerged or unsafe entry")
        if b"\n" in path or b"\r" in path:
            raise ImpactError("Git index contains an unsupported path")
    with tempfile.TemporaryDirectory(prefix="p05-index-identity-") as temporary:
        tree = _clone_index(root, Path(temporary) / "candidate")
        return tree


def verify_prepared_index(root: Path, candidate: str) -> None:
    """Read-only proof that materialized bytes still equal the selected tree."""
    if _git(root, "diff", "--cached", "--exit-code", candidate, "--") != b"":
        raise ImpactError("prepared index tree differs from selected candidate")
    _raw_index_checkout(root, verify_only=True)
    if _git(root, "ls-files", "--others", "--exclude-standard", "-z") != b"":
        raise ImpactError("prepared candidate has unexpected untracked files")


@contextmanager
def prepared_index(root: Path):
    """Share one exact staged candidate within an invocation."""
    raw_path = _git(root, "rev-parse", "--path-format=absolute", "--git-path", "index")
    if raw_path is None:
        raise ImpactError("Git index path unavailable")
    source_index = Path(os.fsdecode(raw_path.strip()))
    before_refs = _refs(root)
    before_repository = _origin_github_repository(root)
    before_marker = merge_marker(root)
    if before_marker is None:
        raise ImpactError("pending merge marker unavailable")
    temporary = tempfile.TemporaryDirectory(prefix="p05-index-")
    try:
        snapshot = Path(temporary.name) / "candidate"
        candidate = _clone_index(root, snapshot)
        _raw_index_checkout(snapshot)
        try:
            yield candidate, snapshot
        finally:
            try:
                # Compare the committed tree, not index bytes: a concurrent
                # `git status` may refresh only the stat cache.
                if (
                    index_tree(snapshot, source_index.read_bytes()) != candidate
                    or _refs(root) != before_refs
                    or _origin_github_repository(root) != before_repository
                    or merge_marker(root) != before_marker
                ):
                    raise ImpactError(
                        "source index, refs, or origin identity changed during candidate validation"
                    )
            except OSError as exc:
                raise ImpactError(
                    "source index unavailable after candidate validation"
                ) from exc
    finally:
        close_revision_checkers(snapshot)
        cleanup_temporary_directory(temporary)


@contextmanager
def index_snapshot(root: Path, candidate: str):
    """Expose exact staged bytes for independent standalone callers."""
    with prepared_index(root) as (actual, snapshot):
        if actual != candidate:
            raise ImpactError("Git index changed after candidate selection")
        yield snapshot


def _paths_from_diff(data: bytes) -> tuple[set[str], set[str]]:
    """Decode NUL statuses and identify paths removed from the worktree."""
    fields = data.split(b"\0")
    if fields[-1:] == [b""]:
        fields.pop()
    paths: set[str] = set()
    deletions: set[str] = set()
    index = 0
    while index < len(fields):
        status = fields[index]
        index += 1
        if re.fullmatch(rb"[RC][0-9]{1,3}", status):
            count = 2
        elif re.fullmatch(rb"(?:A|D|M[0-9]{0,3}|T)", status):
            count = 1
        else:
            raise ImpactError("Git returned an unsupported change status")
        if index + count > len(fields) or any(
            not name
            or name.startswith(b"/")
            or b"\n" in name
            or b"\r" in name
            or any(part in {b".", b".."} for part in name.split(b"/"))
            for name in fields[index : index + count]
        ):
            raise ImpactError("Git returned malformed changed-path data")
        names = tuple(os.fsdecode(encoded) for encoded in fields[index : index + count])
        paths.update(names)
        if status == b"D" or status.startswith(b"R"):
            deletions.add(names[0])
        index += count
    return paths, deletions


def _tools(
    members: tuple[str, ...], *, mode: str, root: Path, paths: set[str] | None = None
) -> tuple[ToolRequirement, ...]:
    paths = set() if paths is None else paths
    declarations = {
        (binary, "required")
        for member in members
        if mode != "derived" or not profiles.LEAVES[member].template_only
        for binary in profiles.LEAVES[member].required_binaries
    } | {
        (binary, "required")
        for member in members
        if mode != "derived" or not profiles.LEAVES[member].template_only
        for binary in profiles.LEAVES[member].optional_binaries
    }
    tools = [ToolRequirement(name, category) for name, category in sorted(declarations)]
    if mode == "template" and {"contract-tests", AFFECTED_REGRESSION} & set(members):
        tools.append(
            ToolRequirement("jsonschema", "required", profiles.JSONSCHEMA_VERSION)
        )
    if any(member in profiles.PYYAML_MEMBERS for member in members):
        tools.append(ToolRequirement("PyYAML", "required", profiles.PYYAML_VERSION))
    if "prettier-format-check" in members:
        tools = [tool for tool in tools if tool.name != "prettier"]
        tools.append(
            ToolRequirement(
                "prettier",
                "required",
                profiles.validation_prettier.pinned_version(root),
            )
        )
    if "final-index-style" in members:
        config = {
            ".pre-commit-config.yaml",
            ".ruff.toml",
            ".prettierrc.json",
            ".prettierignore",
            ".editorconfig",
            ".gitattributes",
        }
        inventory = _git(root, "ls-files", "-z") if paths & config else None
        if paths & config and inventory is None:
            raise ImpactError("staged formatter corpus unavailable")
        all_paths = (
            {os.fsdecode(raw) for raw in inventory.split(b"\0") if raw}
            if inventory is not None
            else paths
        )
        python_scope = (
            all_paths
            if paths & {".pre-commit-config.yaml", ".ruff.toml", ".editorconfig"}
            else paths
        )
        prettier_scope = (
            all_paths
            if paths
            & {
                ".pre-commit-config.yaml",
                ".prettierrc.json",
                ".prettierignore",
                ".editorconfig",
            }
            else paths
        )
        if any(
            path.endswith(".py") and not path.startswith("docs/98.archive/")
            for path in python_scope
        ):
            version = profiles._pinned_ruff_version(root)
            if version is None:
                raise ImpactError("staged Ruff pin unavailable")
            tools.append(ToolRequirement("ruff", "required", version))
        if any(
            not path.startswith("docs/98.archive/")
            and any(
                fnmatch.fnmatch(path, pattern)
                for pattern in profiles.validation_prettier.FORMATTABLE_PATTERNS
            )
            for path in prettier_scope
        ):
            version = profiles.validation_prettier.pinned_version(root)
            if version is None:
                raise ImpactError("staged Prettier pin unavailable")
            tools.append(ToolRequirement("prettier", "required", version))
    manifests = active_stack_manifests(root)
    names = {path.name for path in manifests}
    if "container-validation" in members and (
        any(is_dockerfile(path) for path in manifests)
        or bool(os.environ.get("CONTAINER_IMAGES", "").split())
    ):
        tools.append(ToolRequirement("trivy", "required"))
    if "dependency-audit" in members:
        if names & {"requirements.txt", "pyproject.toml"}:
            tools.append(ToolRequirement("pip-audit", "required", "2.9.0"))
        if "package.json" in names:
            if "package-lock.json" in names:
                tools.append(ToolRequirement("npm", "required"))
            if names & {"pnpm-lock.yaml", "yarn.lock"}:
                tools.append(ToolRequirement("corepack", "required", "0.34.6"))
    return tuple(tools)


def _plan(
    base: str,
    resolved_base: str | None,
    paths: set[str],
    members: tuple[str, ...],
    reasons: tuple[str, ...],
    fallback_profile: str | None,
    mode: str,
    stage: str,
    ordinary_document_only: bool = False,
    candidate: str | None = None,
    application_required: bool = False,
    content_root: Path = profiles.ROOT,
    target_branch: str | None = None,
    affected_tests: tuple[str, ...] = (),
) -> ImpactPlan:
    if mode == "derived":
        members = tuple(
            member for member in members if not profiles.LEAVES[member].template_only
        )
    if mode == "template" and stage == "pr" and target_branch == "main":
        members = tuple(dict.fromkeys((*members, "template-distribution-strict")))
        reasons = (
            *reasons,
            "pr stage: template main target requires strict distribution",
        )
    if stage == "commit" and paths:
        # The staged candidate has one format/style/lint owner per concern.
        # `final-index-style` checks staged whitespace, Python format/lint, and
        # Prettier, while `.pre-commit-config.yaml` owns staged markdownlint,
        # yamllint, and shellcheck hooks so none of them execute twice.
        replaced = {
            "code-style",
            "python-format-check",
            "python-lint-check",
            "prettier-format-check",
            "tracked-markdown-lint",
            "yaml-lint",
            "shell-lint",
        }
        members = tuple(member for member in members if member not in replaced)
        members = tuple(dict.fromkeys((*members, "final-index-style")))
    return ImpactPlan(
        base=base,
        resolved_base=resolved_base,
        input="index" if stage == "commit" else "worktree",
        changed_paths=tuple(sorted(paths)),
        members=members,
        reasons=reasons,
        fallback=fallback_profile is not None,
        fallback_profile=fallback_profile,
        required_tools=_tools(members, mode=mode, root=content_root, paths=paths),
        stage=stage,
        ordinary_document_only=ordinary_document_only,
        candidate=candidate,
        application_required=application_required,
        affected_tests=affected_tests,
    )


def _fallback_members(profile: str, stage: str) -> tuple[str, ...]:
    """Return complete stage-owned leaves for uncertain or global impact."""
    members = profiles.PROFILES[profile]
    if stage == "author":
        return tuple(dict.fromkeys((*members, *profiles.PROFILES["regression"])))
    return tuple(member for member in members if member not in DEFERRED_MEMBERS)


def _ordinary_document(
    path: str,
    registry: object,
    *,
    root: Path,
    allow_missing: bool,
    allow_mapped_policy: bool = False,
) -> bool:
    if not path.endswith((".md", ".mdx")):
        return False
    # Workspace policies are validator input like `.agents/` (ADR-0028).
    if not (
        allow_mapped_policy and path in MAPPED_POLICY_DOCUMENTS
    ) and path.startswith(
        (".agents/", "docs/00.workspace/", "docs/99.templates/", "docs/98.archive/")
    ):
        return False
    matches = [
        profile
        for profile in registry.profiles
        if any(_posix_glob_match(target, path) for target in profile.targets)
    ]
    is_mapped_policy = allow_mapped_policy and path in MAPPED_POLICY_DOCUMENTS
    if (not matches if is_mapped_policy else len(matches) != 1) or any(
        profile.exception_class == "native-format" for profile in matches
    ):
        return False
    candidate = root / path
    current = root
    for segment in Path(path).parts:
        current /= segment
        if current.is_symlink():
            return False
    try:
        metadata = candidate.lstat()
    except FileNotFoundError:
        return allow_missing
    except OSError:
        return False
    if not stat.S_ISREG(metadata.st_mode):
        return False
    # Content defects belong to the selected document checks; they do not
    # turn an unambiguous document path into a repository-wide regression.
    return True


def select_impact(
    base: str,
    *,
    root: Path = profiles.ROOT,
    stage: str = "author",
    prepared: tuple[str, Path] | None = None,
) -> ImpactPlan:
    """Select exact leaves from commit-to-worktree changes, failing closed."""
    if not base or base.startswith("-") or any(ord(char) < 32 for char in base):
        raise ImpactError("--base requires a commit revision")
    if stage not in STAGES:
        raise ImpactError("--stage must be author, commit, or pr")
    candidate = prepared[0] if stage == "commit" and prepared is not None else None
    if stage == "pr":
        head = _git(root, "rev-parse", "--verify", "HEAD^{commit}")
        if head is None or re.fullmatch(rb"[0-9a-f]{40,64}\n", head) is None:
            raise ImpactError("PR candidate commit unavailable")
        candidate = head.decode("ascii").strip()
    if stage == "commit":
        if prepared is not None:
            return _select_impact(
                base,
                root=root,
                content_root=prepared[1],
                stage=stage,
                candidate=candidate,
            )
        with prepared_index(root) as (candidate, snapshot):
            return _select_impact(
                base, root=root, content_root=snapshot, stage=stage, candidate=candidate
            )
    return _select_impact(
        base, root=root, content_root=root, stage=stage, candidate=candidate
    )


def _select_impact(
    base: str, *, root: Path, content_root: Path, stage: str, candidate: str | None
) -> ImpactPlan:
    try:
        identity = profiles.load_identity(content_root)
        mode = identity.workspace_mode
    except (OSError, ValueError, TypeError) as exc:
        raise ImpactError("workspace identity is unavailable") from exc
    branch_bytes = _git(root, "symbolic-ref", "--quiet", "--short", "HEAD")
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    event_target = os.environ.get("GITHUB_BASE_REF", "")
    # A PR is classified by its governed target, including an attached source
    # checkout. An invalid declared target cannot fall back to the source name.
    allowed_pr_targets = {"main"} if mode == "derived" else {"dev", "main"}
    if (
        stage == "pr"
        and event == "pull_request"
        and event_target not in allowed_pr_targets
    ):
        raise ImpactError("PR target branch is unavailable")
    if stage == "pr" and event == "pull_request":
        branch = event_target
    elif branch_bytes is None or not branch_bytes.strip():
        # A detached checkout needs the validated PR event/base pair above.
        raise ImpactError("current branch is unavailable")
    else:
        branch = os.fsdecode(branch_bytes.strip())
    fallback_profile = "release" if mode == "template" and branch == "main" else "full"
    # A missing Git executable or repository cannot establish an empty diff.
    head = _git(root, "rev-parse", "--is-inside-work-tree")
    if head != b"true\n":
        raise ImpactError("Git worktree inventory unavailable")
    resolved = _git(
        root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}"
    )
    unborn = (
        stage == "commit" and base == "HEAD" and resolved is None and unborn_head(root)
    )
    if not unborn and (resolved is None or not resolved.strip()):
        raise ImpactError("--base must resolve to an existing commit")
    resolved_base = None if unborn else os.fsdecode(resolved.strip())
    if stage == "commit":
        # The snapshot index holds the validated candidate; the live index may
        # change before the final identity check.
        changed = _git(
            content_root,
            "diff",
            "--cached",
            "--name-status",
            "-z",
            "-M",
            *(() if unborn else (resolved_base,)),
            "--",
        )
        untracked = b""
    else:
        changed = _git(root, "diff", "--name-status", "-z", "-M", resolved_base, "--")
        untracked = _git(root, "ls-files", "--others", "--exclude-standard", "-z")
    if changed is None or untracked is None:
        raise ImpactError("Git changed-path inventory unavailable")
    try:
        paths, deletions = _paths_from_diff(changed)
    except ImpactError as exc:
        raise ImpactError("Git changed-path inventory malformed") from exc
    paths.update(os.fsdecode(value) for value in untracked.split(b"\0") if value)
    if not paths:
        return _plan(
            base,
            resolved_base,
            paths,
            (),
            (f"{stage} stage: NOT_APPLICABLE (no changed paths)",),
            None,
            mode,
            stage,
            candidate=candidate,
            content_root=content_root,
            target_branch=branch if stage == "pr" and event == "pull_request" else None,
        )
    for path in paths:
        if (
            Path(path).is_absolute()
            or any(part in {".", ".."} for part in path.split("/"))
            or any(ord(char) < 32 for char in path)
        ):
            raise ImpactError("changed path is unsafe")
        current = content_root
        for segment in Path(path).parts:
            current /= segment
            if current.is_symlink():
                raise ImpactError("changed path must not traverse a symlink")
    # Existing top-level surfaces have known static consumers. A new surface
    # needs its mapping in this change rather than an unexplained full suite.
    top_level = (
        _git(root, "ls-files", "--cached", "-z")
        if unborn
        else _git(root, "ls-tree", "--name-only", "-z", resolved_base)
    )
    if top_level is None:
        raise ImpactError("Git validation-surface inventory unavailable")
    known_roots = {
        os.fsdecode(path).split("/", 1)[0] for path in top_level.split(b"\0") if path
    } | {
        "docs",
        "scripts",
        "tests",
        ".agents",
        ".claude",
        ".codex",
        ".github",
        "examples",
        WORKSPACE_PREFIX,
        # Read by the gitleaks pre-commit hook; a release candidate's base
        # (main) can predate it.
        ".gitleaksignore",
    }
    # This derived workspace owns these Producer inputs. Its workflow contract
    # requires the native Producer regression job for the committed candidate.
    if (
        mode == "derived"
        and getattr(identity, "project_name", None) == "hermes-producer-plugin"
    ):
        known_roots.update(
            {
                "LICENSES",
                "REUSE.toml",
                "producer",
                "prompt",
                "source-lock.json",
                "build_review_bundle.py",
                "install_producer_windows.py",
                "producer_transaction_journal.py",
                "producer_transaction_recovery.py",
                "test_build_review_bundle.py",
                "test_install_producer_windows.py",
                "test_producer_transaction_journal.py",
                "test_producer_transaction_recovery.py",
                "test_reuse_licensing.py",
                "test_verify_installed_producer.py",
                "test_verify_review_bundle.py",
                "test_windows_producer_filesystem.py",
                "verify_installed_producer.py",
                "verify_review_bundle.py",
                "windows_producer_filesystem.py",
            }
        )
    manifest_paths = {
        path.relative_to(content_root).as_posix()
        for path in active_stack_manifests(content_root)
    }
    unmapped = tuple(
        sorted(
            path
            for path in paths
            if path.split("/", 1)[0] not in known_roots and path not in manifest_paths
        )
    )
    if unmapped and not active_application_manifests(content_root):
        raise ImpactError(
            "unmapped changed surface requires an owner and check mapping: "
            + ", ".join(repr(path) for path in unmapped)
        )
    if paths:
        current_registry, registry_diagnostics = load_registry_structure(
            content_root / "docs/99.templates/registry.json"
        )
        if (
            current_registry is not None
            and not registry_diagnostics
            and all(
                _ordinary_document(
                    path,
                    current_registry,
                    root=content_root,
                    allow_missing=path in deletions,
                )
                for path in paths
            )
        ):
            content_members = (
                (*DOCUMENT_MEMBERS, "code-style")
                if stage == "author"
                else (*DOCUMENT_MEMBERS, "code-style", "tracked-markdown-lint")
                if stage == "pr"
                else DOCUMENT_MEMBERS
            )
            return _plan(
                base,
                resolved_base,
                paths,
                content_members,
                (
                    f"{stage} stage: every changed path uniquely resolves to a "
                    "current ordinary Markdown profile",
                ),
                None,
                mode,
                stage,
                ordinary_document_only=True,
                candidate=candidate,
                content_root=content_root,
                target_branch=branch,
            )
        if (
            stage == "commit"
            and mode == "derived"
            and current_registry is not None
            and not registry_diagnostics
            and paths & MAPPED_POLICY_DOCUMENTS
            and not (paths & MAPPED_POLICY_DOCUMENTS & deletions)
            and resolved_base is not None
            and all(
                _git(root, "cat-file", "-e", f"{resolved_base}:{path}") == b""
                for path in paths & MAPPED_POLICY_DOCUMENTS
            )
            and all(
                _ordinary_document(
                    path,
                    current_registry,
                    root=content_root,
                    allow_missing=path in deletions,
                    allow_mapped_policy=True,
                )
                for path in paths
            )
        ):
            return _plan(
                base,
                resolved_base,
                paths,
                (
                    *DOCUMENT_MEMBERS,
                    "workspace-paths",
                    "doc-readiness",
                    "doc-governance",
                    "tracked-markdown-lint",
                ),
                ("commit stage: mapped policy documents and ordinary documents",),
                None,
                mode,
                stage,
                candidate=candidate,
                application_required=_active_application(content_root),
                content_root=content_root,
                target_branch=branch,
            )
    if mode == "derived":
        producer_roots = {
            "LICENSES",
            "REUSE.toml",
            "producer",
            "prompt",
            "source-lock.json",
            "build_review_bundle.py",
            "install_producer_windows.py",
            "producer_transaction_journal.py",
            "producer_transaction_recovery.py",
            "test_build_review_bundle.py",
            "test_install_producer_windows.py",
            "test_producer_transaction_journal.py",
            "test_producer_transaction_recovery.py",
            "test_reuse_licensing.py",
            "test_verify_installed_producer.py",
            "test_verify_review_bundle.py",
            "test_windows_producer_filesystem.py",
            "verify_installed_producer.py",
            "verify_review_bundle.py",
            "windows_producer_filesystem.py",
        }
        if (
            getattr(identity, "project_name", None) == "hermes-producer-plugin"
            and paths
            and all(
                path.split("/", 1)[0] in producer_roots
                or path.startswith("tests/application/producer/")
                for path in paths
            )
        ):
            narrow: list[str] = ["workspace-paths", "code-style"]
            if any(path.endswith(".py") for path in paths):
                narrow.extend(["python-format-check", "python-lint-check"])
            if any(path.endswith((".yaml", ".yml")) for path in paths):
                narrow.append("yaml-lint")
            if any(
                any(
                    fnmatch.fnmatch(path, pattern)
                    for pattern in profiles.validation_prettier.FORMATTABLE_PATTERNS
                )
                for path in paths
            ):
                narrow.append("prettier-format-check")
            return _plan(
                base,
                resolved_base,
                paths,
                tuple(dict.fromkeys(narrow)),
                (
                    f"{stage} stage: derived Producer-only change selects "
                    "affected code/style checks",
                ),
                None,
                mode,
                stage,
                candidate=candidate,
                application_required=_active_application(content_root),
                content_root=content_root,
                target_branch=branch,
            )
        return _plan(
            base,
            resolved_base,
            paths,
            _fallback_members("full", stage),
            (f"{stage} stage: derived workspace requires conservative validation",),
            "full",
            mode,
            stage,
            candidate=candidate,
            application_required=_active_application(content_root),
            content_root=content_root,
            target_branch=branch,
        )
    if mode == "template" and branch == "main":
        return _plan(
            base,
            resolved_base,
            paths,
            _fallback_members("release", stage),
            (f"{stage} stage: template main branch requires release scope",),
            "release",
            mode,
            stage,
            candidate=candidate,
            application_required=_active_application(content_root),
            content_root=content_root,
            target_branch=branch,
        )
    registry, diagnostics = load_registry_structure(
        content_root / "docs/99.templates/registry.json"
    )
    if registry is None or diagnostics:
        return _plan(
            base,
            resolved_base,
            paths,
            _fallback_members(fallback_profile, stage),
            (f"{stage} stage: current document Registry unavailable",),
            fallback_profile,
            mode,
            stage,
            candidate=candidate,
            application_required=_active_application(content_root),
            content_root=content_root,
            target_branch=branch,
        )
    unknown = tuple(
        sorted(
            path
            for path in paths
            if not _ordinary_document(
                path, registry, root=content_root, allow_missing=path in deletions
            )
        )
    )
    if unknown:
        reasons = (
            f"{stage} stage: non-document or global-impact path: "
            + ", ".join(repr(path) for path in unknown),
        )
        members = _fallback_members(fallback_profile, stage)
        affected: tuple[str, ...] = ()
        if stage == "author" and mode == "template" and set(unknown) == paths:
            # A bounded Python change runs the test modules its import and
            # invocation closure reaches instead of the whole regression. A
            # diff that also changes documents keeps the whole regression,
            # since tests also read the current document corpus.
            tracked = _git(
                root,
                "ls-tree",
                "-r",
                "-z",
                "--name-only",
                resolved_base,
                "--",
                *unknown,
            )
            # An added or removed path changes the file set that repository
            # listings observe, so it cannot be bounded by contents.
            file_set_changes = deletions | (
                set(unknown) - set(os.fsdecode(tracked or b"").split("\0"))
            )
            affected = (
                affected_test_modules(unknown, file_set_changes, content_root) or ()
            )
        if affected:
            members = tuple(
                AFFECTED_REGRESSION if member == "contract-tests" else member
                for member in members
            )
            reasons = (
                *reasons,
                f"{stage} stage: regression narrowed to {len(affected)} test "
                "modules in the changed Python closure",
            )
        return _plan(
            base,
            resolved_base,
            paths,
            members,
            reasons,
            fallback_profile,
            mode,
            stage,
            candidate=candidate,
            application_required=_active_application(content_root),
            content_root=content_root,
            target_branch=branch,
            affected_tests=affected,
        )
    members = (
        (*DOCUMENT_MEMBERS, "code-style")
        if paths and stage == "author"
        else (*DOCUMENT_MEMBERS, "code-style", "tracked-markdown-lint")
        if paths and stage == "pr"
        else DOCUMENT_MEMBERS
        if paths
        else ()
    )
    reasons = (
        (
            f"{stage} stage: all changed paths uniquely resolve to current ordinary Markdown profiles",
        )
        if paths
        else (f"{stage} stage: no changed paths",)
    )
    return _plan(
        base,
        resolved_base,
        paths,
        members,
        reasons,
        None,
        mode,
        stage,
        candidate=candidate,
        content_root=content_root,
        target_branch=branch,
    )


def _active_application(root: Path) -> bool:
    """Use the active stack manifest contract, excluding template examples."""
    return bool(active_application_manifests(root))
