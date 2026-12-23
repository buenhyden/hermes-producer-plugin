---
title: "Policy rule index plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0075-PLAN-0001"
parent_ids: ["SPEC-0075"]
initial_authorization: "SPEC-0075-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Policy rule index plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

Each session loads about 5 KB less for the same rules.

##### Constraints

Change no rule meaning, and follow the common document contract for the table.

###### Risks and Mitigations

A short cell can misstate a rule. An independent reviewer compares each row with the text.

###### Escalation

Stop and report a change that would alter an approval, a result or a policy meaning.

#### Dependencies

##### Prerequisites

Work runs on branch `docs/policy-rule-index` from `main` (`0f07144`), on the user's instruction of 2026-12-23.

##### Shared Resources

The two policy files.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Short index cells in both rule tables | none | Governance Architect | `docs/00.workspace/04.quality/0001-approval-boundaries.md`, `.agents/governance/bootstrap.md`, `docs/03.specs/**`, `docs/99.templates/registry.json` | AC-0001; AC-0002 | V-001; V-002 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0075-TSK-0001](01.tasks/tsk-0001-policy-rule-index.md) |

##### Dependency Edges

Not applicable: one Work Unit.

###### Change and Rollback

Revert through a new PR.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | Each index row agrees with the rule text, and the rule text is unchanged | Worktree repository | Local repository | Before commit | V-002 |

##### Selected Checks

Every member of the changed validation profile, the contract modules that read either policy, and an independent review.

##### Evidence Plan

Record commands and results in [SPEC-0075-TSK-0001](01.tasks/tsk-0001-policy-rule-index.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Approval Boundaries](../../00.workspace/04.quality/0001-approval-boundaries.md) | none; rule IDs and text stay | V-002 | [SPEC-0075-TSK-0001](01.tasks/tsk-0001-policy-rule-index.md) |
| PROM-0002 | AC-0002 | Governance Architect | [Agent Bootstrap Governance](../../../.agents/governance/bootstrap.md) | none; rule IDs and text stay | V-002 | [SPEC-0075-TSK-0001](01.tasks/tsk-0001-policy-rule-index.md) |

###### Durable Meaning

The two policies hold the rules; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Shorten two policy rule index tables](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Shorten two policy rule index tables](spec.md) | Direct parent Spec. |
