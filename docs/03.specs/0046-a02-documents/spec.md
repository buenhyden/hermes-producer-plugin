---
title: "A02 document boundaries and Antigravity native separation"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0046"
initial_authorization: "SPEC-0046-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A02 document boundaries and Antigravity native separation

## 문서 개요

### 목적과 독자

This Spec records the A02-DOCUMENTS (2/19) delta applied to `hermes-producer-plugin` (`main`): separating Antigravity provider-native files under `.agents/` from common `.agents/` governance assets and documenting the `/.workspace/**` transient root alongside `_workspace/**`, while preserving existing A02B/core-1.1.0 contracts and handing off `core 1.1.1` + `governance-ownership.json` `1.0.1` to `A02A-SSOT-CONTRACT`.

### 책임과 적용 범위

The Governance Architect owns the Stage 00 `documentation-protocol.md` amendment (`R82`, `20.2.0`) and this Spec Package.

## 내용 계약

### 입력과 전제

This package follows `SPEC-0044` (A02B architecture-archive contract, `886fef8`) and `SPEC-0045` (`A01-RECONCILE`, `9ac8967`) under the user's 2026-12-13 derived-workspace sequence. No renumbering or P17 execution occurs in A02.

### 본문과 규칙

#### Overview

##### Goal

Record the file-level boundary between Antigravity native files (native `hooks.json`, `.agents/rules/*.md`, and `.agents/agents/*.md` under `.agents/`) and common `.agents/` governance assets in Stage 00 `documentation-protocol.md`, preserve existing A02B link-direction enforcement and `version` `X.X.X` / glossary boundaries, and hand off `common-document-contract.json` `1.1.1` and `governance-ownership.json` `1.0.1` to `A02A-SSOT-CONTRACT`.

###### Owning Requirements

Apply the registered-profile and documentation-governance boundary in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Governance Architect, Docs Governance, Platform Engineer, and subsequent stages (`A02A-SSOT-CONTRACT` and `A03-NATIVE`).

#### Scope

##### In Scope

Scope: `docs/00.workspace/03.process/documentation-protocol.md` (`20.1.2 -> 20.2.0`, adding `R82` and section 4/7 updates), `SPEC-0046` package (`spec.md`, `plan.md`, `01.tasks/tsk-0001-a02-documents-boundaries.md`), `docs/03.specs/README.md` (`8.0.10 -> 8.0.11`), and `docs/99.templates/registry.json` (`issued_high_water.SPEC = 46`).

##### Out of Scope

Excludes rewriting already-adopted A02B templates or `architecture_archive.py`, patching `common-document-contract.json` `1.1.0 -> 1.1.1` or creating `governance-ownership.json` (owned by `A02A-SSOT-CONTRACT`), implementing Antigravity native runtime files (owned by `A03-NATIVE`/`A06-HOOKS`), and P17 renumbering or Git history reset.

#### Behavior Contract

##### Inputs and Outputs

`documentation-protocol.md` `20.2.0` defines `R82` distinguishing Antigravity native surfaces under `.agents/` from common `.agents/` governance assets, explicitly preserves native-asset syntax without forcing the shared Markdown envelope, states that file presence does not prove live loading or hook enforcement, defers root vs nested `AGENTS.md` loading differences to Provider Support (`D03`), and recognizes `/.workspace/**` alongside `_workspace/**` as transient and non-authoritative.

##### Failure Behavior

Reject any regression in document contracts, cross-links, architecture-archive enforcement, workspace-paths, readiness, or lifecycle transitions.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Stage 00 `documentation-protocol.md` (`20.2.0`) and `SPEC-0046` validate against Registry and contracts | Changed docs and `registry.json` | Local repository | After doc edits | V-001 |
| CHK-002 | Existing link-direction, architecture-archive, workspace-paths, and readiness checks stay green | Live worktree | Local repository | Before commit | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `9ac8967..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `documentation-protocol.md` `20.2.0` defines `R82` separating Antigravity native `.agents/` files from common `.agents/` governance and notes `/.workspace/**` transient boundary | REQ-0001-FR-0003 |
| AC-0002 | Existing A02B link-direction, `version` `X.X.X`, and dual-glossary boundaries are preserved without duplicate re-implementation | REQ-0001-FR-0003 |
| AC-0003 | Selective document, readiness, path, Prettier, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `documents.py contracts --mode registry` and `--mode paths` on all 5 changed docs exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a02-documents-boundaries.md) |
| V-002 | AC-0002 | `documents.py architecture-archive`, `cross-links`, `workspace.py paths`, `readiness.py doc-readiness`, and `prettier --check` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a02-documents-boundaries.md) |
| V-003 | AC-0003 | `lifecycle_events.range_findings` on `9ac8967..HEAD` returns `[]` | Selective Python check | [Owning Task](01.tasks/tsk-0001-a02-documents-boundaries.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A02-DOCUMENTS (2/19) derived-workspace delta for `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A02 document boundaries plan](plan.md) inside `.worktrees/a02-documents` and record observed evidence in [SPEC-0046-TSK-0001](01.tasks/tsk-0001-a02-documents-boundaries.md).

### 확인 기준

All selective contract, link, readiness, path, Prettier, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for registered document profiles. |
| implements | [Documentation Protocol](../../00.workspace/03.process/documentation-protocol.md) | Stage 00 documentation authority amended by this package. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02-DOCUMENTS.md`, `D01`, `D02`, `D14`)
