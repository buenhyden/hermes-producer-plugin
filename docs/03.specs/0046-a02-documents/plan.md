---
title: "A02 document boundaries plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0046-PLAN-0001"
parent_ids: ["SPEC-0046"]
initial_authorization: "SPEC-0046-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A02 document boundaries plan

## 문서 개요

### 목적과 독자

This Plan sequences the Stage 00 `documentation-protocol.md` amendment and selective verification for [SPEC-0046](spec.md).

### 책임과 적용 범위

The Governance Architect owns the Stage 00 documentation boundary update and handoff to `A02A-SSOT-CONTRACT`.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a02-documents` on branch `docs/a02-documents` from `main` (`9ac8967`).

### 본문과 규칙

#### Overview

##### Outcome

Promote Antigravity `.agents/` file-level separation (`R82`) and `/.workspace/**` transient root recognition into `documentation-protocol.md` (`20.2.0`), preserve A02B/versioning/glossary contracts, and hand off `core 1.1.1` + `governance-ownership.json` `1.0.1` to `A02A-SSOT-CONTRACT`.

##### Constraints

Do not re-implement already-merged A02B checks, do not force the shared Markdown envelope onto provider-native files, and do not perform P17 renumbering.

###### Risks and Mitigations

Adding a rule row to `documentation-protocol.md` must stay consistent with section 4 prose and avoid plain workspace-root paths. Mitigate by running `workspace.py paths`, `contracts --mode paths`, `cross-links`, and `doc-readiness` selectively.

###### Escalation

Escalate any conflicting Stage 00 authority or unexpected CI failure to the user.

#### Dependencies

##### Prerequisites

PR #8 (`SPEC-0045`, `9ac8967`) merged into `main`.

##### Shared Resources

`docs/00.workspace/03.process/documentation-protocol.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Update `documentation-protocol.md` (`20.2.0`, `R82`), author `SPEC-0046`, update `docs/03.specs/README.md` (`8.0.11`) and `registry.json` (`SPEC = 46`), and run selective checks | none | Governance Architect | `docs/00.workspace/03.process/documentation-protocol.md`, `docs/03.specs/0046-a02-documents/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0046-TSK-0001](01.tasks/tsk-0001-a02-documents-boundaries.md) |

##### Dependency Edges

Stage 00 update and `SPEC-0046` land in one clean commit so per-commit lifecycle transitions pass cleanly.

###### Change and Rollback

Revert the single PR commit to restore `documentation-protocol.md` `20.1.2` and `registry.json` cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Registry and 5 changed docs validate | `docs/00.workspace/03.process/documentation-protocol.md`, `SPEC-0046`, `docs/03.specs/README.md`, `registry.json` | Local repository | After edits | V-001 |
| CHK-002 | Architecture-archive, cross-links, workspace-paths, Prettier, and doc-readiness pass | Live worktree | Local repository | After edits | V-002 |
| CHK-003 | Lifecycle transitions pass with zero diagnostics | `9ac8967..HEAD` | Local Git | After commit | V-003 |

##### Selected Checks

Run `documents.py contracts --mode registry`, `contracts --mode paths`, `architecture-archive`, `cross-links`, `workspace.py paths`, `prettier --check docs/99.templates/registry.json`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0046-TSK-0001](01.tasks/tsk-0001-a02-documents-boundaries.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Documentation Protocol](../../00.workspace/03.process/documentation-protocol.md) | Add `R82` Antigravity native separation and `/.workspace/**` transient note (`20.2.0`) | V-001; V-002 | [SPEC-0046-TSK-0001](01.tasks/tsk-0001-a02-documents-boundaries.md) |

###### Durable Meaning

Stage 00 `documentation-protocol.md` (`20.2.0`) owns the file-level distinction between Antigravity native `.agents/` files and common `.agents/` governance assets.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02 document boundaries and Antigravity native separation](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0046-TSK-0001](01.tasks/tsk-0001-a02-documents-boundaries.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02 document boundaries and Antigravity native separation](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02-DOCUMENTS.md`, `D01`, `D02`, `D14`)
