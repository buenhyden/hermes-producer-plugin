---
title: "Commit Message Draft Contract"
version: "2.1.0"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-23"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Commit Message Draft Contract

## 내용 계약

### 본문과 규칙

#### Purpose

Turn a staged change into a draft commit message that states one logical change
and how it was verified, without giving the drafting step authority to commit or
reach beyond what the author staged.

#### Scope

Applies when an agent or a maintainer drafts a message from a staged change. It
does not apply to committing, which is a separate responsibility. The commit
message hook checks the format however the draft was made.

#### Inputs

| Field | Content |
| --- | --- |
| Staged diff | `git diff --cached` only. |
| Staged paths | `git diff --cached --name-status`. |
| Owning Spec and Task | The package and Task the change belongs to, or none. |
| Verification | The checks already run for this change, with their exit codes, or none. |
| Change intent | Why the change exists, in the author's words. When the diff does not show it and the author did not state it, ask instead of inventing it. |

#### Output Contract

One message, returned as text for the author to review.

- Subject: the Conventional Commit form that `.cz.toml` defines. Read its types
  and pattern when drafting; it sets no letter-case, length or final-period rule.
- Body, after a blank line: why the change exists, then the checks that actually
  ran. Omit a check that did not run, or name it as not run.
- Footer: `BREAKING CHANGE:` or `BREAKING-CHANGE:` only in the footer block;
  ordinary prose does not mark a breaking change. Attribution lines are
  not part of the draft.
- Claims: nothing the diff or the inputs do not support, such as an approval, an
  acceptance or an unobserved result.

#### References

`.cz.toml` owns the grammar, and
[Git Workflow](../../docs/00.workspace/03.process/0003-git-workflow.md) owns the
one-commit-one-change rule.

#### Failure Behavior

- STOP when nothing is staged.
- STOP when the staged diff holds more than one logical change, and propose the
  split instead of a message that hides it.
- Never read or describe unstaged or untracked content, and never send a diff to
  an external service. Drafting is opt-in; no commit hook calls a model.
- Never run a Git command that writes, and never bypass the message check. The
  draft ends this contract.

#### Related Documents

- [Prompt Contracts Index](./README.md)
- [Git Workflow Governance](../../docs/00.workspace/03.process/0003-git-workflow.md)
- [Git Commit](../roles/git-commit.md)
- [Git Flow and PR Policy](../skills/git-flow-pr-policy/SKILL.md)
