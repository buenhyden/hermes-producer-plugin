---
title: "A04A shared memory 3-DB layout contract and collision guard"
version: "1.0.1"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0051"
initial_authorization: "SPEC-0051-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A04A shared memory 3-DB layout contract and collision guard

## 문서 개요

### 목적과 독자

This Spec defines the A04A-MEMORY-LAYOUT (8/19) implementation in `hermes-producer-plugin` (`main`): adopting `.agents/governance/shared-memory-contract.json` (`2.0.0`), implementing the canonical 3-DB layout resolver and collision/state-transition guard (`scripts/lib/memory_layout.py`), and binding `SHARED-MEMORY-LAYOUT` in `governance-ownership.json`.

### 책임과 적용 범위

Platform Engineer owns `.agents/governance/shared-memory-contract.json`, `scripts/lib/memory_layout.py`, and `tests/template_contract/runtime/test_memory_layout.py`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0050` (`A04-MEMORY-SESSIONS`, `6632fea`). Local `.workspace-memory/` has not yet been initialized on disk; no existing data is deleted and `_workspace/**` remains intact until final package consumption.

### 본문과 규칙

#### Overview

##### Goal

Adopt the D16 3-DB shared memory contract (`2.0.0`) under `.workspace-memory/` (`memory.sqlite3`, `capture.sqlite3`, `analysis.sqlite3`, `identity.json`) with strict state transitions, `TARGET_COLLISION` rejection, and generation rotation planning for `A12`/`P17`.

###### Owning Requirements

Apply the shared memory layout boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, `scripts/validation/docs_ownership.py`, and subsequent cutover stages (`A12`, `A13`, derived `P17`).

#### Scope

##### In Scope

Scope: `.agents/governance/shared-memory-contract.json`, `.agents/governance/README.md` (`4.0.2`), `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/lib/memory_layout.py`, `scripts/README.md` (`3.2.12`), `tests/template_contract/runtime/test_memory_layout.py`, `SPEC-0051`, `docs/03.specs/README.md` (`8.0.16`), and `docs/99.templates/registry.json` (`SPEC = 51`).

##### Out of Scope

Excludes deleting `_workspace/**` before final package consumption, executing P17 reset, or Git commit/tag history rewrite.

#### Behavior Contract

##### Inputs and Outputs

`shared-memory-contract.json` (`2.0.0`) declares the 3 canonical DB paths under `.workspace-memory/`, `identity.json`, `temporary_root = ".workspace/**"`, `worktree_root = ".worktrees"`, 5 lowercase states, allowed transitions, 3 providers (`codex`, `claude`, `antigravity`), and single `generation` field. `memory_layout.py` resolves paths, validates transitions, rejects `TARGET_COLLISION` on mismatched existing DBs, and produces non-mutating generation rotation plans.

##### Failure Behavior

Reject invalid contract versions, duplicate runtime epoch fields, disallowed state transitions, and mismatched existing target DBs (`TARGET_COLLISION`) with `LayoutError`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | 3-DB layout resolver, transition guard, and `TARGET_COLLISION` tests pass | `tests/template_contract/runtime/test_memory_layout.py` | Local Python | After edits | V-001 |
| CHK-002 | `docs_ownership.py`, `script-inventory`, and `contracts` pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Ruff, Prettier, `workspace.py paths`, `doc-readiness`, and `lifecycle_events.range_findings` pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `.agents/governance/shared-memory-contract.json` (`2.0.0`) and `scripts/lib/memory_layout.py` pass all 3 unit tests including `TARGET_COLLISION` and generation rotation planning | REQ-0001-FR-0003 |
| AC-0002 | `governance-ownership.json` (`SHARED-MEMORY-LAYOUT`), `.agents/governance/README.md` (`4.0.2`), and `scripts/README.md` (`3.2.12`) pass ownership and inventory checks | REQ-0001-FR-0003 |
| AC-0003 | Selective contract, path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_memory_layout.py` passes all 3 unit tests | Unit tests | `tests/template_contract/runtime/test_memory_layout.py` |
| V-002 | AC-0002 | `docs_ownership.py`, `workspace.py script-inventory`, and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a04a-memory-layout.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a04a-memory-layout.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A04A-MEMORY-LAYOUT (8/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A04A memory layout plan](plan.md) inside `.worktrees/a04a-memory-layout` and record observed evidence in [SPEC-0051-TSK-0001](01.tasks/tsk-0001-a04a-memory-layout.md).

### 확인 기준

All selective unit, ownership, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for shared memory layout. |
| implements | [Memory and Context](../../../.agents/governance/memory-and-context.md) | Memory and context governance authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04A-MEMORY-LAYOUT.md`, `D16-memory-layout-workspace-migration.md`, `shared-memory-contract.example.json`)
