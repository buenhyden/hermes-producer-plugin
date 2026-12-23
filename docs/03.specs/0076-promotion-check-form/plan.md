---
title: "Promotion check form plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0076-PLAN-0001"
parent_ids: ["SPEC-0076"]
initial_authorization: "SPEC-0076-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Promotion check form plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

Accepted Tasks can be completed without a change to their Plans.

##### Constraints

Accept no row that names no current target, and keep the result of every earlier form.

###### Risks and Mitigations

A wider pattern can accept a wrong target. The tests cover each rejected form, and an independent reviewer looks for a bypass.

###### Escalation

Stop and report a change that would alter an approval, a result or a policy meaning.

#### Dependencies

##### Prerequisites

Work runs on branch `fix/promotion-check-form` from `main` (`8edb307`), on the user's instruction of 2026-12-23.

##### Shared Resources

The two scripts, their test module and the four Task records.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | A promotion check that reads the current Plan form, and its tests | none | Platform Engineer | `scripts/lib/plan_promotion.py`, `scripts/lib/task_promotion.py`, `tests/template_contract/lifecycle/**` | AC-0002 | V-002; V-003 |
| WU2 | Four completed Tasks and this package | WU1 | Governance Architect | `docs/03.specs/**`, `docs/99.templates/registry.json` | AC-0001 | V-001 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0076-TSK-0001](01.tasks/tsk-0001-promotion-check-form.md) |
| WU2 | [SPEC-0076-TSK-0001](01.tasks/tsk-0001-promotion-check-form.md) |

##### Dependency Edges

WU2 depends on WU1.

###### Change and Rollback

Revert through a new PR.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The promotion check accepts the current Plan form and rejects a broken row | Synthetic package | Local repository | Before commit | V-002 |
| CHK-003 | The contract modules that use the promotion check pass on Linux | Worktree repository | Local repository | Before merge | V-003 |

##### Selected Checks

Every member of the changed validation profile, the promotion module on both systems, and the contract modules that use the check on Linux.

##### Evidence Plan

Record commands and results in [SPEC-0076-TSK-0001](01.tasks/tsk-0001-promotion-check-form.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none |

###### Durable Meaning

This package promotes nothing. The script and its tests hold the behavior, and Documentation Protocol already states the promotion rule.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Read the current Plan form in the promotion check](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Read the current Plan form in the promotion check](spec.md) | Direct parent Spec. |
