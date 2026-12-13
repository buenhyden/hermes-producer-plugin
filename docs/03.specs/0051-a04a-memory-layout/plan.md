---
title: "A04A memory layout plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0051-PLAN-0001"
parent_ids: ["SPEC-0051"]
initial_authorization: "SPEC-0051-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A04A memory layout plan

## 문서 개요

### 목적과 독자

This Plan sequences the 3-DB shared memory contract (`2.0.0`), resolver/collision guard, ownership binding, and unit tests for [SPEC-0051](spec.md).

### 책임과 적용 범위

Platform Engineer owns the contract, resolver, and tests under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a04a-memory-layout` on branch `feat/a04a-memory-layout` from `main` (`6632fea`).

### 본문과 규칙

#### Overview

##### Outcome

Adopt `.agents/governance/shared-memory-contract.json` (`2.0.0`), implement `scripts/lib/memory_layout.py`, bind `SHARED-MEMORY-LAYOUT` in `governance-ownership.json`, and verify with unit tests.

##### Constraints

Keep `_workspace/**` untouched until final package consumption, never auto-overwrite colliding target DBs, and keep `P17_READY = false`.

###### Risks and Mitigations

Adding a JSON file under `.agents/governance/` requires updating `.agents/governance/README.md` (`4.0.2`). Mitigate by updating the README index and running `doc-readiness` locally.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #13 (`SPEC-0050`, `6632fea`) merged into `main`.

##### Shared Resources

`.agents/governance/README.md`, `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `.agents/governance/shared-memory-contract.json` (`2.0.0`), `scripts/lib/memory_layout.py`, `test_memory_layout.py`, update READMEs and `governance-ownership.json`, and author `SPEC-0051` | none | Platform Engineer | `.agents/governance/shared-memory-contract.json`, `.agents/governance/README.md`, `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/lib/memory_layout.py`, `scripts/README.md`, `tests/template_contract/runtime/test_memory_layout.py`, `docs/03.specs/0051-a04a-memory-layout/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0051-TSK-0001](01.tasks/tsk-0001-a04a-memory-layout.md) |

##### Dependency Edges

Contract, resolver, ownership binding, tests, and `SPEC-0051` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit tests pass | `test_memory_layout.py` | Local Python | After edits | V-001 |
| CHK-002 | Ownership, inventory, and contracts pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_memory_layout.py`, `docs_ownership.py`, `workspace.py paths`, `script-inventory`, `contracts --mode paths`, `ruff`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0051-TSK-0001](01.tasks/tsk-0001-a04a-memory-layout.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Governance Policies Index](../../../.agents/governance/README.md) | Register `shared-memory-contract.json` (`4.0.2`) | V-002 | [SPEC-0051-TSK-0001](01.tasks/tsk-0001-a04a-memory-layout.md) |

###### Durable Meaning

`.agents/governance/shared-memory-contract.json` (`2.0.0`) owns the canonical 3-DB `.workspace-memory/` layout; `scripts/lib/memory_layout.py` resolves paths and enforces collision/transition checks.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04A shared memory 3-DB layout contract and collision guard](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0051-TSK-0001](01.tasks/tsk-0001-a04a-memory-layout.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04A shared memory 3-DB layout contract and collision guard](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04A-MEMORY-LAYOUT.md`, `D16`)
