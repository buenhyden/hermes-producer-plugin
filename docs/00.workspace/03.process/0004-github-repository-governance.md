---
title: "GitHub Repository Governance"
version: "5.1.1"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
artifact_id: "WS-PRC-0004"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# GitHub Repository Governance

## 문서 개요

### 목적과 독자

Document: GitHub Repository Governance. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Define intended GitHub repository controls and the evidence required before
claiming that GitHub enforces them.

###### Authority

Governance Architect owns this policy, as its front matter records. Amending it
is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md), which this policy cites.

##### Applies To

Applies to branch rules, pull requests, reviews, CODEOWNERS, Actions,
permissions, tokens, environments, security features, repository metadata, and
GitHub-specific automation.

###### Exclusions

This policy does not restate the branch roles, pull-request route, human
approval requirement, or merge and synchronization rules that
[Git Workflow](0003-git-workflow.md) owns, and it holds no time-bound repository
observation; sections 1 and 6 record both boundaries.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Branch roles, pull-request route, human approval, merge and synchronization | Git Workflow owns them; they are not restated here [1. Branch and review intent] | none | none |
| R2 | Claiming that GitHub enforces a control | Repository files express intended controls and do not prove branch protection, required checks, review dismissal, code-owner enforcement, or environment protection; current server claims require settings or API evidence captured for the relevant repository and time [1. Branch and review intent] | manual review | settings or API capture recorded in the owning work item |
| R3 | While the plan offers no server-side branch or tag protection | No policy claims a server refusal; the local pre-push hook and the written rules in Git Workflow section 4 apply; Infra DevOps adopts the protection, or records the compensating control, when the plan allows it [1. Branch and review intent] | local pre-push hook; Infra DevOps | none |
| R4 | CODEOWNERS review routing | `CODEOWNERS` routes review only after placeholders are replaced by valid users or teams and matching server rules are enabled [2. Ownership and metadata] | none | none |
| R5 | Issue and PR templates | They collect evidence and do not authorize actions or create new policy [2. Ownership and metadata] | none | none |
| R6 | Recording requests, scope, execution and planning | The `.github/**` surface is repository operations, not an instruction layer; Issues own incoming requests and their priority, the Spec owns approved scope and the acceptance contract, its Tasks own execution and evidence, and GitHub Project is a derived planning view, not another approval, execution or status ledger; link these owners in PR metadata instead of copying Spec or Task state into competing records [2. Ownership and metadata] | none | links in PR metadata |
| R7 | Acceptance | A closed Issue, including one closed automatically by a `Resolves #` reference when its pull request merges, and a Project or board state never stand in for a Task's acceptance, which only the Task's Criterion Decisions row records [2. Ownership and metadata] | none | the Task's Criterion Decisions row |
| R8 | Project synchronization | No hosted Project synchronization is adopted, so a failed Project update has no fallback to state; one is added with any synchronization adopted later, and it never overrides Task state [2. Ownership and metadata] | none | none |
| R9 | Local Project view adapter | `scripts/validation/project_view.py` emits stable IDs, short titles and derived Task state; `--issue-metadata` supplies only the same repository's Issue URL and priority, labelled external input rather than verified server authority; it writes neither documents nor Project state and copies no Task body [2. Ownership and metadata] | `scripts/validation/project_view.py` | none |
| R10 | Source references and hosted Project facts | Immutable blob URLs require exact committed-byte equality; Project configuration, fields, App permissions and sync behavior require separate actual readback; unavailable scope or HTTP errors remain unknown [2. Ownership and metadata] | none | separate actual readback |
| R11 | GitHub-native agent instructions | GitHub-native agent instruction copies are prohibited unless a future approved architecture explicitly changes this boundary [2. Ownership and metadata] | none | none |
| R12 | Workflow files | They follow the CI/CD policy: least privilege, bounded timeouts, explicit concurrency where required, immutable third-party action pins, disabled checkout credentials by default, no untrusted privileged trigger, and no self-approval or self-merge [3. Actions security] | local workflow validation | none |
| R13 | Action pins | Resolve each approved action SHA from the current workflow declaration and its change evidence; do not copy a dated pin example from policy or replace an immutable pin with a mutable tag [3. Actions security] | none | the change evidence |
| R14 | Self-hosted PR jobs | They use the untrusted-code isolation boundary defined by CI/CD Workflow; retain configuration and execution evidence before claiming that boundary is enforced [3. Actions security] | none | configuration and execution evidence |
| R15 | Workflow inventory | The active workflow set and job topology are derived from `.github/workflows/**`; do not maintain a frozen inventory or exact role matrix in prose or validation fixtures [3. Actions security] | none | none |
| R16 | Tokens and credentials | Use the narrowest token and permissions for the shortest necessary duration; never commit credentials or emit them in logs or artifacts; prefer OIDC for cloud access and protected environments for deployment [4. Tokens, secrets, and incidents] | none | none |
| R17 | A secret incident | It follows the current incident and credential-rotation procedures; history rewriting, forced ref updates, or destructive cleanup requires separate explicit authorization naming the affected refs, risk, rollback, and coordination plan; there is no blanket force-push exception [4. Tokens, secrets, and incidents] | manual review | the separate explicit authorization |
| R18 | Security features | Enable dependency, secret, and code-scanning features according to repository risk and available licensing [5. Security features and required checks] | none | none |
| R19 | Required-check configuration | It must reference current hosted check identities and be reverified after a workflow rename [5. Security features and required checks] | none | none |
| R20 | Time-bound observations, account scopes, run results, and setting snapshots | They belong in the owning Spec Task, audit, incident, release, or operations record; active policy contains durable rules only [6. Current-state evidence] | none | the owning record |
| R21 | Before integration | Confirm that review and hosted check evidence refer to the same head commit [Verification] | manual review | review and hosted check evidence for the same head commit |
| R22 | A GitHub control exception | It requires the approving human, exact repository and ref or setting, reason, compensating control, expiry, rollback, and reconciliation path; urgency does not authorize self-approval, unreviewed protected-branch changes, secret exposure, or destructive history mutation [Exceptions] | manual review | the exception record |
| R23 | Dependency update cooldowns and bot PR trust | Enforce `.github/dependency-policy.json` (`1.0.0`: patch/minor 7d, major 14d, verified security advisory 0d immediate review without auto-merge, explicit unexpired trusted allowlist 1–3d default 2d) through `scripts/lib/dependency_cooldown.py`; reject untrusted release timestamps, mutated digests reusing old release times, and actor-string-only bot trust [5. Security features and required checks] | `scripts/lib/dependency_cooldown.py`; manual review | Cooldown evaluation and required PR checks |

The rule text below is canonical; this table is its index.

###### 1. Branch and review intent

[Git Workflow](0003-git-workflow.md) owns branch roles, the pull-request route,
the human approval requirement, and the merge and synchronization rules. They
are not restated here, so a change to them has one place to be made. This file
records which GitHub controls the repository intends to rely on, and what
evidence is required before claiming GitHub enforces them.

Repository files express intended controls. They do not prove branch
protection, required checks, review dismissal, code-owner enforcement, or
environment protection. Current server claims require settings or API evidence
captured for the relevant repository and time.

When a repository plan offers no server-side branch or tag protection, no
policy claims a server refusal; the local pre-push hook and the written rules
in [Git Workflow](0003-git-workflow.md) section 4 apply, and Infra DevOps adopts
server protection or records the compensating control when the plan allows it.
Time-bound API snapshots belong in the owning Spec Task rather than this durable
policy (section 6). Public derived repositories run CI on GitHub-hosted runners;
private derived repositories use repository-dedicated self-hosted runners and
never inherit Template runner labels or tokens (`self_hosted_registered: false`
until registered and observed).

###### 2. Ownership and metadata

`CODEOWNERS` routes review only after placeholders are replaced by valid users
or teams and matching server rules are enabled. Issue and PR templates collect
evidence; they do not authorize actions or create new policy.

The `.github/**` surface is repository operations, not an instruction layer.
Issues own incoming requests and their priority; the Spec owns the approved
scope and acceptance contract; its Tasks own execution and evidence. GitHub
Project is a derived planning view of those records, not another approval,
execution or status ledger. Link these owners in PR metadata instead of copying
Spec or Task state into competing records. A closed Issue, including one closed
automatically by a `Resolves #` reference when its pull request merges, and a
Project or board state never stand in for a Task's acceptance, which only the
Task's Criterion Decisions row records. No hosted Project synchronization is
adopted, so a failed Project update has no fallback to state; one is added with
any synchronization adopted later, and it never overrides Task state.

The local `scripts/validation/project_view.py --spec <spec-path>` adapter reads
native package execution meaning and emits stable IDs, short titles and derived
Task state. Optional `--issue-metadata <repo-relative-json>` supplies only the
same repository's Issue URL and priority, labelled external input rather than
verified server authority. It writes neither documents nor Project state and
copies no Task body. Source references carry repository paths and local state;
immutable blob URLs require exact committed-byte equality. Local revision
identity does not establish hosted availability. Project configuration, fields,
App permissions and sync behavior require separate actual readback; unavailable
scope or HTTP errors remain unknown.

Common agent governance lives in Stage 00 and `.agents/**`, and provider-native
adapters live in `.claude/**`, `.codex/**`, and Antigravity's `.agents/` native
projection boundary ([Documentation Protocol](0002-documentation-protocol.md), R82).
GitHub-native agent instruction copies are
prohibited unless a future approved architecture explicitly changes this
boundary.

###### 3. Actions security

Workflow files follow the CI/CD policy: least privilege, bounded timeouts,
explicit concurrency where required, immutable third-party action pins,
disabled checkout credentials by default, no untrusted privileged trigger, and
no self-approval or self-merge. Resolve each approved action SHA from the
current workflow declaration and its change evidence; do not copy a dated pin
example from policy or replace an immutable pin with a mutable tag.

Self-hosted PR jobs use the untrusted-code isolation boundary defined by
[CI/CD Workflow](0001-ci-cd-workflow.md). Runner labels or read-only tokens alone
provide no proof of ephemeral isolation; retain configuration and execution
evidence before claiming that boundary is enforced.

The active workflow set and job topology are derived from
`.github/workflows/**`. Do not maintain a frozen inventory or exact role matrix
in prose or validation fixtures.

###### 4. Tokens, secrets, and incidents

Use the narrowest token and permissions for the shortest necessary duration.
Never commit credentials or emit them in logs or artifacts. Prefer OIDC for
cloud access and protected environments for deployment.

A secret incident follows the current incident and credential-rotation
procedures. History rewriting, forced ref updates, or destructive cleanup
requires separate explicit authorization naming the affected refs, risk,
rollback, and coordination plan. This policy does not grant a blanket
force-push exception.

###### 5. Security features and required checks

Enable dependency, secret, and code-scanning features according to repository
risk and available licensing. Required-check configuration must reference
current hosted check identities and be reverified after a workflow rename.

A successful local or hosted check does not prove that GitHub requires it.
Conversely, a settings capture does not prove the check passed for a change.

Dependency updates follow `.github/dependency-policy.json` (`1.0.0`, evaluated
by `scripts/lib/dependency_cooldown.py`): general patch/minor updates wait 7 days,
major updates wait at least 14 days, verified security advisories qualify for
0-day immediate review (never auto-merge), and explicit unexpired trusted entries
wait 1–3 days (default 2 days). Untrusted release timestamps (such as OCI
`image.created` annotations or PR creation time), mutated artifact digests on the
same tag, and bot-actor-only trust bypasses are rejected.

###### 6. Current-state evidence

Time-bound observations, account scopes, run results, and repository-setting
snapshots belong in the owning Spec Task, audit, incident, release, or
operations record. Active policy contains durable rules only.

##### Exceptions

A GitHub control exception requires the approving human, exact repository and
ref or setting, reason, compensating control, expiry, rollback, and
reconciliation path. Urgency does not authorize self-approval, unreviewed
protected-branch changes, secret exposure, or destructive history mutation.

###### Approval and Review

An exception names its approving human, as Exceptions requires. This
policy names no specific approver and records no review or withdrawal step
beyond the stated expiry, rollback, and reconciliation path.

#### Enforcement

##### Mechanisms

###### Verification

Validate repository metadata and workflows locally. For actual enforcement,
inspect current GitHub settings or API results and record the capture in the
owning work item. Confirm that review and hosted check evidence refer to the
same head commit before integration.

##### Limits

Repository files express intended controls; they do not prove branch
protection, required checks, review dismissal, code-owner enforcement, or
environment protection, and plans without server-side branch or tag protection
rely on local hooks and written workflow rules (1. Branch and review intent). A
successful local or hosted check does not prove that GitHub requires it, and a
settings capture does not prove the check passed for a change (5. Security
features and required checks). Local revision identity does not establish
hosted availability (2. Ownership and metadata).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. Under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md), routine review follows
[Quality Standards](../04.quality/0005-quality-standards.md) and a protected Stage 00 policy
change needs human authorization before mutation. This policy names no other
reviewer or approver.

##### Review Triggers

A change to this policy follows the amendment basis under Authority.
The front matter records this policy's current version and last update date.
This policy records no separate migration or adoption step for itself; its
recorded checks are those under Verification.

###### Related Documents

- [Git Workflow](0003-git-workflow.md)
- [CI/CD Workflow](0001-ci-cd-workflow.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [Quality Standards](../04.quality/0005-quality-standards.md)
- Operations procedures (`docs/05.operations/README.md`)
- [GitHub Repository Surface](../../../.github/repository-surface.md)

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
