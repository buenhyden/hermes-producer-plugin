---
title: "A03 Antigravity provider matrix"
version: "1.2.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0049"
initial_authorization: "SPEC-0049-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A03 Antigravity provider matrix

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Register Antigravity (`provider_id: antigravity`, distinct from legacy `gemini-cli`) in the Provider Support Matrix.

Governance Architect owns `.agents/governance/provider-support.md`.

###### Owning Requirements

Apply the governance and provider boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Governance Architect, Platform Engineer, `scripts/validation/docs_ownership.py`, and subsequent hook/parallel stages (`A04`–`A06`).

#### Scope

##### In Scope

Scope: `.agents/governance/provider-support.md` (`8.2.2 -> 8.3.0`), `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/README.md` (`3.2.10`), `SPEC-0049`, `docs/03.specs/README.md` (`8.0.14`), and `docs/99.templates/registry.json` (`SPEC = 49`).

Scope change on 2026-12-24, approved by the user: `scripts/lib/question_budget.py` had three known defects and no caller outside its test. The module and its test are deleted.

Second scope change on 2026-12-24, approved by the user: the task question budget is withdrawn. `.agents/governance/interaction-policy.json` declared it, but no policy text stated the rule and no script enforced it. The file and the `INTERACTION-POLICY` ownership entry are deleted, and AC-0001 now records the withdrawal.

##### Out of Scope

Excludes live Antigravity hook/sandbox runtime execution (marked `NOT_RUN` until observed), `.agents/hooks.json` registration (owned by `A06-HOOKS`), and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

Follows `SPEC-0048` (`T02-PORTABLE-RUNTIME`, `50c825d`). Preserves existing Claude/Codex provider projections and separates documented Antigravity capabilities from unobserved live runtime (`NOT_RUN`).

##### Failure Behavior

`docs_ownership.py` fails when an active ownership entry names a file that does not exist.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The question budget is absent | `.agents/`, `docs/00.workspace/`, `docs/99.templates/`, `scripts/`, `tests/` | Local repository | After policy edits | V-001 |
| CHK-002 | `docs_ownership.py`, `contracts`, `script-inventory`, `ruff`, `prettier`, and `doc-readiness` pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `50c825d..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | No task question budget is in force: no current policy, contract, script or test declares or names one | REQ-0001-FR-0003 |
| AC-0002 | `.agents/governance/provider-support.md` documents Antigravity (`provider_id: antigravity`) separately from legacy `gemini-cli` | REQ-0001-FR-0003 |
| AC-0003 | Selective contract, ownership, inventory, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `git grep` finds no `interaction-policy`, `INTERACTION-POLICY` or `question_budget` in those folders, and `docs_ownership.py` passes | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a03-native.md) |
| V-002 | AC-0002 | `docs_ownership.py` and `contracts --mode paths` pass, and a review reads the provider matrix | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a03-native.md) |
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
