---
title: "Commit Message Draft Contract"
version: "2.0.2"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Commit Message Draft Contract

## 문서 개요

### 목적과 독자

Document: Commit Message Draft Contract. Purpose and readers: [Purpose](#purpose).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Scope](#scope), [Inputs](#inputs).

### 본문과 규칙

#### Purpose

Turn a staged change into a drafted commit message that states one logical
change and how it was verified, without the drafting step gaining the authority
to commit or the reach to read anything the author did not stage.

#### Scope

Applies when a commit message is drafted from a staged change, whether by an
agent asked to draft one or by a maintainer using the same fields by hand.

Does not apply to committing. Drafting a message and running the commit are
separate responsibilities, and the message format is checked by the commit
message hook regardless of how the draft was produced.

#### Inputs

| Field | Content |
| --- | --- |
| Staged diff | The staged change only, obtained with `git diff --cached`. Unstaged and untracked content is out of scope and is not read. |
| Staged paths | The staged path list, from `git diff --cached --name-status`. |
| Owning Spec and Task | The Spec Package and Task the change belongs to, when one exists. |
| Verification | The checks already run for this change, with their exit codes. |
| Change intent | Why the change exists, in the author's words, where the diff alone does not show it. |

#### Output Contract

One message, returned as text for the author to review. The drafting step runs
no Git command that writes.

- Subject: use the Conventional Commit schema in `.cz.toml`, including its
  allowed types, optional scope and breaking marker and nonempty Unicode summary.
  No uppercase, count or trailing-period restriction applies. Read that
  canonical configuration when drafting; this prompt
  does not define a second grammar.
- Body and footer: after a blank separator, explain why the change exists and
  how it was verified, naming the checks that were actually run. Multiple
  paragraphs and footer-block `BREAKING CHANGE:` or `BREAKING-CHANGE:` are allowed.
  Mentioning the marker in ordinary prose is not a breaking footer. A check that was not run is
  either omitted or named as not run; it is never implied.
- Scope: one logical change. When the staged diff contains more than one, the
  draft says so and proposes the split instead of writing a message that hides it.
- No claim the diff does not support: no acceptance the author did not record,
  no approval, and no verification result that was not observed.

#### References

The one-commit-one-change rule is owned by the
[Git workflow rule](../../docs/00.workspace/03.process/0003-git-workflow.md). Allowed types, executable
grammar and summary shape are owned by `.cz.toml` and checked
by Commitizen; this contract only guides the drafting step.
Commit attribution is repository configuration and is not restated here.

#### Failure Behavior

- STOP when nothing is staged; there is no change to describe.
- STOP when the staged diff spans more than one logical change, and propose the
  split rather than a message that covers both.
- Never read, transmit, or describe unstaged content, untracked files, or the
  working tree beyond what is staged.
- Never send a diff to an external service as part of drafting. Drafting is a
  local, explicit, opt-in step; no commit-time hook performs a model call, and
  none is added by this contract.
- Never run the commit, amend, or bypass the commit message check. Producing the
  draft ends this contract's responsibility.

#### Related Documents

- [Prompt Contracts Index](./README.md)
- [Git Workflow Governance](../../docs/00.workspace/03.process/0003-git-workflow.md)
- [Git Commit](../roles/git-commit.md)
- [Git Flow and PR Policy](../skills/git-flow-pr-policy/SKILL.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)

## 적용과 확인

### 적용 방법

Content: [본문과 규칙](#본문과-규칙).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [References](#references), [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
