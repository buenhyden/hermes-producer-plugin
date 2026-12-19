---
title: "DevOps, QA, release, and review optimization plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0067-PLAN-0001"
parent_ids: ["SPEC-0067"]
initial_authorization: "SPEC-0067-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# DevOps, QA, release, and review optimization plan

## 문서 개요

### 목적과 독자

This Plan sequences WU1–WU3 delivering [SPEC-0067](spec.md): hook deduplication and Bandit alignment, `pure`/`fs` Producer test tiers, `pr-scope` path/LOC/risk fixes, derived `release.yml`/`versioned-release.py` and `CHANGELOG.md` repair, contract test updates, and Stage 00/repository doc synchronization.

### 책임과 적용 범위

Infra DevOps, QA Inspector, and Governance Architect coordinate execution and verification under this Plan.

## 내용 계약

### 입력과 전제

Work runs on branch `ci/devops-qa-release-review-optimization` created from `main` (`10f71d1`).

### 본문과 규칙

#### Overview

##### Outcome

Zero duplicate `ruff check` on Python commits, unified Medium+ Bandit policy, crisp `pure`/`fs` Producer test tiers, accurate `pr-scope` path filtering and code-only LOC triage, functional derived `release.yml`/`versioned-release.py` with clean `CHANGELOG.md`, repaired push-guard tests, and synchronized documentation.

##### Constraints

Keep locked `producer/` files, `source-lock.json`, `prompt/research-submission-prompt.txt`, and `release/0.4.10` untouched; preserve all workflow/metadata/document contracts; run checks without bypassing hooks.

###### Risks and Mitigations

High-risk surface (`.github/workflows/**`, `.pre-commit-config.yaml`, `scripts/setup/versioned-release.py`, `docs/00.workspace/**`): validate locally with `delivery.py`, `documents.py`, `transitions.py`, `docs_relations.py`, `runtime.py`, `ruff`, `yamllint`, and unit/contract tests before opening the PR; record `solo_owner_review=performed`.

###### Escalation

Stop and report any failing check, hook error, or remote PR blocker to the user.

#### Dependencies

##### Prerequisites

User explicit 2026-12-19 approval of Phase 2 plan, `CHANGELOG.md` baseline reset, and `SPEC-0067` topic branch commit and PR creation.

##### Shared Resources

`.pre-commit-config.yaml`, `scripts/{harness/install-push-guard.sh,qa/run-producer-tests.py,setup/versioned-release.py,validation/workflow_shape.py}`, `.github/{workflows/ci-global.yml,workflows/release.yml,CODEOWNERS,labeler.yml,repository-surface.md}`, `test_verify_review_bundle.py`, `tests/template_contract/delivery/**`, `CHANGELOG.md`, `README.md`, `CONTRIBUTING.md`, `tests/README.md`, `.agents/governance/formatting-and-linting.md`, `docs/00.workspace/**`, `docs/03.specs/**`, and `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Deduplicate `ruff-check` hook, align Bandit `-ll -ii`, update `install-push-guard.sh`, add `pure`/`fs` tiers to `run-producer-tests.py`, repair derived `versioned-release.py`, and remove dead `windows-validation` allowlist | none | Infra DevOps | `.pre-commit-config.yaml`, `scripts/**` | AC-0001; AC-0002 | V-001; V-002 |
| WU2 | Fix `ci-global.yml` `pr-scope` classification/code-LOC/high-risk/cache and `windows-portability`, add `PyYAML==6.0.1` to `release.yml` `prepare`, expand `CODEOWNERS` & `labeler.yml`, and repair/expand unit & contract tests | WU1 | Infra DevOps | `.github/**`, `test_verify_review_bundle.py`, `tests/template_contract/delivery/**` | AC-0001; AC-0002 | V-001; V-002 |
| WU3 | Reset `CHANGELOG.md`, sync Stage 00 policies, `README.md`, `CONTRIBUTING.md`, `tests/README.md`, `.github/repository-surface.md`, `SPEC-0066-TSK-0001`, `docs/03.specs/README.md`, `registry.json` (`SPEC=67`), and create `SPEC-0067` | WU2 | Governance Architect | `CHANGELOG.md`, `README.md`, `CONTRIBUTING.md`, `tests/README.md`, `.agents/governance/formatting-and-linting.md`, `docs/**` | AC-0001; AC-0003 | V-001; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |
| WU2 | [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |
| WU3 | [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |

##### Dependency Edges

WU1–WU3 execute sequentially on `ci/devops-qa-release-review-optimization`, verify locally, commit, push, and open a PR targeting `main`.

###### Change and Rollback

Revert via a new PR on `main` or close/delete the topic branch before merge if needed.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Workflow, strict derived metadata, document contracts, transitions, relations, cross-links, and doc-governance pass | Worktree repository | Local repository | After WU1–WU3 | V-001 |
| CHK-002 | `ruff`, `yamllint`, `--tier pure`, and delivery contract tests pass | Worktree repository | Local repository | Before commit/PR | V-002 |
| CHK-003 | Branch pushed and PR opened targeting `main` | Topic branch & GitHub PR | Hosted GitHub | Before handoff | V-003 |

##### Selected Checks

Run `delivery.py workflows`, `delivery.py metadata --strict-derived`, `documents.py contracts`, `transitions.py`, `docs_relations.py`, `documents.py cross-links`, `runtime.py doc-governance`, `ruff check .`, `ruff format --check .`, `yamllint .`, `run-producer-tests.py --tier pure`, delivery contract unit tests, and GitHub PR creation.

##### Evidence Plan

Record executed commands, observed outputs, and review disposition in [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Git Workflow Governance](../../00.workspace/03.process/0003-git-workflow.md) | Aligned §4/§6 to `main`-only, Bandit `-ll -ii`, and split Windows jobs | V-001 | [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |
| PROM-0002 | AC-0001 | Governance Architect | [CI/CD Workflow Governance](../../00.workspace/03.process/0001-ci-cd-workflow.md) | Documented derived `versioned-release.py` archive/validation behavior | V-001 | [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |
| PROM-0003 | AC-0002 | Infra DevOps | [GitHub Repository Surface](../../../.github/repository-surface.md) | Synced `ci-global.yml` triage/portability and derived `release.yml` inventory | V-002 | [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |

###### Durable Meaning

`hermes-producer-plugin` runs every QA, review, test, and derived release step once at its proper stage with zero duplicate commit linting, accurate PR scope/triage, and a functional derived release producer.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Optimize DevOps, QA deduplication, derived release pipeline, and PR triage](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1–WU3 in [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) and verify with the selected checks above.

### 확인 기준

All local checks, lint/format checks, unit/contract tests, and PR creation must pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Optimize DevOps, QA deduplication, derived release pipeline, and PR triage](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
