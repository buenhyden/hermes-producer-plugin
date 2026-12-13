---
title: "Implement A04-MEMORY-SESSIONS state guard, TTL, and Antigravity envelope"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0050-TSK-0001"
parent_ids: ["SPEC-0050-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A04-MEMORY-SESSIONS state guard, TTL, and Antigravity envelope

## 문서 개요

### 목적과 독자

This Task records the A04-MEMORY-SESSIONS (7/19) implementation changes, selective verification evidence, and handoff to `A04A-MEMORY-LAYOUT` (8/19) for [SPEC-0050](../spec.md).

### 책임과 적용 범위

Platform Engineer owns this task record and handoff.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a04-memory-sessions` on branch `feat/a04-memory-sessions` from `main` (`9085a91`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0050-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0050-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0050 | docs/03.specs/0050-a04-memory-sessions/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0050-PLAN-0001 | docs/03.specs/0050-a04-memory-sessions/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Implemented `scripts/lib/memory_state_guard.py` covering lowercase store states (`uninitialized`, `maintenance`, `fenced`, `verify_only`, `active`), generation fencing + `VerifyToken` validation, read-only foreign DB/hot-journal rejection with byte invariance, strict `min(created+90d, decided+30d, source_expires_at)` candidate TTL without pending-outbox extension, and Antigravity event normalization (rejecting legacy Gemini CLI events and refusing `workspacePaths[0]` fallback).
2. Added `tests/template_contract/runtime/test_memory_state_guard.py` and registered `lib/memory_state_guard.py` in `scripts/README.md` (`3.2.11`).

##### Blockers and Decisions

3-DB `.workspace-memory` layout contract and consumer migration are handed off cleanly to `A04A-MEMORY-LAYOUT` (8/19).

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | State guard, foreign DB byte invariance, TTL, and Antigravity envelope tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_memory_state_guard.py` | 0 | PASS | 4/4 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Script inventory and changed docs | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Contracts, paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally; hosted CI will confirm full-history and Linux/Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | State fencing, byte-invariant foreign DB guard, strict TTL, and Antigravity envelope passed | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002 | Script inventory and Registry contracts passed | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003 | Readiness, ruff, and Prettier passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Memory state guard direct helper | scripts/README.md | Script inventory (`lib/memory_state_guard.py`, `3.2.11`) | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges A04-MEMORY-SESSIONS after hosted CI passes and hands off to `A04A-MEMORY-LAYOUT` (8/19).

## 적용과 확인

### 적용 방법

Track all A04-MEMORY-SESSIONS verification evidence and handoff conditions in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04 memory sessions plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04-MEMORY-SESSIONS.md`, `D04`, `D16`)
