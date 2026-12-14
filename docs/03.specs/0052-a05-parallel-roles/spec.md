---
title: "A05 native parallel WBS coordinator, write leases, and generation guard"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0052"
initial_authorization: "SPEC-0052-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A05 native parallel WBS coordinator, write leases, and generation guard

## 문서 개요

### 목적과 독자

This Spec defines the A05-PARALLEL-ROLES (9/19) implementation in `hermes-producer-plugin` (`main`): `scripts/lib/native_parallel_coordinator.py` enforcing native subagent-only parallel dispatch, DAG dependencies, disjoint write-scope leases with fail/cancel release, A04/A04A `active` state and generation checks, non-propagation of `verify_only` tokens, and explicit Antigravity fresh-context handoff packets.

### 책임과 적용 범위

Platform Engineer owns `scripts/lib/native_parallel_coordinator.py` and `tests/template_contract/runtime/test_native_parallel_coordinator.py`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0051` (`A04A-MEMORY-LAYOUT`, `6392082`). Preserves existing 18 canonical roles without adding duplicate roles.

### 본문과 규칙

#### Overview

##### Goal

Enforce native subagent WBS coordination, disjoint write-scope leases, generation/state fencing, and Antigravity fresh-context handoff packets in `scripts/lib/native_parallel_coordinator.py`.

###### Owning Requirements

Apply the parallel delegation and independent review boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, Governance Architect, and subsequent hook/skill stages (`A06`–`A07`).

#### Scope

##### In Scope

Scope: `scripts/lib/native_parallel_coordinator.py`, `tests/template_contract/runtime/test_native_parallel_coordinator.py`, `scripts/README.md` (`3.2.13`), `SPEC-0052`, `docs/03.specs/README.md` (`8.0.17`), and `docs/99.templates/registry.json` (`SPEC = 52`).

##### Out of Scope

Excludes external CLI worker pools or API SDK dispatchers (explicitly forbidden), adding duplicate roles, and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

`ParallelCoordinator` validates DAG dependencies, enforces disjoint write-scope leases across concurrent running nodes, releases leases on `settled`/`failed`/`cancelled`, checks `StoreIdentity.state == "active"` and matching `generation` on claim and settle, forbids `verify_only` token propagation, and produces explicit Antigravity `invoke_subagent` handoff packets.

##### Failure Behavior

Reject non-native mechanisms (`cli_worker_pool`, API SDK), overlapping write leases (`LEASE_CONFLICT`), unsatisfied dependencies (`UNSATISFIED_DEPENDENCY`), non-active stores (`STORE_NOT_ACTIVE`), stale generations, and `verify_only` token propagation (`VERIFY_TOKEN_PROPAGATION_FORBIDDEN`) with `ParallelPolicyError`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Native parallel coordinator unit tests pass | `tests/template_contract/runtime/test_native_parallel_coordinator.py` | Local Python | After edits | V-001 |
| CHK-002 | Script inventory and Registry contracts pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Ruff, Prettier, paths, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `native_parallel_coordinator.py` passes all 4 unit tests covering disjoint overlap, lease conflict/release, non-native/fenced/token rejection, and Antigravity handoff packets | REQ-0001-FR-0003 |
| AC-0002 | `scripts/README.md` (`3.2.13`) and `docs/03.specs/README.md` (`8.0.17`) pass script inventory and contract checks | REQ-0001-FR-0003 |
| AC-0003 | Selective path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_native_parallel_coordinator.py` passes all 4 unit tests | Unit tests | `tests/template_contract/runtime/test_native_parallel_coordinator.py` |
| V-002 | AC-0002 | `workspace.py script-inventory`, `contracts --mode registry`, and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a05-parallel-roles.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a05-parallel-roles.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A05-PARALLEL-ROLES (9/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A05 parallel roles plan](plan.md) inside `.worktrees/a05-parallel-roles` and record observed evidence in [SPEC-0052-TSK-0001](01.tasks/tsk-0001-a05-parallel-roles.md).

### 확인 기준

All selective unit, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for role routing and parallel delegation. |
| implements | [Role Routing](../../../.agents/governance/role-routing.md) | Role routing governance authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A05-PARALLEL-ROLES.md`, `D05-native-parallel-roles.md`)
