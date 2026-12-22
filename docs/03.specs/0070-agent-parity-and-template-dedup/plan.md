---
title: "Agent parity and template deduplication plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-22"
layer: "specs"
artifact_id: "SPEC-0070-PLAN-0001"
parent_ids: ["SPEC-0070"]
initial_authorization: "SPEC-0070-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Agent parity and template deduplication plan

## 내용 계약

### 입력과 전제

Work runs on branch `fix/agent-parity-and-template-dedup` from `main` (`18c2c22`).

### 본문과 규칙

#### Overview

##### Outcome

Agents get equal model settings in every provider and read documents without repeated sections.

##### Constraints

Keep every role payload unchanged when an outer section is removed, and keep locked product inputs unchanged.

###### Risks and Mitigations

A scripted removal can drop real content. Remove a section only when it is empty, only links back into its document, or repeats the front matter, and compare the payload before and after.

###### Escalation

Stop and report a failing check or a change that touches a prohibition, an approval gate or a permission.

#### Dependencies

##### Prerequisites

The user's instruction of 2026-12-22 to audit and update the agent surface, align the models and clean up duplicated template sections.

##### Shared Resources

`.agents/**`, `.claude/**`, `.codex/**`, `docs/**`, `scripts/**`, `tests/**`, `.workspace/**`, `.github/repository-surface.md`, `.pre-commit-config.yaml`, `AGENTS.md`, `CONTRIBUTING.md` and `README.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Correct stale and conflicting text | none | Governance Architect | `.agents/**`, `docs/00.workspace/**`, `docs/01.requirements/**`, `docs/02.architecture/**`, `docs/05.operations/**`, `docs/90.references/**`, `.workspace/**`, `.github/repository-surface.md`, `AGENTS.md`, `CONTRIBUTING.md`, `README.md` | AC-0001 | V-001 |
| WU2 | Apply the 1.2.0 outer to forms and documents | WU4 | Docs Governance | `docs/**` | AC-0002 | V-002 |
| WU3 | Align class tiers and efforts and regenerate the agents | none | Governance Architect | `.agents/governance/**`, `.claude/**`, `.codex/**` | AC-0003 | V-003 |
| WU4 | Accept the 1.2.0 outer in the validators and the bootstrap | none | Platform Engineer | `scripts/**`, `.pre-commit-config.yaml` | AC-0002 | V-002 |
| WU5 | Test the outer edition and the model parity | WU3; WU4 | QA Inspector | `tests/**` | AC-0002; AC-0003 | V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |
| WU2 | [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |
| WU3 | [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |
| WU4 | [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |
| WU5 | [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |

##### Dependency Edges

WU2 depends on WU4, and WU5 depends on WU3 and WU4. WU1 and WU3 are independent.

###### Change and Rollback

Revert through a new PR and regenerate the agents.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | Every contract module runs without a failure on Linux | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | Class tiers and efforts match across providers, and generated agents match their sources | Worktree repository | Local repository | Before commit | V-003 |

##### Selected Checks

Every member of the changed validation profile, the whole contract suite on Linux, and the projection check.

##### Evidence Plan

Record commands and results in [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0003 | Governance Architect | [Model Policy](../../../.agents/governance/model-policy.md) | Provider projections and the generated agents | V-003 | [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |
| PROM-0002 | AC-0002 | Governance Architect | [Stage 99 Templates](../../99.templates/README.md) | Forms and the documents that use them | V-002 | [SPEC-0070-TSK-0001](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |

###### Durable Meaning

Model Policy, Provider Support and the common document contract hold the lasting rules; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Align agent models and remove duplicated document sections](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Align agent models and remove duplicated document sections](spec.md) | Direct parent Spec. |
