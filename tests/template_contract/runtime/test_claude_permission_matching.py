"""What each Claude permission rule matches, not only that it is listed.

`match` re-implements the Claude Code 2.1.325 Bash rule matcher: a rule ending
in `:*` is a literal prefix (the command equals it or continues with a space),
any other rule with `*` is a whole-command wildcard, and the rest match
exactly. A rule that mixes `*` with a trailing `:*` is a literal prefix and
never matches what it seems to say.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PERMISSIONS = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))[
    "permissions"
]
GUARD = ROOT / ".claude/hooks/git-delivery-guard.py"
GC = "git " + "commit"


def _parse(rule: str) -> tuple[str, str]:
    body = rule[len("Bash(") : -1]
    prefix = re.match(r"^(.+):\*$", body, re.S)
    if prefix:
        return "prefix", prefix.group(1)
    return ("wildcard", body) if "*" in body else ("exact", body)


def _wildcard(pattern: str, command: str) -> bool:
    text = re.sub(r"[ \t]+", " ", pattern.strip())
    line = re.sub(r"[ \t]+", " ", command)
    regex = re.sub(r"[.+?^${}()|\[\]\\'\"]", lambda m: "\\" + m.group(0), text).replace(
        "*", ".*"
    )
    if regex.endswith(" .*") and text.count("*") == 1:
        regex = regex[:-3] + "( .*)?"
    return re.match("^" + regex + "$", line, re.S) is not None


def _hits(kind: str, command: str) -> list[str]:
    found = []
    for rule in PERMISSIONS[kind]:
        if not rule.startswith("Bash("):
            continue
        shape, value = _parse(rule)
        if shape == "prefix":
            ok = command == value or command.startswith(value + " ")
        elif shape == "wildcard":
            ok = _wildcard(value, command)
        else:
            ok = command == value
        if ok:
            found.append(rule)
    return found


def verdict(command: str) -> str:
    if _hits("deny", command):
        return "deny"
    if _hits("ask", command):
        return "ask"
    return "allow" if _hits("allow", command) else "default"


DENIED = (
    "gh pr merge 12 --admin",
    "gh pr merge --admin 12",
    "gh pr merge 12 --squash --admin",
    "git push origin HEAD:main",
    "git push origin x:refs/heads/dev",
    "git push origin refs/heads/main",
)
# The user's 2026-11-15 instruction limits the rules to forced merge and a
# direct main/dev push; everything else on the user's list runs.
ALLOWED = (
    "git push -u origin docs/spec-0097-w04-generation-nine",
    "git push origin feature/dev",
    "git push origin fix-dev --follow-tags",
    "git push origin maintenance",
    "git push origin v1.2.3",
    "git push --force origin feature-x",
    "git push origin --delete feature-x",
    # The guard, not a text rule, refuses a bare main/dev word (L2).
    "git push -u origin feat && gh pr create --base dev",
    "git push origin refs/tags/v1:refs/tags/v1",
    f'{GC} -m "explain the -n flag"',
    f"{GC} --no-verify -m x",
    "gh pr merge 12 --merge",
    "gh pr merge 12 --auto",
    "gh pr view 12",
    "gh pr review 12 --approve",
    "gh workflow disable ci.yml",
    "gh run rerun 5",
)
# The user's 2026-12-22 decision keeps direct tags and releases per-action.
ASKED = (
    "git tag v1.2.3",
    "gh release create v1.2.3",
    "gh release delete v1",
    "git remote add x y",
    "git reset --hard HEAD~1",
    "git clean -fd",
    "gh repo edit --visibility public",
)


class PermissionMatchingTests(unittest.TestCase):
    def test_no_rule_is_an_inert_literal_prefix(self) -> None:
        inert = [
            rule
            for kind in ("allow", "ask", "deny")
            for rule in PERMISSIONS[kind]
            if rule.startswith("Bash(")
            and _parse(rule)[0] == "prefix"
            and "*" in _parse(rule)[1]
        ]
        self.assertEqual([], inert)

    def test_refused_forms_are_denied(self) -> None:
        for command in DENIED:
            with self.subTest(command=command):
                self.assertEqual("deny", verdict(command))

    def test_ordinary_delivery_is_allowed(self) -> None:
        for command in ALLOWED:
            with self.subTest(command=command):
                self.assertEqual("allow", verdict(command))

    def test_pre_delegation_prompts_are_asked(self) -> None:
        for command in ASKED:
            with self.subTest(command=command):
                self.assertEqual("ask", verdict(command))


class GuardBackstopTests(unittest.TestCase):
    """Forms no text rule can express are denied by the PreToolUse guard."""

    def decide(self, command: str, cwd: str) -> str | None:
        payload = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd}
        result = subprocess.run(
            [sys.executable, "-I", str(GUARD)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            cwd=cwd,
            check=True,
        )
        if not result.stdout.strip():
            return None
        return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"]

    def test_a_bare_push_from_main_is_denied(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for args in (
                ("init", "-q", "-b", "main"),
                ("-c", "user.email=t@example.invalid", "-c", "user.name=t", GC.split()[1],
                 "-q", "--allow-empty", "-m", "c"),
            ):  # fmt: skip
                subprocess.run(
                    ["git", "-C", tmp, *args], check=True, capture_output=True
                )
            for command in ("git push", "git push origin", "git push origin :main"):
                with self.subTest(command=command):
                    self.assertEqual("deny", self.decide(command, tmp))


if __name__ == "__main__":
    unittest.main()
