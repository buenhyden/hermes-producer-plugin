---
title: "A02A SSOT contract plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Docs Governance"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0047-PLAN-0001"
parent_ids: ["SPEC-0047"]
initial_authorization: "SPEC-0047-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A02A SSOT contract plan

## 문서 개요

### 목적과 독자

This Plan sequences the core `1.1.1` patch, `WORKSPACE-GOVERNANCE-OWNERSHIP` `1.0.1` schema/instance, `docs_ownership.py` validator, and unit tests for [SPEC-0047](spec.md).

### 책임과 적용 범위

Docs Governance owns the Stage 99 contracts, adoption ledger, validator, and tests under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a02a-ssot-contract` on branch `feat/a02a-ssot-contract` from `main` (`ae505b2`).

### 본문과 규칙

#### Overview

##### Outcome

Adopt `WORKSPACE-DOCUMENT-CORE` `1.1.1` and `WORKSPACE-GOVERNANCE-OWNERSHIP` `1.0.1`, wire `docs_ownership.py` into `readiness.py`, and verify with live and negative-counterexample tests.

##### Constraints

Preserve `state: "designed-for-local-adoption"` and all 32 payloads in core `1.1.1`, keep scripts under 800 lines, keep `PROVIDER-ANTIGRAVITY` as `planned` until `A03`/`A06`, and skip Template-only `T01-MAIN-CONTRACT`.

###### Risks and Mitigations

Updating `WORKSPACE-DOCUMENT-CORE` digest and adding a new contract adoption record touches Registry consumers. Mitigate by running `derive-adoption-view.py`, `contracts --mode registry`, `readiness.py doc-readiness`, and Stage 99 unit tests together.

###### Escalation

Escalate any unexpected Registry or CI failure to the user.

#### Dependencies

##### Prerequisites

PR #9 (`SPEC-0046`, `ae505b2`) merged into `main`.

##### Shared Resources

`docs/99.templates/registry.json`, `docs/99.templates/README.md`, `scripts/README.md`, `docs/03.specs/README.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Patch core `1.1.1`, add `governance-ownership.schema.json` & `governance-ownership.json` (`1.0.1`), update `registry.json` & `README.md`, add `scripts/validation/docs_ownership.py` wired into `readiness.py`, register in `scripts/README.md`, add `test_governance_ownership.py`, and author `SPEC-0047` | none | Docs Governance | `docs/99.templates/**`, `docs/03.specs/0047-a02a-ssot-contract/**`, `docs/03.specs/README.md`, `scripts/lib/registry_role_graphs.py`, `scripts/validation/docs_ownership.py`, `scripts/validation/readiness.py`, `scripts/README.md`, `tests/template_contract/documents/test_governance_ownership.py` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0047-TSK-0001](01.tasks/tsk-0001-a02a-ssot-contract.md) |

##### Dependency Edges

Contracts, Registry adoptions, validator, and tests land together in one clean commit.

###### Change and Rollback

Revert the single PR commit to restore core `1.1.0` and remove `docs_ownership.py` cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Registry, core `1.1.1`, ownership `1.0.1`, and derived README view agree | `docs/99.templates/**` | Local repository | After Stage 99 edits | V-001 |
| CHK-002 | Live ownership check and negative counterexamples pass | Live tree and fixtures | Local Python | After validator edits | V-002 |
| CHK-003 | Readiness, inventory, ruff, Prettier, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Selected Checks

Run `derive-adoption-view.py --write`, `documents.py contracts --mode registry`, `contracts --mode paths`, `docs_ownership.py`, `readiness.py doc-readiness`, `workspace.py paths`, `workspace.py script-inventory`, `ruff format --check`, `prettier --check`, `unittest` (`test_governance_ownership.py`, `test_stage99_registry.py`, `test_adoption_ledger.py`, `test_template_definition_projection.py`), and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0047-TSK-0001](01.tasks/tsk-0001-a02a-ssot-contract.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Docs Governance | [Template Catalog](../../99.templates/README.md) | Derive Adopted Contracts view for core `1.1.1` and ownership `1.0.1` | V-001 | [SPEC-0047-TSK-0001](01.tasks/tsk-0001-a02a-ssot-contract.md) |

###### Durable Meaning

Stage 99 owns `common-document-contract.json` (`1.1.1`), `governance-ownership.schema.json` (`1.0.1`), and `governance-ownership.json` (`1.0.1`); `scripts/validation/docs_ownership.py` enforces them in `readiness.py`.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02A common core 1.1.1 and governance ownership 1.0.1](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0047-TSK-0001](01.tasks/tsk-0001-a02a-ssot-contract.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02A common core 1.1.1 and governance ownership 1.0.1](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02A-SSOT-CONTRACT.md`, `D15`, `ownership-contract-patch-1.0.1.md`)
