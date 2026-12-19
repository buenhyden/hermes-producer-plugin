---
title: "Optimize DevOps, QA deduplication, derived release pipeline, and PR triage"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0067"
initial_authorization: "SPEC-0067-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Optimize DevOps, QA deduplication, derived release pipeline, and PR triage

## 문서 개요

### 목적과 독자

This Spec defines the end-to-end DevOps, QA, Code Review, and derived Release optimization approved on 2026-12-19 for `hermes-producer-plugin`: eliminating duplicate `ruff check` execution on Python commits, aligning `pre-push` Bandit severity/confidence (`-ll -ii`) with `validate-security.sh`, adding `pure` and `fs` tiers to `scripts/qa/run-producer-tests.py` while keeping `--tier unit` backward compatible, fixing `ci-global.yml` `pr-scope` path classification, code-only LOC sizing, and high-risk lists, fixing broken `test_native_push_guard.py` and wiring its cross-platform suites into `windows-portability`, repairing `release.yml` (`prepare` `PyYAML`) and `scripts/setup/versioned-release.py` (`derived` archive naming and distribution check), resetting `CHANGELOG.md` from upstream template history to the derived baseline, and syncing all remaining Stage 00/repository docs (`dev` and `windows-validation` leftovers).

### 책임과 적용 범위

Infra DevOps owns CI/CD, hooks, test runner, and release producer repairs; QA Inspector owns test tiering and contract coverage; Governance Architect owns synchronized Stage 00 policy and documentation updates under explicit 2026-12-19 user approval.

## 내용 계약

### 입력과 전제

Follows `SPEC-0066` (`10f71d1`). Preserves all locked `producer/` files, `source-lock.json` hashes, `prompt/research-submission-prompt.txt`, and the active `release/0.4.10` branch without modifying locked product inputs.

### 본문과 규칙

#### Overview

##### Goal

Remove remaining hook/CI duplication, eliminate false-positive Windows CI triggers and LOC miscounts in `pr-scope`, make `release.yml` (`prepare` and `publish`) genuinely executable in this `derived` repository, repair broken `main`-only push-guard tests, and eliminate residual `dev`/`windows-validation` documentation drift.

###### Owning Requirements

Apply the product delivery, quality, and documentation governance requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, Infra DevOps, QA Inspector, Code Reviewer, Governance Architect, AI agents, and all delivery/document/runtime validation scripts.

#### Scope

##### In Scope

Scope: `.pre-commit-config.yaml`, `scripts/harness/install-push-guard.sh`, `scripts/qa/run-producer-tests.py`, `scripts/setup/versioned-release.py`, `scripts/validation/workflow_shape.py`, `.github/workflows/{ci-global,release}.yml`, `.github/{CODEOWNERS,labeler.yml,repository-surface.md}`, `test_verify_review_bundle.py`, `tests/template_contract/delivery/{test_native_push_guard,test_run_producer_tests,test_windows_ci_contract,test_versioned_release}.py`, `CHANGELOG.md`, `README.md`, `CONTRIBUTING.md`, `tests/README.md`, `.agents/governance/formatting-and-linting.md`, `docs/00.workspace/03.process/{0001-ci-cd-workflow,0003-git-workflow}.md`, `docs/00.workspace/04.quality/0001-approval-boundaries.md`, `docs/00.workspace/05.environment/0001-environment-readiness.md`, `docs/03.specs/0066-code-review-strategy-optimization/01.tasks/tsk-0001-code-review-strategy-optimization.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC = 67`), and `docs/03.specs/0067-devops-qa-release-review-optimization/**`.

##### Out of Scope

Excludes modifying locked `producer/` files or `source-lock.json`, touching `release/0.4.10`, or executing a live GitHub Release publication.

#### Behavior Contract

##### Inputs and Outputs

- `.pre-commit-config.yaml` keeps `ruff-check` in `stages: [manual]` so `validate-docs-schema` (`final-index-style`) runs `ruff check` once per Python commit, and pins `bandit` to `['-c', 'bandit.yaml', '-ll', '-ii']`.
- `scripts/qa/run-producer-tests.py` exposes `--tier pure` (29 pure Python tests) and `--tier fs` (41 fast Win32 filesystem tests) in addition to `--tier unit|ntfs|sacl|all|bundle`.
- `ci-global.yml` `pr-scope` classifies root governance docs (`AGENTS.md`, `CLAUDE.md`, `DESIGN.md`) and workspace configs under `portability_required` without triggering `windows-producer`, excludes docs/locks from code LOC sizing, expands high-risk paths, and runs `test_native_push_guard` cross-platform suites in `windows-portability`.
- `release.yml` (`prepare`) installs `PyYAML==6.0.1` with `pre-commit==4.6.2`; `versioned-release.py` reads `.project-template.json` in `derived` mode to emit `hermes-producer-plugin-<version>.tar.gz`, accepts an empty `# Changelog\n` baseline, and runs derived governance/licensing checks instead of template-only `template-distribution --strict`.

##### Failure Behavior

Any broken workflow, metadata, document, license, push-guard, runner, or derived release contract fails closed with nonzero exit.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `delivery.py workflows`, `delivery.py metadata --strict-derived`, `documents.py contracts`, `transitions.py`, `docs_relations.py`, `documents.py cross-links`, and `runtime.py doc-governance` pass | Worktree repository | Local repository | After edits | V-001 |
| CHK-002 | `ruff check .`, `ruff format --check .`, `yamllint .`, `run-producer-tests.py --tier pure`, and delivery contract tests (`test_native_push_guard`, `test_run_producer_tests`, `test_windows_ci_contract`, `test_versioned_release`, `test_ci_quality_declarations`) pass | Worktree repository | Local repository | Before PR | V-002 |
| CHK-003 | Topic branch `ci/devops-qa-release-review-optimization` commits cleanly, pushes to origin, and opens a PR targeting `main` | Git branch & GitHub PR | Local & Hosted GitHub | Before handoff | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Deduplicated hooks, `pure`/`fs` runner tiers, refined `pr-scope` classification/triage, and derived `release.yml`/`versioned-release.py` pass all workflow, metadata, and document validators | REQ-0001-FR-0003 |
| AC-0002 | `ruff`, `yamllint`, `run-producer-tests.py --tier pure` (29/29 warning-free), and delivery contract suites (including repaired `test_native_push_guard` and derived release tests) pass | REQ-0001-NFR-0001 |
| AC-0003 | `CHANGELOG.md` baseline, synced Stage 00/repository docs, and `SPEC-0067` commit cleanly on `ci/devops-qa-release-review-optimization` with an open PR to `main` | REQ-0001-FR-0002 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `delivery.py`, `documents.py`, `transitions.py`, `docs_relations.py`, `runtime.py` exit 0 | Automated CLI validators | [Owning Task](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |
| V-002 | AC-0002 | `ruff`, `yamllint`, `--tier pure` (29 tests), and delivery unit tests exit 0 | Automated lint & unit tests | [Owning Task](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |
| V-003 | AC-0003 | Local commit, push to `ci/devops-qa-release-review-optimization`, and open PR URL targeting `main` | Git & GitHub CLI | [Owning Task](01.tasks/tsk-0001-devops-qa-release-review-optimization.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0002 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0002`, `REQ-0001-FR-0003`, and `REQ-0001-NFR-0001`.

###### Historical and Navigation

Builds on `SPEC-0064`, `SPEC-0065`, and `SPEC-0066` to close remaining QA duplication, PR scope/triage defects, broken push-guard tests, derived release failures, and Stage 00 doc drift.

## 적용과 확인

### 적용 방법

Execute WU1–WU3 in [DevOps, QA, release, and review optimization plan](plan.md) on branch `ci/devops-qa-release-review-optimization` from `main` and record verification evidence in [SPEC-0067-TSK-0001](01.tasks/tsk-0001-devops-qa-release-review-optimization.md).

### 확인 기준

All local validation checks, lint/format checks, unit/contract tests, and topic-branch PR creation must succeed.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository delivery and governance. |
| implements | [CI/CD Workflow Governance](../../00.workspace/03.process/0001-ci-cd-workflow.md) | Aligns derived release behavior and split Windows CI rules. |
| implements | [Git Workflow Governance](../../00.workspace/03.process/0003-git-workflow.md) | Removes residual `dev` and `windows-validation` drift. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
