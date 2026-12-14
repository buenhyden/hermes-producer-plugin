---
title: "Refresh Stage 00 docs/00.workspace policies, architecture, and maintenance"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0061"
initial_authorization: "SPEC-0061-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Refresh Stage 00 docs/00.workspace policies, architecture, and maintenance

## 문서 개요

### 목적과 독자

This Spec defines the Stage 00 (`docs/00.workspace/`) review, alignment, and cleanup in `hermes-producer-plugin` (`main`): reconciling stale template references, updating provider and 3-DB memory bindings, removing the time-bound API snapshot from `github-repository-governance.md`, binding `.github/dependency-policy.json`, and completing the 4 required SRE/A02B sections in `workspace-maintenance.md` so `missing_sections` is retired.

### 책임과 적용 범위

Governance Architect owns the Stage 00 policy updates; System Architect and Ops Manager own the workspace architecture and maintenance updates.

## 내용 계약

### 입력과 전제

Follows `SPEC-0060` (`.workspace/**` migration, `c6551ec`). Preserves each folder's single responsibility under `docs/00.workspace/` without duplicating `.agents/**` execution rules or Stage 99 forms.

### 본문과 규칙

#### Overview

##### Goal

Bring all Stage 00 (`docs/00.workspace/`) documents into alignment with the adopted v6.1.0 contracts (`A02B`–`A13` and `SPEC-0060`), eliminate stale or conflicting statements, and retire the last `missing_sections` migration exception in `architecture-archive-contract.json`.

###### Owning Requirements

Apply the governance documentation standards in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Maintainers, Governance Architect, System Architect, Ops Manager, Platform Engineer, and all Stage 00 validators.

#### Scope

##### In Scope

Scope: `docs/00.workspace/01.project/README.md`, `docs/00.workspace/01.project/glossary.md`, `docs/00.workspace/02.architecture/01.descriptions/workspace-control-plane.md`, `docs/00.workspace/03.process/github-repository-governance.md`, `docs/00.workspace/05.environment/environment-readiness.md`, `docs/00.workspace/06.maintenance/workspace-maintenance.md`, `docs/99.templates/01.contracts/architecture-archive-contract.json`, `docs/99.templates/registry.json` (`SPEC = 61`), `scripts/lib/registry_role_graphs.py`, `docs/03.specs/0061-refresh-stage00-docs/**`, and `docs/03.specs/README.md` (`8.0.26`).

##### Out of Scope

Excludes fabricating live Antigravity host observations (`observed_live: false`), registering self-hosted runners (`self_hosted_registered: false`), or duplicating `.agents/**` execution rules inside Stage 00.

#### Behavior Contract

##### Inputs and Outputs

All updated Stage 00 documents conform to their Stage 99 Registry profiles and `architecture-archive-contract.json` with `migration_exceptions.missing_sections == []`.

##### Failure Behavior

Any broken cross-link, missing template section, digest mismatch, or unbumped document version fails `contracts`, `doc-readiness`, or `lifecycle-transitions`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `architecture_archive` contract tests and `documents.py contracts` pass with `missing_sections == []` | Updated Stage 00 docs and contracts | Local Python | After edits | V-001 |
| CHK-002 | `workspace.py paths`, `docs_ownership.py`, `runtime.py doc-governance`, and `cross-links` pass | Repository tree | Local repository | Before push/PR | V-002 |
| CHK-003 | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `test_architecture_archive_contract.py` and `documents.py contracts --mode registry/paths` pass with zero `missing_sections` exceptions | REQ-0001-FR-0003 |
| AC-0002 | `workspace.py paths`, `docs_ownership.py`, `runtime.py doc-governance`, and `documents.py cross-links` exit 0 | REQ-0001-FR-0003 |
| AC-0003 | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_architecture_archive_contract.py` and `documents.py contracts` exit 0 | Unit and CLI checks | [Owning Task](01.tasks/tsk-0001-refresh-stage00-docs.md) |
| V-002 | AC-0002 | `workspace.py paths`, `docs_ownership.py`, `doc-governance`, and `cross-links` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-refresh-stage00-docs.md) |
| V-003 | AC-0003 | `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-refresh-stage00-docs.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package refreshes and reconciles Stage 00 (`docs/00.workspace/`) documentation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [Refresh Stage 00 docs plan](plan.md) inside `.worktrees/refresh-stage00-docs` and record evidence in [SPEC-0061-TSK-0001](01.tasks/tsk-0001-refresh-stage00-docs.md).

### 확인 기준

All contract, link, readiness, formatting, and lifecycle checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for workspace documentation governance. |
| implements | [Workspace Governance](../../00.workspace/README.md) | Stage 00 workspace governance hub. |

### 외부 근거

- A02B `ARCHITECTURE-ARCHIVE-CONTRACT` (`1.0.0`) and `SPEC-0044` through `SPEC-0060`
