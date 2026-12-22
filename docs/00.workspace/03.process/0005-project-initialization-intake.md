---
title: "Project Initialization Intake"
version: "4.0.4"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
artifact_id: "WS-PRC-0005"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Project Initialization Intake

## 문서 개요

### 목적과 독자

Document: Project Initialization Intake. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Require explicit project identity, scope, ownership, runtime, quality, security,
and operations decisions before a derived project creates governed artifacts or
stack-specific automation.

###### Authority

Governance Architect owns this policy, as its front matter records. This file
cites no separate basis for amending it. Any Stage 00 policy change still
falls under the first row of the [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
Surface or action table.

##### Applies To

Applies when this repository is converted from the reusable template into a
derived project or when a derived project activates a new application stack.

###### Exclusions

Stack activation under this policy does not gate template release, validation,
documentation, security, and operations work; section 4 keeps that work available
without an application stack. Model and account selection follows
[Model Policy](../../../.agents/governance/model-policy.md), as section 3 records.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Before project-specific generation | Record project name, purpose, stakeholders and owning organization; product boundary, primary users, success criteria and explicit non-goals; repository, license, security contact, data classification and external service boundaries; selected runtime, language, package manager, framework, persistence and deployment target, or an explicit `not selected` value; test, coverage, lint, format, type, build, release, rollback and operations expectations; human and canonical agent role ownership [1. Intake before generation] | none | the intake record |
| R2 | Choosing a stack | Do not infer a stack from examples, installed local tools, or agent preference [1. Intake before generation] | none | none |
| R3 | Unknown or optional intake choices | Unknown mandatory choices remain blockers; optional choices may be deferred with an owner and follow-up condition [1. Intake before generation] | none | the recorded owner and follow-up condition |
| R4 | Bootstrap identity transition | Bootstrap accepts only a valid schema-v1 identity with `workspace_mode: template`; a dry run leaves it unchanged; a successful non-dry run atomically changes the mode to `derived` and sets the project name; failure restores the prior state [2. Template-to-derived transition] | Bootstrap | a dry run leaves `.project-template.json` byte-identical and a successful bootstrap produces `workspace_mode: derived` |
| R5 | Bootstrap seed creation | Bootstrap may create the first draft Stage 01 Requirement seed; it must not create Architecture, Spec Package, Operations, Reference, or Archive instances before their applicable SDLC transition and Registry contract are satisfied [2. Template-to-derived transition] | `bash scripts/ws.sh validate-derived`; `bash scripts/ws.sh validate` | no undeclared stack or stage artifact appears |
| R6 | Generated TODOs | They are draft intake prompts, not approved requirements [2. Template-to-derived transition] | none | none |
| R7 | Template maintenance artifacts | They remain in the upstream template repository and are not copied into a derived project; Stage 98 keeps only its empty catalog router [3. Release-template boundary] | distribution validator | none |
| R8 | Deriving a project | Derive only from a history without the maintenance surface: create the repository from `main` with "Use this template", or clone it with `git clone --single-branch --branch main` [3. Release-template boundary] | Bootstrap refuses a history in which any ref retained Archive records, before it changes a file | none |
| R9 | Release process | It uses the Stage 05 release runbook and strict distribution verification; do not retain compatibility documents, redirects, historical packages, or migration ledgers to explain the transition [3. Release-template boundary] | strict distribution verification | none |
| R10 | Model and account selection at intake | It follows Model Policy; generated intake carries no upstream configured model or effort; record destination provider, authorized model/effort choice, available account access evidence and permission constraints before configuring its native source [3. Release-template boundary] | none | the recorded provider, choice, access evidence and constraints |
| R11 | An unavailable observation at intake | It remains unobserved; do not collect credentials or private stores, make a paid probe or change global runtime settings to complete intake [3. Release-template boundary] | none | none |
| R12 | Activating a stack | A stack becomes active only after intake names its concrete choices and creates the corresponding manifest [4. Conditional stack activation] | none | the corresponding manifest |
| R13 | Before activating Backend Engineer or Frontend Engineer | Intake also names concrete implementation paths, accompanying implementation-test paths, and independent verification paths with one writer per file; available definitions and discovered adapters do not satisfy this requirement [4. Conditional stack activation] | none | the intake record |
| R14 | Work without an application stack | Template release, validation, documentation, security, and operations work remains available without an application stack [4. Conditional stack activation] | none | none |
| R15 | Once a stack is active | The derived project must align source and test structure; deterministic dependency installation and lock strategy; lint, format, type, build, test, and project-declared coverage evidence with measured scope, risk, baseline, environment and explicit threshold; data and secret handling; stack-specific CI jobs and deployment approvals; root README, `.env.example` placeholder names, and `DESIGN.md` when UI is in scope; current Stage 05 release, rollback, incident, and service procedures required by the operating model [4. Conditional stack activation] | none | none |
| R16 | Base template | It remains stack-neutral and must not fail because optional application tooling is absent [4. Conditional stack activation] | none | none |
| R17 | Runtime surfaces during bootstrap | `.claude/**` and `.codex/**` remain provider-native adapters subordinate to Stage 00; do not create cross-provider hook stores, a tracked default MCP server, or a parallel policy tree; `.workspace/**` and `.agent-work/**` remain local, transient, and untracked [5. Runtime surfaces] | none | none |
| R18 | After the identity transition | Use the Stage 99 Registry and forms in canonical SDLC order: Requirement, Architecture, Spec Package, then Operations; a new stage artifact is authored only when the upstream authority is sufficient or an approved exception records the missing input and risk [6. Authoring sequence] | none | the approved exception record when used |
| R19 | Deferring an intake item | An optional intake item may be deferred when its owner, decision trigger, and affected downstream work are recorded; project purpose, authority ownership, security contact, protected-action boundaries, and any runtime required for the next stage cannot be inferred or silently deferred [Exceptions] | none | the recorded owner, decision trigger and affected downstream work |

The rule text below is canonical; this table is its index.

###### 1. Intake before generation

Before project-specific generation, record:

- project name, purpose, stakeholders, and owning organization;
- product boundary, primary users, success criteria, and explicit non-goals;
- repository, license, security contact, data classification, and external
  service boundaries;
- selected runtime, language, package manager, framework, persistence, and
  deployment target, or an explicit `not selected` value;
- test, coverage, lint, format, type, build, release, rollback, and operations
  expectations;
- human and canonical agent role ownership.

Do not infer a stack from examples, installed local tools, or agent preference.
Unknown mandatory choices remain blockers; optional choices may be deferred
with an owner and follow-up condition.

###### 2. Template-to-derived transition

`.project-template.json` is the machine identity. Bootstrap accepts only a
valid schema-v1 identity with `workspace_mode: template`. A dry run leaves it
unchanged. A successful non-dry run atomically changes the mode to `derived`
and sets the project name; failure restores the prior state.

Bootstrap may create the first draft Stage 01 Requirement seed. It must not
create Architecture, Spec Package, Operations, Reference, or Archive instances
before their applicable SDLC transition and Registry contract are satisfied.
Registered empty stage routers are reusable structure, not project instances.
Generated TODOs are draft intake prompts, not approved requirements.

###### 3. Release-template boundary

`main` is the clean template-consumption surface. In the base release skeleton,
The distribution validator selects the required empty README and folder `AGENTS.md` routing structure. Template
maintenance artifacts remain in the upstream template repository and are not copied into a
derived project. Stage 98 keeps only its empty catalog router.

Derive a project only from a history without the maintenance surface: create
the repository from `main` with "Use this template", or clone it with
`git clone --single-branch --branch main`. Bootstrap refuses a history in which
any ref retained Archive records, before it changes a file.

The release process uses the Stage 05 release runbook and strict distribution
verification. Do not retain compatibility documents, redirects, historical
packages, or migration ledgers to explain the transition.

Model/account selection follows [Model Policy](../../../.agents/governance/model-policy.md). Generated
intake carries no upstream configured model or effort. Record destination
provider, authorized model/effort choice, available account access evidence and
permission constraints before configuring its native source. An unavailable
observation remains unobserved; do not collect credentials or private stores,
make a paid probe or change global runtime settings to complete intake.

###### 4. Conditional stack activation

A stack becomes active only after intake names its concrete choices and creates
the corresponding manifest. Before activating Backend Engineer or Frontend
Engineer, intake also names concrete implementation paths, accompanying
implementation-test paths, and independent verification paths with one writer
per file. Their available definitions and discovered adapters do not satisfy
this requirement. Template release, validation, documentation, security, and
operations work remains available without an application stack.

Once active, the derived project must align:

- source and test structure;
- deterministic dependency installation and lock strategy;
- lint, format, type, build, test, and project-declared coverage evidence
  with measured scope, risk, baseline, environment and explicit threshold;
- data and secret handling;
- stack-specific CI jobs and deployment approvals;
- root README, `.env.example` placeholder names, and `DESIGN.md` when UI is in
  scope;
- current Stage 05 release, rollback, incident, and service procedures required
  by the operating model.

The base template remains stack-neutral and must not fail because optional
application tooling is absent.

###### 5. Runtime surfaces

`.claude/**` and `.codex/**` remain provider-native adapters subordinate to
Stage 00. Do not create cross-provider hook stores, a tracked default MCP
server, or a parallel policy tree during bootstrap. `.workspace/**` and
`.agent-work/**` remain local, transient, and untracked.

###### 6. Authoring sequence

After the identity transition, use the Stage 99 Registry and forms in canonical
SDLC order: Requirement, Architecture, Spec Package, then Operations. A new
stage artifact is authored only when the upstream authority is sufficient or
an approved exception records the missing input and risk.

##### Exceptions

An optional intake item may be deferred when its owner, decision trigger, and
affected downstream work are recorded. Project purpose, authority ownership,
security contact, protected-action boundaries, and any runtime required for the
next stage cannot be inferred or silently deferred.

###### Approval and Review

A deferral is recorded with its owner and decision trigger, as Exceptions states. This policy names no separate approver and records no
separate review or withdrawal step.

#### Enforcement

##### Mechanisms

###### Verification

Confirm a dry run leaves `.project-template.json` byte-identical, a successful
bootstrap produces `workspace_mode: derived`, and no undeclared stack or stage
artifact appears. Then run `bash scripts/ws.sh validate-derived` and
`bash scripts/ws.sh validate`.

##### Limits

The available Backend Engineer and Frontend Engineer definitions and
discovered adapters do not satisfy the activation requirement (4. Conditional
stack activation). Generated TODOs are draft intake prompts, not approved
requirements (2. Template-to-derived transition), and an unavailable model or
account observation remains unobserved (3. Release-template boundary).

#### Ownership

##### Owner

Governance Architect writes this policy, as its front matter records. This file
names no separate reviewer or approver.

##### Review Triggers

The front matter records this policy's current version and last update date.
This policy records no separate migration or adoption step for itself; its
recorded checks are those under Verification.

###### Related Documents

- [Bootstrap](../../../.agents/governance/bootstrap.md)
- [Environment Readiness](../05.environment/0001-environment-readiness.md)
- [Documentation Protocol](0002-documentation-protocol.md)
- [SDLC Gates](0007-sdlc-gates.md)
- [Template Document Lifecycle](0008-template-document-lifecycle.md)
- Stage 99 Templates (`docs/99.templates/README.md`)
- Project Operations guides (`docs/05.operations/README.md`)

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
