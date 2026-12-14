---
title: "Implement A04A-MEMORY-LAYOUT 3-DB contract and resolver"
version: "1.0.1"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0051-TSK-0001"
parent_ids: ["SPEC-0051-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A04A-MEMORY-LAYOUT 3-DB contract and resolver

## 문서 개요

### 목적과 독자

This Task records the A04A-MEMORY-LAYOUT (8/19) implementation changes, selective verification evidence, and handoff to `A05-PARALLEL-ROLES` (9/19) for [SPEC-0051](../spec.md).

### 책임과 적용 범위

Platform Engineer owns this task record and handoff.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a04a-memory-layout` on branch `feat/a04a-memory-layout` from `main` (`6632fea`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0051-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0051-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0051 | docs/03.specs/0051-a04a-memory-layout/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0051-PLAN-0001 | docs/03.specs/0051-a04a-memory-layout/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `.agents/governance/shared-memory-contract.json` (`2.0.0`) declaring the canonical 3-DB `.workspace-memory/` layout (`memory.sqlite3`, `capture.sqlite3`, `analysis.sqlite3`, `identity.json`), `temporary_root = ".workspace/**"`, `worktree_root = ".worktrees"`, 5 lowercase states, allowed transitions, 3 providers (`codex`, `claude`, `antigravity`), and single `generation` field.
2. Implemented `scripts/lib/memory_layout.py` providing `resolve_layout`, `validate_state_transition`, `check_target_collision` (`TARGET_COLLISION`), and `plan_generation_rotation`.
3. Bound `SHARED-MEMORY-LAYOUT` (`active`) in `governance-ownership.json`, updated `.agents/governance/README.md` (`4.0.2`) and `scripts/README.md` (`3.2.12`), and added `tests/template_contract/runtime/test_memory_layout.py`.

##### Blockers and Decisions

No blocking conflicts. Legacy `_workspace/**` remains untouched until final stage consumption.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Layout resolver, state transitions, and collision tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_memory_layout.py` | 0 | PASS | 3/3 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Governance ownership and script inventory | Local Windows Python 3.13 | `python -X utf8 scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Contracts, paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally; hosted CI will confirm full-history and Linux/Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | 3-DB layout contract (`2.0.0`), resolver, transitions, and `TARGET_COLLISION` passed | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002 | Ownership and script inventory passed | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003 | Readiness, ruff, and Prettier passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Shared memory 3-DB layout contract (`2.0.0`) | .agents/governance/README.md | Documents index (`4.0.2`) | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges A04A-MEMORY-LAYOUT after hosted CI passes and hands off to `A05-PARALLEL-ROLES` (9/19).

## 적용과 확인

### 적용 방법

Track all A04A-MEMORY-LAYOUT verification evidence and handoff conditions in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04A memory layout plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04A-MEMORY-LAYOUT.md`, `D16`)
