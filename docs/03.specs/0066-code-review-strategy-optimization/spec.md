---
title: "Optimize Code Review strategy, CODEOWNERS, PR triage, and contributor guidance"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0066"
initial_authorization: "SPEC-0066-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Optimize Code Review strategy, CODEOWNERS, PR triage, and contributor guidance

## 문서 개요

### 목적과 독자

This Spec defines the Code Review strategy optimization approved on 2026-12-19 for `hermes-producer-plugin`: separating automated style/lint/test/security checks from human/semantic code review, adding explicit Product & Lock ownership entries to `.github/CODEOWNERS` (enforced by `repo_metadata.py`), upgrading `.github/PULL_REQUEST_TEMPLATE.md` and `.github/labeler.yml` (+ registering missing GitHub labels `producer`, `tests`, `runbook`, `security-lock`), emitting a zero-extra-job PR Review Triage Summary inside `ci-global.yml` (`pr-scope`), adding a local Developer Mode hint on skipped native bundle tests, and adding a complete Code Review Guidelines section to `CONTRIBUTING.md`.

### 책임과 적용 범위

Infra DevOps and Governance Architect own the GitHub metadata, workflow triage summary, validator rules, and contributor guidance updates under explicit 2026-12-19 user approval.

## 내용 계약

### 입력과 전제

Follows `SPEC-0065` (`f01cb79`). Keeps all locked `producer/` files and `source-lock.json` untouched, keeps `ci-global.yml` free of duplicate jobs, and preserves all `repo_metadata.py` required PR template and CODEOWNERS invariants.

### 본문과 규칙

#### Overview

##### Goal

Ensure human/agent code review focuses strictly on design, logic, Windows NTFS/SACL safety, lock/license integrity, and rollback — backed by explicit `CODEOWNERS`, accurate GitHub labels, focused PR template rubric, zero-cost PR triage summary, and clear `CONTRIBUTING.md` guidelines.

###### Owning Requirements

Apply the delivery, quality, and documentation governance requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, Code Reviewer, Infra DevOps, QA Inspector, Governance Architect, and AI agents.

#### Scope

##### In Scope

Scope: `.github/CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/labeler.yml`, `.github/workflows/ci-global.yml` (`pr-scope` triage summary), `.github/repository-surface.md`, `scripts/validation/repo_metadata.py`, `tests/template_contract/delivery/test_windows_ci_contract.py`, `tests/application/producer/run_windows_bundle_tests.py`, `CONTRIBUTING.md`, `docs/03.specs/0065-test-placement-ci-dx-optimization/01.tasks/tsk-0001-test-placement-ci-dx-optimization.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC = 66`), `docs/03.specs/0066-code-review-strategy-optimization/**`, and GitHub repository labels (`producer`, `tests`, `runbook`, `security-lock`).

##### Out of Scope

Excludes modifying locked files under `producer/` or `source-lock.json`, adding new CI jobs or third-party Actions, or changing the `main` branch protection rules already applied under `SPEC-0065`.

#### Behavior Contract

##### Inputs and Outputs

- `.github/CODEOWNERS` declares explicit ownership for the Product & Lock layer (`producer/**`, `prompt/**`, `source-lock.json`, `REUSE.toml`, `LICENSES/**`, 7 root Producer `.py` modules, `tests/application/producer/**`), enforced for derived `hermes-producer-plugin` by `repo_metadata.py`.
- `.github/labeler.yml` aligns with registered GitHub labels (`producer`, `tests`, `runbook`, `security-lock`, `governance`, `cicd`, `scripts`, `documentation`, `template`).
- `ci-global.yml` (`pr-scope`) writes an advisory PR Review Triage Summary (size tier `XS/S/M/L`, inferred Review Risk `low`/`medium`/`high`, and Locked-File Alert) to `$GITHUB_STEP_SUMMARY` with zero extra jobs.
- `.github/PULL_REQUEST_TEMPLATE.md` and `CONTRIBUTING.md` separate automated checks from human review focus (`Blocking` / `Advisory` / `Informational` per `change-review`).

##### Failure Behavior

Missing derived Producer `CODEOWNERS` paths, forbidden active globs in `labeler.yml`, missing PR template contract markers, or broken workflow/metadata/doc contracts fail closed with nonzero exit.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `delivery.py workflows`, `delivery.py metadata --strict-derived`, `documents.py contracts`, `transitions.py`, `docs_relations.py`, and `documents.py cross-links` pass | Worktree repository | Local repository | After edits | V-001 |
| CHK-002 | `ruff check .`, `ruff format --check .`, `yamllint .`, delivery contract tests, and local `pre-commit`/`commit-msg`/`pre-push` hooks pass | Worktree repository | Local repository | Before PR/merge | V-002 |
| CHK-003 | GitHub labels exist, hosted PR CI passes with live labels and `pr-scope` Review Triage Summary, PR squash-merges into `main`, and branch cleans up | Hosted PR & GitHub API | Hosted GitHub | Before completion | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Derived `CODEOWNERS`, `labeler.yml`, PR template, `pr-scope` triage summary, and `repo_metadata.py` pass all workflow, metadata, and document checks | REQ-0001-FR-0003 |
| AC-0002 | `ruff`, `yamllint`, delivery contract unit tests, and local Git hooks pass | REQ-0001-NFR-0001 |
| AC-0003 | GitHub labels (`producer`, `tests`, `runbook`, `security-lock`) are active and hosted PR CI passes and squash-merges cleanly into `main` | REQ-0001-FR-0002 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `delivery.py`, `documents.py`, `transitions.py`, `docs_relations.py` exit 0 | Automated CLI checks | [Owning Task](01.tasks/tsk-0001-code-review-strategy-optimization.md) |
| V-002 | AC-0002 | `ruff`, `yamllint`, delivery unit tests, and local hooks exit 0 | Automated lint, unit tests & hooks | [Owning Task](01.tasks/tsk-0001-code-review-strategy-optimization.md) |
| V-003 | AC-0003 | `gh api` label list, hosted PR CI green, squash merge SHA on `main` | Hosted CI & GitHub API readback | [Owning Task](01.tasks/tsk-0001-code-review-strategy-optimization.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0002 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0002`, `REQ-0001-FR-0003`, and `REQ-0001-NFR-0001`.

###### Historical and Navigation

Completes the Code Review pillar alongside `SPEC-0064` (Git/QA/CI alignment) and `SPEC-0065` (test placement, Windows CI split, DX, and server branch protection).

## 적용과 확인

### 적용 방법

Execute WU1–WU2 in [Code Review strategy optimization plan](plan.md) on branch `ci/code-review-strategy-optimization` from `main` and record verification evidence in [SPEC-0066-TSK-0001](01.tasks/tsk-0001-code-review-strategy-optimization.md).

### 확인 기준

All local checks, local Git hooks, hosted PR CI checks, and GitHub label verification must pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository delivery and governance. |
| implements | [GitHub Repository Governance](../../00.workspace/03.process/0004-github-repository-governance.md) | Aligns CODEOWNERS, PR template, and labeler controls. |
| implements | [Agent Quality and Safety Standards](../../00.workspace/04.quality/0005-quality-standards.md) | Connects §4 Review Risk tiers directly to PR review triage and contributor guidance. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
