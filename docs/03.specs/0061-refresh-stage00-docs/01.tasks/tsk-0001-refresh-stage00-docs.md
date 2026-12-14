---
title: "Execute Stage 00 docs/00.workspace refresh and alignment"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0061-TSK-0001"
parent_ids: ["SPEC-0061-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute Stage 00 docs/00.workspace refresh and alignment

## 문서 개요

### 목적과 독자

This Task records the Stage 00 (`docs/00.workspace/`) review, cleanup, and verification evidence for [SPEC-0061](../spec.md).

### 책임과 적용 범위

Governance Architect owns this task record.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/refresh-stage00-docs` on branch `docs/refresh-stage00-docs` from `main` (`c6551ec`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0061-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-14 request to review, update, and clean up `docs/00.workspace/` and its subfolders.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User requested reviewing and refreshing all `docs/00.workspace/` documents | [SPEC-0061-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0061 | docs/03.specs/0061-refresh-stage00-docs/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0061-PLAN-0001 | docs/03.specs/0061-refresh-stage00-docs/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Updated `docs/00.workspace/01.project/README.md` (`2.0.2`, fixed stale `Project-Template Workspace Glossary` label) and `docs/00.workspace/01.project/glossary.md` (`2.0.2`, added `LOCAL-TRANSIENT-ROOT` and `LOCAL-SHARED-MEMORY-ROOT` local bindings).
2. Updated `docs/00.workspace/02.architecture/01.descriptions/workspace-control-plane.md` (`1.1.0`, added Antigravity 3rd-provider boundary with `observed_live: false` and updated to canonical 3-DB `.workspace-memory/` layout under `shared-memory-contract.json` `2.0.0`).
3. Updated `docs/00.workspace/03.process/github-repository-governance.md` (`5.1.0`, removed time-bound `2026-11-14` API snapshot conflicting with R20, added public/private derived runner boundary with `self_hosted_registered: false`, added Antigravity `.agents/` native boundary, and added R23 binding `.github/dependency-policy.json` and `scripts/lib/dependency_cooldown.py`).
4. Updated `docs/00.workspace/05.environment/environment-readiness.md` (`4.4.0`, added Antigravity runtime surface and OS-neutral `workspace_platform.py` / `platform_scheduler.py` adapters).
5. Updated `docs/00.workspace/06.maintenance/workspace-maintenance.md` (`2.4.0`, added the 4 required SRE/A02B subsections `Assets and Retention`, `Inspection and Analysis Procedure`, `Recovery and Rollback`, and `Stop Conditions`, linked `provider_observability.py` and `cutover_readiness.py`) and retired `migration_exceptions.missing_sections` in `architecture-archive-contract.json`, `registry.json`, and `registry_role_graphs.py`.

##### Blockers and Decisions

Preserved single-responsibility boundaries across `01.project/` through `06.maintenance/` without duplicating `.agents/**` execution rules or creating unnecessary extra files.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Archive contract tests and `documents.py contracts` | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest tests/template_contract/documents/test_architecture_archive_contract.py` | 0 | PASS | All archive contract tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Paths, ownership, doc-governance, and cross-links | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py cross-links` | 0 | PASS | Cross-links validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all Stage 00 updates locally; hosted CI will confirm Linux and Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Archive contract tests and document contracts passed | Governance Architect | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0002 | Paths, ownership, doc-governance, and cross-links passed | Governance Architect | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0003 | Ruff, Prettier, doc-readiness, and lifecycle checks passed | Governance Architect | Governance Architect | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Complete SRE/A02B maintenance sections | docs/00.workspace/06.maintenance/workspace-maintenance.md | Procedure subsections (`2.4.0`) | pending PR commit | yes | PASS | Governance Architect | Pending PR merge |

##### Next Owner

Governance Architect merges PR after hosted CI passes and cleans up `.worktrees/refresh-stage00-docs`.

## 적용과 확인

### 적용 방법

Track all Stage 00 refresh verification evidence in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh Stage 00 docs plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- A02B `ARCHITECTURE-ARCHIVE-CONTRACT` (`1.0.0`)
