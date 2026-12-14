---
title: "Refresh root README.md and all folder README.md indexes"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0062"
initial_authorization: "SPEC-0062-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Refresh root README.md and all folder README.md indexes

## 문서 개요

### 목적과 독자

This Spec defines the repository-wide review and refresh of root `README.md` and all 40 folder `README.md` files in `hermes-producer-plugin` (`main`): normalizing stale `Project-Template` scope subjects to `hermes-producer-plugin`, adding `docs/00.workspace/` and 3-provider Antigravity boundaries to root `README.md` and `.agents/README.md`, and preserving every `common/readme` and `archive/catalog` template contract.

### 책임과 적용 범위

Governance Architect owns the governance README updates; Project Maintainers own root `README.md`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0061` (`docs/00.workspace/` refresh, `97e5197`). Preserves each folder's single responsibility without duplicating policy prose or breaking `root_router_contracts.py` or Stage 99 `common/readme` profiles.

### 본문과 규칙

#### Overview

##### Goal

Align all 41 tracked `README.md` files with the derived `hermes-producer-plugin` identity, the 3-provider (`Claude`, `Codex`, `Antigravity` with `observed_live: false`) governance model, and `.workspace/**` / `.github/dependency-policy.json` boundaries.

###### Owning Requirements

Apply the documentation and index standards in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, Governance Architect, AI agents, and all README/contract/link validators.

#### Scope

##### In Scope

Scope: root `README.md` (`3.0.4`), 18 folder `README.md` files normalized from `Project-Template` to `hermes-producer-plugin` scope (`scope.subject` and `대상:`), `.agents/README.md` (`5.0.1`), `docs/03.specs/README.md` (`8.0.27`), `docs/99.templates/registry.json` (`SPEC = 62`), and `docs/03.specs/0062-refresh-readmes/**`.

##### Out of Scope

Excludes fabricating live Antigravity host observations (`observed_live: false`) or adding unnecessary duplicate documentation files.

#### Behavior Contract

##### Inputs and Outputs

All 41 tracked `README.md` files conform to their Stage 99 Registry profiles (`common/readme`, `archive/catalog`), keep accurate `Documents` navigation tables, and use `hermes-producer-plugin` scope identity.

##### Failure Behavior

Any broken cross-link, template violation, or unbumped document version fails `contracts`, `cross-links`, `doc-readiness`, or `lifecycle-transitions`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `documents.py contracts --mode all` and `cross-links` pass | All tracked docs and READMEs | Local repository | After edits | V-001 |
| CHK-002 | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, and `runtime.py doc-governance` pass | Repository tree | Local repository | Before push/PR | V-002 |
| CHK-003 | Prettier, `doc-readiness`, and `lifecycle_events.range_findings` pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `documents.py contracts --mode all` and `documents.py cross-links` exit 0 across all 41 READMEs | REQ-0001-FR-0003 |
| AC-0002 | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, and `runtime.py doc-governance` exit 0 | REQ-0001-FR-0003 |
| AC-0003 | Prettier, `readiness.py doc-readiness`, and `lifecycle_events.range_findings` exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `documents.py contracts --mode all` and `cross-links` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-refresh-readmes.md) |
| V-002 | AC-0002 | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, and `doc-governance` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-refresh-readmes.md) |
| V-003 | AC-0003 | `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-refresh-readmes.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package refreshes root `README.md` and all folder `README.md` indexes in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [Refresh READMEs plan](plan.md) inside `.worktrees/refresh-readmes` and record evidence in [SPEC-0062-TSK-0001](01.tasks/tsk-0001-refresh-readmes.md).

### 확인 기준

All contract, link, governance, readiness, formatting, and lifecycle checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository documentation. |
| implements | [hermes-producer-plugin](../../../README.md) | Root repository README updated by this Spec. |

### 외부 근거

- Stage 99 `common/readme` contract (`docs/99.templates/registry.json`)
