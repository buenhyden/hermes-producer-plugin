---
title: "A01 derived workspace governance reconciliation"
version: "1.0.2"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0045"
initial_authorization: "SPEC-0045-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A01 derived workspace governance reconciliation

## 문서 개요

### 목적과 독자

This Spec establishes the A01-RECONCILE (1/19) baseline for applying the common governance items from reference package `workspace-governance-precutover-6.1.0-20261211` to the derived repository `hermes-producer-plugin` (`main`).

### 책임과 적용 범위

The Governance Architect owns the reconciliation ledger, preserved-completion exclusions, derived-only scope boundaries, `_workspace/**` consumer handoff inventory for `A04A`, and `P17_READY` gating recorded in this package.

## 내용 계약

### 입력과 전제

This reconciliation uses `hermes-producer-plugin` (`workspace_mode: "derived"`, default branch `main`, base commit `886fef8`) together with the user's 2026-12-13 decisions: apply only common governance stages to `hermes-producer-plugin` (`main`), exclude Template-only stages (`T01-MAIN-CONTRACT`, `T03-PROJECT-INTAKE`, `A11-PRODUCT`) and `P17-FINAL-CUTOVER` Git commit/tag history reset (`Q01`), preserve already completed and merged work (`SPEC-0043`, `SPEC-0044`), and keep `P17_READY = false`.

### 본문과 규칙

#### Overview

##### Goal

Record the current repository state, preserved completions, derived-scope exclusions, `_workspace/**` migration handoff inventory, `.workspace/**` ignore boundary, and ordered next-stage execution plan (`A02-DOCUMENTS` through derived `P17` state cleanup) without re-executing completed work or triggering P17.

###### Owning Requirements

Apply the registered-profile and governance-intake boundary in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Workspace maintainers, Governance Architect, Docs Governance, Platform Engineer, and subsequent governance stages (`A02` through `A13` and derived `P17`).

#### Scope

##### In Scope

Scope: `SPEC-0045` reconciliation package (`spec.md`, `plan.md`, `01.tasks/tsk-0001-reconcile-governance-baseline.md`), `docs/03.specs/README.md` registration, `docs/99.templates/registry.json` (`issued_high_water.SPEC = 45`), and adding `/.workspace/**` to `.gitignore` to prepare the transient workspace ignore boundary without removing `_workspace/**` before `A04A`.

##### Out of Scope

Excludes re-executing completed `SPEC-0043` or `SPEC-0044`, Template-only `T01-MAIN-CONTRACT`, `T03-PROJECT-INTAKE`, `A11-PRODUCT`, Git commit/tag history reset (`Q01`), runtime/DB reset, deleting `_workspace/**` before `A04A`, or executing `P17`.

#### Behavior Contract

##### Inputs and Outputs

Reconciliation produces: (1) an explicit preserved-completion exclusion list (`SPEC-0043` local import evidence and owner review, `SPEC-0044` A02B architecture-archive contract merged at `886fef8`), (2) a derived-applicable stage sequence of 15 stages (`A01`, `A02`, `A02A`, `T02`, `A03`, `A04`, `A04A`, `A05`, `A06`, `A07`, `A08`, `A09`, `A10`, `A12`, `A13`, and derived `P17` state cleanup excluding Git history reset), (3) an observed `_workspace/**` consumer inventory of 121 tracked files handed off to `A04A`, (4) `/.workspace/**` registered in `.gitignore`, and (5) `P17_READY = false`.

##### Failure Behavior

Reject any attempt to re-execute preserved completions, apply Template-only stages or Git history rewrite to `hermes-producer-plugin`, mark unobserved local DB/provider/OS/runner states as PASS, or advance `P17_READY` before `A13-ACCEPT`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Registry, SPEC-0045 documents, links, and readiness agree | `docs/03.specs/0045-a01-reconcile/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | Local repository | Any Spec Package change | V-001 |
| CHK-002 | `.gitignore` `/.workspace/**` boundary passes workspace-paths and Prettier checks | `.gitignore`, `docs/99.templates/registry.json` | Local repository | Before commit | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `886fef8..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Preserved completions, derived-scope exclusions, `_workspace/**` 121-file consumer inventory, next input order, and `P17_READY = false` are recorded in `SPEC-0045` | REQ-0001-FR-0003 |
| AC-0002 | `/.workspace/**` ignore boundary is registered in `.gitignore` while `_workspace/**` remains intact for package consumption until `A04A` | REQ-0001-FR-0003 |
| AC-0003 | All selective document, readiness, path, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `documents.py contracts --mode registry`, `--mode paths`, `architecture-archive`, `cross-links`, and `readiness.py doc-readiness` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-reconcile-governance-baseline.md) |
| V-002 | AC-0002 | `workspace.py workspace-paths` and pinned Prettier check on `registry.json` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-reconcile-governance-baseline.md) |
| V-003 | AC-0003 | `lifecycle_events.range_findings` on `886fef8..HEAD` returns zero diagnostics | Selective Python check | [Owning Task](01.tasks/tsk-0001-reconcile-governance-baseline.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A01-RECONCILE (1/19) derived-workspace reconciliation baseline for `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A01 derived workspace governance reconciliation plan](plan.md) inside `.worktrees/a01-reconcile` and record observed evidence in [SPEC-0045-TSK-0001](01.tasks/tsk-0001-reconcile-governance-baseline.md).

### 확인 기준

All selective contract, readiness, path, Prettier, and lifecycle-transition checks must pass and be recorded in the owning Task; `P17_READY` must remain `false`.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for registered document profiles. |
| implements | [Template Document Lifecycle and Ownership](../../00.workspace/03.process/template-document-lifecycle.md) | Stage 00 lifecycle and retention authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A01-RECONCILE.md`, `D01`, `D13`, `D15`, `D16`, `decisions.md`, `execution-contract.md`)
