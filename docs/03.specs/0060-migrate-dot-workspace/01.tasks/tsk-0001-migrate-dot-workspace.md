---
title: "Execute _workspace to .workspace/** migration"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0060-TSK-0001"
parent_ids: ["SPEC-0060-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute _workspace to .workspace/** migration

## 문서 개요

### 목적과 독자

This Task records the Q12 `_workspace` to `.workspace/**` migration changes and verification evidence for [SPEC-0060](../spec.md).

### 책임과 적용 범위

Platform Engineer owns this task record.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/migrate-dot-workspace` on branch `feat/migrate-dot-workspace` from `main` (`4a86768`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0060-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-14 request to complete the `_workspace` to `.workspace/**` migration.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User requested completing the `_workspace` to `.workspace/**` migration | [SPEC-0060-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0060 | docs/03.specs/0060-migrate-dot-workspace/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0060-PLAN-0001 | docs/03.specs/0060-migrate-dot-workspace/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Moved all 7 tracked transient workspace README indexes from `_workspace/` to `.workspace/**` via `git mv`.
2. Migrated active tracked `_workspace` path references across 84 files (`.gitignore`, `.graphifyignore`, `README.md`, `mkdocs.yml`, `.github/`, `.agents/`, `docs/00.workspace/`, `docs/99.templates/`, `scripts/`, `tests/`), updated `workspace_constants.py` regexes with `(?![A-Za-z0-9_-])` to protect `.workspace-memory` and `.workspace-env`, and bumped frontmatter versions on every modified governed Markdown document.

##### Blockers and Decisions

Closed historical Spec records (`SPEC-0045`–`SPEC-0059`) are preserved untouched.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Workspace path, topology, shell token, and preview ignore contract tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest discover -s tests/template_contract/workspace -p "test_*.py"` | 0 | PASS | All workspace tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, and `contracts` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py paths` | 0 | PASS | Workspace path validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the `.workspace/**` migration locally; hosted CI will confirm Linux and Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Workspace contract tests passed | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002 | Path, inventory, ownership, and contract checks passed | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003 | Ruff, Prettier, doc-readiness, and lifecycle checks passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI on PR #23 must pass before squash-merge and local `_workspace` directory handoff.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | `.workspace/**` canonical transient root | docs/00.workspace/03.process/documentation-protocol.md | Section 7 | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges PR #23 after hosted CI passes and moves the untracked local reference package into `.workspace/**`.

## 적용과 확인

### 적용 방법

Track all `.workspace/**` migration verification evidence in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Migrate dot workspace plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`Q12`, `D16`)
