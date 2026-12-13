---
title: "A05 parallel roles plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0052-PLAN-0001"
parent_ids: ["SPEC-0052"]
initial_authorization: "SPEC-0052-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A05 parallel roles plan

## 문서 개요

### 목적과 독자

This Plan sequences `scripts/lib/native_parallel_coordinator.py`, unit tests, and registration for [SPEC-0052](spec.md).

### 책임과 적용 범위

Platform Engineer owns the coordinator and tests under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a05-parallel-roles` on branch `feat/a05-parallel-roles` from `main` (`6392082`).

### 본문과 규칙

#### Overview

##### Outcome

Deliver `scripts/lib/native_parallel_coordinator.py` and `tests/template_contract/runtime/test_native_parallel_coordinator.py`.

##### Constraints

Reject CLI worker pools, preserve existing 18 roles, keep scripts under 800 lines, and do not fabricate live multi-child native runtime observations.

###### Risks and Mitigations

None; module composes cleanly over `memory_state_guard.py`.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #14 (`SPEC-0051`, `6392082`) merged into `main`.

##### Shared Resources

`scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `scripts/lib/native_parallel_coordinator.py`, `test_native_parallel_coordinator.py`, update `scripts/README.md`, and author `SPEC-0052` | none | Platform Engineer | `scripts/lib/native_parallel_coordinator.py`, `scripts/README.md`, `tests/template_contract/runtime/test_native_parallel_coordinator.py`, `docs/03.specs/0052-a05-parallel-roles/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0052-TSK-0001](01.tasks/tsk-0001-a05-parallel-roles.md) |

##### Dependency Edges

Coordinator, tests, registration, and `SPEC-0052` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit tests pass | `test_native_parallel_coordinator.py` | Local Python | After edits | V-001 |
| CHK-002 | Contracts and script inventory pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_native_parallel_coordinator.py`, `contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0052-TSK-0001](01.tasks/tsk-0001-a05-parallel-roles.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Docs Governance | [Scripts & Utilities](../../../scripts/README.md) | Register `lib/native_parallel_coordinator.py` (`3.2.13`) | V-002 | [SPEC-0052-TSK-0001](01.tasks/tsk-0001-a05-parallel-roles.md) |

###### Durable Meaning

`scripts/lib/native_parallel_coordinator.py` owns native subagent WBS coordination, disjoint write-scope leases, generation/state fencing, and Antigravity handoff packet construction.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A05 native parallel WBS coordinator, write leases, and generation guard](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0052-TSK-0001](01.tasks/tsk-0001-a05-parallel-roles.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A05 native parallel WBS coordinator, write leases, and generation guard](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A05-PARALLEL-ROLES.md`, `D05`)
