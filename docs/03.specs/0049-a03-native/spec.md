---
title: "A03 Antigravity provider matrix and task question budget"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0049"
initial_authorization: "SPEC-0049-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A03 Antigravity provider matrix and task question budget

## 문서 개요

### 목적과 독자

This Spec defines the A03-NATIVE (6/19) implementation in `hermes-producer-plugin` (`main`): adopting `.agents/governance/interaction-policy.json` (`schema_version: "2.0.0"`), implementing the task-scoped clarification question budget ledger (`scripts/lib/question_budget.py`), updating `.agents/governance/provider-support.md` (`8.3.0`) with Antigravity (`provider_id: antigravity`) boundaries, and registering `INTERACTION-POLICY` in `governance-ownership.json`.

### 책임과 적용 범위

Governance Architect owns `.agents/governance/provider-support.md` and `.agents/governance/interaction-policy.json`; Platform Engineer owns `scripts/lib/question_budget.py` and `tests/template_contract/runtime/test_question_budget.py`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0048` (`T02-PORTABLE-RUNTIME`, `50c825d`). Preserves existing Claude/Codex provider projections and separates documented Antigravity capabilities from unobserved live runtime (`NOT_RUN`).

### 본문과 규칙

#### Overview

##### Goal

Enforce the task-scoped `max_questions_per_task = 5` clarification budget (`schema_version: "2.0.0"`) across parent/child/resume/provider/worktree handoffs and register Antigravity (`provider_id: antigravity`, distinct from legacy `gemini-cli`) in Provider Support Matrix and Governance Ownership.

###### Owning Requirements

Apply the governance and provider boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Governance Architect, Platform Engineer, `scripts/validation/docs_ownership.py`, and subsequent hook/parallel stages (`A04`–`A06`).

#### Scope

##### In Scope

Scope: `.agents/governance/interaction-policy.json`, `scripts/lib/question_budget.py`, `.agents/governance/provider-support.md` (`8.2.2 -> 8.3.0`), `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/README.md` (`3.2.10`), `tests/template_contract/runtime/test_question_budget.py`, `SPEC-0049`, `docs/03.specs/README.md` (`8.0.14`), and `docs/99.templates/registry.json` (`SPEC = 49`).

##### Out of Scope

Excludes live Antigravity hook/sandbox runtime execution (marked `NOT_RUN` until observed), `.agents/hooks.json` registration (owned by `A06-HOOKS`), and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

`.agents/governance/interaction-policy.json` (`2.0.0`) is the sole `value_owner` for `max_questions_per_task = 5`, `budget_scope = "task"`, `count_question_items_not_calls = true`, `on_exhausted = "block_affected_mutations"`, and `plain_text_bypass = false`. `question_budget.py` enforces item-level atomic reservation, semantic deduplication of answered items, idempotent retry, conservative `unknown` conservation, explicit `confirmed_not_emitted` release, and locked persistence.

##### Failure Behavior

Reject legacy `1.0.0` or invalid negative policy configs with `PolicyConfigError`, reject 6th question item reservation with `QuestionBudgetExhausted`, and refuse auto-refunding `unknown` emissions.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Task question budget ledger and `interaction-policy.json` (`2.0.0`) pass all unit tests | `tests/template_contract/runtime/test_question_budget.py` | Local Python | After runtime edits | V-001 |
| CHK-002 | `docs_ownership.py`, `contracts`, `script-inventory`, `ruff`, `prettier`, and `doc-readiness` pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `50c825d..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `.agents/governance/interaction-policy.json` (`2.0.0`) and `scripts/lib/question_budget.py` enforce `max_questions_per_task = 5`, item counting, semantic dedup, `unknown` conservation, and locked persistence | REQ-0001-FR-0003 |
| AC-0002 | `.agents/governance/provider-support.md` (`8.3.0`) documents Antigravity (`provider_id: antigravity`) separately from legacy `gemini-cli` and `governance-ownership.json` binds `INTERACTION-POLICY` (`active`) | REQ-0001-FR-0003 |
| AC-0003 | Selective contract, ownership, inventory, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_question_budget.py` passes all 6 unit tests | Unit tests | `tests/template_contract/runtime/test_question_budget.py` |
| V-002 | AC-0002 | `docs_ownership.py` and `contracts --mode paths` pass on updated provider matrix and ownership contract | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a03-native.md) |
| V-003 | AC-0003 | `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a03-native.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A03-NATIVE (6/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A03 native provider plan](plan.md) inside `.worktrees/a03-native` and record observed evidence in [SPEC-0049-TSK-0001](01.tasks/tsk-0001-a03-native.md).

### 확인 기준

All selective unit, ownership, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for provider governance. |
| implements | [Provider Support Matrix](../../../.agents/governance/provider-support.md) | Provider support authority updated to `8.3.0`. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A03-NATIVE.md`, `D03-native-providers-brief-sandbox.md`, `antigravity-provider-contract.json`)
