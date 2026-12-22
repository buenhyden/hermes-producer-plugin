---
title: "Agent surface hooks and release body plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0072-PLAN-0001"
parent_ids: ["SPEC-0072"]
initial_authorization: "SPEC-0072-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Agent surface hooks and release body plan

## 문서 개요

### 목적과 독자

This Plan orders the work that delivers [SPEC-0072](spec.md).

### 책임과 적용 범위

Platform Engineer and Governance Architect carry out WU1 to WU3.

## 내용 계약

### 입력과 전제

Work runs on branch `fix/agent-surface-hooks` from `main` (`8ab7076`).

### 본문과 규칙

#### Overview

##### Outcome

The two delivery limits hold in every shell tool, and the release preparation can open its PR.

##### Constraints

Add no permission rule, and weaken no existing denial.

###### Risks and Mitigations

A scoped `PowerShell(...)` permission rule would turn on a tool that the Bash deny rules keep off while Git Bash is installed. Change only the hook matcher.

###### Escalation

Stop and report a failing check or a change that needs a new policy decision.

#### Dependencies

##### Prerequisites

User instruction received on 2026-12-22: check, improve and update the hooks, Skills, rules, roles, governance, agents, prompts and knowledge.

##### Shared Resources

`.claude/**`, `scripts/**`, `tests/template_contract/**` and `.agents/governance/provider-support.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Align the policy texts and record the package | WU2 | Governance Architect | `.agents/governance/provider-support.md`, `docs/00.workspace/03.process/0001-ci-cd-workflow.md`, `docs/00.workspace/03.process/0009-versioning.md`, `scripts/AGENTS.md`, `docs/03.specs/**`, `docs/99.templates/registry.json` (issued SPEC number) | AC-0001 | V-001 |
| WU2 | Extend the guard and share it with the Antigravity adapter | none | Platform Engineer | `.claude/hooks/git-delivery-guard.py`, `.claude/settings.json`, `scripts/**`, `tests/template_contract/**` | AC-0002 | V-002 |
| WU3 | Repair the release PR body | none | Platform Engineer | `scripts/lib/release_pr_body.py`, `.github/PULL_REQUEST_TEMPLATE.md`, `tests/template_contract/**` | AC-0003 | V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0072-TSK-0001](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md) |
| WU2 | [SPEC-0072-TSK-0001](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md) |
| WU3 | [SPEC-0072-TSK-0001](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md) |

##### Dependency Edges

WU1 describes the result of WU2. WU3 is independent.

###### Change and Rollback

Revert through a new PR.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The delivery limits hold in the guard, its settings and the Antigravity adapter | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The release body renders from the current template | Worktree repository | Local repository | Before commit | V-003 |

##### Selected Checks

Every member of `bash scripts/ws.sh validate --profile changed --base HEAD`, and the six affected contract modules on Windows and Linux.

##### Evidence Plan

Record commands and results in [SPEC-0072-TSK-0001](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Provider Support](../../../.agents/governance/provider-support.md) | none | V-002 | [SPEC-0072-TSK-0001](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md) |

###### Durable Meaning

Provider Support holds the lasting description; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Extend the delivery guard and repair the release body](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 to WU3 in [SPEC-0072-TSK-0001](01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md).

### 확인 기준

CHK-001 to CHK-003 pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Extend the delivery guard and repair the release body](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
