---
title: "Approval Boundaries"
version: "5.1.0"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
artifact_id: "WS-QUA-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Approval Boundaries

## 문서 개요

### 목적과 독자

Document: Approval Boundaries. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define the protected actions that need human authorization before mutation and
the single exception record used when a permitted check must be deferred.

###### Authority

The Governance Architect owns this policy, as its front matter records.
Amending it is a Stage 00 policy change, so the first row of the
Surface or action table and the explicit-amendment rule below that table apply.

##### Applies To

Applies to protected actions: changes to Stage 00 and Stage 99 contracts, Git
delivery, external systems, executable components, real data and credentials. The owner
who compares the current user instruction with the exact target enforces it.

###### Exclusions

This policy records no separate exclusion. The Requirements state its
boundary with other owners: real protected values remain subject to
[Data Handling](0002-data-handling.md), and routine review follows
[Quality Standards](0005-quality-standards.md).

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Stage 00 policy, roles, provider routes, or Stage 99 contracts | Default inspect and propose; approval is required before changing authority, lifecycle, form, runtime route, permission, hook, or model selection [Requirements] | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R2 | Git and remote collaboration | Default inspect and draft; approval is required before staging, committing, pushing, opening/merging a PR, publishing, tagging, or changing remote settings [Requirements] | the executing owner's comparison (Enforcement) | the owning Spec Task record, or a PR body when no Spec exists for a trivial approved Git action (Evidence) |
| R3 | External systems or paid resources | Default inspect; approval is required before creating, updating, deleting, dispatching, messaging, or spending [Requirements] | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R4 | Dependencies and executable AI components | Default inspect; approval is required before adding, enabling, upgrading, or repointing a dependency, model, MCP server, Skill, or agent runtime [Requirements] | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R5 | Destructive local action | Default diagnose; approval is required before deleting, overwriting, or irreversibly transforming material data [Requirements] | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R6 | Secrets, credentials, and private data | Default do not access or expose; approval is required before any read, write, copy, transmission, or commit unless the user explicitly authorizes a necessary secure workflow [Requirements] | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R7 | Git delivery by agents working under an owning Task in this repository | The user's instruction of 2026-11-14, not this record, an allow rule or a passing check, is the approval; it covers commit and the staging for it, push to a work branch, PR create and view, review (including an approving review of another author's PR), merge under Git Workflow section 4, and dispatch of the release producer and workflows with observation of their runs; it does not cover creating a tag or publishing a release directly, which needs per-action approval; where the settings allow more than this scope, the scope governs [Requirements] | none (agent conduct; the settings are a permission surface, not the scope) | the Evidence record (the owning Task or PR body) for each action |
| R8 | Withdrawal or narrowing of the Git delegation | The agent stops and asks at once, and this record and the settings are corrected in the same change [Requirements] | none | none |
| R9 | A derived project's shipped allow list | It is a default permission surface, not consent; that project's user confirms or narrows it at intake [Requirements] | none | none |
| R10 | A forced merge (`gh pr merge --admin`) or a direct push to `main` (the sole protected branch in this derived repository's `main`-only GitHub Flow) | The user excluded both; both fall under the no-exception rule for protected-branch bypass [Requirements] | PreToolUse guard and Claude settings (plain forms); native pre-push hook, once linked (pushes to `main`) | none |
| R11 | Force push and remote-history deletion | They stay agent conduct rules in Git Workflow section 4 [Requirements] | none | none |
| R12 | Remote changes, `git reset --hard`, `git clean`, repository edits, and merged remote branches | Remote changes (`git remote`), `git reset --hard`, `git clean` and repository edits (`gh repo edit`) still need per-action approval; a merged remote branch is deleted only under Git Workflow section 4 [Requirements] | manual review | none |
| R13 | Approval for a Spec or Plan | It authorizes only its stated scope, not later scope expansion, a new protected action, or an external side effect that was not named [Requirements] | none | none |
| R14 | Applying approval | Apply approval to the actual operation, not words in its content; scoped, reversible authoring of ordinary documents, redacted examples, synthetic input, and secret-free metadata may proceed under the existing user instruction and the assigned writing role; describing a secret read, live command, remote write, or destructive step does not authorize performing it; real protected values remain subject to Data Handling, including scanning [Requirements] | none | none |
| R15 | An explicit request to amend a policy | It authorizes the bounded corrective edit, and the policy being repaired must not permanently veto that edit; update its affected consumers under the same scope; it creates no general permission to change policy later and cannot override a provider sandbox or native refusal [Requirements] | none | none |
| R16 | Historical approvals and document corrections | Historical approvals, quotations, review verdicts, and authored metadata grant no current execution authority; route document corrections from a read-only reviewer to an assigned writer; routine review follows Quality Standards without duplicate human approval [Requirements] | manual review | none |
| R17 | Before a protected action | Record the exact target, reason, risk, recoverability, approving instruction, and smallest safe action; stop and seek new authorization when target or risk expands; provider adapters and Skills cannot weaken this control [Mechanisms] | manual review | the recorded target, reason, risk, recoverability, approving instruction and smallest safe action |
| R18 | Immediately before a protected operation | The executing owner compares the authenticated current user instruction with the actor, operation, exact subject, relevant revision or candidate state, and scope recorded in the owning Task, and confirms that approval has not been withdrawn and that no input or risk has expanded; a prior instruction still covering these inputs needs no repeat approval; a missing, mismatched, or withdrawn instruction blocks that operation while independent safe work continues [Mechanisms] | manual review (the executing owner's comparison) | none |
| R19 | No automated authenticated route exists | Retain the operator comparison and its named attestor instead of generating an approval from a passing check [Mechanisms] | manual review | the named attestor |
| R20 | Recording a protected action | The owning Spec Task records authorization, before-state reference, command or mutation, validation result, rollback route, and post-action outcome; a PR body may carry the record when no Spec exists for a trivial approved Git action, and that exception does not authorize archive disposition or replace its Task and historical-source contract under Documentation Protocol [Evidence] | none | the owning Spec Task or PR body record |
| R21 | Reviewing a protected action | Review the action against the Surface or action table and confirm that authorization predates the mutation, target and scope match, required evidence exists, and rollback remains executable [Verification] | manual review | none |
| R22 | Deferring a check | Only a permitted check or an actual technical/resource requirement may be deferred; work deadlines, session time budgets and verification-reserve approvals need no exception; before use the record identifies the governing rule, accountable owner, approver, rationale, compensating control, expiry, and return condition; there is no retroactive approval and no exception for secret exposure, protected-branch bypass, unscoped destructive action, or falsified evidence [Exceptions] | manual review | the exception record |
| R23 | An incident | It may start without a Spec only to contain immediate harm; create the corrective Spec as soon as containment permits [Exceptions] | none | the corrective Spec |

The rule text below is canonical; this table is its index.

| Surface or action | Default | Approval required before |
| --- | --- | --- |
| Stage 00 policy, roles, provider routes, or Stage 99 contracts | inspect and propose | changing authority, lifecycle, form, runtime route, permission, hook, or model selection |
| Git and remote collaboration | inspect and draft | staging, committing, pushing, opening/merging a PR, publishing, tagging, or changing remote settings |
| External systems or paid resources | inspect | creating, updating, deleting, dispatching, messaging, or spending |
| Dependencies and executable AI components | inspect | adding, enabling, upgrading, or repointing a dependency, model, MCP server, Skill, or agent runtime |
| Destructive local action | diagnose | deleting, overwriting, or irreversibly transforming material data |
| Secrets, credentials, and private data | do not access or expose | any read, write, copy, transmission, or commit unless the user explicitly authorizes a necessary secure workflow |

Standing delegation for Git delivery. This paragraph records the user's
instruction of 2026-11-14, quoted below. The instruction, not this record, an
allow rule or a passing check, is the approval. It covers agents working under
an owning Task in this repository for these Git-row actions: commit and the
staging for it, push to a work branch, PR create and view, review (including
an approving review of another author's PR), merge under
[Git Workflow](../03.process/0003-git-workflow.md) section 4, and dispatch of the release
producer and workflows with observation of their runs. By the user's decision
of 2026-12-22, creating a tag or publishing a release directly, outside that
workflow, is not delegated and needs per-action approval, although the quoted
list names both. Where the settings allow more than this scope, the scope
governs. The Evidence record below
(the owning Task or PR body) still applies to each action. On withdrawal or
narrowing, the agent stops and asks at once, and this record and the settings
are corrected in the same change. In a derived project the shipped allow
list is a default permission surface, not consent; that project's user
confirms or narrows it at intake. The user excluded two actions: a forced
merge (`gh pr merge --admin`) and a direct push to `main` (the sole protected
branch in this derived repository's `main`-only GitHub Flow). Both fall
under the no-exception rule for protected-branch bypass below. The
PreToolUse guard and the Claude settings refuse the plain forms of both; the
native pre-push hook, once linked, also refuses pushes to `main`,
but it cannot see a merge, so a forced merge in a form the guard does not
read stays a conduct rule. By the user's instruction of 2026-11-15, quoted
below, these are the only Git limits the guard and settings enforce; force push and remote-history
deletion stay agent conduct rules in [Git Workflow](../03.process/0003-git-workflow.md)
section 4. Remote changes (`git remote`), `git reset --hard`, `git clean` and
repository edits (`gh repo edit`) still need per-action approval, as before
the delegation. A merged remote branch is deleted only under Git Workflow
section 4.

> allow 목록에 git commit, push, pr 생성 및 확인 그리고 승인, merge, tag, release, gh relase, gh workflow 포함. 단, 강제 병합, main, dev에 직접 push 금지. …

The instruction of 2026-11-15:

> "complex commands ask" and "command-word allowlist." 제거 및 폐기. git은 내가 요청한 사항에 대해서만 처리

Approval for a Spec or Plan authorizes only its stated scope. It does not
authorize later scope expansion, a new protected action, or an external side
effect that was not named.

Apply approval to the actual operation, not words in its content. Scoped,
reversible authoring of ordinary documents, redacted examples, synthetic input,
and secret-free metadata may proceed under the existing user instruction and
the assigned writing role. Describing a secret read, live command, remote write,
or destructive step does not authorize performing it. Real protected values
remain subject to [Data Handling](0002-data-handling.md), including scanning.

An explicit request to amend a policy authorizes the bounded corrective edit;
the policy being repaired must not permanently veto that edit. Update its
affected consumers under the same scope. This creates no general permission
to change policy later and cannot override a provider sandbox or native refusal.
Historical approvals, quotations, review verdicts, and authored metadata grant
no current execution authority. Route document corrections from a read-only
reviewer to an assigned writer; routine review follows
[Quality Standards](0005-quality-standards.md) without duplicate human approval.

##### Exceptions

Only a permitted check or an actual technical/resource requirement may be deferred.
Work deadlines, session time budgets and verification-reserve approvals are not
requirements and need no exception. Before use, its
record identifies the governing rule, accountable owner, approver, rationale,
compensating control, expiry, and return condition. There is no retroactive
approval and no exception for secret exposure, protected-branch bypass,
unscoped destructive action, or falsified evidence. An incident may start
without a Spec only to contain immediate harm; create the corrective Spec as
soon as containment permits.

###### Approval and Review

The exception record names its accountable owner and approver before use.
This policy fixes no other approver and records no separate review or
withdrawal step for an exception.

#### Enforcement

##### Mechanisms

Before a protected action, record the exact target, reason, risk,
recoverability, approving instruction, and smallest safe action. Stop and seek
new authorization when target or risk expands. Provider adapters and Skills
cannot weaken this control.

Immediately before a protected operation, the executing owner compares the
authenticated current user instruction with the actor, operation, exact
subject, relevant revision or candidate state, and scope recorded in the owning
Task. Confirm that approval has not been withdrawn and that no input or risk
has expanded. A prior instruction still covering these inputs needs no repeat
approval; a missing, mismatched, or withdrawn instruction blocks that operation
while independent safe work continues. User/provider authentication is the
approval source. Task tables, Git ancestry, hashes, and local validators check
record structure and integrity; they cannot authenticate consent. If no
automated authenticated route exists, retain this operator comparison and its
named attestor instead of generating an approval from a passing check.

###### Evidence

The owning Spec Task records authorization, before-state reference, command or
mutation, validation result, rollback route, and post-action outcome. A PR body
may carry the record when no Spec exists for a trivial approved Git action.
That exception does not authorize archive disposition or replace its Task and
historical-source contract under
[Documentation Protocol](../03.process/0002-documentation-protocol.md).

###### Verification

Review the action against the Surface or action table and confirm that authorization predates
the mutation, target and scope match, required evidence exists, and rollback
remains executable.

##### Limits

Task tables, Git ancestry, hashes, and local validators check record
structure and integrity; they cannot authenticate consent (Mechanisms). The
native pre-push hook cannot see a merge, so a forced merge in a form the guard
does not read stays a conduct rule, and force push and remote-history deletion
stay agent conduct rules in Git Workflow section 4 (Requirements).

#### Ownership

##### Owner

The Governance Architect writes this policy, as its front matter records.
A human authorizes each protected action, and the executing owner makes
the comparison that Enforcement requires. This policy names no separate
reviewer for itself.

##### Review Triggers

An explicit request to amend this policy authorizes the bounded corrective
edit and the update of its affected consumers under the same scope, as the
Requirements state.
The front matter `version` and `updated` fields identify the current revision.

###### Related Documents

- [SDLC](../03.process/0006-sdlc.md)
- [Role Activation](../../../.agents/governance/role-activation.md)
- [Data Handling](0002-data-handling.md)
- [Git Workflow](../03.process/0003-git-workflow.md)
- Operations procedures (`docs/05.operations/README.md`)

## 적용과 확인

### 적용 방법

Application: [Rules](#rules).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
