---
title: "Architecture and archive document contract plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0044-PLAN-0001"
parent_ids: ["SPEC-0044"]
initial_authorization: "SPEC-0044-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Architecture and archive document contract plan

## 문서 개요

### 목적과 독자

This Plan sequences the contract, template, policy, validator, and test changes required to deliver [SPEC-0044](spec.md).

### 책임과 적용 범위

The Governance Architect and Docs Governance own the Stage 00 and Stage 99 surfaces named in the Work Breakdown.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a02b-architecture-archive-contract` on branch `feat/a02b-architecture-archive-contract` under the user's 2026-12-13 approval.

### 본문과 규칙

#### Overview

##### Outcome

Deliver the A02B contract, 10 template kinds under existing paths, updated Stage 00/90/98 policies, deterministic validator enforcement, and 4 negative counterexample tests.

##### Constraints

Preserve the flat single-line Frontmatter grammar, keep `scripts/` files within the 800-line inventory limit, and keep pre-P17 migration exceptions explicit and bounded.

###### Risks and Mitigations

Adding new canonical keys or Stage 00 profiles can break existing schema, adoption-ledger, or responsibility-layer tests. Mitigate by updating the Registry, schemas, bindings, README views, and existing test classifications in one slice and running selective checks.

###### Escalation

Escalate any conflicting Stage 00 authority or unexpected check failure to the user before expanding scope.

#### Dependencies

##### Prerequisites

Dedicated worktree created from `main` (`bce9661`) and user approval of answers 1 through 4.

##### Shared Resources

Stage 99 Registry (`docs/99.templates/registry.json`), `docs/99.templates/README.md`, and `scripts/README.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Register A02B contract, flat Frontmatter keys, 5 new workspace templates, aligned existing templates, Stage 00/90/98 policies, validator wiring, and 4 negative counterexample tests | none | Docs Governance | `docs/99.templates/**`, `docs/00.workspace/03.process/template-document-lifecycle.md`, `docs/98.archive/README.md`, `docs/90.references/README.md`, `docs/03.specs/0044-architecture-archive-contract/**`, `docs/03.specs/README.md`, `scripts/lib/architecture_archive.py`, `scripts/lib/document_contract_types.py`, `scripts/lib/registry_role_graphs.py`, `scripts/lib/repository_contracts.py`, `scripts/lib/role_core.py`, `scripts/validation/documents.py`, `scripts/validation/readiness.py`, `scripts/README.md`, `tests/template_contract/**` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0044-TSK-0001](01.tasks/tsk-0001-implement-a02b-contract.md) |

##### Dependency Edges

Contract and Registry updates precede template and validator validation; all changes land together as one coherent slice.

###### Change and Rollback

Revert the branch or worktree commits to restore the prior Stage 99 and Stage 00 state cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Registry, templates and projection agree | `docs/99.templates/**` | Local repository | After Stage 99 edits | V-001 |
| CHK-002 | All 4 violation classes fail closed | Live tree and 4 negative fixtures | Local Python | After validator edits | V-002 |
| CHK-003 | Links, lifecycle, readiness and script inventory pass | Changed surfaces | Local repository | Before handoff | V-003 |

##### Selected Checks

Run `documents.py contracts --mode registry`, `--mode templates`, `--mode all`, `cross-links`, `lifecycle`, `architecture-archive`, `readiness.py doc-readiness`, `workspace.py script-inventory`, `project-template-definitions.py`, and the targeted unit test modules including `test_architecture_archive_contract.py`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0044-TSK-0001](01.tasks/tsk-0001-implement-a02b-contract.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Docs Governance | [Template Catalog](../../99.templates/README.md) | Derive Adopted Contracts view and update Artifact Identifier Grammar table | V-001 | [SPEC-0044-TSK-0001](01.tasks/tsk-0001-implement-a02b-contract.md) |
| PROM-0002 | AC-0003 | Governance Architect | [Template Document Lifecycle and Ownership](../../00.workspace/03.process/template-document-lifecycle.md) | Record A02B archive and Stage 90 reset rules alongside Stage 98/90 READMEs | V-003 | [SPEC-0044-TSK-0001](01.tasks/tsk-0001-implement-a02b-contract.md) |

###### Durable Meaning

Stage 00 owns the archive and reference-reset policy; Stage 99 owns the machine-readable contract, Registry profiles, and templates; `scripts/lib/architecture_archive.py` enforces the 4 checks.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Architecture and archive document contract](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0044-TSK-0001](01.tasks/tsk-0001-implement-a02b-contract.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must pass and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Architecture and archive document contract](spec.md) | Direct parent Spec. |

### 외부 근거

- ISO/IEC/IEEE 42010, arc42, MADR, Diataxis, ISO/IEC 25010, ISO 15489-1
