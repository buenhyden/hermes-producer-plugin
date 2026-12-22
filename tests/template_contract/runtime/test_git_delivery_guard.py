"""Contract tests for .claude/hooks/git-delivery-guard.py.

By the user's instruction of 2026-11-15 the guard enforces only the two
limits the user asked for: no forced merge and no direct push to main or dev.
Everything else, a force push to a work branch included, returns no decision.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = (
    Path(__file__).resolve().parents[3] / ".claude" / "hooks" / "git-delivery-guard.py"
)


def decide(command, cwd=None, tool="Bash"):
    payload = {"tool_name": tool, "tool_input": {"command": command}}
    if cwd:
        payload["cwd"] = str(cwd)
    r = subprocess.run(
        [sys.executable, "-I", str(HOOK)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stderr
    if not r.stdout.strip():
        return None
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]


def git(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class RepoCase(unittest.TestCase):
    branch = "docs/x"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        git(self.repo, "init", "-q", "-b", self.branch)
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "t")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "init")

    def expect(self, level, commands, tool="Bash"):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(level, decide(command, self.repo, tool))


class PowerShellTests(RepoCase):
    def test_powershell_forms_are_read(self):
        self.expect(
            "deny",
            [
                "gh pr merge 12 `\n --admin",
                "git push origin `\r\n main",
                r"C:\Tools\Git\cmd\git.exe push origin main",
                r'& "C:\Program Files\Git\cmd\git.exe" push origin HEAD:main',
                "git add .; if ($?) { git push origin main }",
                "$r = gh pr merge 12 --admin",
                "<# note #> git push origin main",
            ],
            tool="PowerShell",
        )
        self.expect(
            "ask",
            [
                "Set-Location ..; git push",
                "Push-Location x; git push origin HEAD",
                # The rewrite must never hide a push that PowerShell would run.
                '"<#"; git push origin main; "#>"',
                '"<#"; git push origin main; "#>"; git push origin docs/x',
                'echo "`""; git push origin main; echo "`""',
            ],
            tool="PowerShell",
        )
        self.expect(
            None,
            [
                "git push -u origin docs/x",
                "if ($?) { git push }",
                r"Get-Content C:\main\push.txt",
            ],
            tool="PowerShell",
        )


class ForcedMergeTests(RepoCase):
    def test_admin_merges_are_denied(self):
        self.expect(
            "deny",
            [
                "gh pr merge 12 --admin",
                "gh pr merge --admin 12",
                "gh pr merge 12 --squash --admin",
                "gh pr merge 12 --admin=true",
                "gh -R o/r pr merge 12 --admin",
                "rtk gh pr merge 12 --admin",
                "echo ok && gh pr merge 12 --admin",
                "bash -c 'gh pr merge 12 --admin'",
                "gh.exe pr merge 12 --admin",
                "Git.exe push origin HEAD:main",
            ],
        )

    def test_ordinary_merges_are_allowed(self):
        self.expect(
            None,
            [
                "gh pr merge 12 --merge",
                "gh pr merge 12 --squash --delete-branch",
                "gh pr merge 12 --auto --merge",
                "gh pr view 12 --json state",
                "gh pr review 12 --approve",
            ],
        )


class ProtectedPushTests(RepoCase):
    def test_pushes_to_main_and_dev_are_denied(self):
        self.expect(
            "deny",
            [
                "git push origin main",
                "git push origin dev",
                "git push -u origin main",
                "git push origin HEAD:main",
                "git push origin feature:dev",
                "git push origin x:refs/heads/main",
                "git push origin refs/heads/dev",
                "git push origin +HEAD:main",
                "git push origin :main",
                "git push origin --delete dev",
                "git push --all origin",
                "git push --mirror origin",
                "git -C . push origin main",
                "rtk git push origin main",
                "echo hi; git push origin main",
                "bash -c 'git push origin dev'",
            ],
        )

    def test_work_branch_pushes_are_allowed(self):
        self.expect(
            None,
            [
                "git push",
                "git push origin",
                "git push -u origin docs/x",
                "git push origin HEAD",
                "git push --force origin docs/x",
                "git push origin --delete old-branch",
                "git push origin v1.2.3",
                "git push origin tag main",
                "git push origin feature/dev",
                "git push origin maintenance",
                "git push --no-verify origin docs/x",
            ],
        )


class BarePushFromProtectedTests(RepoCase):
    branch = "main"

    def test_bare_push_on_main_is_denied(self):
        self.expect("deny", ["git push", "git push origin", "git push origin HEAD"])
        self.expect(None, ["git push origin docs/x"])

    def test_send_pack_head_on_main_is_denied(self):
        """Fourth follow-up review F3."""
        self.expect(
            "deny",
            [
                "git send-pack origin HEAD",
                "git send-pack origin @",
                "git send-pack origin docs/x tag HEAD",
                "git -c alias.sp=send-pack sp origin main",
            ],
        )
        self.expect(
            None,
            [
                "git send-pack ssh://host/repo docs/x",
            ],
        )

    def test_a_hash_inside_a_multiline_string_is_not_a_comment(self):
        """W11 confirmation review: quote state carries across lines."""
        self.expect(
            "deny",
            [
                'git commit -m "feat: x\n\nRefs #12" && git push origin main\n'
                'gh pr comment 12 --body "done\nsee #12"',
                'git commit -m "a\n#b" && gh pr merge 5 --admin',
            ],
        )
        self.expect(None, ['git commit -m "feat: x\n\nRefs #12"'])

    def test_a_comment_line_inside_a_multiline_script_is_read(self):
        """Eighth follow-up review B1: the newline inside a quote is kept."""
        self.expect(
            "deny",
            [
                "bash -c 'set -e\n# publish\ngit push origin main'",
                "bash -c '\n  # note\ngh pr merge 5 --admin\n'",
                'bash -c "set -e\n# publish\ngit push origin dev"',
                "bash -c 'echo a # note\ngit push origin main'",
            ],
        )

    def test_a_checkout_alias_is_never_expanded(self):
        """Seventh follow-up review F1: git never aliases a builtin."""
        self.expect(
            "ask",
            ["git -c alias.checkout=status checkout main && git push origin HEAD"],
        )

    def test_aliases_follow_git_rules(self):
        """Sixth follow-up review B1 and B2: git never aliases a builtin."""
        self.expect(
            "deny",
            [
                "git -c alias.push='send-pack x y' push origin",
                "git -c alias.send-pack=push send-pack origin",
                "git -c alias.sp='send-pack origin \"main\"' sp",
                "git -c alias.a=sp -c alias.sp=send-pack a origin main",
            ],
        )
        self.expect(
            "ask",
            [
                "git --attr-source HEAD -c alias.sp=send-pack sp origin main",
                "git -c alias.p='-C /tmp push' p origin main",
                "git -c alias.x=sp -c alias.sp=x x origin main",
                "git -c alias.p=push --attr-source HEAD p origin main",
            ],
        )


class TrackingProtectedTests(RepoCase):
    def test_a_work_branch_tracking_dev_is_denied(self):
        git(self.repo, "config", "branch.docs/x.merge", "refs/heads/dev")
        self.expect("deny", ["git push", "git push origin"])
        self.expect(None, ["git push origin docs/x"])


class AllowAndFailSafeTests(RepoCase):
    def test_normal_work_is_allowed(self):
        self.expect(
            None,
            [
                "git status",
                "git log --oneline -5 | head",
                'git commit -m "msg $(date)"',
                "git diff --stat | tail -1 && python3 -m ruff format --check .",
                "gh pr checks 201 | cat",
                "cat f.json | python3 -m json.tool",
                "git tag v1.2.3 && git push origin v1.2.3",
                "gh release create v1.2.3 --generate-notes",
                "gh workflow run ci.yml",
                "set -euo pipefail; python3 x.py",
                "PAGER=cat git log -3",
                "ls | xargs wc -l",
            ],
        )

    def test_an_unparseable_risky_line_asks(self):
        self.expect("ask", ["git push origin 'main", 'gh pr merge 12 --admin "x'])
        self.expect(None, ["echo 'unterminated"])

    def test_non_bash_payloads_are_ignored(self):
        r = subprocess.run(
            [sys.executable, "-I", str(HOOK)],
            input="not json",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, r.returncode)
        self.assertEqual("", r.stdout.strip())


class ConfirmationReviewFormsTests(RepoCase):
    """Confirmation review of PR #202: plain spellings of the two rules."""

    def test_merge_forms_are_denied(self):
        self.expect(
            "deny",
            [
                "gh pr merge 5 --admin # comment",
                "gh pr merge 5 --squash \\\n  --admin",
                "gh pr -R o/r merge 5 --admin",
                "gh pr merge -R o/r 5 --admin",
                "gh pr merge 5 --admin>/dev/null",
                "gh pr merge 5 --admin 2>&1 | tail -3",
                "bash -lc 'gh pr merge 5 --admin'",
                "zsh -ic 'gh pr merge 5 --admin'",
                "nice -n 5 gh pr merge 5 --admin",
                "timeout -s KILL 5 gh pr merge 5 --admin",
                "sudo -u root gh pr merge 5 --admin",
                "env -u X gh pr merge 5 --admin",
            ],
        )

    def test_push_forms_are_denied(self):
        self.expect(
            "deny",
            [
                "git push origin main # trailing comment",
                "git push origin main>/dev/null",
                "git push origin main 2>&1",
                "git push origin +HEAD:main",
                "git push --al origin",
                "git push --mir origin",
                "git push --branches origin",
                "git push origin 'refs/heads/*'",
                "git push origin 'm*'",
                "git push origin :",
                "git push origin refs/heads//main",
                "git push origin feat:main/",
                "git push --repo=origin main",
                "stdbuf -oL git push origin main",
                "git -c alias.p=push p origin main",
                "git send-pack origin main",
                "git -c remote.origin.push=refs/heads/x:refs/heads/main push origin",
            ],
        )

    def test_lines_after_a_heredoc_lookalike_are_read(self):
        """W11 review H1: a heredoc start the guard misreads hid later lines."""
        later = ("git push origin main", "gh pr merge 5 --admin")
        for opener in (
            "cat > f <<'END-MSG'\nx\nEND-MSG",
            'grep -c x <<< "abc"',
            'git commit -m "fix: a << b"',
            "echo $((1 << 4))",
            "(( x = 1 << 2 ))",
        ):
            self.expect("deny", [f"{opener}\n{line}" for line in later])

    def test_a_skipped_heredoc_body_with_a_risky_line_asks(self):
        """Commit security review: any misread start hides only into an ask."""
        self.expect(
            "ask",
            [
                "cat <<EOF\ngit push origin main",
                "cat <<EOF\ngit push origin main\nEOF",
                'cat <<E"OF"\nEOF\ngit push origin main\nE"OF"',
            ],
        )
        self.expect(None, ["cat <<EOF\nplain text", "cat <<EOF\nplain\nEOF"])
        # Not heredocs at all, so the next line is read and denied.
        self.expect(
            "deny",
            [
                "echo \\<<EOF\ngit push origin main\nEOF",
                "echo $[1<<2]\nx\ngh pr merge 5 --admin\n2]",
            ],
        )

    def test_a_deny_elsewhere_wins_over_a_skipped_body(self):
        """Second follow-up review B1 and B2."""
        self.expect(
            "deny",
            [
                "git commit -q -F - <<'EOF'\nfix(runtime): keep git push off main\n"
                "EOF\ngit push origin main",
                "gh pr merge 5 --admin --body-file - <<'EOF'\ndo not gh pr merge "
                "by hand\nEOF",
            ],
        )
        self.expect(
            "ask",
            [
                'cat <<E"OF"\nEOF\ngit send-pack origin main\nE"OF"',
                "cat <<\\EOF\nx\nEOF\ngit send-pack origin main",
            ],
        )

    def test_send_pack_everything_and_bare_forms_are_denied(self):
        """Third follow-up review N1: send-pack has no pre-push backstop."""
        self.expect(
            "deny",
            [
                "git send-pack --all origin",
                "git send-pack --mirror origin",
                "git send-pack --mir origin",
                "git send-pack origin",
                "git send-pack --thin origin main",
                "git send-pack --stdin origin docs/x",
                "git send-pack --std origin docs/x",
                "git send-pack --exec /p origin",
                "git send-pack --rec /p origin",
                "git send-pack --remote origin url",
                "git send-pack origin --push-option x",
            ],
        )
        self.expect(
            None,
            [
                "git send-pack origin docs/x",
                "git send-pack --exec /p origin docs/x",
                "git send-pack --exec=/p origin docs/x",
                "legit pushback",
            ],
        )
        self.expect("ask", ["git --attr-source HEAD send-pack origin main"])

    def test_a_heredoc_in_a_quoted_substitution_is_skipped(self):
        """Follow-up review: the usual commit and PR body form."""
        message = "git commit -m \"$(cat <<'EOF'\n{}\nEOF\n)\""
        self.expect(
            None,
            [
                message.format('docs: explain the "don\'t merge" rule'),
                message.format('test: a "x; y" case\nmore 5" text'),
                "gh pr create --body \"$(cat <<'EOF'\nSummary\nEOF\n)\"",
            ],
        )
        self.expect(
            "deny",
            [message.format("docs: note") + "\ngit push origin main"],
        )

    def test_one_letter_everything_prefixes_are_denied(self):
        self.expect("deny", ["git push --m origin", "git push --b origin"])

    def test_comments_and_globs_that_miss_are_allowed(self):
        self.expect(
            None,
            [
                "git push origin docs/x # into main later",
                "git push origin 'docs/*'",
                "curl https://example.com/#main",
                "git push -u origin docs/x && gh pr create --base dev",
            ],
        )

    def test_unknown_global_options_and_moves_ask(self):
        self.expect(
            "ask",
            [
                "git --attr-source HEAD push origin x",
                "git checkout main && git push",
                "git switch dev; git push origin HEAD",
                "cd /nonexistent/x && git push",
            ],
        )

    def test_cd_and_git_dir_are_followed(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        other = Path(tmp.name).as_posix()  # Bash text; a backslash would escape
        git(other, "init", "-q", "-b", "main")
        git(other, "config", "user.email", "t@example.com")
        git(other, "config", "user.name", "t")
        git(other, "commit", "-q", "--allow-empty", "-m", "init")
        self.expect(
            "deny",
            [
                f"cd {other} && git push",
                f"(cd {other}; git push origin HEAD)",
                f"git --git-dir={other}/.git push",
                f"GIT_DIR={other}/.git git push",
            ],
        )
        self.expect(None, [f"(cd {other}; git status); git push"])


class PushTargetConfigTests(RepoCase):
    def test_push_remote_and_matching_are_followed(self):
        git(self.repo, "remote", "add", "fork", ".")
        git(self.repo, "config", "remote.fork.push", "HEAD:refs/heads/dev")
        git(self.repo, "config", "branch.docs/x.pushRemote", "fork")
        self.expect("deny", ["git push"])
        git(self.repo, "config", "--unset", "branch.docs/x.pushRemote")
        git(self.repo, "config", "remote.pushDefault", "fork")
        self.expect("deny", ["git push"])
        git(self.repo, "config", "--unset", "remote.pushDefault")
        self.expect("deny", ["git -c push.default=matching push"])


class DeadlineTests(unittest.TestCase):
    def test_a_slow_git_on_a_push_line_asks(self):
        import importlib.util
        import io
        from contextlib import redirect_stdout

        spec = importlib.util.spec_from_file_location("guard_slow", HOOK)
        guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guard)
        guard.DEADLINE = 1

        def slow(*args, **kwargs):
            import time

            time.sleep(3)

        from types import SimpleNamespace

        guard.subprocess = SimpleNamespace(
            run=slow, SubprocessError=subprocess.SubprocessError
        )
        out, stdin = io.StringIO(), sys.stdin
        sys.stdin = io.StringIO(json.dumps({"tool_input": {"command": "git push"}}))
        try:
            with redirect_stdout(out):
                guard.main()
        finally:
            sys.stdin = stdin
        self.assertEqual(
            "ask",
            json.loads(out.getvalue())["hookSpecificOutput"]["permissionDecision"],
        )


if __name__ == "__main__":
    unittest.main()
