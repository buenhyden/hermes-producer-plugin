---
title: "Code Review strategy optimization plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0066-PLAN-0001"
parent_ids: ["SPEC-0066"]
initial_authorization: "SPEC-0066-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Code Review strategy optimization plan

## 문서 개요

### 목적과 독자

This Plan sequences the work units delivering [SPEC-0066](spec.md): Product & Lock `CODEOWNERS`, focused `PULL_REQUEST_TEMPLATE.md`, synchronized `labeler.yml` + GitHub labels, zero-extra-job `pr-scope` Review Triage Summary, local bundle skip hint, and `CONTRIBUTING.md` Code Review Guidelines.

### 책임과 적용 범위

Infra DevOps and Governance Architect coordinate implementation and verification under this Plan.

## 내용 계약

### 입력과 전제

Work runs on branch `ci/code-review-strategy-optimization` created from `main` (`f01cb79`).

### 본문과 규칙

#### Overview

##### Outcome

Complete separation between automated QA gates and human/semantic Code Review, explicit Product & Lock CODEOWNERS enforced by `repo_metadata.py`, synchronized PR labels, zero-extra-job PR triage summary, and unified contributor review guidance.

##### Constraints

Keep locked `producer/` files and `source-lock.json` untouched, add zero duplicate CI jobs, preserve all `repo_metadata.py` PR template and CODEOWNERS contracts, run all local Git hooks without bypass, and merge via Squash without `--admin`.

###### Risks and Mitigations

Medium/High surface (`.github/workflows/ci-global.yml`, `.github/CODEOWNERS`, `scripts/validation/repo_metadata.py`): verify locally with `delivery.py`, `ruff`, `yamllint`, and delivery contract tests plus hosted PR CI before squash-merge; record `solo_owner_review=performed` in the owning Task.

###### Escalation

Stop and escalate to the user if any hosted CI check or GitHub label operation fails.

#### Dependencies

##### Prerequisites

User explicit 2026-12-19 approval of Phase 2 Code Review optimization plan and GitHub label creation (`producer`, `tests`, `runbook`, `security-lock`).

##### Shared Resources

`.github/{CODEOWNERS,PULL_REQUEST_TEMPLATE.md,labeler.yml,repository-surface.md,workflows/ci-global.yml}`, `scripts/validation/repo_metadata.py`, `tests/template_contract/delivery/test_windows_ci_contract.py`, `tests/application/producer/run_windows_bundle_tests.py`, `CONTRIBUTING.md`, `docs/99.templates/registry.json`, and `docs/03.specs/**`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Register GitHub labels (`producer`, `tests`, `runbook`, `security-lock`), update `CODEOWNERS`, `PULL_REQUEST_TEMPLATE.md`, `labeler.yml`, `ci-global.yml` (`pr-scope` triage summary), `repo_metadata.py`, `test_windows_ci_contract.py`, and `run_windows_bundle_tests.py` | none | Infra DevOps | `.github/**`, `scripts/validation/repo_metadata.py`, `tests/template_contract/delivery/test_windows_ci_contract.py`, `tests/application/producer/run_windows_bundle_tests.py` | AC-0001; AC-0002 | V-001; V-002 |
| WU2 | Add Code Review Guidelines to `CONTRIBUTING.md`, remove stale template footer, update `.github/repository-surface.md`, sync `SPEC-0065-TSK-0001` (`f01cb79`), bump `registry.json` (`SPEC=66`), and record `SPEC-0066` | WU1 | Governance Architect | `CONTRIBUTING.md`, `.github/repository-surface.md`, `docs/03.specs/**`, `docs/99.templates/registry.json` | AC-0001; AC-0003 | V-001; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0066-TSK-0001](01.tasks/tsk-0001-code-review-strategy-optimization.md) |
| WU2 | [SPEC-0066-TSK-0001](01.tasks/tsk-0001-code-review-strategy-optimization.md) |

##### Dependency Edges

WU1–WU2 commit cleanly on `ci/code-review-strategy-optimization`, verify locally and on hosted PR CI, squash-merge into `main`, and clean up the branch.

###### Change and Rollback

Revert the squash merge commit on `main` via a new PR if needed; GitHub labels can be deleted or renamed via `gh label`.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Workflow, strict derived metadata, document contracts, transitions, relations, and cross-links pass | Worktree repository | Local repository | After WU1–WU2 | V-001 |
| CHK-002 | `ruff`, `yamllint`, delivery contract tests, and local hooks pass | Worktree repository | Local repository | Before PR/merge | V-002 |
| CHK-003 | GitHub labels active, hosted PR CI passes, PR squash-merges cleanly | Hosted PR & GitHub API | Hosted GitHub | Before completion | V-003 |

##### Selected Checks

Run `delivery.py workflows`, `delivery.py metadata --strict-derived`, `documents.py contracts`, `transitions.py`, `documents.py execution --spec SPEC-0066`, `docs_relations.py`, `documents.py cross-links`, `ruff check .`, `ruff format --check .`, `yamllint .`, delivery contract tests, local `pre-commit`/`commit-msg`/`pre-push` hooks, and hosted PR CI.

##### Evidence Plan

Record executed commands, observed results, and review disposition in [SPEC-0066-TSK-0001](01.tasks/tsk-0001-code-review-strategy-optimization.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Infra DevOps | [GitHub Repository Surface](../../../.github/repository-surface.md) | `pr-scope` triage summary and expanded labeler rules documented | V-001 | [SPEC-0066-TSK-0001](01.tasks/tsk-0001-code-review-strategy-optimization.md) |
| PROM-0002 | AC-0002 | Governance Architect | [Contributing](../../../CONTRIBUTING.md) | Code Review Guidelines added and stale template footer retired | V-002 | [SPEC-0066-TSK-0001](01.tasks/tsk-0001-code-review-strategy-optimization.md) |

###### Durable Meaning

`hermes-producer-plugin` routes Product & Lock ownership explicitly in `CODEOWNERS`, labels PRs accurately, summarizes PR size/risk/lock touches without extra CI jobs, and gives contributors an explicit automated-vs-human Code Review contract.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Optimize Code Review strategy, CODEOWNERS, PR triage, and contributor guidance](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1–WU2 in [SPEC-0066-TSK-0001](01.tasks/tsk-0001-code-review-strategy-optimization.md) and verify with the selected checks above.

### 확인 기준

All local checks, hooks, and hosted PR CI checks must pass before squash-merge into `main`.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Optimize Code Review strategy, CODEOWNERS, PR triage, and contributor guidance](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
