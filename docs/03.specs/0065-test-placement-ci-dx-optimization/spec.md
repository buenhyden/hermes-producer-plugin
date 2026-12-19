---
title: "Optimize test placement, Windows CI split, local DX, and legacy config hygiene"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0065"
initial_authorization: "SPEC-0065-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Optimize test placement, Windows CI split, local DX, and legacy config hygiene

## 문서 개요

### 목적과 독자

This Spec defines the Phase 2/3 optimization approved on 2026-12-19 for `hermes-producer-plugin`: introducing a single unified tiered Producer test/coverage runner (`scripts/qa/run-producer-tests.py`), wiring conditional fast Producer unit tests into `pre-push`, splitting `ci-global.yml` into 3-tier `pr-scope` plus parallel `windows-producer` and `windows-portability` jobs, eliminating local Windows DX bottlenecks (`docs_inventory.py` registry caching and automatic Windows Prettier PATH), adding derived-mode guards to template-only contract tests, retiring unused legacy root configs (`.hadolint.yaml`, `.readthedocs.yaml`), syncing remaining docs (`RUN-0001` 19→20, `0009-versioning.md`, `tests/application/README.md`), applying GitHub server-side `main` protection/merge settings, and cleaning up approved stale branches.

### 책임과 적용 범위

Infra DevOps owns CI/CD, hooks, runner, DX, and GitHub server settings; QA Inspector owns test placement and coverage contracts; Governance Architect and Ops Manager own synchronized policy and runbook updates under explicit 2026-12-19 user approval.

## 내용 계약

### 입력과 전제

Follows `SPEC-0064` (`704257f`) and root README sync (`5736c1a`). Keeps all locked `producer/` files and `source-lock.json` hashes intact, keeps GitHub Actions SHA-pinned, and preserves `release/0.4.10` and untracked `.workspace/**` user artifacts.

### 본문과 규칙

#### Overview

##### Goal

Cut Producer-only PR Windows CI latency by ~85% (avoiding unnecessary 350s harness portability checks when only Producer files change), cut local Windows `validate_readme_indexes()` latency ~7x via registry caching, unify local/pre-push/CI Producer test execution under one script, remove unused legacy configs, align server-side GitHub `main` protection with `0003-git-workflow.md`, and synchronize all affected docs and runbooks.

###### Owning Requirements

Apply the delivery, quality, and documentation governance requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, Infra DevOps, QA Inspector, Ops Manager, Governance Architect, AI agents, and all delivery/profile/document validation scripts.

#### Scope

##### In Scope

Scope: `scripts/qa/run-producer-tests.py`, `scripts/validation/{docs_inventory,validation_impact,workflow_phase,workflow_shape}.py`, `scripts/setup/windows_validation_env.py`, `.github/workflows/ci-global.yml`, `.github/repository-surface.md`, `.pre-commit-config.yaml`, removal of `.hadolint.yaml` and `.readthedocs.yaml`, `tests/template_contract/delivery/{test_run_producer_tests,test_windows_ci_contract,test_ci_boundaries,test_checkout_materialization,test_delivery_workflows,test_versioned_release}.py`, `tests/template_contract/workspace/test_docs_build.py`, `tests/template_contract/profiles/test_changed_profile_selection.py`, `docs/05.operations/03.runbooks/0001-producer-release-and-rollback.md`, `docs/00.workspace/03.process/{0001-ci-cd-workflow,0003-git-workflow,0009-versioning}.md`, `docs/00.workspace/04.quality/0005-quality-standards.md`, `tests/{README,application/README}.md`, `scripts/README.md`, `README.md`, `CONTRIBUTING.md`, `docs/03.specs/0064-qa-cicd-github-flow-optimization/01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC = 65`), `docs/03.specs/0065-test-placement-ci-dx-optimization/**`, GitHub server-side `main` branch protection and merge settings, and cleanup of `docs/template-adoption-review`, `release/0.4.9-w1`, and `sync/live-0.4.8-843`.

##### Out of Scope

Excludes modifying locked `producer/` files or `source-lock.json`, touching `release/0.4.10`, or deleting untracked files under `.workspace/**`.

#### Behavior Contract

##### Inputs and Outputs

- `scripts/qa/run-producer-tests.py` exposes `--tier unit|ntfs|sacl|all|bundle`, `--sacl`, `--coverage`, `--xml`, `--threshold`, and `--dry-run`.
- `.pre-commit-config.yaml` runs `producer-unit-tests` (`--tier unit`) at `pre-push` only when Producer paths change, and retires unused `check-readthedocs` and `hadolint-docker` hooks.
- `ci-global.yml` classifies PRs via 3-tier `pr-scope` (`producer_required`, `portability_required`), runs `windows-producer` (without 63s managed toolset install) and `windows-portability` (7 portability + 5 derived delivery contract tests) conditionally in parallel, and aggregates fail-closed in `ci-result`.
- `docs_inventory.py` caches parsed Stage 99 registry by file identity; `windows_validation_env.py` automatically prepends `.workspace-env/node/node_modules/.bin` to `PATH` when present.

##### Failure Behavior

Any missing `pr-scope` output, failed or unexpectedly skipped `windows-producer`/`windows-portability` job, coverage below `COVERAGE_THRESHOLD`, failed pre-push Producer unit test, or broken workflow/metadata/doc contract fails closed with nonzero exit.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `run-producer-tests.py --tier unit` (70 tests), `--tier all --coverage --threshold 75`, and delivery/profile contract tests pass | Worktree repository | Local repository | After edits | V-001 |
| CHK-002 | `delivery.py workflows`, `delivery.py metadata --strict-derived`, `workspace.py script-inventory`, `docs_inventory` cached speedup, `ruff`, `yamllint`, and `ws.sh validate --profile changed` pass | Worktree repository | Local repository | Before PR/merge | V-002 |
| CHK-003 | Hosted PR CI (`pr-scope`, `pre-commit`, `windows-producer`, `windows-portability`, `ci-result`, `lint-pr`, `ci-security`) passes, PR squash-merges into `main`, GitHub server protection/merge settings apply, and approved stale branches are cleaned up | Hosted PR & GitHub API | Hosted GitHub | Before completion | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Unified tiered Producer runner (`--tier unit`, `--tier all --coverage`), `pre-push` unit guard, and delivery/profile contract tests pass | REQ-0001-FR-0002 |
| AC-0002 | Split `windows-producer`/`windows-portability` CI workflow, retired legacy configs, DX caching/PATH fixes, and all synced docs/runbook pass validation | REQ-0001-FR-0003 |
| AC-0003 | Hosted PR CI passes and merges cleanly, GitHub `main` protection/Squash-only/delete-branch-on-merge are active, and stale branches are pruned with R23 audit receipt | REQ-0001-NFR-0001 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `run-producer-tests.py` unit (70 tests) & coverage (`>=75%`) + delivery/profile contract tests exit 0 | Automated unit & contract tests | [Owning Task](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |
| V-002 | AC-0002 | `delivery.py`, `workspace.py script-inventory`, `docs_inventory` timing, `ruff`, `yamllint`, `pre-commit`/`commit-msg` hooks exit 0 | Automated local validators & hooks | [Owning Task](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |
| V-003 | AC-0003 | Hosted PR checks green, squash merge SHA on `main`, `gh api` readback of branch protection & repo settings, and R23 branch deletion receipt | Hosted CI & GitHub API readback | [Owning Task](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0002 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0002`, `REQ-0001-FR-0003`, and `REQ-0001-NFR-0001`.

###### Historical and Navigation

Builds directly on `SPEC-0064` (`704257f`) by refining test placement, Windows CI job granularity, local Windows DX, legacy config hygiene, and GitHub server-side enforcement.

## 적용과 확인

### 적용 방법

Execute WU1–WU3 in [Test placement, Windows CI split, and DX optimization plan](plan.md) on branch `ci/test-placement-ci-dx-optimization` from `main` and record verification evidence in [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md).

### 확인 기준

All local validation checks, local Git hooks, hosted PR CI checks, GitHub API protection readback, and branch cleanup receipts must succeed.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository delivery and governance. |
| implements | [CI/CD Workflow Governance](../../00.workspace/03.process/0001-ci-cd-workflow.md) | Updated 3-tier `pr-scope` and split Windows CI authority. |
| implements | [Git Workflow Governance](../../00.workspace/03.process/0003-git-workflow.md) | Updated `pre-push` unit guard and server enforcement alignment. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
