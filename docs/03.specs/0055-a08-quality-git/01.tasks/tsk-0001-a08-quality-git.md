---
title: "Implement A08-QUALITY-GIT selective quality gate helper"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0055-TSK-0001"
parent_ids: ["SPEC-0055-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A08-QUALITY-GIT selective quality gate helper

## 문서 개요

### 목적과 독자

This Task records the A08-QUALITY-GIT (12/19) implementation changes, selective verification evidence, and handoff to `A09-RUNNERS-BOTS` (13/19) for [SPEC-0055](../spec.md).

### 책임과 적용 범위

Platform Engineer owns this task record and handoff.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a08-quality-git` on branch `feat/a08-quality-git` from `main` (`eec4cf2`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0055-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Platform Engineer executes WU1 under the user's explicit sequential derived governance instruction.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0055-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0055 | docs/03.specs/0055-a08-quality-git/spec.md | User instruction (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0055-PLAN-0001 | docs/03.specs/0055-a08-quality-git/plan.md | User instruction | User | Current session record |

#### Execution Log

##### Work Performed

1. Implemented `scripts/lib/selective_quality_gate.py` covering initial-root/zero-before-SHA vs truncated/unresolved-base classification, always-concluding CI aggregate verdicts (`PASS`, `FAIL`, `EXECUTION_UNAVAILABLE`), content-bound evidence reuse keys, and risk-tier classification.
2. Added 5 unit/CLI tests in `tests/template_contract/runtime/test_selective_quality_gate.py` and updated `scripts/README.md` (`3.2.16`), `docs/03.specs/README.md` (`8.0.20`), and `docs/99.templates/registry.json` (`SPEC = 55`).

##### Blockers and Decisions

Existing `ci-global.yml` and Git hooks remain preserved; no Git history rewrite is performed in this derived workspace.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Selective quality gate unit and CLI tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_selective_quality_gate.py` | 0 | PASS | 5/5 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Script inventory and document contracts | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally; hosted CI will confirm full-history and Linux/Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Selective quality gate unit/CLI tests passed (5/5) | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002 | Script inventory and contracts passed | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003 | Readiness, ruff, and Prettier passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Selective quality gate helper | scripts/README.md | Script Inventory and Direct Commands (`3.2.16`) | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges A08-QUALITY-GIT after hosted CI passes and hands off to `A09-RUNNERS-BOTS` (13/19).

## 적용과 확인

### 적용 방법

Track all A08-QUALITY-GIT verification evidence and handoff conditions in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A08 quality git plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A08-QUALITY-GIT.md`, `D07`)
