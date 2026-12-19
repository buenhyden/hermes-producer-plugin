---
title: "Test placement, Windows CI split, and DX optimization plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0065-PLAN-0001"
parent_ids: ["SPEC-0065"]
initial_authorization: "SPEC-0065-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Test placement, Windows CI split, and DX optimization plan

## 문서 개요

### 목적과 독자

This Plan sequences the work units delivering [SPEC-0065](spec.md): unified tiered Producer test runner, Windows DX optimizations, derived-mode contract test alignment, 3-tier `pr-scope` + parallel `windows-producer`/`windows-portability` CI split, legacy root config cleanup, documentation/runbook sync, GitHub server-side branch protection, and approved stale branch cleanup.

### 책임과 적용 범위

Infra DevOps, QA Inspector, Ops Manager, and Governance Architect coordinate implementation and verification under this Plan.

## 내용 계약

### 입력과 전제

Work runs on branch `ci/test-placement-ci-dx-optimization` created from `main` (`5736c1a`), keeping `release/0.4.10` and untracked `.workspace/**` files untouched.

### 본문과 규칙

#### Overview

##### Outcome

Fast 1-second local/pre-push Producer unit tier, ~85% faster Producer-only Windows PR CI via 2-job split, ~7x faster local README index validation, automatic Windows Prettier resolution, zero unused legacy `.hadolint.yaml`/`.readthedocs.yaml`, aligned docs/runbook (`20` members), active GitHub server `main` protection + Squash-only + auto-delete-branch, and pruned legacy branches.

##### Constraints

Keep locked `producer/` files and `source-lock.json` unchanged, keep Actions SHA-pinned, run real local `pre-commit`/`commit-msg`/`pre-push` hooks on every commit/push, never use `gh pr merge --admin`, and record R23 branch deletion audit details.

###### Risks and Mitigations

High-risk surface (CI trust boundaries, pre-push hook, GitHub server branch protection): verify locally with delivery/profile/unit tests and hosted PR CI before squash-merge; apply server-side `main` protection after PR merge and read back settings via `gh api`.

###### Escalation

Stop and escalate to the user if hosted CI fails or if GitHub API rejects branch protection due to plan/permission limits.

#### Dependencies

##### Prerequisites

User explicit 2026-12-19 approval of Phase 2 plan, conditional `pre-push` unit test hook, `gh api` GitHub server settings, stale branch cleanup, and unused legacy root config removal.

##### Shared Resources

`scripts/qa/run-producer-tests.py`, `scripts/validation/**`, `scripts/setup/windows_validation_env.py`, `.github/workflows/ci-global.yml`, `.pre-commit-config.yaml`, `tests/template_contract/**`, `docs/00.workspace/**`, `docs/05.operations/03.runbooks/0001-producer-release-and-rollback.md`, `README.md`, `CONTRIBUTING.md`, `scripts/README.md`, `tests/**`, `docs/99.templates/registry.json`, and `docs/03.specs/**`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `scripts/qa/run-producer-tests.py`, cache registry in `docs_inventory.py`, auto-add Windows Prettier PATH in `windows_validation_env.py`, fix `validation_impact.py` mapped-policy matching, and add derived-mode guards/tests | none | QA Inspector | `scripts/qa/run-producer-tests.py`, `scripts/validation/{docs_inventory,validation_impact}.py`, `scripts/setup/windows_validation_env.py`, `tests/template_contract/**` | AC-0001 | V-001 |
| WU2 | Split `ci-global.yml` into 3-tier `pr-scope` + parallel `windows-producer`/`windows-portability`, add `pre-push` unit hook, retire `.hadolint.yaml` & `.readthedocs.yaml`, and update workflow validators/tests | WU1 | Infra DevOps | `.github/workflows/ci-global.yml`, `.pre-commit-config.yaml`, `.hadolint.yaml`, `.readthedocs.yaml`, `scripts/validation/{workflow_phase,workflow_shape}.py`, `tests/template_contract/delivery/{test_windows_ci_contract,test_ci_boundaries}.py` | AC-0002 | V-002 |
| WU3 | Sync `RUN-0001` (19→20), Stage 00 docs, READMEs, `SPEC-0064-TSK-0001`, `registry.json` (`SPEC=65`), and `SPEC-0065`; verify hosted CI, merge PR, apply GitHub server settings via `gh api`, and clean up approved stale branches | WU2 | Governance Architect | `docs/05.operations/**`, `docs/00.workspace/**`, `docs/03.specs/**`, `docs/99.templates/registry.json`, `README.md`, `CONTRIBUTING.md`, `scripts/README.md`, `tests/**`, `.github/repository-surface.md` | AC-0002; AC-0003 | V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |
| WU2 | [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |
| WU3 | [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |

##### Dependency Edges

WU1–WU3 land as logical commits on `ci/test-placement-ci-dx-optimization`, integrate via squash-merge PR after hosted CI passes, then GitHub server settings and stale branch cleanup execute on synced `main`.

###### Change and Rollback

Revert the merged PR commit on `main` via a new PR if needed; GitHub branch protection and merge settings can be adjusted via `gh api`; deleted branches can be restored via their recorded R23 commit SHAs.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `run-producer-tests.py` tiers + coverage + delivery/profile contract tests pass | Worktree repository | Local repository | After WU1–WU2 | V-001 |
| CHK-002 | Workflow, metadata, script-inventory, lint, format, yamllint, and commit/push hooks pass | Worktree repository | Local repository | Before PR/merge | V-002 |
| CHK-003 | Hosted PR CI passes, squash merge succeeds, `gh api` protection/settings readback confirms active state, and branch cleanup completes | Hosted PR & GitHub API | Hosted GitHub | Before completion | V-003 |

##### Selected Checks

Run `run-producer-tests.py --tier unit`, `run-producer-tests.py --tier all --coverage --threshold 75`, `delivery.py workflows`, `delivery.py metadata --strict-derived`, `workspace.py script-inventory`, `documents.py contracts`, `documents.py cross-links`, `docs_relations.py`, `ruff check .`, `ruff format --check .`, `yamllint .`, delivery/profile unit tests, local `pre-commit`/`commit-msg`/`pre-push` hooks, hosted PR CI, and `gh api` readback.

##### Evidence Plan

Record all executed commands, observed results, and review disposition in [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Agent Quality and Safety Standards](../../00.workspace/04.quality/0005-quality-standards.md) | Tiered Producer runner and `windows-producer` coverage recorded | V-001 | [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |
| PROM-0002 | AC-0002 | Governance Architect | [CI/CD Workflow Governance](../../00.workspace/03.process/0001-ci-cd-workflow.md) | 3-tier `pr-scope`, parallel `windows-producer`/`windows-portability`, and retired `.readthedocs.yaml` recorded | V-002 | [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |
| PROM-0003 | AC-0003 | Ops Manager | [Research Producer release and rollback](../../05.operations/03.runbooks/0001-producer-release-and-rollback.md) | Runbook member counts corrected from 19 to 20 | V-003 | [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) |

###### Durable Meaning

`hermes-producer-plugin` separates fast local/pre-push Producer unit checks from PR `windows-producer` and `windows-portability` jobs, removes unused legacy configs, keeps local Windows DX fast and self-contained, and aligns GitHub server controls with `main`-only GitHub Flow.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Optimize test placement, Windows CI split, local DX, and legacy config hygiene](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1–WU3 in [SPEC-0065-TSK-0001](01.tasks/tsk-0001-test-placement-ci-dx-optimization.md) and verify with the selected checks above.

### 확인 기준

Every local check, hosted PR CI check, and GitHub API readback must pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Optimize test placement, Windows CI split, local DX, and legacy config hygiene](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
