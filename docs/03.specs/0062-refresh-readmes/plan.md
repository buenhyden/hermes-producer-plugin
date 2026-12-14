---
title: "Refresh READMEs plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0062-PLAN-0001"
parent_ids: ["SPEC-0062"]
initial_authorization: "SPEC-0062-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Refresh READMEs plan

## 문서 개요

### 목적과 독자

This Plan sequences updating root `README.md`, normalizing `scope.subject` across 18 folder `README.md` files, and verifying all 41 READMEs for [SPEC-0062](spec.md).

### 책임과 적용 범위

Governance Architect owns the README refresh under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/refresh-readmes` on branch `docs/refresh-readmes` from `main` (`97e5197`).

### 본문과 규칙

#### Overview

##### Outcome

Align all 41 tracked `README.md` files with `hermes-producer-plugin` derived identity and the 3-provider governance model with zero contract or link errors.

##### Constraints

Bump `version` on every modified README, preserve `common/readme` structure, and keep `observed_live: false` for Antigravity host execution.

###### Risks and Mitigations

Run `documents.py contracts --mode all` and `readiness.py doc-readiness` locally before committing.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #24 (`SPEC-0061`, `97e5197`) merged into `main`.

##### Shared Resources

`README.md`, `.agents/**/README.md`, `.claude/README.md`, `.workspace/**`, `docs/99.templates/**/README.md`, `scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Update root `README.md`, normalize 18 folder `README.md` files, update `docs/03.specs/README.md` and `registry.json`, and author `SPEC-0062` | none | Governance Architect | `README.md`, `.agents/**/README.md`, `.claude/README.md`, `.workspace/**`, `docs/99.templates/**/README.md`, `scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`, `docs/03.specs/0062-refresh-readmes/**` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0062-TSK-0001](01.tasks/tsk-0001-refresh-readmes.md) |

##### Dependency Edges

All README refreshes and `SPEC-0062` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | All document contracts and cross-links pass | All tracked docs | Local repository | After edits | V-001 |
| CHK-002 | Paths, inventory, ownership, and doc-governance pass | Repository tree | Local repository | After edits | V-002 |
| CHK-003 | Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `documents.py contracts --mode all`, `documents.py cross-links`, `workspace.py paths`, `script-inventory`, `docs_ownership.py`, `runtime.py doc-governance`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0062-TSK-0001](01.tasks/tsk-0001-refresh-readmes.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Project Maintainers | [hermes-producer-plugin](../../../README.md) | Add `docs/00.workspace/`, `.github/dependency-policy.json`, and Antigravity boundary (`3.0.4`) | V-001 | [SPEC-0062-TSK-0001](01.tasks/tsk-0001-refresh-readmes.md) |

###### Durable Meaning

All 41 tracked `README.md` files reflect `hermes-producer-plugin` derived identity and current governance owners.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh root README.md and all folder README.md indexes](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0062-TSK-0001](01.tasks/tsk-0001-refresh-readmes.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh root README.md and all folder README.md indexes](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 `common/readme` contract (`docs/99.templates/registry.json`)
