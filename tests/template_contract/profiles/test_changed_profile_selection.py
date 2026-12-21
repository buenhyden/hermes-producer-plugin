"""Impact selection is based on real staged, unstaged and untracked Git paths."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/validation"))
import validation_impact as impact  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts/lib"))
import stack_discovery  # noqa: E402
from task_proof import _origin_github_repository  # noqa: E402

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ("scripts/lib", "scripts/validation")

DOCUMENT_MEMBERS = (
    "document-contract-all",
    "cross-links",
    "document-relations",
    "lifecycle-corpus",
    "lifecycle-transitions",
)
SPEC_TEXT = (
    '---\ntitle: "Fixture"\nversion: "1.0.0"\ntype: "sdlc/spec"\n'
    'status: "draft"\nowner: "Fixture"\nupdated: "2026-10-06"\n'
    'layer: "specs"\nartifact_id: "SPEC-0999"\n---\n# Fixture\n'
)


def git(root: Path, *arguments: str) -> None:
    subprocess.run(
        ["git", "-C", str(root), *arguments],
        check=True,
        capture_output=True,
        text=True,
    )


def write(root: Path, path: str, content: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


class ChangedProfileSelectionTests(unittest.TestCase):
    def test_derived_commit_selects_mapped_policy_document_checks_only(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "main")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
            policy = "docs/00.workspace/03.process/0003-git-workflow.md"
            environment = (
                "docs/00.workspace/05.environment/0001-environment-readiness.md"
            )
            spec = "docs/03.specs/0999-fixture/spec.md"
            write(root, policy, "initial policy\n")
            write(root, environment, "initial environment\n")
            write(root, spec, SPEC_TEXT)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            )
            write(root, policy, "changed policy\n")
            write(root, environment, "changed environment\n")
            write(root, spec, SPEC_TEXT + "changed\n")
            git(root, "add", policy, environment, spec)
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="derived"),
            ):
                plan = impact.select_impact("HEAD", root=root, stage="commit")
            self.assertFalse(plan.fallback)
            self.assertFalse(plan.ordinary_document_only)
            self.assertTrue(
                {
                    "document-contract-all",
                    "cross-links",
                    "lifecycle-transitions",
                    "doc-readiness",
                    "doc-governance",
                    "final-index-style",
                }.issubset(plan.members)
            )
            self.assertNotIn("shell-lint", plan.members)
            self.assertNotIn("container-validation", plan.members)
            with (
                patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="derived"),
                ),
                patch.dict(
                    os.environ, {"GITHUB_EVENT_NAME": "", "GITHUB_BASE_REF": ""}
                ),
            ):
                self.assertTrue(
                    impact.select_impact("HEAD", root=root, stage="author").fallback
                )
                self.assertTrue(
                    impact.select_impact("HEAD", root=root, stage="pr").fallback
                )
            unknown = "docs/00.workspace/04.quality/0001-approval-boundaries.md"
            write(root, unknown, "unmapped policy\n")
            git(root, "add", unknown)
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="derived"),
            ):
                self.assertTrue(
                    impact.select_impact("HEAD", root=root, stage="commit").fallback
                )
            git(root, "rm", "-q", "--cached", unknown)
            (root / unknown).unlink()
            git(root, "rm", "-q", "-f", policy)
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="derived"),
            ):
                self.assertTrue(
                    impact.select_impact("HEAD", root=root, stage="commit").fallback
                )

    def test_empty_diff_is_not_applicable_in_each_workspace_mode(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            write(root, "fixture.txt", "initial\n")
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            )
            for mode in ("template", "derived"):
                for branch in ("dev", "main"):
                    git(root, "branch", "-M", branch)
                    for stage in ("author", "commit", "pr"):
                        with (
                            self.subTest(mode=mode, branch=branch, stage=stage),
                            patch.object(
                                impact.profiles,
                                "load_identity",
                                return_value=SimpleNamespace(workspace_mode=mode),
                            ),
                        ):
                            plan = impact.select_impact("HEAD", root=root, stage=stage)
                            self.assertEqual((), plan.changed_paths)
                            self.assertEqual((), plan.members)
                            self.assertEqual((), plan.required_tools)
                            self.assertFalse(plan.fallback)
                            with self.assertRaises(impact.ImpactError):
                                impact.select_impact(
                                    "missing-base", root=root, stage=stage
                                )

    def test_diff_parser_rejects_traversal_and_control_paths(self) -> None:
        for path in (b"../outside.md", b"docs/../outside.md", b"docs/x\r.md"):
            with self.subTest(path=path), self.assertRaises(impact.ImpactError):
                impact._paths_from_diff(b"M\0" + path + b"\0")

    def test_prepared_index_preserves_only_validated_github_origin(self) -> None:
        for origin, expected in (
            ("https://github.com/acme/project.git", ("acme", "project")),
            ("git@github.com:acme/project.git", ("acme", "project")),
            (
                "https://user:token@github.com/acme/project.git",  # pragma: allowlist secret; synthetic rejected-origin fixture
                None,
            ),
            ("https://example.invalid/acme/project.git", None),
        ):
            with (
                self.subTest(origin=origin),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                git(root, "init", "-q")
                write(root, "fixture.txt", "initial\n")
                git(root, "add", "fixture.txt")
                git(
                    root,
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "commit",
                    "-qm",
                    "initial",
                )
                git(root, "remote", "add", "origin", origin)
                write(root, "fixture.txt", "staged\n")
                git(root, "add", "fixture.txt")
                with impact.prepared_index(root) as (_, snapshot):
                    self.assertEqual(expected, _origin_github_repository(snapshot))
                self.assertEqual(
                    origin,
                    subprocess.run(
                        [
                            "git",
                            "-C",
                            str(root),
                            "config",
                            "--local",
                            "--get",
                            "remote.origin.url",
                        ],
                        check=True,
                        capture_output=True,
                        text=True,
                    ).stdout.strip(),
                )

    def test_prepared_index_rejects_origin_identity_change_during_validation(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            write(root, "fixture.txt", "initial\n")
            git(root, "add", "fixture.txt")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "initial",
            )
            git(root, "remote", "add", "origin", "https://github.com/acme/project.git")
            with self.assertRaisesRegex(impact.ImpactError, "origin identity changed"):
                with impact.prepared_index(root):
                    git(
                        root,
                        "remote",
                        "set-url",
                        "origin",
                        "https://github.com/acme/other.git",
                    )

    def test_prepared_index_allows_stat_refresh_and_rejects_staged_change(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            write(root, "fixture.txt", "initial\n")
            git(root, "add", "fixture.txt")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "initial",
            )
            write(root, "fixture.txt", "staged\n")
            git(root, "add", "fixture.txt")
            index = root / ".git/index"
            with impact.prepared_index(root):
                before = index.read_bytes()
                # A concurrent `git status` refreshes only the stat cache.
                stamp = (root / "fixture.txt").stat().st_mtime + 5
                os.utime(root / "fixture.txt", (stamp, stamp))
                git(root, "status", "--porcelain")
                self.assertNotEqual(before, index.read_bytes())
            changed = "source index, refs, or origin identity changed"
            with self.assertRaisesRegex(impact.ImpactError, changed):
                with impact.prepared_index(root):
                    write(root, "fixture.txt", "unvalidated\n")
                    git(root, "add", "fixture.txt")
            with self.assertRaisesRegex(impact.ImpactError, changed):
                with impact.prepared_index(root):
                    git(root, "update-index", "--chmod=+x", "fixture.txt")
            git(root, "update-index", "--chmod=-x", "fixture.txt")
            # Selection reads the validated candidate, not a later live index.
            plans = []
            with (
                patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="template"),
                ),
                self.assertRaisesRegex(impact.ImpactError, changed),
            ):
                with impact.prepared_index(root) as prepared:
                    write(root, "other.txt", "late\n")
                    git(root, "add", "other.txt")
                    plans.append(
                        impact.select_impact(
                            "HEAD", root=root, stage="commit", prepared=prepared
                        )
                    )
            self.assertEqual(("fixture.txt",), plans[0].changed_paths)

    def test_final_index_style_declares_only_applicable_staged_formatters(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            shutil.copyfile(
                ROOT / ".pre-commit-config.yaml", root / ".pre-commit-config.yaml"
            )
            for name in ("README.md", "app.py", "data.json"):
                write(root, name, "fixture\n")
            git(root, "add", ".")

            def tools(paths: set[str]) -> dict[str, str | None]:
                return {
                    tool.name: tool.version
                    for tool in impact._tools(
                        ("final-index-style",), mode="template", root=root, paths=paths
                    )
                }

            self.assertFalse({"ruff", "prettier"} & tools({"README.md"}).keys())
            self.assertEqual({"ruff": "0.16.6"}, tools({"app.py"}))
            self.assertEqual({"prettier": "3.8.3"}, tools({"data.json"}))
            self.assertEqual(
                {"ruff": "0.16.6", "prettier": "3.8.3"},
                tools({".pre-commit-config.yaml"}),
            )

    def test_nested_examples_and_build_are_active_like_shell_discovery(self) -> None:
        """Only top-level template output roots are excluded from app discovery."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in (
                "apps/examples/package.json",
                "apps/build/package.json",
                "examples/package.json",
                "build/package.json",
            ):
                write(root, name, "{}\n")
            bash = "bash"
            convert = 'source "$1"; cd "$2"; '
            if os.name == "nt":
                bash = str(
                    Path(os.environ.get("ProgramFiles", "C:/Program Files"))
                    / "Git/bin/bash.exe"
                )
                convert = 'source "$(cygpath -u "$1")"; cd "$(cygpath -u "$2")"; '
            shell = subprocess.run(
                [
                    bash,
                    "-c",
                    convert
                    + 'stack_discovery_find_stack_manifests "$PWD" | while IFS= read -r p; do printf "%s\\n" "${p#"$PWD"/}"; done',
                    "_",
                    str(ROOT / "scripts/lib/stack-discovery.sh"),
                    str(root),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            shell_paths = set(shell.stdout.splitlines())
            python_paths = {
                path.relative_to(root).as_posix()
                for path in stack_discovery.active_application_manifests(root)
            }
            self.assertEqual(
                {"apps/examples/package.json", "apps/build/package.json"},
                shell_paths,
            )
            self.assertEqual(shell_paths, python_paths)
            self.assertTrue(impact._active_application(root))

    def test_dockerfile_only_does_not_require_application_verification(self) -> None:
        """Container scanning is separate from application tests and coverage."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertFalse(impact._active_application(root))
            write(root, "Dockerfile", "FROM scratch\n")
            self.assertFalse(impact._active_application(root))
            write(root, "package.json", "{}\n")
            self.assertTrue(impact._active_application(root))
            (root / "package.json").unlink()
            write(root, "requirements.txt", "example==1.0\n")
            self.assertTrue(impact._active_application(root))

    def test_selected_tool_requirements_follow_active_stack_manifests(self) -> None:
        """Optional ecosystem tools are selected only for real active inputs."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            members = ("dependency-audit", "container-validation")

            def names() -> set[str]:
                return {
                    tool.name
                    for tool in impact._tools(members, mode="template", root=root)
                }

            absent = names()
            self.assertFalse({"pip-audit", "npm", "corepack", "trivy"} & absent)
            write(root, "requirements.txt", "example==1.0\n")
            write(root, "Dockerfile", "FROM scratch\n")
            python_container = names()
            self.assertIn("pip-audit", python_container)
            self.assertIn("trivy", python_container)
            self.assertNotIn("npm", python_container)
            self.assertNotIn("corepack", python_container)
            write(root, "package.json", "{}\n")
            write(root, "pnpm-lock.yaml", "lockfileVersion: '9.0'\n")
            self.assertIn("corepack", names())
            self.assertNotIn("npm", names())
            write(root, "package-lock.json", "{}\n")
            self.assertIn("npm", names())

    def test_commit_plan_uses_staged_document_even_when_worktree_is_malformed(
        self,
    ) -> None:
        """An unstaged edit must not turn a valid index candidate into a fallback."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
            path = "docs/03.specs/0999-fixture/spec.md"
            write(root, path, SPEC_TEXT)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            )
            write(root, path, SPEC_TEXT + "staged prose\n")
            git(root, "add", path)
            write(root, path, "broken unstaged frontmatter\n")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                plan = impact.select_impact("HEAD", root=root, stage="commit")
            self.assertEqual("index", plan.input)
            self.assertEqual((path,), plan.changed_paths)
            self.assertTrue(plan.ordinary_document_only)
            self.assertFalse(plan.fallback)
            self.assertEqual(1, plan.members.count("final-index-style"))

    def test_native_commit_modes_validate_the_index_git_actually_commits(self) -> None:
        """Automatic staging and path-limited commits use a temporary Git index."""
        path = "docs/03.specs/0999-fixture/spec.md"
        for flags, stage_other in ((("-a",), False), (("--", path), True)):
            with (
                self.subTest(flags=flags),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                git(root, "init", "-q", "-b", "dev")
                git(root, "config", "user.name", "Fixture")
                git(root, "config", "user.email", "fixture@example.invalid")
                for name in (
                    ".project-template.json",
                    "docs/99.templates/registry.json",
                ):
                    write(root, name, (ROOT / name).read_text(encoding="utf-8"))
                write(root, path, SPEC_TEXT)
                write(root, "other.txt", "unrelated baseline\n")
                git(root, "add", ".")
                git(root, "commit", "-qm", "fixture")

                hook_code = f"""
import contextlib
import io
import json
import os
import sys
from pathlib import Path
sys.path.insert(0, {str(ROOT / "scripts/validation")!r})
import final_index_style
import validation_impact as impact
root = Path.cwd()
with impact.prepared_index(root) as prepared:
    plan = impact.select_impact("HEAD", root=root, stage="commit", prepared=prepared)
    impact.verify_prepared_index(prepared[1], prepared[0])
    contents = (prepared[1] / {path!r}).read_text(encoding="utf-8")
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    style = final_index_style.check(root)
print(json.dumps([list(plan.changed_paths), contents, style]))
"""
                hook = root / ".git/hooks/pre-commit"
                hook.write_text(
                    f"#!/bin/sh\n{shlex.quote(sys.executable)} -B -c "
                    f"{shlex.quote(hook_code)} > .git/validation.json\n",
                    encoding="utf-8",
                )
                hook.chmod(0o755)
                if stage_other:
                    write(root, "other.txt", "unrelated staged change\n")
                    git(root, "add", "other.txt")
                candidate = SPEC_TEXT + "native candidate trailing space \n"
                write(root, path, candidate)
                git(root, "commit", "-qm", "native candidate", *flags)
                observed = json.loads(
                    (root / ".git/validation.json").read_text(encoding="utf-8")
                )
                self.assertEqual([[path], candidate, 1], observed)

    def test_unstaged_registry_edit_does_not_change_commit_classification(self) -> None:
        """The index candidate must use its own document rules."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
            path = "docs/03.specs/0999-fixture/spec.md"
            write(root, path, SPEC_TEXT)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            )
            write(root, path, SPEC_TEXT + "staged prose\n")
            git(root, "add", path)
            registry.write_text("invalid unstaged registry\n", encoding="utf-8")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                plan = impact.select_impact("HEAD", root=root, stage="commit")
            self.assertEqual("index", plan.input)
            self.assertTrue(plan.ordinary_document_only)
            self.assertFalse(plan.fallback)

    def test_phase_specific_document_selection_includes_pr_lint_and_style(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
            path = "docs/03.specs/0999-fixture/spec.md"
            write(root, path, SPEC_TEXT)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-q",
                "-m",
                "fixture",
            )
            write(root, path, SPEC_TEXT + "changed\n")
            git(root, "add", path)
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                author = impact.select_impact("HEAD", root=root, stage="author")
                commit = impact.select_impact("HEAD", root=root, stage="commit")
                pr = impact.select_impact("HEAD", root=root, stage="pr")
            self.assertEqual(
                set(DOCUMENT_MEMBERS) | {"code-style"}, set(author.members)
            )
            self.assertEqual(
                set(DOCUMENT_MEMBERS) | {"final-index-style"}, set(commit.members)
            )
            self.assertEqual(
                set(DOCUMENT_MEMBERS) | {"tracked-markdown-lint", "code-style"},
                set(pr.members),
            )
            self.assertIs(pr.as_dict()["ordinary_document_only"], True)
            self.assertIn(
                ("PyYAML", "required", "6.0.1"),
                {(tool.name, tool.kind, tool.version) for tool in pr.required_tools},
            )
            self.assertIn("cross-links", pr.members)
            with (
                patch.dict("os.environ", {"GITHUB_ACTIONS": "true"}),
                patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="template"),
                ),
            ):
                hosted_author = impact.select_impact("HEAD", root=root, stage="author")
            self.assertIn("cross-links", hosted_author.members)
            self.assertFalse(commit.fallback)
            self.assertEqual(1, pr.members.count("document-relations"))
            self.assertNotIn("doc-readiness", pr.members)
            self.assertNotIn("contract-tests", pr.members)
            self.assertFalse(
                {"jsonschema", "rsync"} & {tool.name for tool in commit.required_tools}
            )
            git(root, "branch", "-M", "main")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                main_pr = impact.select_impact("HEAD", root=root, stage="pr")
            self.assertIsNone(main_pr.fallback_profile)
            self.assertEqual(
                set(DOCUMENT_MEMBERS)
                | {
                    "tracked-markdown-lint",
                    "code-style",
                    "template-distribution-strict",
                },
                set(main_pr.members),
            )
            self.assertEqual(1, main_pr.members.count("template-distribution-strict"))
            self.assertIs(main_pr.as_dict()["ordinary_document_only"], True)
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="derived"),
            ):
                derived_pr = impact.select_impact("HEAD", root=root, stage="pr")
            self.assertIsNone(derived_pr.fallback_profile)
            self.assertEqual(
                set(DOCUMENT_MEMBERS) | {"tracked-markdown-lint", "code-style"},
                set(derived_pr.members),
            )
            self.assertIs(derived_pr.as_dict()["ordinary_document_only"], True)

    def test_selected_document_checks_require_pinned_yaml_before_execution(
        self,
    ) -> None:
        with patch.object(
            impact.profiles.importlib,
            "import_module",
            side_effect=ImportError("No module named 'yaml'"),
        ):
            self.assertEqual(
                1,
                impact.profiles.check_selected_prerequisites(("document-relations",)),
            )

    def test_selected_document_relation_leaf_rejects_staged_archive_authority(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            for name in (
                ".project-template.json",
                "docs/99.templates/registry.json",
            ):
                write(root, name, (ROOT / name).read_text(encoding="utf-8"))
            # The leaf imports sibling validators (documents.py) and scripts/lib.
            for tree in ("scripts/lib", "scripts/validation"):
                shutil.copytree(
                    ROOT / tree,
                    root / tree,
                    ignore=shutil.ignore_patterns("__pycache__"),
                )
            path = "docs/03.specs/0999-fixture/spec.md"
            body = (
                "\n## References\n\n### Normative and Evidence\n\n"
                "| Requirement ID | Architecture ID | Acceptance ID | Verification ID |\n"
                "| --- | --- | --- | --- |\n"
                "| REQ-0999-FR-0001 | {authority} | AC-0999-01 | V-0999-01 |\n"
            )
            current = SPEC_TEXT + body.format(authority="AD-0999")
            write(root, path, current)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qm",
                "fixture",
            )
            archived = "[Former authority](/docs/98.archive/01.superseded/removed.md)"
            write(root, path, SPEC_TEXT + body.format(authority=archived))
            git(root, "add", path)
            write(root, path, current)

            with impact.prepared_index(root) as prepared:
                plan = impact.select_impact(
                    "HEAD", root=root, stage="commit", prepared=prepared
                )
                self.assertTrue(plan.ordinary_document_only)
                self.assertIn("document-relations", plan.members)
                self.assertNotIn("doc-readiness", plan.members)
                self.assertNotIn("contract-tests", plan.members)
                leaf = impact.profiles.LEAVES["document-relations"]
                result = subprocess.run(
                    (sys.executable, *leaf.argv[1:]),
                    cwd=prepared[1],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertIn(
                    "cites archived docs/98.archive/01.superseded/removed.md",
                    result.stdout,
                )

    def test_commit_phase_rename_delete_and_untracked_paths_remain_conservative(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
            shutil.copyfile(
                ROOT / ".pre-commit-config.yaml", root / ".pre-commit-config.yaml"
            )
            old = "docs/03.specs/0999-old/spec.md"
            gone = "docs/03.specs/0998-gone/spec.md"
            new = "docs/03.specs/0997-new/spec.md"
            for path in (old, gone):
                write(root, path, SPEC_TEXT)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-q",
                "-m",
                "fixture",
            )
            (root / new).parent.mkdir(parents=True)
            (root / old).rename(root / new)
            (root / gone).unlink()
            git(root, "add", "-A")
            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                plan = impact.select_impact("HEAD", root=root, stage="commit")
                self.assertFalse(plan.fallback, plan.reasons)
                self.assertEqual({old, gone, new}, set(plan.changed_paths))
                self.assertIn("lifecycle-transitions", plan.members)
                write(root, "scripts/validation/unknown.py", "# unknown impact\n")
                unstaged = impact.select_impact("HEAD", root=root, stage="commit")
                self.assertEqual(set(plan.changed_paths), set(unstaged.changed_paths))
                self.assertFalse(unstaged.fallback)
                git(root, "add", "scripts/validation/unknown.py")
                fallback = impact.select_impact("HEAD", root=root, stage="commit")
                self.assertEqual(1, fallback.members.count("final-index-style"))
                self.assertFalse(
                    {"code-style", "python-format-check", "prettier-format-check"}
                    & set(fallback.members)
                )
                self.assertEqual("full", fallback.fallback_profile)
                self.assertIn("script-inventory", fallback.members)
                self.assertIn("github-workflows", fallback.members)
                self.assertIn("doc-readiness", fallback.members)
                self.assertNotIn("document-relations", fallback.members)
                self.assertNotIn("contract-tests", fallback.members)
                self.assertNotIn("document-lifecycle-tests", fallback.members)
                self.assertIs(fallback.as_dict()["ordinary_document_only"], False)
                with patch.dict("os.environ", {"GITHUB_ACTIONS": "true"}):
                    hosted_fallback = impact.select_impact(
                        "HEAD", root=root, stage="author"
                    )
                self.assertIn("cross-links", hosted_fallback.members)
                with self.assertRaises(impact.ImpactError):
                    impact.select_impact("missing-ref", root=root, stage="commit")
                git(root, "branch", "-M", "main")
                main = impact.select_impact("HEAD", root=root, stage="commit")
                self.assertEqual("release", main.fallback_profile)
                self.assertIn("template-distribution-strict", main.members)
                self.assertNotIn("contract-tests", main.members)
                self.assertNotIn("secret-scan", main.members)

    def test_ordinary_document_rename_delete_staged_unstaged_and_untracked(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git(root, "init", "-q")
            git(root, "branch", "-M", "dev")
            registry = root / "docs/99.templates/registry.json"
            registry.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "docs/99.templates/registry.json", registry)
            before = "docs/03.specs/0999-before/spec.md"
            after = "docs/03.specs/0999-after/spec.md"
            modified = "docs/03.specs/0998-modified/spec.md"
            deleted = "docs/03.specs/0997-deleted/spec.md"
            untracked = "docs/03.specs/0996-new/spec.md"
            for path in (before, modified, deleted):
                write(root, path, SPEC_TEXT)
            git(root, "add", ".")
            git(
                root,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-q",
                "-m",
                "fixture",
            )
            (root / after).parent.mkdir(parents=True)
            (root / before).rename(root / after)
            (root / deleted).unlink()
            write(root, modified, SPEC_TEXT + "staged\n")
            git(root, "add", modified)
            write(root, modified, SPEC_TEXT + "staged and unstaged\n")
            write(root, untracked, SPEC_TEXT)

            with patch.object(
                impact.profiles,
                "load_identity",
                return_value=SimpleNamespace(workspace_mode="template"),
            ):
                plan = impact.select_impact("HEAD", root=root)
                self.assertFalse(plan.fallback, plan.reasons)
                self.assertEqual(
                    set(DOCUMENT_MEMBERS) | {"code-style"}, set(plan.members)
                )
                self.assertEqual(1, plan.members.count("document-relations"))
                self.assertNotIn("contract-tests", plan.members)
                self.assertFalse(
                    {"jsonschema", "rsync"}
                    & {tool.name for tool in plan.required_tools}
                )
                self.assertEqual(
                    tuple(sorted((before, after, modified, deleted, untracked))),
                    plan.changed_paths,
                )
                parsed_registry, registry_diagnostics = impact.load_registry_structure(
                    registry
                )
                self.assertIsNotNone(parsed_registry, registry_diagnostics)
                spec_profile = next(
                    profile
                    for profile in parsed_registry.profiles
                    if profile.id == "sdlc:spec"
                )
                ambiguous_registry = replace(
                    parsed_registry,
                    profiles=(*parsed_registry.profiles, spec_profile),
                )
                with patch.object(
                    impact,
                    "load_registry_structure",
                    return_value=(ambiguous_registry, []),
                ):
                    ambiguous = impact.select_impact("HEAD", root=root)
                self.assertEqual("full", ambiguous.fallback_profile)
                self.assertEqual(1, ambiguous.members.count("contract-tests"))
                write(root, untracked, "# missing frontmatter\n")
                malformed = impact.select_impact("HEAD", root=root)
                self.assertIsNone(malformed.fallback_profile)
                self.assertNotIn("contract-tests", malformed.members)
                self.assertTrue(malformed.ordinary_document_only)
                write(root, untracked, SPEC_TEXT)
                link = root / "docs/03.specs/0995-symlink/spec.md"
                link.parent.mkdir(parents=True)
                link.symlink_to(root / untracked)
                with self.assertRaisesRegex(impact.ImpactError, "symlink"):
                    impact.select_impact("HEAD", root=root)
                link.unlink()
                with patch.object(
                    impact.profiles,
                    "load_identity",
                    return_value=SimpleNamespace(workspace_mode="derived"),
                ):
                    derived = impact.select_impact("HEAD", root=root)
                self.assertIsNone(derived.fallback_profile)
                self.assertEqual(
                    set(DOCUMENT_MEMBERS) | {"code-style"}, set(derived.members)
                )
                self.assertIs(derived.as_dict()["ordinary_document_only"], True)
                write(root, "scripts/validation/new.py", "# code\n")
                global_plan = impact.select_impact("HEAD", root=root)
                self.assertTrue(global_plan.fallback)
                self.assertEqual("full", global_plan.fallback_profile)
                self.assertLessEqual(
                    set(impact.profiles.PROFILES["full"]), set(global_plan.members)
                )
                self.assertEqual(1, global_plan.members.count("contract-tests"))
                self.assertIn(
                    "jsonschema", {tool.name for tool in global_plan.required_tools}
                )
                with self.assertRaises(impact.ImpactError):
                    impact.select_impact("missing-ref", root=root)
                git(root, "branch", "-M", "main")
                main_plan = impact.select_impact("HEAD", root=root)
                self.assertEqual("release", main_plan.fallback_profile)
                self.assertEqual(1, main_plan.members.count("contract-tests"))
                git(root, "checkout", "--detach", "-q", "HEAD")
                with self.assertRaises(impact.ImpactError):
                    impact.select_impact("HEAD", root=root)


if __name__ == "__main__":
    unittest.main()
