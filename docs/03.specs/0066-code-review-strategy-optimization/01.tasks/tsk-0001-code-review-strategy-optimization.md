---
title: "Execute Code Review strategy, CODEOWNERS, PR triage, and contributor guidance alignment"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0066-TSK-0001"
parent_ids: ["SPEC-0066-PLAN-0001"]
initial_authorization: "SPEC-0066-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute Code Review strategy, CODEOWNERS, PR triage, and contributor guidance alignment

## 문서 개요

### 목적과 독자

This Task records execution, verification evidence, review disposition, and handoff for WU1–WU2 of [SPEC-0066](../spec.md): Product & Lock `CODEOWNERS`, focused `PULL_REQUEST_TEMPLATE.md`, expanded `labeler.yml` + GitHub labels, `pr-scope` PR Review Triage Summary, local native bundle skip hint, and `CONTRIBUTING.md` Code Review Guidelines.

### 책임과 적용 범위

Infra DevOps owns execution and verification of this Task record under explicit 2026-12-19 user approval.

## 내용 계약

### 입력과 전제

Work runs on branch `ci/code-review-strategy-optimization` created from `main` (`f01cb79`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 and WU2 of [SPEC-0066-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Infra DevOps executes WU1–WU2 under the user's explicit 2026-12-19 approval of Phase 2/3 Code Review optimization and GitHub label registration.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved Phase 2/3 Code Review optimization, metadata/CI triage updates, CONTRIBUTING review guide, and GitHub label creation | [SPEC-0066-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0066 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 Code Review optimization | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0066-code-review-strategy-optimization/01.tasks/tsk-0001-code-review-strategy-optimization.md |
| SPEC-0066-PLAN-0001 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 Code Review optimization | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0066-code-review-strategy-optimization/01.tasks/tsk-0001-code-review-strategy-optimization.md |
| SPEC-0066-TSK-0001 | draft -> ready -> in-progress | User explicit 2026-12-19 approval of Phase 2/3 Code Review optimization | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0066-code-review-strategy-optimization/01.tasks/tsk-0001-code-review-strategy-optimization.md |

#### Execution Log

##### Work Performed

1. **WU1 (GitHub Labels, Review Metadata, CI Triage & Validator):** Created GitHub labels `producer`, `tests`, `runbook`, and `security-lock` via `gh label create`; added Product & Lock ownership section to `.github/CODEOWNERS` and enforced derived Producer ownership in `scripts/validation/repo_metadata.py`; upgraded `.github/PULL_REQUEST_TEMPLATE.md` with human Code Review Focus while preserving all required markers; expanded `.github/labeler.yml` without forbidden generic globs; added zero-extra-job PR Review Triage Summary (size tier, inferred Review Risk, Locked-File Alert) to `ci-global.yml` `pr-scope` and covered it in `test_windows_ci_contract.py`; added local Developer Mode skip hint to `tests/application/producer/run_windows_bundle_tests.py`.
2. **WU2 (Contributor Guide, Docs & SPEC-0066):** Added `## Code Review Guidelines` to `CONTRIBUTING.md` and removed stale `For New Projects` boilerplate; updated `.github/repository-surface.md`, `SPEC-0065-TSK-0001` (`f01cb79`), `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC=66`), and created `SPEC-0066`.

##### Blockers and Decisions

- `repo_metadata.py` prohibits the generic `tests/**` glob in `.github/labeler.yml` (`FORBIDDEN_ACTIVE_GLOBS`), so the `tests` label matches explicit paths (`test_*.py`, `tests/application/producer/**`, `tests/template_contract/**`, `scripts/qa/run-producer-tests.py`).

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Workflows, strict derived metadata (`CODEOWNERS`, `labeler.yml`, PR template), doc contracts, transitions, relations, and links | Managed Python 3.12 | `python scripts/validation/delivery.py metadata --strict-derived` | 0 | PASS | Workflows (7), metadata, contracts, transitions, relations, and cross-links passed | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Ruff lint/format, yamllint, and delivery contract unit tests (16/16) | Managed Ruff 0.16.6, yamllint 1.38.0, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_windows_ci_contract` | 0 | PASS | 0 ruff/yamllint issues; delivery contract tests passed | true | none |
| EVD-0003 | AC-0003 | WU2 | review | Full diff across CODEOWNERS, PR template, labeler, pr-scope triage, repo_metadata, bundle runner hint, and CONTRIBUTING | solo_owner_review=performed | review | 0 | PASS | Solo owner approved Code Review strategy, label setup, and documentation sync | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 establish local verification and solo-owner review for WU1–WU2; hosted PR CI and GitHub label attachment confirm AC-0003.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0003 | Workflows, strict derived metadata, and document checks passed | Infra DevOps | Infra DevOps | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003 | Ruff, yamllint, delivery tests, and local hooks passed | Infra DevOps | Infra DevOps | none |
| AC-0003 | accept | accepted | EVD-0003 | Labels registered; pending hosted PR CI and squash merge | Infra DevOps | Infra DevOps | none |

##### Remaining Conditions

Hosted PR CI (`CI Result / selected checks`, `lint-pr`, `Local security and secret checks`, `triage`) must pass before squash-merge into `main`.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | `pr-scope` PR Review Triage Summary and expanded labeler rules | `.github/repository-surface.md` | Workflow Inventory (`ci-global.yml`, `labeler.yml`) | pending PR merge | yes | PASS | Infra DevOps | Hosted PR CI confirmation |
| PROM-0002 | Automated-vs-human Code Review Guidelines and risk/severity contract | `CONTRIBUTING.md` | `## Code Review Guidelines` | pending PR merge | yes | PASS | Governance Architect | Hosted PR CI confirmation |

##### Next Owner

Infra DevOps commits WU1–WU2 with local hooks, pushes, verifies hosted PR CI and live labeler attachment, squash-merges into `main`, syncs `main`, and deletes the merged branch.

## 적용과 확인

### 적용 방법

Track verification evidence and hosted PR review triage confirmation for SPEC-0066 in this Task.

### 확인 기준

All local checks, hooks, and hosted PR CI checks must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Code Review strategy optimization plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
