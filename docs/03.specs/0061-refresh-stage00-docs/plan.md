---
title: "Refresh Stage 00 docs plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0061-PLAN-0001"
parent_ids: ["SPEC-0061"]
initial_authorization: "SPEC-0061-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Refresh Stage 00 docs plan

## 문서 개요

### 목적과 독자

This Plan sequences the Stage 00 (`docs/00.workspace/`) documentation refresh, retirement of the `workspace-maintenance.md` missing-section exception, and verification for [SPEC-0061](spec.md).

### 책임과 적용 범위

Governance Architect owns the Stage 00 updates under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/refresh-stage00-docs` on branch `docs/refresh-stage00-docs` from `main` (`c6551ec`).

### 본문과 규칙

#### Overview

##### Outcome

Align Stage 00 documents with adopted v6.1.0 contracts and retire `migration_exceptions.missing_sections` cleanly.

##### Constraints

Keep `observed_live: false` for Antigravity host execution and `self_hosted_registered: false` for runners; bump `version` on every modified governed Markdown document.

###### Risks and Mitigations

Updating `architecture-archive-contract.json` digest in both `registry.json` and `registry_role_graphs.py` keeps contract checks consistent.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #23 (`SPEC-0060`, `c6551ec`) merged into `main`.

##### Shared Resources

`docs/99.templates/01.contracts/architecture-archive-contract.json`, `docs/99.templates/registry.json`, `scripts/lib/registry_role_graphs.py`, `docs/03.specs/README.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Refresh Stage 00 docs, retire `missing_sections` exception, update contract digests, and author `SPEC-0061` | none | Governance Architect | `docs/00.workspace/**`, `docs/99.templates/01.contracts/architecture-archive-contract.json`, `docs/99.templates/registry.json`, `scripts/lib/registry_role_graphs.py`, `docs/03.specs/0061-refresh-stage00-docs/**`, `docs/03.specs/README.md` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0061-TSK-0001](01.tasks/tsk-0001-refresh-stage00-docs.md) |

##### Dependency Edges

Stage 00 updates, retired exception digest update, and `SPEC-0061` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Archive contract tests and `documents.py contracts` pass | Updated Stage 00 docs and contracts | Local Python | After edits | V-001 |
| CHK-002 | Paths, ownership, doc-governance, and cross-links pass | Repository tree | Local repository | After edits | V-002 |
| CHK-003 | Ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `test_architecture_archive_contract.py`, `documents.py contracts --mode registry/paths`, `documents.py cross-links`, `workspace.py paths`, `docs_ownership.py`, `runtime.py doc-governance`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0061-TSK-0001](01.tasks/tsk-0001-refresh-stage00-docs.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Ops Manager | [Workspace Maintenance](../../00.workspace/06.maintenance/workspace-maintenance.md) | Add all 4 required SRE/A02B subsections and retire `missing_sections` exception | V-001 | [SPEC-0061-TSK-0001](01.tasks/tsk-0001-refresh-stage00-docs.md) |

###### Durable Meaning

Stage 00 documents reflect the current 3-provider, 3-DB `.workspace-memory/`, `.workspace/**`, and `.github/dependency-policy.json` contracts with zero missing template sections.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh Stage 00 docs/00.workspace policies, architecture, and maintenance](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0061-TSK-0001](01.tasks/tsk-0001-refresh-stage00-docs.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh Stage 00 docs/00.workspace policies, architecture, and maintenance](spec.md) | Direct parent Spec. |

### 외부 근거

- A02B `ARCHITECTURE-ARCHIVE-CONTRACT` (`1.0.0`)
