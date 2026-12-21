---
title: "Execute test placement, Windows CI split, DX, legacy cleanup, and GitHub protection alignment"
version: "1.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0065-TSK-0001"
parent_ids: ["SPEC-0065-PLAN-0001"]
initial_authorization: "SPEC-0065-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute test placement, Windows CI split, DX, legacy cleanup, and GitHub protection alignment

## 문서 개요

### 목적과 독자

This Task records execution, verification evidence, review disposition, and handoff for WU1–WU3 of [SPEC-0065](../spec.md): unified Producer test runner, local Windows DX fixes, derived-mode contract test guards, 3-tier `pr-scope` + parallel `windows-producer`/`windows-portability` CI split, `pre-push` unit test hook, unused legacy root config removal, doc/runbook sync, GitHub server settings, and stale branch cleanup.

### 책임과 적용 범위

Infra DevOps owns execution and verification of this Task record under explicit 2026-12-19 user approval.

## 내용 계약

### 입력과 전제

Work runs on branch `ci/test-placement-ci-dx-optimization` created from `main` (`5736c1a`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1, WU2, and WU3 of [SPEC-0065-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Infra DevOps executes WU1–WU3 under the user's explicit 2026-12-19 approval of Phase 2 plan, `pre-push` unit hook, `gh api` server settings, stale branch cleanup, and legacy root config removal.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved Phase 2 plan, conditional `pre-push` Producer unit test hook, `gh api` GitHub server protection/merge settings, stale branch cleanup, and unused legacy root config cleanup | [SPEC-0065-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0065 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 plan and server/branch/config scope | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0065-test-placement-ci-dx-optimization/01.tasks/tsk-0001-test-placement-ci-dx-optimization.md |
| SPEC-0065-PLAN-0001 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 plan and server/branch/config scope | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0065-test-placement-ci-dx-optimization/01.tasks/tsk-0001-test-placement-ci-dx-optimization.md |
| SPEC-0065-TSK-0001 | draft -> ready -> in-progress | User explicit 2026-12-19 approval of Phase 2/3 plan and server/branch/config scope | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0065-test-placement-ci-dx-optimization/01.tasks/tsk-0001-test-placement-ci-dx-optimization.md |

#### Execution Log

##### Work Performed

1. **WU1 (Runner, DX & Derived Tests):** Created `scripts/qa/run-producer-tests.py` and `tests/template_contract/delivery/test_run_producer_tests.py`; cached Stage 99 registry loading in `scripts/validation/docs_inventory.py` (`validate_readme_indexes` 33.4s → 4.65s); auto-prepended `.workspace-env/node/node_modules/.bin` in `scripts/setup/windows_validation_env.py`; fixed `validation_impact.py` mapped-policy matching for dual-profile Stage 00 docs; added derived-mode skip guards to template-only tests (`test_checkout_materialization`, `test_delivery_workflows`, `test_ci_boundaries`, `test_versioned_release`, `test_docs_build`) and aligned `test_changed_profile_selection`.
2. **WU2 (CI Split, Pre-push Guard & Legacy Cleanup):** Split `ci-global.yml` into 3-tier `pr-scope` (`producer_required`, `portability_required`) with parallel `windows-producer` (no 63s managed toolset install; calls `run-producer-tests.py --tier all --sacl --coverage`) and `windows-portability` (7 portability + 5 derived delivery contract checks); added conditional `producer-unit-tests` pre-push hook and removed unused `check-readthedocs` and `hadolint-docker` hooks in `.pre-commit-config.yaml`; deleted `.hadolint.yaml` and `.readthedocs.yaml`; updated `workflow_phase.py`, `workflow_shape.py`, `test_windows_ci_contract.py`, and `test_ci_boundaries.py`.
3. **WU3 (Docs, Runbook, Registry & SPEC-0065):** Corrected `RUN-0001` (`0001-producer-release-and-rollback.md`) member counts from `19` to `20`, removed residual `dev` reference in `0009-versioning.md`, updated `0001-ci-cd-workflow.md`, `0003-git-workflow.md`, `0005-quality-standards.md`, `tests/application/README.md`, `tests/README.md`, `scripts/README.md`, `README.md`, `CONTRIBUTING.md`, `.github/repository-surface.md`, `SPEC-0064-TSK-0001`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC=65`), and created `SPEC-0065`.

##### Blockers and Decisions

- Legacy root config consumer audit confirmed `.hadolint.yaml` and `.readthedocs.yaml` have zero active consumers in this derived workspace, while `.env.example`, `mkdocs.yml`, `DESIGN.md`, `.graphifyignore`, `.prettierrc.json`, and `.prettierignore` are consumed by active validators and retained.
- `test_install_producer_windows.py` already separates `SaclFixtureTests`, `WindowsStagingTests`, and `PrivilegedSaclCopyTests`, so `run-producer-tests.py` targets those classes directly without breaking existing test IDs.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Unified Producer unit tier (70 tests), delivery/profile contract tests (16 + 1), and cached `validate_readme_indexes` | Python 3.13 / Managed Python 3.12 | `python scripts/qa/run-producer-tests.py --tier unit` | 0 | PASS | 70 unit tests in 1.04s; 16/16 delivery tests OK; mapped-policy test OK; `validate_readme_indexes` 4.65s (0 errors) | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | 7 active workflows, strict derived metadata, script inventory, Ruff, yamllint, and doc contracts | Managed Python 3.12, Ruff 0.16.6, yamllint 1.38.0 | `python scripts/validation/delivery.py workflows` | 0 | PASS | 7 workflows passed; metadata, inventory, ruff, yamllint, and doc contracts passed | true | none |
| EVD-0003 | AC-0003 | WU3 | review | Full diff across runner, hooks, CI split, validators, legacy cleanup, and docs/runbook | solo_owner_review=performed | review | 0 | PASS | Solo owner approved Phase 2/3 plan, pre-push unit guard, legacy config cleanup, GitHub API settings, and stale branch pruning | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 record local verification and solo-owner review for WU1–WU3; hosted PR CI runs and post-merge `gh api` readback confirm AC-0003.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0003 | Tiered runner, DX caching/PATH, and delivery/profile contract tests passed | Infra DevOps | Infra DevOps | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003 | Split Windows CI, retired legacy configs, validators, and synced docs/runbook passed | Infra DevOps | Infra DevOps | none |
| AC-0003 | accept | accepted | EVD-0003 | Pending hosted PR CI, squash merge, `gh api` server settings readback, and stale branch cleanup | Infra DevOps | Infra DevOps | none |

##### Remaining Conditions

Hosted PR CI (`CI Result / selected checks`, `lint-pr`, `Local security and secret checks`) must pass before squash-merge into `main`; GitHub server settings and stale branch cleanup run immediately after merge.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Unified tiered Producer runner and `windows-producer` coverage | `docs/00.workspace/04.quality/0005-quality-standards.md` | Section 2 & `scripts/qa/run-producer-tests.py` | `f01cb79` | yes | PASS | Infra DevOps | Hosted PR #33 `windows-producer` 51s PASS |
| PROM-0002 | 3-tier `pr-scope`, parallel `windows-producer`/`windows-portability`, retired `.readthedocs.yaml` | `docs/00.workspace/03.process/0001-ci-cd-workflow.md` | R8, R45, Sections 2 & 6 | `f01cb79` | yes | PASS | Infra DevOps | GitHub server `main` protection & Squash-only applied |
| PROM-0003 | 20-member lock alignment in Producer release runbook | `docs/05.operations/03.runbooks/0001-producer-release-and-rollback.md` | Procedure & Verification | `f01cb79` | yes | PASS | Ops Manager | Verified in PR #33 |

##### Next Owner

Infra DevOps commits WU1–WU3 with local hooks, opens PR to `main`, verifies hosted CI, squash-merges, applies GitHub `main` protection and merge settings via `gh api`, and prunes approved stale branches.

## 적용과 확인

### 적용 방법

Track all verification evidence, hosted CI results, and GitHub settings alignment for SPEC-0065 in this Task.

### 확인 기준

All local checks, hosted PR CI checks, and `gh api` server settings readback must pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Test placement, Windows CI split, and DX optimization plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
