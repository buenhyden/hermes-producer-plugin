---
title: "Derived contract suite and agent template plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-22"
layer: "specs"
artifact_id: "SPEC-0069-PLAN-0001"
parent_ids: ["SPEC-0069"]
initial_authorization: "SPEC-0069-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Derived contract suite and agent template plan

## 문서 개요

### 목적과 독자

This Plan orders the work that delivers [SPEC-0069](spec.md).

### 책임과 적용 범위

Governance Architect, Platform Engineer and QA Inspector carry out WU1 to WU3.

## 내용 계약

### 입력과 전제

Work runs on branch `fix/derived-contract-tests-and-agent-template` from `main` (`0c0ed11`).

### 본문과 규칙

#### Overview

##### Outcome

The contract suite reports only real defects, and each Claude agent follows its role file.

##### Constraints

Change no assertion to hide a defect, and keep locked product inputs unchanged.

###### Risks and Mitigations

A skip can hide a defect. Skip only what a derived workspace cannot run, name the reason in the skip, and correct every other expectation against the current source.

###### Escalation

Stop and report a failing check or a change that needs a new policy decision.

#### Dependencies

##### Prerequisites

The user's instructions of 2026-12-22 to add the four `scripts/AGENTS.md` notes and to handle the Linux tests and the Claude agent template.

##### Shared Resources

`docs/99.templates/**`, `docs/01.requirements/README.md`, `docs/03.specs/**`, `.claude/agents/**`, `scripts/**` and `tests/template_contract/**`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add the environment notes and correct the Stage 01 index | none | Governance Architect | `scripts/AGENTS.md`, `docs/**` | AC-0001 | V-001 |
| WU2 | Repair the failing contract modules and the defects behind them | none | QA Inspector | `scripts/lib/**`, `tests/template_contract/**` | AC-0002 | V-002 |
| WU3 | Add the role instruction to the Claude agent template and regenerate | none | Governance Architect | `docs/99.templates/**`, `.claude/agents/**` | AC-0003 | V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0069-TSK-0001](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md) |
| WU2 | [SPEC-0069-TSK-0001](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md) |
| WU3 | [SPEC-0069-TSK-0001](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md) |

##### Dependency Edges

The three work units are independent.

###### Change and Rollback

Revert through a new PR and regenerate the agents.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | Every contract module runs without a failure on Linux, and each skip names what is absent | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The generated agents match their template | Worktree repository | Local repository | Before commit | V-003 |

##### Selected Checks

Every member of `bash scripts/ws.sh validate --profile changed --base HEAD`, the whole contract suite on Linux, and the projection check.

##### Evidence Plan

Record commands and results in [SPEC-0069-TSK-0001](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0003 | Governance Architect | [Claude agent template](../../99.templates/02.templates/92.runtime/claude-agent.template.md) | The 18 generated Claude agents | V-003 | [SPEC-0069-TSK-0001](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md) |

###### Durable Meaning

The template and `scripts/AGENTS.md` hold the lasting text; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Repair the derived contract suite and the Claude agent template](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 to WU3 in [SPEC-0069-TSK-0001](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md).

### 확인 기준

CHK-001 to CHK-003 pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Repair the derived contract suite and the Claude agent template](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
