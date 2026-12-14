---
title: "A12 derived-workspace cutover readiness and rehearsal guard"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0058"
initial_authorization: "SPEC-0058-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A12 derived-workspace cutover readiness and rehearsal guard

## 문서 개요

### 목적과 독자

This Spec defines the A12-PREPARE-CUTOVER (17/19) implementation in `hermes-producer-plugin` (`main`): implementing `scripts/lib/cutover_readiness.py` and unit tests to prepare non-destructive derived-workspace cutover readiness while explicitly excluding Git commit/tag history reset (`Q01`) per user decision.

### 책임과 적용 범위

Platform Engineer owns `scripts/lib/cutover_readiness.py` and its unit tests under `tests/template_contract/runtime/`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0057` (`A10-FORECAST-OBSERVABILITY`, `e4d5a0d`; Template-only `16/19 A11-PRODUCT` excluded per user decision). Performs zero destructive mutations, zero renumbering, and zero Git history rewrites.

### 본문과 규칙

#### Overview

##### Goal

Deliver a deterministic cutover-readiness validator ensuring derived-mode plans reject Git history resets and force-pushes, keep `mutation_allowed=false` and `writer_fence_active=false` during A12, detect `expected_old_oid` drift and dirty worktrees, and protect `.workspace-memory` and `.worktrees` from cleanup deletion.

###### Owning Requirements

Apply the lifecycle and cutover safety rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, `A13-ACCEPT` (18/19), and derived `P17-FINAL-CUTOVER` (19/19).

#### Scope

##### In Scope

Scope: `scripts/lib/cutover_readiness.py`, `scripts/README.md` (`3.2.19`), `tests/template_contract/runtime/test_cutover_readiness.py`, `SPEC-0058`, `docs/03.specs/README.md` (`8.0.23`), and `docs/99.templates/registry.json` (`SPEC = 58`).

##### Out of Scope

Excludes Git commit/tag history reset (`Q01` excluded for derived workspace), destructive renumbering, or modifying remote branch protection.

#### Behavior Contract

##### Inputs and Outputs

`cutover_readiness.py` exposes `validate_cutover_plan(plan)` returning structured `CutoverFinding` diagnostics.

##### Failure Behavior

Reports `DERIVED_HISTORY_RESET_FORBIDDEN`, `PREMATURE_MUTATION_FLAG`, `DIRTY_WORKTREE`, `EXPECTED_OID_DRIFT`, and `PROTECTED_PATH_IN_CLEANUP`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Cutover readiness unit and CLI tests pass | `tests/template_contract/runtime/test_cutover_readiness.py` | Local Python | After edits | V-001 |
| CHK-002 | Script inventory and document contracts pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `cutover_readiness.py` passes all 5 unit/CLI tests covering derived exclusion, A12 non-executable flags, OID drift, dirty worktree, and protected cleanup paths | REQ-0001-FR-0003 |
| AC-0002 | `scripts/README.md`, `docs/03.specs/README.md`, and `registry.json` pass `script-inventory` and `contracts` | REQ-0001-FR-0003 |
| AC-0003 | Selective path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_cutover_readiness.py` passes all 5 tests | Unit and CLI tests | `tests/template_contract/runtime/test_cutover_readiness.py` |
| V-002 | AC-0002 | `workspace.py script-inventory` and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a12-prepare-cutover.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a12-prepare-cutover.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A12-PREPARE-CUTOVER (17/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A12 prepare cutover plan](plan.md) inside `.worktrees/a12-cutover` and record observed evidence in [SPEC-0058-TSK-0001](01.tasks/tsk-0001-a12-prepare-cutover.md).

### 확인 기준

All selective unit, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for cutover readiness. |
| implements | [Documentation Protocol](../../00.workspace/03.process/documentation-protocol.md) | Lifecycle and archival policy. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A12-PREPARE-CUTOVER.md`, `D13-cutover-lifecycle.md`)
