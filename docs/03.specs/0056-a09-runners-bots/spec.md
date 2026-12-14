---
title: "A09 runner boundary, dependency cooldown policy, and bot trust guard"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0056"
initial_authorization: "SPEC-0056-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A09 runner boundary, dependency cooldown policy, and bot trust guard

## 문서 개요

### 목적과 독자

This Spec defines the A09-RUNNERS-BOTS (13/19) implementation in `hermes-producer-plugin` (`main`): adopting `.github/dependency-policy.json` (`1.0.0`) and implementing `scripts/lib/dependency_cooldown.py` with unit tests to enforce D08 cooldown tiers (`7/7/14/0/2`), runner isolation metadata (`self_hosted_registered: false`), timestamp/digest integrity, and bot trust boundaries.

### 책임과 적용 범위

Platform Engineer owns `.github/dependency-policy.json`, `scripts/lib/dependency_cooldown.py`, and its unit tests.

## 내용 계약

### 입력과 전제

Follows `SPEC-0055` (`A08-QUALITY-GIT`, `5afca02`). Preserves existing GitHub-hosted CI workflows without claiming unregistered self-hosted runners.

### 본문과 규칙

#### Overview

##### Goal

Deliver the machine-readable `.github/dependency-policy.json` contract (`patch/minor 7d`, `major 14d`, `security 0d` immediate review without auto-merge, `trusted 1-3d` default `2d`, `self_hosted_registered: false`) and deterministic evaluator `scripts/lib/dependency_cooldown.py`.

###### Owning Requirements

Apply the runner and dependency security rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, CI workflows, and subsequent observability/cutover stages (`A10`–`A13`).

#### Scope

##### In Scope

Scope: `.github/dependency-policy.json`, `scripts/lib/dependency_cooldown.py`, `scripts/README.md` (`3.2.17`), `tests/template_contract/runtime/test_dependency_cooldown.py`, `SPEC-0056`, `docs/03.specs/README.md` (`8.0.21`), and `docs/99.templates/registry.json` (`SPEC = 56`).

##### Out of Scope

Excludes registering or claiming self-hosted runners (`self_hosted_registered: false`), modifying GitHub account billing/settings, or skipping `T03-PROJECT-INTAKE` (excluded as Template-only).

#### Behavior Contract

##### Inputs and Outputs

`dependency_cooldown.py` loads `.github/dependency-policy.json`, evaluates cooldown priority (`security_fix` 0d -> `major` 14d -> explicit unexpired `trusted` 1-3d -> standard `patch`/`minor` 7d), and enforces bot actor boundaries via `verify_bot_actor_boundary`.

##### Failure Behavior

Fails closed (`BLOCK_UNVERIFIED`) on untrusted timestamp sources (`oci_image_created_annotation`, `pr_created_at`), missing/future timestamps, or mutated artifact digests on the same tag; rejects bot actor bypass of required checks or fork secret exposure.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Dependency cooldown and bot trust unit tests pass | `tests/template_contract/runtime/test_dependency_cooldown.py` | Local Python | After edits | V-001 |
| CHK-002 | Script inventory, delivery metadata, and document contracts pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `dependency_cooldown.py` passes all 5 unit/CLI tests covering policy defaults, priority rules, timestamp/digest rejection, and bot trust boundaries | REQ-0001-FR-0003 |
| AC-0002 | `.github/dependency-policy.json`, `scripts/README.md`, and `docs/03.specs/README.md` pass `script-inventory` and `contracts` | REQ-0001-FR-0003 |
| AC-0003 | Selective path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_dependency_cooldown.py` passes all 5 tests | Unit and CLI tests | `tests/template_contract/runtime/test_dependency_cooldown.py` |
| V-002 | AC-0002 | `workspace.py script-inventory` and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a09-runners-bots.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a09-runners-bots.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A09-RUNNERS-BOTS (13/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A09 runners bots plan](plan.md) inside `.worktrees/a09-runners-bots` and record observed evidence in [SPEC-0056-TSK-0001](01.tasks/tsk-0001-a09-runners-bots.md).

### 확인 기준

All selective unit, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for runner and dependency governance. |
| implements | [GitHub Repository Governance](../../00.workspace/03.process/github-repository-governance.md) | Repository security and governance policy. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A09-RUNNERS-BOTS.md`, `D08-runners-dependency-bots.md`)
