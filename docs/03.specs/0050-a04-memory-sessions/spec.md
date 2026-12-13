---
title: "A04 shared memory state fencing, purpose guard, TTL, and Antigravity capture"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0050"
initial_authorization: "SPEC-0050-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A04 shared memory state fencing, purpose guard, TTL, and Antigravity capture

## 문서 개요

### 목적과 독자

This Spec defines the A04-MEMORY-SESSIONS (7/19) implementation in `hermes-producer-plugin` (`main`): common lowercase store states (`uninitialized`, `maintenance`, `fenced`, `verify_only`, `active`), generation fencing, read-only foreign DB / hot-journal rejection without byte mutation, strict candidate/outbox TTL (`min(created+90d, decided+30d, source_expires_at)` with no pending extension), and Antigravity capture event normalization.

### 책임과 적용 범위

Platform Engineer owns `scripts/lib/memory_state_guard.py` and `tests/template_contract/runtime/test_memory_state_guard.py`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0049` (`A03-NATIVE`, `9085a91`). Prepares the safe reader/writer/TTL/envelope primitives consumed by `A04A-MEMORY-LAYOUT` (8/19) without deleting existing data or performing P17 reset.

### 본문과 규칙

#### Overview

##### Goal

Implement `scripts/lib/memory_state_guard.py` enforcing D04/D16 store states, generation fencing, byte-preserving foreign DB/hot-journal rejection, strict candidate TTL without pending-outbox extension, and Antigravity event normalization.

###### Owning Requirements

Apply the memory and session governance boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, `A04A-MEMORY-LAYOUT` (8/19), and session capture/analysis consumers.

#### Scope

##### In Scope

Scope: `scripts/lib/memory_state_guard.py`, `tests/template_contract/runtime/test_memory_state_guard.py`, `scripts/README.md` (`3.2.11`), `SPEC-0050`, `docs/03.specs/README.md` (`8.0.15`), and `docs/99.templates/registry.json` (`SPEC = 50`).

##### Out of Scope

Excludes `A04A-MEMORY-LAYOUT` 3-DB migration and `_workspace/**` path migration, live Antigravity runtime observation, and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

`admit_write` enforces `workspace_id`, `generation`, and lowercase store states (`active`, `maintenance` drain-only, `fenced`, `verify_only` with scoped unexpired `VerifyToken`). `inspect_sqlite_purpose` checks `store_meta` in read-only URI mode and refuses foreign hot-journals without mutating DB or sidecar bytes. `is_candidate_expired` enforces `min(created+90d, decided+30d, source_expires_at)` regardless of `pending` outbox state. `normalize_antigravity_event` maps official Antigravity events with canonical workspace root matching and nullable unobserved fields.

##### Failure Behavior

Reject generation/workspace mismatches, foreign hot-journals, purpose mismatches, legacy Gemini CLI events (`BeforeAgent`, `BeforeTool`), and unmatched workspace roots with `StoreGuardError`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | State fencing, foreign DB/hot-journal byte invariance, strict TTL, and Antigravity envelope tests pass | `tests/template_contract/runtime/test_memory_state_guard.py` | Local Python | After runtime edits | V-001 |
| CHK-002 | Script inventory, ruff format, Prettier, contracts, and doc-readiness pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `9085a91..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `memory_state_guard.py` passes unit tests for generation fencing, `verify_only` token, foreign DB/hot-journal byte invariance, strict TTL, and Antigravity event normalization | REQ-0001-FR-0003 |
| AC-0002 | `scripts/README.md` (`3.2.11`) and `docs/03.specs/README.md` (`8.0.15`) pass script inventory and contract checks | REQ-0001-FR-0003 |
| AC-0003 | Ruff, Prettier, doc-readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_memory_state_guard.py` passes all 4 unit tests | Unit tests | `tests/template_contract/runtime/test_memory_state_guard.py` |
| V-002 | AC-0002 | `workspace.py script-inventory`, `contracts --mode registry`, and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a04-memory-sessions.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a04-memory-sessions.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A04-MEMORY-SESSIONS (7/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A04 memory sessions plan](plan.md) inside `.worktrees/a04-memory-sessions` and record observed evidence in [SPEC-0050-TSK-0001](01.tasks/tsk-0001-a04-memory-sessions.md).

### 확인 기준

All selective unit, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for memory/session safety boundaries. |
| implements | [Memory and Context](../../../.agents/governance/memory-and-context.md) | Memory and context governance authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04-MEMORY-SESSIONS.md`, `D04-shared-memory-sessions.md`, `D16-memory-layout-workspace-migration.md`)
