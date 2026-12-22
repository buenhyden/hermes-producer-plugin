#!/usr/bin/env python3
"""Claude Code PreToolUse guard for shell tools: the user's two Git delivery limits.

By the user's instruction of 2026-11-15 the guard enforces only what the user
asked for (Approval Boundaries, Git Workflow section 4):

- deny a forced merge: `gh pr merge` with `--admin`;
- deny a direct push to `main` or `dev`: a destination `main`, `dev`,
  `refs/heads/main|dev`, `<src>:main|dev` or a refspec glob that can match
  either (a deletion included), the matching refspec `:`, `--all`,
  `--branches` or `--mirror` (or a prefix of them), and a bare `git push` or
  `git push <remote>` while the current branch, its upstream, the push
  remote's configured refspecs or `push.default=matching` reach `main` or
  `dev`;
- deny a `git send-pack` that can reach either: `--all`, `--mirror`,
  `--stdin`, a protected or resolving ref, or no ref (the matching refs).

Everything else returns no decision. It asks when a skipped heredoc body line
holds a push or a merge and nothing else decided, on a push line when it cannot
resolve the branch (a `cd` it cannot follow, a `checkout` or `switch` earlier
on the line, an unknown git global option, git failing or the deadline), and
on a line it cannot parse that holds `gh pr merge`, `git push` or
`git send-pack`.

Residuals, not read here: `eval`, `if`/`then` and `{ }` bodies, variable and
expansion forms, shell aliases and git config file aliases,
`nocorrect`/`noglob`, scripts, the dashed programs (`git-push`,
`git-send-pack`), a branch that is a symbolic ref to `main` or `dev`, and
the further forms Provider Support lists; the guard reads plain forms only.
A PowerShell line is first rewritten to POSIX spelling (backtick, backslash,
`{ }`, `<# #>` and `$x =`), and a push after `Set-Location` and its like asks.
The native pre-push hook is the backstop for pushes; send-pack runs no
pre-push hook, so its unread forms and a forced merge in those forms are
conduct rules only.
"""

import fnmatch
import json
import os
import re
import shlex
import subprocess
import sys
import threading

DOC = "docs/00.workspace/03.process/0003-git-workflow.md"
DEADLINE = 10  # seconds; past it the guard asks on a risky line
PROTECTED = ("main", "dev")
OPS = set(";&|()<>")
REDIRECT = re.compile(r"[0-9]*(&>>?|[<>]&|<<<|<<-?|<>|>>|>\|?|<)")
WRAPPER_VALUES = {
    "env": {"-u", "--unset", "-C", "--chdir", "-S", "--split-string"},
    "sudo": {"-u", "--user", "-g", "--group", "-h", "--host", "-p", "--prompt",
             "-C", "--close-from", "-D", "--chdir", "-r", "--role", "-t", "--type"},
    "nice": {"-n", "--adjustment"},
    "timeout": {"-s", "--signal", "-k", "--kill-after"},
    "stdbuf": {"-i", "-o", "-e", "--input", "--output", "--error"},
}  # fmt: skip
PS_MOVES = {"set-location", "sl", "chdir", "push-location", "pop-location", "popd"}
WRAPPERS = set(WRAPPER_VALUES) | {
    "rtk", "proxy", "command", "builtin", "exec", "nohup", "time", "xargs",
    "then", "do", "else", "!",
}  # fmt: skip
ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
env_git = []  # --git-dir/--work-tree from GIT_DIR/GIT_WORK_TREE prefixes
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
GIT_FLAGS = {
    "-P", "-p", "--paginate", "--no-pager", "--bare", "--no-replace-objects",
    "--literal-pathspecs", "--glob-pathspecs", "--noglob-pathspecs",
    "--icase-pathspecs", "--no-optional-locks",
}  # fmt: skip
PUSH_VALUE_OPTS = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
EVERYTHING = ("--all", "--branches", "--mirror")
# Git never expands an alias named after a builtin; these are the ones read.
BUILTINS = ("push", "send-pack", "checkout", "switch")
SEND_PACK_EVERYTHING = ("--all", "--mirror", "--stdin")
SEND_PACK_VALUE_OPTS = ("--receive-pack", "--exec", "--remote", "--push-option")
RISKY = re.compile(r"\bgh\b.*\bmerge|\bgit\b.*\b(?:push|send-pack)", re.S | re.I)


class Ask(Exception):
    """A push line whose branch or destination cannot be resolved."""


def git_out(cwd, gopts, *args):
    """A git query's stdout; Ask when git cannot answer (never the deadline)."""
    try:
        r = subprocess.run(
            ["git", "-C", cwd, *gopts, *args],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError) as e:
        raise Ask(f"git cannot answer ({e.__class__.__name__})") from None
    return r.returncode, r.stdout.strip()


def git_value(cwd, gopts, *args):
    rc, out = git_out(cwd, gopts, *args)
    return out if rc == 0 else ""


HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([^\s;&|()<>'\"]+)\1")


def heredoc_word(line, quote=None):
    """The delimiter of a heredoc the line opens as shell syntax, or None.

    A stack follows quotes, command substitution, which is shell again even
    inside double quotes, and arithmetic, where `<<` is a shift.
    """
    stack, i = ([quote] if quote else []), 0
    while i < len(line):
        c, top = line[i], stack[-1] if stack else None
        if top == "'":
            stack.pop() if c == "'" else None
        elif top in ("((", "("):
            if top == "((" and line.startswith("))", i):
                stack.pop()
                i += 1
            elif c == "(":
                stack.append("(")
            elif c == ")" and top == "(":
                stack.pop()
        elif top == "$[":
            stack.pop() if c == "]" else None
        elif c == "\\":
            i += 1  # the escaped character is literal
        elif line.startswith("$((", i) or (top != '"' and line.startswith("((", i)):
            stack.append("((")
            i += 2 if c == "$" else 1
        elif line.startswith("$[", i):
            stack.append("$[")
            i += 1
        elif line.startswith("$(", i):
            stack.append("$(")
            i += 1
        elif top == '"':
            stack.pop() if c == '"' else None
        elif c in "'\"":
            stack.append(c)
        elif c == ")" and top == "$(":
            stack.pop()
        elif c == "<":
            m = HEREDOC.match(line, i)
            if m:
                return m.group(2)
            while i + 1 < len(line) and line[i + 1] == "<":
                i += 1
        i += 1
    return None


def split_heredocs(command):
    """The command lines outside heredoc bodies, and the skipped body lines."""
    command = command.replace("\\\n", "")
    out, skipped, heredoc, quote = [], [], None, None
    for line in command.split("\n"):
        if heredoc is not None:
            if line.strip() == heredoc:
                heredoc = None
            else:
                skipped.append(line)
            continue
        # A quoted string can span lines, so its quote state carries over.
        text, after = strip_comment(line, quote)
        if quote and out:
            # Still inside a quoted argument: keep the real newline so an
            # inner `bash -c` script is split into its own lines again.
            out[-1] += "\n" + text
        else:
            out.append(text)
        heredoc = heredoc_word(text, quote)
        quote = after
    return out, skipped


def prepare(command):
    """The command text without continuations, comments and heredoc bodies."""
    return " ; ".join(split_heredocs(command)[0])


def strip_comment(line, quote=None):
    """Cut a `#` comment that starts a word outside quotes.

    Returns the kept text and the quote still open at the end of the line.
    """
    escaped = False
    for i, c in enumerate(line):
        if escaped:
            escaped = False
        elif c == "\\" and quote != "'":
            escaped = True
        elif quote:
            if c == quote:
                quote = None
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or line[i - 1] in " \t;&|()<>"):
            return line[:i], quote
    return line, quote


def tokens(command):
    lex = shlex.shlex(prepare(command), posix=True, punctuation_chars=";&|()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def segments(command):
    """(simple command words, depth) with redirects and their targets dropped."""
    seg, depth, drop = [], 0, False
    for tok in tokens(command):
        if set(tok) <= OPS:
            if REDIRECT.fullmatch(tok) or (tok[-1:] in "<>" and set(tok) <= set("<>&")):
                drop = True  # the next word is the redirect target
                if seg and seg[-1].isdigit():
                    seg.pop()  # its file descriptor
                continue
            if seg:
                yield seg, depth
            seg = []
            depth += tok.count("(") - tok.count(")")
        elif drop:
            drop = False
        else:
            seg.append(tok)
    if seg:
        yield seg, depth


def strip(seg):
    """(the command after prefixes and wrappers, env -C directory or None)."""
    i, chdir = 0, None
    env_git.clear()
    while i < len(seg):
        word = os.path.basename(seg[i])
        if ASSIGN.match(seg[i]):
            name, _, value = seg[i].partition("=")
            if name in ("GIT_DIR", "GIT_WORK_TREE"):
                flag = "--git-dir" if name == "GIT_DIR" else "--work-tree"
                env_git.append(f"{flag}={value}")
            i += 1
        elif word in WRAPPERS:
            values = WRAPPER_VALUES.get(word, set())
            i += 1
            while i < len(seg) and seg[i].startswith("-") and seg[i] != "-":
                name = seg[i].partition("=")[0]
                if word == "env" and name in ("-C", "--chdir"):
                    chdir = seg[i].partition("=")[2] or (
                        seg[i + 1] if i + 1 < len(seg) else ""
                    )
                i += 2 if name in values and "=" not in seg[i] else 1
            if word == "timeout" and i < len(seg):
                i += 1  # the duration
        else:
            break
    return seg[i:], chdir


def merge_admin(args):
    """`gh pr merge` with --admin, flags and -R values anywhere."""
    pos, i = [], 0
    while i < len(args):
        a = args[i]
        i += 1
        if a in ("-R", "--repo", "--hostname"):
            i += 1
        elif not a.startswith("-"):
            pos.append(a)
    return pos[:2] == ["pr", "merge"] and any(
        a == "--admin" or a.startswith("--admin=") for a in args
    )


def protected(ref):
    """A refspec destination (or glob) that can name main or dev."""
    if ref.removeprefix("+") == ":":
        return True  # the matching refspec `:`
    dest = ref.removeprefix("+").rpartition(":")[2]
    dest = re.sub("/+", "/", dest).strip("/").lower()  # git normalizes these
    for name in PROTECTED:
        for form in (name, f"refs/heads/{name}", f"heads/{name}"):
            if dest == form or (
                any(c in dest for c in "*?[") and fnmatch.fnmatch(form, dest)
            ):
                return True
    return False


def push_finding(args, cwd, gopts, unsure, over, tags=True):
    """("deny"|"ask", reason) for a push that reaches main or dev, or None."""
    pos, i = [], 0
    while i < len(args):
        a = args[i]
        i += 1
        if a == "--":
            pos += args[i:]
            break
        name = a.partition("=")[0]
        if (
            a.startswith("--")
            and len(name) > 2
            and any(o.startswith(name) for o in EVERYTHING)
        ):
            return "deny", f"git push {a} pushes main and dev"
        if a.startswith("--"):
            i += name in PUSH_VALUE_OPTS and "=" not in a
        elif a.startswith("-"):
            i += a in PUSH_VALUE_OPTS
        else:
            pos.append(a)
    repo = any(a.startswith("--repo") for a in args)
    refspecs, skip = [], False
    for r in pos if repo else pos[1:]:
        if skip:
            skip = False
        elif r == "tag" and tags:
            skip = True  # `tag <name>` names a tag; send-pack has no such word
        else:
            refspecs.append(r)
    for r in refspecs:
        if protected(r):
            return "deny", f"git push of {r!r} reaches main or dev"
    head = [
        r for r in refspecs if r.removeprefix("+").rpartition(":")[2] in ("HEAD", "@")
    ]
    if refspecs and not head:
        return None
    if unsure:
        return "ask", unsure
    rc, branch = git_out(cwd, gopts, "rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0:
        return "ask", "the current branch cannot be resolved"
    if branch in PROTECTED:
        return "deny", f"git push from {branch!r} reaches main or dev"
    if head:
        return None
    merge = git_value(cwd, gopts, "config", "--get", f"branch.{branch}.merge")
    if protected(merge):
        return "deny", f"a bare git push tracking {merge!r} reaches main or dev"
    remote = (pos[:1] or [""])[0] or (
        git_value(cwd, gopts, "config", "--get", f"branch.{branch}.pushRemote")
        or git_value(cwd, gopts, "config", "--get", "remote.pushDefault")
        or git_value(cwd, gopts, "config", "--get", f"branch.{branch}.remote")
        or "origin"
    )
    pushes = git_value(
        cwd, gopts, "config", "--get-all", f"remote.{remote}.push"
    ).split("\n")
    pushes.append(over.get(f"remote.{remote}.push", ""))
    if any(protected(r) for r in pushes if r):
        return "deny", f"remote.{remote}.push reaches main or dev"
    default = over.get("push.default") or git_value(
        cwd, gopts, "config", "--get", "push.default"
    )
    if default == "matching":
        return "deny", "push.default=matching pushes main and dev"
    return None


def check(command, cwd):
    """The decision for a command: ("deny"|"ask", reason) or None."""
    found = check_lines(command, cwd)
    # A misread heredoc start could hide a real command in a skipped body, so
    # a risky body line asks unless another line already decided.
    if found is None and any(RISKY.search(x) for x in split_heredocs(command)[1]):
        return "ask", "a skipped heredoc line holds a push or a merge"
    return found


def from_powershell(command):
    """A PowerShell line in the spelling that the POSIX reading understands.

    ponytail: rewrites text, quotes included, and is no PowerShell parser; a
    real parser is worth it only if a plain form slips through.
    """
    command = re.sub(r"`\r?\n", " ", command).replace("`", "").replace("\\", "/")
    command = re.sub(r"<#.*?#>", " ", command, flags=re.S)
    command = re.sub(r"\$[\w:]+\s*=\s*", "", command)
    return re.sub(r"[{}]", " ; ", command)


def decide(command, cwd, powershell=False):
    """check(), with every failure on a risky line turned into an ask."""
    if powershell:
        found = decide(from_powershell(command), cwd)
        # The rewrite knows no quotes, so these spellings could hide a command.
        if not found and RISKY.search(command) and re.search("<#|`[\"']", command):
            return "ask", "PowerShell quoting that the guard cannot read"
        return found
    risky = RISKY.search(command) is not None
    try:
        return check(command, cwd)
    except Ask as e:
        return "ask", str(e)
    except ValueError:
        return ("ask", "the command cannot be parsed") if risky else None
    except Exception as e:  # noqa: BLE001 - fail safe on a guard defect
        return ("ask", f"guard error {e!r}") if risky else None


def decide_in_time(command, cwd, powershell=False, seconds=DEADLINE):
    """decide(), or an ask on a risky line when the deadline passes."""
    results = []

    def judge():
        results.append(decide(command, cwd, powershell))

    # A daemon thread bounds the check on every platform; Windows has no SIGALRM.
    worker = threading.Thread(target=judge, daemon=True)
    worker.start()
    worker.join(seconds)
    if results:
        return results[0]
    return ("ask", "the guard deadline passed") if RISKY.search(command) else None


def check_lines(command, cwd):
    """The decision from the lines outside heredoc bodies."""
    stack, unsure, found = [cwd], None, None
    for seg, depth in segments(command):
        while len(stack) > depth + 1:
            stack.pop()
        while len(stack) < depth + 1:
            stack.append(stack[-1])
        cmd, chdir = strip(seg)
        if not cmd:
            continue
        # Windows names the same programs git.exe and gh.exe, in any case.
        name = os.path.basename(cmd[0]).lower().removesuffix(".exe")
        here = stack[-1]
        if chdir is not None:
            here = os.path.join(here, chdir)
        if name in ("cd", "pushd"):
            target = cmd[1] if len(cmd) > 1 else os.path.expanduser("~")
            path = os.path.join(stack[-1], os.path.expanduser(target))
            if "$" in target or not os.path.isdir(path):
                unsure = f"cd {target} cannot be followed"
            else:
                stack[-1] = os.path.normpath(path)
        elif name in PS_MOVES:
            unsure = f"{name} is not followed"
        elif name == "gh" and merge_admin(cmd[1:]):
            return "deny", "gh pr merge --admin is a forced merge"
        elif name == "git":
            result = git_command(cmd[1:], here, unsure)
            if result and result[0] == "deny":
                return result
            if result and result[0] == "switch":
                unsure = result[1]
            elif result:
                found = found or result
        elif name in ("bash", "sh", "zsh", "dash", "ksh"):
            for j, a in enumerate(cmd[1:], 1):
                if re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", a) and j + 1 < len(cmd):
                    inner = check(cmd[j + 1], here)
                    if inner and inner[0] == "deny":
                        return inner
                    found = found or inner
                    break
    return found


def git_command(args, cwd, unsure):
    gopts, over = list(env_git), {}
    while args and args[0].startswith("-"):
        a = args.pop(0)
        name, _, attached = a.partition("=")
        if name in GIT_VALUE_OPTS:
            value = attached or (args.pop(0) if args else "")
            if name in ("-C", "--git-dir", "--work-tree"):
                gopts += [name, value] if name == "-C" else [f"{name}={value}"]
            if name == "-c":
                key, _, val = value.partition("=")
                over[key.lower()] = val
        elif a not in GIT_FLAGS:
            if any("push" in x or "send-pack" in x for x in [*args, *over.values()]):
                return "ask", f"git global option {a} is not modeled"
    # Expand `-c alias.*` as git does: never for a builtin name, with shell
    # word splitting, and through chained aliases (bounded).
    for _ in range(10):
        if not args or args[0] in BUILTINS:
            break
        words = shlex.split(over.get(f"alias.{args[0].lower()}", ""))
        if not words:
            break
        if words[0].startswith("-"):
            # An alias that leads with a global option is not modeled.
            return "ask", f"alias {args[0]} starts with a git option"
        args = words + args[1:]
    else:
        return "ask", "an alias chain does not end"
    if args[:1] == ["send-pack"]:
        # send-pack runs no pre-push hook, so every form that can reach main or
        # dev is denied here: --all, --mirror, --stdin (refs the guard cannot
        # read), a protected ref, no ref at all (the matching refs), and
        # `HEAD` or `@` on a protected branch, resolved as for git push.
        pos, i = [], 1
        while i < len(args):
            a, i = args[i], i + 1
            name = a.partition("=")[0]
            prefix = a.startswith("--") and len(name) > 2
            if prefix and any(e.startswith(name) for e in SEND_PACK_EVERYTHING):
                return "deny", f"git send-pack {a} can reach main or dev"
            if (
                prefix
                and "=" not in a
                and any(v.startswith(name) for v in SEND_PACK_VALUE_OPTS)
            ):
                i += 1
            elif not a.startswith("-"):
                pos.append(a)
        if len(pos) < 2 or any(protected(r) for r in pos[1:]):
            return "deny", "git send-pack reaches main or dev"
        return push_finding(pos, cwd, gopts, unsure, over, tags=False)
    if args[:1] in (["checkout"], ["switch"]):
        return "switch", "a checkout or switch earlier on the line moves HEAD"
    if args[:1] == ["push"]:
        return push_finding(args[1:], cwd, gopts, unsure, over)
    return None


def emit(level, reason):
    out = {
        "hookEventName": "PreToolUse",
        "permissionDecision": level,
        "permissionDecisionReason": f"git-delivery-guard: {reason}. See {DOC}.",
    }
    print(json.dumps({"hookSpecificOutput": out}))


def main():
    try:
        data = json.load(sys.stdin)
        command = data["tool_input"]["command"]
        if not isinstance(command, str):
            return 0
    except (ValueError, KeyError, TypeError):
        return 0  # not a shell payload; nothing to guard
    cwd = data.get("cwd") or os.getcwd()
    found = decide_in_time(command, cwd, data.get("tool_name") == "PowerShell")
    if found:
        emit(*found)
    return 0


if __name__ == "__main__":
    sys.exit(main())
