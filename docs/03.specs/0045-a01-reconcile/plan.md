---
title: "A01 derived workspace governance reconciliation plan"
version: "1.0.2"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0045-PLAN-0001"
parent_ids: ["SPEC-0045"]
initial_authorization: "SPEC-0045-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A01 derived workspace governance reconciliation plan

## 문서 개요

### 목적과 독자

This Plan sequences the reconciliation baseline, `.gitignore` transient boundary preparation, and selective verification required to deliver [SPEC-0045](spec.md).

### 책임과 적용 범위

The Governance Architect owns the reconciliation ledger and next-stage execution order for `hermes-producer-plugin` (`main`).

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a01-reconcile` on branch `docs/a01-reconcile` from `main` (`886fef8`) under the user's 2026-12-13 instruction to complete `A01-RECONCILE` (1/19) on the derived-repository basis.

### 본문과 규칙

#### Overview

##### Outcome

Establish the A01-RECONCILE baseline for `hermes-producer-plugin` (`main`), prepare the `/.workspace/**` ignore boundary in `.gitignore`, record the 121-file `_workspace/**` consumer handoff inventory for `A04A`, and keep `P17_READY = false`.

##### Constraints

Do not commit directly to `main`, do not delete `_workspace/**` while the reference package is still being consumed, do not touch `.workspace-memory/` or unrelated worktrees, and do not include Template-only stages (`T01`, `T03`, `A11`) or Git history reset (`Q01`).

###### Risks and Mitigations

Adding `/.workspace/**` to `.gitignore` could interact with workspace-path rules if misconfigured. Mitigate by running `workspace-paths` and `doc-readiness` selectively before committing.

###### Escalation

Escalate any conflicting Stage 00 authority or unexpected CI failure to the user before expanding scope.

#### Dependencies

##### Prerequisites

PR #7 (`SPEC-0044`, `886fef8`) merged into `main` and `.worktrees/a02b-architecture-archive-contract` cleaned up.

##### Shared Resources

`docs/03.specs/README.md`, `docs/99.templates/registry.json`, and `.gitignore`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Author `SPEC-0045` reconciliation baseline, bump `docs/03.specs/README.md` (`8.0.10`) and `registry.json` (`SPEC = 45`), add `/.workspace/**` to `.gitignore`, and verify selectively | none | Governance Architect | `docs/03.specs/0045-a01-reconcile/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`, `.gitignore` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0045-TSK-0001](01.tasks/tsk-0001-reconcile-governance-baseline.md) |

##### Dependency Edges

Reconciliation ledger and `.gitignore` boundary land in a single clean commit so per-commit lifecycle transitions pass without rewriting branch history.

###### Change and Rollback

Revert the single PR commit to restore the prior `.gitignore`, `docs/03.specs/README.md`, and `registry.json` cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Registry, SPEC-0045 documents, links, and readiness pass | `docs/03.specs/0045-a01-reconcile/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | Local repository | After edits | V-001 |
| CHK-002 | Workspace-paths and Prettier formatting pass | `.gitignore`, `docs/99.templates/registry.json` | Local repository | After edits | V-002 |
| CHK-003 | Lifecycle transitions pass with zero diagnostics | `886fef8..HEAD` | Local Git | After commit | V-003 |

##### Selected Checks

Run `documents.py contracts --mode registry`, `documents.py contracts --mode paths`, `documents.py architecture-archive`, `documents.py cross-links`, `readiness.py doc-readiness`, `workspace.py workspace-paths`, pinned Prettier on `registry.json`, and `lifecycle_events.range_findings` on `886fef8..HEAD`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0045-TSK-0001](01.tasks/tsk-0001-reconcile-governance-baseline.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Spec Packages](../README.md) | Register `0045-a01-reconcile` and bump version to `8.0.10` | V-001 | [SPEC-0045-TSK-0001](01.tasks/tsk-0001-reconcile-governance-baseline.md) |

###### Durable Meaning

Stage 03 `SPEC-0045` holds the derived-workspace reconciliation ledger until subsequent stages promote durable policy and runtime changes into Stage 00, Stage 99, `.agents/`, and `scripts/`.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A01 derived workspace governance reconciliation](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0045-TSK-0001](01.tasks/tsk-0001-reconcile-governance-baseline.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A01 derived workspace governance reconciliation](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A01-RECONCILE.md`, `D01`, `D13`, `D15`, `D16`)
