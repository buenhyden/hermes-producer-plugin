---
title: "Implement A03-NATIVE provider matrix and question budget"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0049-TSK-0001"
parent_ids: ["SPEC-0049-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A03-NATIVE provider matrix and question budget

## 문서 개요

### 목적과 독자

This Task records the A03-NATIVE (6/19) implementation changes, selective verification evidence, and handoff to `A04-MEMORY-SESSIONS` (7/19) for [SPEC-0049](../spec.md).

### 책임과 적용 범위

Governance Architect owns this task record and handoff.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a03-native` on branch `feat/a03-native` from `main` (`50c825d`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0049-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0049-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0049 | docs/03.specs/0049-a03-native/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0049-PLAN-0001 | docs/03.specs/0049-a03-native/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `.agents/governance/interaction-policy.json` (`schema_version: "2.0.0"`) setting `max_questions_per_task = 5`, `budget_scope = "task"`, `count_question_items_not_calls = true`, `on_exhausted = "block_affected_mutations"`, and `plain_text_bypass = false`.
2. Implemented `scripts/lib/question_budget.py` enforcing atomic item reservation, semantic deduplication of answered items, idempotent retry, conservative `unknown` state conservation, explicit `confirmed_not_emitted` release, and locked persistence via `workspace_platform`.
3. Updated `.agents/governance/provider-support.md` (`8.2.2 -> 8.3.0`) adding Antigravity (`provider_id: antigravity`) separately from legacy `gemini-cli`, preserving Claude/Codex surfaces, and marking live Antigravity hook/sandbox runtime as `NOT_RUN`.
4. Added `INTERACTION-POLICY` (`active`) to `docs/99.templates/01.contracts/governance-ownership.json`, registered `lib/question_budget.py` in `scripts/README.md` (`3.2.10`), and added `tests/template_contract/runtime/test_question_budget.py`.

##### Blockers and Decisions

Live Antigravity hook loading, PreToolUse deny behavior, and OS terminal sandbox enforcement remain `NOT_RUN` until observed in an installed Antigravity runtime (`A06-HOOKS`).

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Question budget unit tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_question_budget.py` | 0 | PASS | 6/6 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Governance ownership check including `INTERACTION-POLICY` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0003 | AC-0002 | WU1 | automated | Stage 99 Registry and changed docs | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode paths --path .agents/governance/provider-support.md --path docs/03.specs/README.md --path scripts/README.md --path docs/03.specs/0049-a03-native/spec.md --path docs/03.specs/0049-a03-native/plan.md --path docs/03.specs/0049-a03-native/01.tasks/tsk-0001-a03-native.md` | 0 | PASS | `validated=6`, `diagnostics=0` | true | none |
| EVD-0004 | AC-0003 | WU1 | automated | Script inventory, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0004 verify all changed policy, code, ownership, inventory, formatting, and readiness checks locally; hosted CI will confirm full-history and Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Task question budget (`2.0.0`, max 5) passed all 6 unit tests | Governance Architect | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003 | Provider Support Matrix `8.3.0` and `INTERACTION-POLICY` ownership validated | Governance Architect | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0004 | Readiness, inventory, ruff, and Prettier passed | Governance Architect | Governance Architect | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup; live Antigravity runtime remains `NOT_RUN` until observed.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Antigravity provider matrix and legacy `gemini-cli` boundary | .agents/governance/provider-support.md | Native File Support (`8.3.0`) | pending PR commit | yes | PASS | Governance Architect | Pending PR merge |

##### Next Owner

Governance Architect merges A03-NATIVE after hosted CI passes and hands off to `A04-MEMORY-SESSIONS` (7/19).

## 적용과 확인

### 적용 방법

Track all A03-NATIVE verification evidence and handoff conditions in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A03 native provider plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A03-NATIVE.md`, `D03-native-providers-brief-sandbox.md`)
