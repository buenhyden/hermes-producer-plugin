---
title: "Policy conflicts and derived tests plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-22"
layer: "specs"
artifact_id: "SPEC-0068-PLAN-0001"
parent_ids: ["SPEC-0068"]
initial_authorization: "SPEC-0068-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Policy conflicts and derived tests plan

## 문서 개요

### 목적과 독자

This Plan orders the work that delivers [SPEC-0068](spec.md).

### 책임과 적용 범위

Governance Architect, Platform Engineer and QA Inspector carry out WU1 to WU4.

## 내용 계약

### 입력과 전제

Work runs on branch `fix/policy-conflicts-and-derived-tests` from `main` (`051baf4`).

### 본문과 규칙

#### Overview

##### Outcome

The four policy conflicts are settled and the contract tests report only real defects.

##### Constraints

Change no assertion to hide a defect, and keep Stage 99 forms and locked product inputs unchanged.

###### Risks and Mitigations

The session store move and the delivery rules are high-risk surfaces. Run the store suites on Linux, where the scripts run, and record the solo-owner review state truthfully.

###### Escalation

Stop and report a failing check or a change that needs a new policy decision.

#### Dependencies

##### Prerequisites

The user's four decisions of 2026-12-22, and the instruction of the same day to update the agent settings, hooks, Skills, roles, governance and READMEs.

##### Shared Resources

`docs/00.workspace/**`, `.agents/**`, `.claude/**`, `.codex/**`, `docs/02.architecture/**`, `docs/98.archive/README.md`, `scripts/**`, `tests/template_contract/**`, `docs/03.specs/**` and `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Align the four rules and remove the release transition exception | none | Governance Architect | `docs/**`, `.agents/governance/**`, `scripts/lib/**`, `scripts/validation/**` | AC-0001 | V-001 |
| WU2 | Move the session, analysis and memory stores to one directory | WU1 | Platform Engineer | `scripts/harness/**`, `scripts/lib/**`, `tests/template_contract/runtime/**` | AC-0002 | V-002 |
| WU3 | Repair or honestly skip the failing contract tests | WU1 | QA Inspector | `scripts/lib/task_resolution.py`, `tests/template_contract/**` | AC-0003 | V-003 |
| WU4 | Bring the agent surface up to date | WU1 | Governance Architect | `.agents/**`, `.claude/**`, `.codex/**`, `scripts/validation/**`, `tests/**`, `docs/**` | AC-0004 | V-004 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| WU2 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| WU3 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| WU4 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |

##### Dependency Edges

WU2, WU3 and WU4 follow WU1.

###### Change and Rollback

Revert through a new PR. Before a revert, move `.workspace-memory/` capture files back only if a session has written there.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The capture, analysis and memory-store contract suites pass on Linux | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The 30 previously failing contract modules pass on Windows and Linux, and no other module newly fails | Worktree repository | Local repository | Before commit | V-003 |
| CHK-004 | The agent-surface contract modules pass and the generated agents match their sources | Worktree repository | Local repository | Before commit | V-004 |

##### Selected Checks

`bash scripts/ws.sh validate --profile changed --base HEAD`, the store suites on Linux, the 30 modules on both systems, and the whole contract suite on Linux against unmodified `main`.

##### Evidence Plan

Record commands and results in [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Documentation Protocol](../../00.workspace/03.process/0002-documentation-protocol.md) | Archive retention in the lifecycle policy, Stage 02 and Stage 98 | V-001 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| PROM-0002 | AC-0001 | Governance Architect | [Git Workflow Governance](../../00.workspace/03.process/0003-git-workflow.md) | R34 removed; delegation scope stated in Approval Boundaries | V-001 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| PROM-0003 | AC-0002 | Governance Architect | [Memory and Context](../../../.agents/governance/memory-and-context.md) | One directory for the three stores | V-002 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |
| PROM-0004 | AC-0004 | Governance Architect | [Provider Support Matrix](../../../.agents/governance/provider-support.md) | Provider sources, generated agents and provider READMEs | V-004 | [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md) |

###### Durable Meaning

The policies above hold the lasting rules; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Resolve policy conflicts and derived-workspace contract tests](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 to WU4 in [SPEC-0068-TSK-0001](01.tasks/tsk-0001-policy-conflicts-and-derived-tests.md).

### 확인 기준

CHK-001 to CHK-004 pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Resolve policy conflicts and derived-workspace contract tests](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
