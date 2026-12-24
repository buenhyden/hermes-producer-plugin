---
title: "A03 Antigravity provider matrix and task question budget"
version: "1.1.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0049"
initial_authorization: "SPEC-0049-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A03 Antigravity provider matrix and task question budget

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Declare the task-scoped `max_questions_per_task = 5` clarification budget (`schema_version: "2.0.0"`) and register Antigravity (`provider_id: antigravity`, distinct from legacy `gemini-cli`) in Provider Support Matrix and Governance Ownership.

Governance Architect owns `.agents/governance/provider-support.md` and `.agents/governance/interaction-policy.json`.

###### Owning Requirements

Apply the governance and provider boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Governance Architect, Platform Engineer, `scripts/validation/docs_ownership.py`, and subsequent hook/parallel stages (`A04`–`A06`).

#### Scope

##### In Scope

Scope: `.agents/governance/interaction-policy.json`, `.agents/governance/provider-support.md` (`8.2.2 -> 8.3.0`), `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/README.md` (`3.2.10`), `SPEC-0049`, `docs/03.specs/README.md` (`8.0.14`), and `docs/99.templates/registry.json` (`SPEC = 49`).

Scope change on 2026-12-24, approved by the user: `scripts/lib/question_budget.py` had three known defects and no caller outside its test. The module and its test are deleted and leave AC-0001. The values stay in `interaction-policy.json`, and no script enforces them.

##### Out of Scope

Excludes live Antigravity hook/sandbox runtime execution (marked `NOT_RUN` until observed), `.agents/hooks.json` registration (owned by `A06-HOOKS`), and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

Follows `SPEC-0048` (`T02-PORTABLE-RUNTIME`, `50c825d`). Preserves existing Claude/Codex provider projections and separates documented Antigravity capabilities from unobserved live runtime (`NOT_RUN`).

`.agents/governance/interaction-policy.json` (`2.0.0`) is the sole `value_owner` for `max_questions_per_task = 5`, `budget_scope = "task"`, `count_question_items_not_calls = true`, `on_exhausted = "block_affected_mutations"`, and `plain_text_bypass = false`. `docs_ownership.py` checks only that the section exists. No script enforces the values.

##### Failure Behavior

`docs_ownership.py` fails when `interaction-policy.json` or its `clarification` section is missing. Nothing stops a sixth question.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `interaction-policy.json` (`2.0.0`) holds the five budget values and its ownership entry resolves | `.agents/governance/interaction-policy.json` | Local repository | After policy edits | V-001 |
| CHK-002 | `docs_ownership.py`, `contracts`, `script-inventory`, `ruff`, `prettier`, and `doc-readiness` pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `50c825d..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `.agents/governance/interaction-policy.json` (`2.0.0`) declares `max_questions_per_task = 5`, `budget_scope = "task"`, `count_question_items_not_calls = true`, `on_exhausted = "block_affected_mutations"`, and `plain_text_bypass = false` | REQ-0001-FR-0003 |
| AC-0002 | `.agents/governance/provider-support.md` (`8.3.0`) documents Antigravity (`provider_id: antigravity`) separately from legacy `gemini-cli` and `governance-ownership.json` binds `INTERACTION-POLICY` (`active`) | REQ-0001-FR-0003 |
| AC-0003 | Selective contract, ownership, inventory, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `docs_ownership.py` resolves the `INTERACTION-POLICY` entry, and a review reads the five values | Selective CLI check and review | [Owning Task](01.tasks/tsk-0001-a03-native.md) |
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

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for provider governance. |
| implements | [Provider Support Matrix](../../../.agents/governance/provider-support.md) | Provider support authority updated to `8.3.0`. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A03-NATIVE.md`, `D03-native-providers-brief-sandbox.md`, `antigravity-provider-contract.json`)
