"""Claude project permission baselines that runtime_contracts.py enforces exactly.

The allow set realizes the user's Git delivery delegation of 2026-11-14
(Approval Boundaries); the deny set keeps out the two actions the user
excluded, a forced merge and a direct push to `main` or `dev`. The user's
2026-11-15 instruction limits the Git rules to exactly those requests.
"""

from __future__ import annotations


# Secret rules follow the gitignored secret paths, so the tracked
# `.env.example` stays readable; an allow rule cannot carve out of a deny.
CLAUDE_DENY_BASELINE = (
    "Bash(rm -rf:*)",
    "Bash(curl -X DELETE:*)",
    "Bash(rtk rm -rf:*)",
    "Bash(rtk curl -X DELETE:*)",
    "Bash(rm -fr:*)",
    "Bash(rtk rm -fr:*)",
    "Read(.env)",
    "Read(.env.local)",
    "Read(.env.production)",
    "Read(secrets/**)",
    "Read(**/*.pem)",
    "Read(**/*.key)",
    "Read(~/.ssh/**)",
    "Read(~/.aws/**)",
    "Read(~/.config/gh/hosts.yml)",
    "Read(~/.codex/auth.json)",
    "Edit(.env)",
    "Edit(.env.local)",
    "Edit(.env.production)",
    "Edit(secrets/**)",
)


def _bash(*commands: str, suffix: str = ":*") -> tuple[str, ...]:  # + rtk form
    return tuple(f"Bash({p}{c}{suffix})" for c in commands for p in ("", "rtk "))


# The user's list: commit, push, PR create, view and checks, review (approve),
# merge and workflows, run without a prompt.
CLAUDE_ALLOW_BASELINE = _bash(
    *("git commit", "git push", "gh pr create", "gh pr view", "gh pr checks"),
    *("gh pr list", "gh pr status", "gh pr diff", "gh pr review", "gh pr merge"),
    *("gh workflow", "gh run"),
    "python3 scripts/setup/versioned-release.py",
)
# The prompts that existed before the delegation stay as they were. A direct tag
# or release needs per-action approval by the user's decision of 2026-12-22.
CLAUDE_ASK_BASELINE = _bash(
    *("git remote", "git reset --hard", "git clean", "gh repo edit"),
    *("git tag", "gh release"),
)
# The two exclusions. Text rules match a prefix or a wildcard pattern only, so
# the PreToolUse guard and the native pre-push hook carry the enforcement.
CLAUDE_DELIVERY_DENY = _bash("gh pr merge --admin") + _bash(
    "gh pr merge * --admin*",
    *(
        f"git push {form}{branch}{tail}"
        for branch in ("main", "dev")
        # No bare-word form: `git push * dev` would also match
        # `git push -u origin x && gh pr create --base dev`.
        for form in ("*:", "*:refs/heads/")
        for tail in ("", " *")
    ),
    *("git push * refs/heads/main*", "git push * refs/heads/dev*"),
    suffix="",
)
