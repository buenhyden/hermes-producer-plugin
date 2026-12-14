---
title: "Migrate dot workspace plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0060-PLAN-0001"
parent_ids: ["SPEC-0060"]
initial_authorization: "SPEC-0060-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Migrate dot workspace plan

## 문서 개요

### 목적과 독자

This Plan sequences moving `_workspace` to `.workspace/**` and updating all active tracked consumers, validators, and tests for [SPEC-0060](spec.md).

### 책임과 적용 범위

Platform Engineer owns the migration and verification under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/migrate-dot-workspace` on branch `feat/migrate-dot-workspace` from `main` (`4a86768`).

### 본문과 규칙

#### Overview

##### Outcome

Complete the Q12 `_workspace` to `.workspace/**` transition across all active tracked files with passing local tests and hosted CI.

##### Constraints

Never match `.workspace-memory` or `.workspace-env` as transient `.workspace/**` tokens; bump frontmatter `version` on every modified governed Markdown document.

###### Risks and Mitigations

Regex negative lookahead `(?![A-Za-z0-9_-])` prevents `.workspace-memory` and `.workspace-env` false positives.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #22 (`SPEC-0059`, `4a86768`) merged into `main`.

##### Shared Resources

`.gitignore`, `docs/99.templates/registry.json`, `scripts/validation/workspace_constants.py`, `docs/03.specs/README.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Move `_workspace` to `.workspace/**`, migrate all active tracked references and tests, bump governed doc versions, and author `SPEC-0060` | none | Platform Engineer | `.workspace/**`, `.gitignore`, `.graphifyignore`, `README.md`, `mkdocs.yml`, `.github/**`, `.agents/**`, `docs/00.workspace/**`, `docs/99.templates/**`, `scripts/**`, `tests/**`, `docs/03.specs/0060-migrate-dot-workspace/**`, `docs/03.specs/README.md` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0060-TSK-0001](01.tasks/tsk-0001-migrate-dot-workspace.md) |

##### Dependency Edges

All path updates, version bumps, tests, and `SPEC-0060` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Workspace contract tests pass | `tests/template_contract/workspace/` | Local Python | After edits | V-001 |
| CHK-002 | Path, inventory, ownership, and contract checks pass | Repository tree | Local repository | After edits | V-002 |
| CHK-003 | Ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `tests/template_contract/workspace/`, `workspace.py paths`, `script-inventory`, `docs_ownership.py`, `contracts`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0060-TSK-0001](01.tasks/tsk-0001-migrate-dot-workspace.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Documentation Protocol](../../00.workspace/03.process/documentation-protocol.md) | Update transient workspace root references to `.workspace/**` | V-002 | [SPEC-0060-TSK-0001](01.tasks/tsk-0001-migrate-dot-workspace.md) |

###### Durable Meaning

`.workspace/**` is the canonical transient workspace root across all active repository surfaces.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Migrate transient workspace root from _workspace to .workspace/** (Q12)](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0060-TSK-0001](01.tasks/tsk-0001-migrate-dot-workspace.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Migrate transient workspace root from _workspace to .workspace/** (Q12)](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`Q12`, `D16`)
