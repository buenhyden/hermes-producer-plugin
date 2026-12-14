---
title: "A12 prepare cutover plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0058-PLAN-0001"
parent_ids: ["SPEC-0058"]
initial_authorization: "SPEC-0058-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A12 prepare cutover plan

## 문서 개요

### 목적과 독자

This Plan sequences `scripts/lib/cutover_readiness.py`, unit tests, and registry/README updates for [SPEC-0058](spec.md).

### 책임과 적용 범위

Platform Engineer owns the cutover readiness guard and tests under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a12-cutover` on branch `feat/a12-prepare-cutover` from `main` (`e4d5a0d`).

### 본문과 규칙

#### Overview

##### Outcome

Deliver the derived-workspace cutover readiness validator and 5 passing unit/CLI tests.

##### Constraints

Keep `mutation_allowed=false`, `writer_fence_active=false`, and `git_history_reset_excluded=true`; perform zero destructive mutations.

###### Risks and Mitigations

None; read-only plan validator.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #20 (`SPEC-0057`, `e4d5a0d`) merged into `main`.

##### Shared Resources

`scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `cutover_readiness.py`, `test_cutover_readiness.py`, update READMEs/registry, and author `SPEC-0058` | none | Platform Engineer | `scripts/lib/cutover_readiness.py`, `scripts/README.md`, `tests/template_contract/runtime/test_cutover_readiness.py`, `docs/03.specs/0058-a12-prepare-cutover/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0058-TSK-0001](01.tasks/tsk-0001-a12-prepare-cutover.md) |

##### Dependency Edges

Guard, tests, README updates, and `SPEC-0058` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit and CLI tests pass | `test_cutover_readiness.py` | Local Python | After edits | V-001 |
| CHK-002 | Inventory and contracts pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_cutover_readiness.py`, `contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0058-TSK-0001](01.tasks/tsk-0001-a12-prepare-cutover.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Docs Governance | [Scripts & Utilities](../../../scripts/README.md) | Register `lib/cutover_readiness.py` (`3.2.19`) | V-002 | [SPEC-0058-TSK-0001](01.tasks/tsk-0001-a12-prepare-cutover.md) |

###### Durable Meaning

`scripts/lib/cutover_readiness.py` owns derived-workspace cutover readiness and safety invariant validation.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A12 derived-workspace cutover readiness and rehearsal guard](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0058-TSK-0001](01.tasks/tsk-0001-a12-prepare-cutover.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A12 derived-workspace cutover readiness and rehearsal guard](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A12-PREPARE-CUTOVER.md`, `D13`)
