---
title: "Execute root and folder README.md refresh"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0062-TSK-0001"
parent_ids: ["SPEC-0062-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute root and folder README.md refresh

## 문서 개요

### 목적과 독자

This Task records the repository-wide `README.md` review, updates, and verification evidence for [SPEC-0062](../spec.md).

### 책임과 적용 범위

Governance Architect owns this task record.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/refresh-readmes` on branch `docs/refresh-readmes` from `main` (`97e5197`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0062-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-14 request to review and refresh root `README.md` and every folder `README.md`.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User requested refreshing root `README.md` and all folder `README.md` files | [SPEC-0062-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0062 | docs/03.specs/0062-refresh-readmes/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0062-PLAN-0001 | docs/03.specs/0062-refresh-readmes/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Audited all 41 tracked `README.md` files across the repository.
2. Normalized stale `Project-Template` `scope.subject` and `대상:` metadata to `hermes-producer-plugin` across 18 `README.md` files (`.agents/**/README.md`, `.claude/README.md`, `.workspace/**`, `docs/99.templates/**/README.md`, `scripts/README.md`), bumping every document `version`.
3. Updated root `README.md` (`3.0.4`) to add `docs/00.workspace/`, `.github/dependency-policy.json`, and Antigravity `.agents/skills/` direct canonical reuse (`observed_live: false`), and updated `.agents/README.md` (`5.0.1`) to reflect 3 providers (`Claude`, `Codex`, `Antigravity`).

##### Blockers and Decisions

Preserved existing folder README responsibilities and `common/readme` structure without duplicating policy prose.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | All modified README and Spec contracts and cross-links | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py cross-links` | 0 | PASS | All internal links are valid | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Paths, inventory, ownership, and doc-governance | Local Windows Python 3.13 | `python -X utf8 scripts/validation/runtime.py doc-governance` | 0 | PASS | Root-router contract validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Prettier, `doc-readiness`, and `lifecycle_events.range_findings` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all 41 READMEs locally; hosted CI will confirm Linux and Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | All document contracts and cross-links passed | Governance Architect | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0002 | Paths, inventory, ownership, and doc-governance passed | Governance Architect | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0003 | Prettier, doc-readiness, and lifecycle checks passed | Governance Architect | Governance Architect | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Derived README identity and 3-provider boundaries | README.md | Purpose & Repository Map (`3.0.4`) | pending PR commit | yes | PASS | Governance Architect | Pending PR merge |

##### Next Owner

Governance Architect merges PR after hosted CI passes and cleans up `.worktrees/refresh-readmes`.

## 적용과 확인

### 적용 방법

Track all README refresh verification evidence in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh READMEs plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 `common/readme` contract (`docs/99.templates/registry.json`)
