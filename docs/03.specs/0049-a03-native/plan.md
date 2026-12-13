---
title: "A03 native provider plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0049-PLAN-0001"
parent_ids: ["SPEC-0049"]
initial_authorization: "SPEC-0049-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A03 native provider plan

## 문서 개요

### 목적과 독자

This Plan sequences the interaction-policy `2.0.0`, question budget ledger, Antigravity provider matrix update, and tests for [SPEC-0049](spec.md).

### 책임과 적용 범위

Governance Architect and Platform Engineer own the files in Work Breakdown below.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a03-native` on branch `feat/a03-native` from `main` (`50c825d`).

### 본문과 규칙

#### Overview

##### Outcome

Adopt `.agents/governance/interaction-policy.json` (`2.0.0`), implement `scripts/lib/question_budget.py`, update `.agents/governance/provider-support.md` (`8.3.0`) and `governance-ownership.json`, and verify with unit tests.

##### Constraints

Do not fabricate live Antigravity hook/sandbox observations, preserve existing Claude/Codex surfaces, and keep `PROVIDER-ANTIGRAVITY` as `planned` until `A06-HOOKS`.

###### Risks and Mitigations

Adding Antigravity documentation to `provider-support.md` must not reference nonexistent files as hardcoded doc paths. Mitigate by using descriptive notation and running `doc-readiness` locally.

###### Escalation

Escalate any conflicting provider authority or CI failure to the user.

#### Dependencies

##### Prerequisites

PR #11 (`SPEC-0048`, `50c825d`) merged into `main`.

##### Shared Resources

`.agents/governance/provider-support.md`, `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `.agents/governance/interaction-policy.json` (`2.0.0`), implement `scripts/lib/question_budget.py`, update `provider-support.md` (`8.3.0`) & `governance-ownership.json`, register in `scripts/README.md`, add `test_question_budget.py`, and author `SPEC-0049` | none | Governance Architect | `.agents/governance/interaction-policy.json`, `.agents/governance/provider-support.md`, `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/lib/question_budget.py`, `scripts/README.md`, `tests/template_contract/runtime/test_question_budget.py`, `docs/03.specs/0049-a03-native/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0049-TSK-0001](01.tasks/tsk-0001-a03-native.md) |

##### Dependency Edges

Policy config, ledger code, provider matrix, ownership binding, tests, and `SPEC-0049` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Question budget unit tests pass | `test_question_budget.py` | Local Python | After edits | V-001 |
| CHK-002 | Ownership, contracts, inventory, ruff, Prettier, and doc-readiness pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Lifecycle transitions pass with zero diagnostics | `50c825d..HEAD` | Local Git | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_question_budget.py`, `docs_ownership.py`, `documents.py contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff format --check`, `prettier --check`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0049-TSK-0001](01.tasks/tsk-0001-a03-native.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Provider Support Matrix](../../../.agents/governance/provider-support.md) | Add Antigravity (`provider_id: antigravity`) matrix rows and legacy `gemini-cli` separation (`8.3.0`) | V-002 | [SPEC-0049-TSK-0001](01.tasks/tsk-0001-a03-native.md) |

###### Durable Meaning

`.agents/governance/interaction-policy.json` (`2.0.0`) owns the task clarification budget values; `scripts/lib/question_budget.py` enforces them; `.agents/governance/provider-support.md` (`8.3.0`) owns the 3-provider support matrix.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A03 Antigravity provider matrix and task question budget](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0049-TSK-0001](01.tasks/tsk-0001-a03-native.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A03 Antigravity provider matrix and task question budget](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A03-NATIVE.md`, `D03-native-providers-brief-sandbox.md`)
