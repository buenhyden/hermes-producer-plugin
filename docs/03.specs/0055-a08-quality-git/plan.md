---
title: "A08 quality git plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0055-PLAN-0001"
parent_ids: ["SPEC-0055"]
initial_authorization: "SPEC-0055-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A08 quality git plan

## 문서 개요

### 목적과 독자

This Plan sequences `scripts/lib/selective_quality_gate.py`, unit tests, and registry/README updates for [SPEC-0055](spec.md).

### 책임과 적용 범위

Platform Engineer owns the selective quality gate helper and tests under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a08-quality-git` on branch `feat/a08-quality-git` from `main` (`eec4cf2`).

### 본문과 규칙

#### Overview

##### Outcome

Deliver the selective quality gate helper covering initial-root classification, always-concluding aggregate verdicts, content-bound evidence reuse, and risk tiers, verified by 5 unit/CLI tests.

##### Constraints

Preserve existing `ci-global.yml` and Git hooks; never conflate `runner_id=0, steps=0` unavailability with `PASS`.

###### Risks and Mitigations

None; pure helper module with zero side effects on live workflows.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #17 (`SPEC-0054`, `eec4cf2`) merged into `main`.

##### Shared Resources

`scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `selective_quality_gate.py`, `test_selective_quality_gate.py`, update READMEs/registry, and author `SPEC-0055` | none | Platform Engineer | `scripts/lib/selective_quality_gate.py`, `scripts/README.md`, `tests/template_contract/runtime/test_selective_quality_gate.py`, `docs/03.specs/0055-a08-quality-git/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0055-TSK-0001](01.tasks/tsk-0001-a08-quality-git.md) |

##### Dependency Edges

Helper, tests, README updates, and `SPEC-0055` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit and CLI tests pass | `test_selective_quality_gate.py` | Local Python | After edits | V-001 |
| CHK-002 | Inventory and contracts pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_selective_quality_gate.py`, `contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0055-TSK-0001](01.tasks/tsk-0001-a08-quality-git.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Docs Governance | [Scripts & Utilities](../../../scripts/README.md) | Register `lib/selective_quality_gate.py` (`3.2.16`) | V-002 | [SPEC-0055-TSK-0001](01.tasks/tsk-0001-a08-quality-git.md) |

###### Durable Meaning

`scripts/lib/selective_quality_gate.py` owns deterministic initial-root classification, aggregate verdict semantics, content-bound evidence reuse, and risk-tier rules.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A08 selective quality gate, initial-root range, and aggregate verdict](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0055-TSK-0001](01.tasks/tsk-0001-a08-quality-git.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A08 selective quality gate, initial-root range, and aggregate verdict](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A08-QUALITY-GIT.md`, `D07`)
