---
title: "A13 consolidated derived-workspace governance acceptance"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0059"
initial_authorization: "SPEC-0059-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A13 consolidated derived-workspace governance acceptance

## 문서 개요

### 목적과 독자

This Spec consolidates the A13-ACCEPT (18/19) acceptance evidence across all derived-applicable governance stages (`SPEC-0044` through `SPEC-0058`, PR #7 through PR #21) in `hermes-producer-plugin` (`main`), explicitly separating locally verified tests, hosted CI results, Template-only exclusions, and unobserved (`NOT_RUN`) boundaries.

### 책임과 적용 범위

Platform Engineer owns this consolidated acceptance record and the derived `P17` readiness determination.

## 내용 계약

### 입력과 전제

Follows `SPEC-0058` (`A12-PREPARE-CUTOVER`, `4f0a28e`). Preserves the user's explicit scope decision excluding Template-only `T01`, `T03`, `A11`, and `P17` Git commit/tag history reset (`Q01`).

### 본문과 규칙

#### Overview

##### Goal

Verify zero regressions across all governance contract tests (`SPEC-0044` through `SPEC-0058`), confirm governance ownership, skill discovery, dependency cooldown, cutover readiness, script inventory, workspace paths, and document readiness, and issue an honest `P17_READY` verdict distinguishing non-destructive derived finalization from excluded Git history reset.

###### Owning Requirements

Apply the acceptance and evidence honesty rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, repository owner, and `P17-FINAL-CUTOVER` (19/19, derived non-destructive cleanup only).

#### Scope

##### In Scope

Scope: consolidated regression run over `tests/template_contract/` modules introduced in `SPEC-0044` through `SPEC-0058`, `docs_ownership.py`, `skill_discovery_guard.py`, `dependency_cooldown.py`, `cutover_readiness.py`, `contracts`, `workspace.py paths`, `script-inventory`, `doc-readiness`, `SPEC-0059`, `docs/03.specs/README.md` (`8.0.24`), and `docs/99.templates/registry.json` (`SPEC = 59`).

##### Out of Scope

Excludes claiming live Antigravity host hook/skill execution (`observed_live: false`), claiming `anthropic-skills:skill-creator` or `ecc:skill-create` installation (`NOT_RUN`), claiming macOS host execution (`NOT_RUN`), claiming self-hosted runner registration (`self_hosted_registered: false`), or performing Git commit/tag history reset (`P17_GIT_HISTORY_RESET_READY = false`).

#### Behavior Contract

##### Inputs and Outputs

Consolidated test suite and governance validators exit 0 on the current `main` tree (`4f0a28e` + `SPEC-0059`). Unobserved runtime environments remain explicitly marked `NOT_RUN` / `observed_live: false`.

##### Failure Behavior

Any test failure, ownership diagnostic, path violation, or readiness failure blocks `P17_DERIVED_NON_DESTRUCTIVE_FINALIZATION_READY`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Consolidated governance unit and contract tests (SPEC-0044 through SPEC-0058) pass | 13 governance test modules | Local Python | Before P17 | V-001 |
| CHK-002 | Governance ownership, skill discovery, dependency cooldown, cutover readiness, inventory, and contracts pass | Repository governance surfaces | Local repository | Before push/PR | V-002 |
| CHK-003 | Workspace paths, Prettier, doc-readiness, and lifecycle transitions pass | Changed files and repo corpus | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | All 13 governance test modules from `SPEC-0044`–`SPEC-0058` pass with 0 failures and 0 errors | REQ-0001-FR-0003 |
| AC-0002 | `docs_ownership.py`, `skill_discovery_guard.py`, `dependency_cooldown.py`, `cutover_readiness.py`, `script-inventory`, and `contracts` exit 0 | REQ-0001-FR-0003 |
| AC-0003 | `workspace.py paths`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Consolidated `unittest` run across all 13 governance test modules passes | Consolidated unit tests | [Owning Task](01.tasks/tsk-0001-a13-accept.md) |
| V-002 | AC-0002 | All governance guard CLIs, `script-inventory`, and `contracts` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a13-accept.md) |
| V-003 | AC-0003 | `workspace.py paths`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a13-accept.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A13-ACCEPT (18/19) consolidated acceptance in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A13 accept plan](plan.md) inside `.worktrees/a13-accept` and record consolidated evidence in [SPEC-0059-TSK-0001](01.tasks/tsk-0001-a13-accept.md).

### 확인 기준

All consolidated tests, validators, readiness checks, and hosted CI checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for consolidated governance acceptance. |
| implements | [A12 derived-workspace cutover readiness and rehearsal guard](../0058-a12-prepare-cutover/spec.md) | Consumes A12 readiness baseline. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A13-ACCEPT.md`, `D13-cutover-lifecycle.md`)
