---
title: "A04 memory sessions plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0050-PLAN-0001"
parent_ids: ["SPEC-0050"]
initial_authorization: "SPEC-0050-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A04 memory sessions plan

## 문서 개요

### 목적과 독자

This Plan sequences `scripts/lib/memory_state_guard.py`, unit tests, and registration for [SPEC-0050](spec.md).

### 책임과 적용 범위

Platform Engineer owns the module and tests under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a04-memory-sessions` on branch `feat/a04-memory-sessions` from `main` (`9085a91`).

### 본문과 규칙

#### Overview

##### Outcome

Deliver `scripts/lib/memory_state_guard.py` and `tests/template_contract/runtime/test_memory_state_guard.py` ready for `A04A-MEMORY-LAYOUT` consumption.

##### Constraints

Do not mutate foreign DBs or sidecars, do not perform 3-DB layout migration before `A04A`, and do not execute P17 reset.

###### Risks and Mitigations

Read-only SQLite URI handling differs subtly across OS path formats. Mitigate by using `Path.resolve().as_posix()` and verifying on both local Windows and hosted Linux/Windows CI.

###### Escalation

Escalate any cross-OS SQLite failure to the user.

#### Dependencies

##### Prerequisites

PR #12 (`SPEC-0049`, `9085a91`) merged into `main`.

##### Shared Resources

`scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `scripts/lib/memory_state_guard.py`, `tests/template_contract/runtime/test_memory_state_guard.py`, register in `scripts/README.md`, and author `SPEC-0050` | none | Platform Engineer | `scripts/lib/memory_state_guard.py`, `scripts/README.md`, `tests/template_contract/runtime/test_memory_state_guard.py`, `docs/03.specs/0050-a04-memory-sessions/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0050-TSK-0001](01.tasks/tsk-0001-a04-memory-sessions.md) |

##### Dependency Edges

Guard module, tests, registration, and `SPEC-0050` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit tests pass on native Windows | `test_memory_state_guard.py` | Local Python | After edits | V-001 |
| CHK-002 | Contracts, inventory, paths, ruff, Prettier, and doc-readiness pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Lifecycle transitions pass with zero diagnostics | `9085a91..HEAD` | Local Git | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_memory_state_guard.py`, `contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff format --check`, `prettier --check`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0050-TSK-0001](01.tasks/tsk-0001-a04-memory-sessions.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Docs Governance | [Scripts & Utilities](../../../scripts/README.md) | Register `lib/memory_state_guard.py` (`3.2.11`) | V-002 | [SPEC-0050-TSK-0001](01.tasks/tsk-0001-a04-memory-sessions.md) |

###### Durable Meaning

`scripts/lib/memory_state_guard.py` owns store state fencing, foreign DB/hot-journal read-only checks, strict candidate TTL, and Antigravity event normalization.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04 shared memory state fencing, purpose guard, TTL, and Antigravity capture](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0050-TSK-0001](01.tasks/tsk-0001-a04-memory-sessions.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04 shared memory state fencing, purpose guard, TTL, and Antigravity capture](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04-MEMORY-SESSIONS.md`, `D04`, `D16`)
