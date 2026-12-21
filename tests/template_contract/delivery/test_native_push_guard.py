"""The native pre-push wrapper sees every pushed ref, deletions included."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/harness/protected-branch-push.py"
WRAPPER = ROOT / "scripts/harness/git-hooks/pre-push"
Z40, SHA = "0" * 40, "a" * 40


def guard(stdin: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "PRE_COMMIT_REMOTE_BRANCH"}
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=stdin,
        capture_output=True,
        text=True,
        env=env,
    )


class StdinTests(unittest.TestCase):
    def test_refused(self) -> None:
        for stdin in (
            f"refs/heads/w {SHA} refs/heads/w {Z40}\nrefs/heads/main {SHA} refs/heads/main {SHA}\n",
            f"refs/heads/main {SHA} refs/heads/main {Z40}\nrefs/heads/feature {SHA} refs/heads/feature {Z40}\n",
            f"(delete) {Z40} refs/heads/main {SHA}\n",
        ):
            with self.subTest(stdin=stdin):
                self.assertEqual(1, guard(stdin).returncode)

    def test_allowed(self) -> None:
        for ref in ("refs/heads/w", "refs/tags/v1"):
            self.assertEqual(0, guard(f"{ref} {SHA} {ref} {Z40}\n").returncode)
        # Main-only GitHub Flow protects refs/heads/main: deleting another
        # remote ref is not refused here.
        for ref in ("refs/heads/w", "refs/tags/v1"):
            self.assertEqual(0, guard(f"(delete) {Z40} {ref} {SHA}\n").returncode)


class StdinAuthorityTests(unittest.TestCase):
    """M3: a caller's PRE_COMMIT_REMOTE_BRANCH cannot hide the real ref lines."""

    def test_stdin_wins_over_an_exported_remote_branch(self) -> None:
        env = dict(os.environ, PRE_COMMIT_REMOTE_BRANCH="refs/heads/x")
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=f"refs/heads/w {SHA} refs/heads/main {Z40}\n",
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(1, result.returncode, result.stderr)

    def test_the_environment_still_counts_without_stdin(self) -> None:
        env = dict(os.environ, PRE_COMMIT_REMOTE_BRANCH="refs/heads/main")
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input="",
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(1, result.returncode)


class StdinValidationTests(unittest.TestCase):
    def test_malformed_records_fail_closed(self) -> None:
        valid = f"refs/heads/w {SHA} refs/heads/w {Z40}\n"
        protected = f"refs/heads/w {SHA} refs/heads/main {Z40}\n"
        for stdin in (
            "refs/heads/w\n",
            valid.rstrip() + " unexpected\n",
            "\n",
            valid + "malformed\n",
            protected + "malformed\n",
        ):
            with self.subTest(stdin=stdin):
                result = guard(stdin)
                self.assertEqual(2, result.returncode, result.stderr)
                self.assertIn("ERROR: push guard:", result.stderr)

    def test_invalid_object_ids_fail_closed(self) -> None:
        for field in (1, 3):
            for invalid in ("a" * 39, "a" * 41, "g" * 40, "private-value"):
                with self.subTest(field=field, invalid=invalid):
                    local_oid = invalid if field == 1 else SHA
                    remote_oid = invalid if field == 3 else Z40
                    result = guard(
                        f"refs/heads/w {local_oid} refs/heads/w {remote_oid}\n"
                    )
                    self.assertEqual(2, result.returncode, result.stderr)
                    self.assertIn("ERROR: push guard:", result.stderr)
                    self.assertNotIn(invalid, result.stderr)

    def test_empty_input_and_sha256_updates_remain_valid(self) -> None:
        self.assertEqual(0, guard("").returncode)
        sha, zero = "a" * 64, "0" * 64
        for stdin in (
            f"refs/heads/w {sha} refs/heads/w {zero}\n",
            f"(delete) {zero} refs/heads/w {sha}\n",
            (
                f"refs/heads/w {sha} refs/heads/w {zero}\n"
                f"refs/tags/v1 {sha} refs/tags/v1 {zero}\n"
            ),
        ):
            with self.subTest(stdin=stdin):
                result = guard(stdin)
                self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            1, guard(f"refs/heads/w {sha} refs/heads/main {zero}\n").returncode
        )


class RealPushTests(unittest.TestCase):
    def test_real_git_push(self) -> None:
        def git(cwd, *args):
            return subprocess.run(
                ["git", "-C", str(cwd), *args], capture_output=True, text=True
            )

        with tempfile.TemporaryDirectory() as tmp:
            remote, work = Path(tmp, "r.git"), Path(tmp, "w")
            git(tmp, "init", "-q", "--bare", str(remote))
            git(tmp, "init", "-q", "-b", "main", str(work))
            for k, v in (("user.email", "t@example.invalid"), ("user.name", "t")):
                git(work, "config", k, v)
            git(work, "commit", "-q", "--allow-empty", "-m", "c")
            git(work, "remote", "add", "origin", str(remote))
            git(work, "branch", "aaa")
            git(work, "branch", "bbb")
            git(work, "tag", "v1")
            # Install after seeding nothing: seed the remote branches first.
            for b in ("aaa", "bbb"):
                self.assertEqual(0, git(work, "push", "origin", b).returncode)
            hook = work / ".git/hooks/pre-push"
            hook.symlink_to(WRAPPER)
            for args in (
                ("origin", "aaa", "main"),  # main sorts after the work branch
                ("origin", "--all"),
            ):
                with self.subTest(args=args):
                    r = git(work, "push", *args)
                    self.assertNotEqual(0, r.returncode)
                    self.assertIn("refused", r.stderr)
            git(work, "branch", "ccc")
            for args in (("origin", "ccc"), ("origin", "v1"), ("origin", ":bbb")):
                with self.subTest(args=args):
                    r = git(work, "push", *args)
                    self.assertEqual(0, r.returncode, r.stderr)


@unittest.skipUnless(shutil.which("pre-commit"), "pre-commit is not installed")
class InstalledGuardTests(unittest.TestCase):
    """A real `pre-commit install` plus install-push-guard.sh guards every ref."""

    def test_installer_guards_every_ref_through_pre_commit(self) -> None:
        def git(cwd, *args):
            return subprocess.run(
                ["git", "-C", str(cwd), *args], capture_output=True, text=True
            )

        with tempfile.TemporaryDirectory() as tmp:
            remote, work = Path(tmp, "r.git"), Path(tmp, "w")
            git(tmp, "init", "-q", "--bare", str(remote))
            git(tmp, "init", "-q", "-b", "main", str(work))
            for k, v in (("user.email", "t@example.invalid"), ("user.name", "t")):
                git(work, "config", k, v)
            harness = work / "scripts/harness"
            (harness / "git-hooks").mkdir(parents=True)
            shutil.copy(SCRIPT, harness / SCRIPT.name)
            shutil.copy(WRAPPER, harness / "git-hooks/pre-push")
            shutil.copy(ROOT / "scripts/harness/install-push-guard.sh", harness)
            # A hermetic config: only the local guard, so no hook environment
            # needs the network.
            (work / ".pre-commit-config.yaml").write_text(
                "default_install_hook_types: [pre-commit, pre-push]\n"
                "repos:\n  - repo: local\n    hooks:\n"
                "      - id: protected-branch-push\n"
                "        name: guard\n"
                "        entry: python3 scripts/harness/protected-branch-push.py\n"
                "        language: system\n"
                "        pass_filenames: false\n"
                "        always_run: true\n"
                "        stages: [pre-push]\n",
                encoding="utf-8",
            )
            git(work, "add", ".")
            git(work, "commit", "-q", "-m", "c")
            git(work, "remote", "add", "origin", str(remote))
            for name in ("work", "old"):
                git(work, "branch", name)
                self.assertEqual(0, git(work, "push", "origin", name).returncode)
            git(work, "tag", "v1")
            self.assertEqual(0, git(work, "push", "origin", "v1").returncode)
            installed = subprocess.run(
                ["bash", "scripts/harness/install-push-guard.sh"],
                cwd=work,
                capture_output=True,
                text=True,
            )
            self.assertEqual(0, installed.returncode, installed.stderr)
            for args in (
                ("origin", "work", "main"),
                ("origin", "--all"),
            ):
                with self.subTest(args=args):
                    result = git(work, "push", *args)
                    self.assertNotEqual(0, result.returncode, result.stderr)
            git(work, "branch", "feature")
            git(work, "tag", "v2")
            for args in (
                ("origin", "feature"),
                ("origin", "v2"),
                ("origin", "--delete", "old"),
                ("origin", ":refs/tags/v1"),
            ):
                with self.subTest(args=args):
                    result = git(work, "push", *args)
                    self.assertEqual(0, result.returncode, result.stderr)

    def test_pre_push_is_a_default_install_hook_type(self) -> None:
        config = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
        line = next(
            item for item in config.splitlines() if item.startswith("default_install")
        )
        self.assertIn("pre-push", line)


def _git(cwd, *args, env=None):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, env=env
    )


def _work(tmp: str) -> tuple[Path, Path]:
    """A clone with the guard files, a local-only pre-commit config and a remote."""
    remote, work = Path(tmp, "r.git"), Path(tmp, "w")
    _git(tmp, "init", "-q", "--bare", str(remote))
    _git(tmp, "init", "-q", "-b", "feature", str(work))
    for k, v in (("user.email", "t@example.invalid"), ("user.name", "t")):
        _git(work, "config", k, v)
    harness = work / "scripts/harness"
    (harness / "git-hooks").mkdir(parents=True)
    shutil.copy(SCRIPT, harness / SCRIPT.name)
    shutil.copy(WRAPPER, harness / "git-hooks/pre-push")
    shutil.copy(ROOT / "scripts/harness/install-push-guard.sh", harness)
    (work / ".pre-commit-config.yaml").write_text(
        "default_install_hook_types: [pre-commit, pre-push]\nrepos: []\n",
        encoding="utf-8",
    )
    _git(work, "add", ".")
    _git(work, "commit", "-q", "-m", "c")
    _git(work, "remote", "add", "origin", str(remote))
    return remote, work


def _install(work: Path, *args: str, env=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", "scripts/harness/install-push-guard.sh", *args],
        cwd=work,
        capture_output=True,
        text=True,
        env=env,
    )


class InstallerReviewTests(unittest.TestCase):
    """PR #201 review M3, M4 and M5."""

    def test_m3_a_missing_tracked_guard_refuses_every_push(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            (work / "scripts/harness/git-hooks/pre-push").rename(work / "moved")
            result = _git(work, "push", "origin", "feature")
            self.assertNotEqual(0, result.returncode, result.stderr)
            self.assertIn("push guard", result.stderr)

    def test_m4_an_existing_pre_push_hook_is_preserved_and_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            hooks = Path(
                _git(
                    work, "rev-parse", "--path-format=absolute", "--git-path", "hooks"
                ).stdout.strip()
            )
            own = "#!/bin/sh\necho developer hook\n"
            (hooks / "pre-push").write_text(own, encoding="utf-8")
            (hooks / "pre-push").chmod(0o755)
            result = _install(work)
            self.assertNotEqual(0, result.returncode)
            self.assertIn("existing pre-push hook", result.stderr)
            kept = [
                p
                for p in hooks.iterdir()
                if p.is_file()
                and p.read_text(encoding="utf-8", errors="replace") == own
            ]
            self.assertTrue(kept, "the developer hook was overwritten")

    def test_a_symlinked_developer_legacy_hook_is_kept(self) -> None:
        """Confirmation review: only a link to the tracked guard is ours."""
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            hooks = Path(
                _git(
                    work, "rev-parse", "--path-format=absolute", "--git-path", "hooks"
                ).stdout.strip()
            )
            own = Path(tmp, "developer-hook")
            own.write_text("#!/bin/sh\necho developer hook\n", encoding="utf-8")
            own.chmod(0o755)
            legacy = hooks / "pre-push.legacy"
            legacy.unlink()
            legacy.symlink_to(own)
            result = _install(work)
            self.assertNotEqual(0, result.returncode)
            self.assertTrue(legacy.is_symlink())
            self.assertEqual(own.resolve(), legacy.resolve())
            legacy.unlink()
            legacy.symlink_to(work / "scripts/harness/git-hooks/pre-push")
            self.assertEqual(0, _install(work).returncode)

    def _hooks(self, work: Path) -> Path:
        return Path(
            _git(
                work, "rev-parse", "--path-format=absolute", "--git-path", "hooks"
            ).stdout.strip()
        )

    def test_a_marker_holding_developer_hook_is_kept(self) -> None:
        """Review 79dadd43..f01beb85: the marker alone does not make a hook ours."""
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            legacy = self._hooks(work) / "pre-push.legacy"
            own = legacy.read_text(encoding="utf-8") + "echo developer step\n"
            legacy.write_text(own, encoding="utf-8")
            self.assertNotEqual(0, _install(work).returncode)
            self.assertEqual(own, legacy.read_text(encoding="utf-8"))

    def test_check_does_not_attest_a_truncated_legacy_launcher(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            legacy = self._hooks(work) / "pre-push.legacy"
            original = legacy.read_text(encoding="utf-8")
            prior = original.replace("refusing the push.", "refusing the push")
            legacy.write_text(prior, encoding="utf-8")
            self.assertEqual(0, _install(work, "--check").returncode)
            truncated = "\n".join(original.splitlines()[:2]) + "\n"
            legacy.write_text(truncated, encoding="utf-8")
            self.assertNotEqual(0, _install(work, "--check").returncode)
            self.assertNotEqual(0, _install(work).returncode)
            self.assertEqual(truncated, legacy.read_text(encoding="utf-8"))

    def test_check_rejects_a_framework_without_pre_push_dispatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            hook = self._hooks(work) / "pre-push"
            hook.write_text(
                hook.read_text(encoding="utf-8").replace(
                    "--hook-type=pre-push", "--hook-type=pre-commit"
                ),
                encoding="utf-8",
            )
            self.assertNotEqual(0, _install(work, "--check").returncode)

    def test_check_rejects_framework_with_only_dispatch_declaration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            hook = self._hooks(work) / "pre-push"
            original = hook.read_text(encoding="utf-8")
            hook.write_text(original.split("# end templated", 1)[0], encoding="utf-8")
            self.assertNotEqual(0, _install(work, "--check").returncode)

    def test_check_does_not_count_a_developer_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            legacy = self._hooks(work) / "pre-push.legacy"
            own = Path(tmp, "dev-hook")
            own.write_text(
                "#!/bin/sh\n# protected-branch-push launcher\necho dev\n",
                encoding="utf-8",
            )
            legacy.unlink()
            legacy.symlink_to(own)
            result = _install(work, "--check")
            self.assertNotEqual(0, result.returncode)
            self.assertIn("not linked", result.stdout)

    def test_a_dangling_legacy_link_is_named(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            legacy = self._hooks(work) / "pre-push.legacy"
            legacy.unlink()
            legacy.symlink_to(Path(tmp, "gone"))
            result = _install(work)
            self.assertNotEqual(0, result.returncode)
            self.assertIn("dangling", result.stderr)

    def test_the_launcher_names_the_next_step(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            (work / "scripts/harness/git-hooks/pre-push").rename(work / "moved")
            result = _git(work, "push", "origin", "feature")
            self.assertIn("install-push-guard.sh", result.stderr)

    def test_m4_reinstall_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            self.assertEqual(0, _install(work).returncode)
            self.assertEqual(0, _install(work).returncode)

    def test_m5_hooks_path_says_exactly_what_to_do(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            _git(work, "config", "core.hooksPath", str(Path(tmp, "elsewhere")))
            result = _install(work)
            self.assertNotEqual(0, result.returncode)
            self.assertIn("core.hooksPath", result.stderr)
            self.assertIn(
                "git config --local --unset-all core.hooksPath", result.stderr
            )

    def test_m5_check_reports_linked_state_without_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            before = _install(work, "--check")
            self.assertNotEqual(0, before.returncode)
            self.assertIn("push guard: not linked", before.stdout)
            self.assertEqual(0, _install(work).returncode)
            after = _install(work, "--check")
            self.assertEqual(0, after.returncode, after.stdout + after.stderr)
            self.assertIn("push guard: linked", after.stdout)
            legacy = self._hooks(work) / "pre-push.legacy"
            legacy.chmod(0o644)
            self.assertNotEqual(0, _install(work, "--check").returncode)

    def test_check_rejects_different_or_undiscovered_native_registration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            env = self._stubbed(tmp, "2.54.0")
            self.assertEqual(0, _install(work, env=env).returncode)
            self.assertEqual(0, _install(work, "--check", env=env).returncode)
            self.assertNotEqual(
                0,
                _install(
                    work, "--check", env={**env, "FIXTURE_HOOK_UNDISCOVERED": "1"}
                ).returncode,
            )
            _git(work, "config", "hook.push-guard.event", "post-commit")
            self.assertNotEqual(0, _install(work, "--check", env=env).returncode)
            _git(work, "config", "hook.push-guard.event", "pre-push")
            _git(work, "config", "hook.push-guard.command", "true")
            self.assertNotEqual(0, _install(work, "--check", env=env).returncode)

    def _stubbed(self, tmp: str, version: str) -> dict:
        """PATH with a git reporting `version` and a pre-commit that installs
        nothing, as on Git 2.54 where pre-commit has no hooks directory."""
        bin_dir = Path(tmp, "bin")
        bin_dir.mkdir()
        real = shutil.which("git")
        (bin_dir / "git").write_text(
            "#!/usr/bin/env bash\n"
            f'if [ "$1" = version ]; then echo "git version {version}"; exit 0; fi\n'
            'if [ "$1" = hook ] && [ "$2" = list ]; then '
            'if [ "${FIXTURE_HOOK_UNDISCOVERED:-}" = 1 ]; then exit 0; fi; '
            f'"{real}" config --get-regexp "^hook\\..*\\.event$" | '
            "sed -E 's/^hook\\.([^.]+)\\.event .*/\\1/'; exit 0; fi\n"
            f'exec "{real}" "$@"\n',
            encoding="utf-8",
        )
        (bin_dir / "pre-commit").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        for name in ("git", "pre-commit"):
            (bin_dir / name).chmod(0o755)
        return dict(os.environ, PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}")

    def test_m5_config_hook_branch_on_git_2_54(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            env = self._stubbed(tmp, "2.54.0")
            result = _install(work, env=env)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("push-guard config hook", result.stdout)
            self.assertEqual(
                "pre-push", _git(work, "config", "hook.push-guard.event").stdout.strip()
            )
            self.assertTrue(
                _git(work, "config", "hook.push-guard.command").stdout.strip()
            )

    def test_m5_old_git_without_pre_commit_hook_fails_loudly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, work = _work(tmp)
            result = _install(work, env=self._stubbed(tmp, "2.53.0"))
            self.assertEqual(1, result.returncode)
            self.assertIn("NOT installed", result.stderr)


if __name__ == "__main__":
    unittest.main()
