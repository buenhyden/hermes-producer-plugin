---
title: "Implement A05-PARALLEL-ROLES coordinator and lease guard"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0052-TSK-0001"
parent_ids: ["SPEC-0052-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A05-PARALLEL-ROLES coordinator and lease guard

## 문서 개요

### 목적과 독자

This Task records the A05-PARALLEL-ROLES (9/19) implementation changes, selective verification evidence, and handoff to `A06-HOOKS` (10/19) for [SPEC-0052](../spec.md).

### 책임과 적용 범위

Platform Engineer owns this task record and handoff.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a05-parallel-roles` on branch `feat/a05-parallel-roles` from `main` (`6392082`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0052-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0052-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0052 | docs/03.specs/0052-a05-parallel-roles/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0052-PLAN-0001 | docs/03.specs/0052-a05-parallel-roles/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Implemented `scripts/lib/native_parallel_coordinator.py` enforcing native subagent-only delegation, DAG dependencies, disjoint write-scope leases with fail/cancel release, A04/A04A `active` state and generation checks, non-propagation of `verify_only` tokens, and Antigravity fresh-context handoff packet construction.
2. Added `tests/template_contract/runtime/test_native_parallel_coordinator.py` and registered `lib/native_parallel_coordinator.py` in `scripts/README.md` (`3.2.13`).

##### Blockers and Decisions

Live multi-child Antigravity subagent overlap execution remains distinct from unit-tested coordinator logic (`NOT_RUN` for live multi-child observation).

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Parallel coordinator unit tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_native_parallel_coordinator.py` | 0 | PASS | 4/4 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Script inventory and Registry contracts | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally; hosted CI will confirm full-history and Linux/Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Coordinator unit tests passed (4/4) | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002 | Script inventory and Registry contracts passed | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003 | Readiness, ruff, and Prettier passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Native parallel coordinator direct helper | scripts/README.md | Script inventory (`lib/native_parallel_coordinator.py`, `3.2.13`) | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges A05-PARALLEL-ROLES after hosted CI passes and hands off to `A06-HOOKS` (10/19).

## 적용과 확인

### 적용 방법

Track all A05-PARALLEL-ROLES verification evidence and handoff conditions in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A05 parallel roles plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A05-PARALLEL-ROLES.md`, `D05`)
