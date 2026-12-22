---
title: "Product version policy plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-22"
layer: "specs"
artifact_id: "SPEC-0071-PLAN-0001"
parent_ids: ["SPEC-0071"]
initial_authorization: "SPEC-0071-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Product version policy plan

## 문서 개요

### 목적과 독자

This Plan orders the work that delivers [SPEC-0071](spec.md).

### 책임과 적용 범위

Governance Architect and SRE Ops carry out WU1 to WU3.

## 내용 계약

### 입력과 전제

Work runs on branch `docs/product-version-policy` from `main` (`5646994`).

### 본문과 규칙

#### Overview

##### Outcome

The product version has one owner and rule, and the open records state the actual decisions.

##### Constraints

Change no product file, lock, tag or earlier evidence row.

###### Risks and Mitigations

An approval could hide an open failure. Leave a criterion pending while its required failure is open, and leave a behavior Task in progress when it has no recorded RED row.

###### Escalation

Stop and report a failing check or a change that needs a new policy decision.

#### Dependencies

##### Prerequisites

User instruction of 2026-12-22: define the product version policy, review and settle the citation of the missing policy, and review and approve SPEC-0068, 0069 and 0070.

##### Shared Resources

`docs/00.workspace/03.process/0009-versioning.md`, `docs/05.operations/04.incidents/README.md` and `docs/03.specs/**`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Define the Producer product version, its tag and its local-change rule | none | Governance Architect | `docs/00.workspace/03.process/0009-versioning.md` | AC-0001 | V-002 |
| WU2 | Replace the citation of the missing policy | none | SRE Ops | `docs/05.operations/04.incidents/README.md` | AC-0002 | V-001 |
| WU3 | Review and record the acceptance of three packages | none | Governance Architect | `docs/03.specs/**`, `docs/99.templates/registry.json` (issued SPEC number), `scripts/README.md`, `docs/99.templates/README.md`, `docs/00.workspace/03.process/0002-documentation-protocol.md`, `docs/05.operations/04.incidents/README.md` | AC-0003 | V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0071-TSK-0001](01.tasks/tsk-0001-product-version-policy.md) |
| WU2 | [SPEC-0071-TSK-0001](01.tasks/tsk-0001-product-version-policy.md) |
| WU3 | [SPEC-0071-TSK-0001](01.tasks/tsk-0001-product-version-policy.md) |

##### Dependency Edges

The three work units are independent.

###### Change and Rollback

Revert through a new PR.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The policy agrees with the plugin manifest, the lock and the existing tags | Worktree repository and its tags | Local repository | Before commit | V-002 |
| CHK-003 | Each accepted criterion has passed evidence and no open required failure | SPEC-0068, SPEC-0069 and SPEC-0070 Tasks | Local repository | Before commit | V-003 |

##### Selected Checks

Every member of `bash scripts/ws.sh validate --profile changed --base HEAD`, and a comparison of the policy with the manifest, the lock and the tags.

##### Evidence Plan

Record commands and results in [SPEC-0071-TSK-0001](01.tasks/tsk-0001-product-version-policy.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Versioning](../../00.workspace/03.process/0009-versioning.md) | none; the release workflow and the runbook already point to their owners | V-002 | [SPEC-0071-TSK-0001](01.tasks/tsk-0001-product-version-policy.md) |

###### Durable Meaning

Versioning holds the lasting rule; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Define the product version policy and settle open governance records](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 to WU3 in [SPEC-0071-TSK-0001](01.tasks/tsk-0001-product-version-policy.md).

### 확인 기준

CHK-001 to CHK-003 pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Define the product version policy and settle open governance records](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
