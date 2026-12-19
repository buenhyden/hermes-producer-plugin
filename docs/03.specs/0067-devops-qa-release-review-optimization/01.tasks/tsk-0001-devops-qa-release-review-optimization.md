---
title: "Execute DevOps, QA deduplication, derived release repair, and PR triage alignment"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0067-TSK-0001"
parent_ids: ["SPEC-0067-PLAN-0001"]
initial_authorization: "SPEC-0067-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute DevOps, QA deduplication, derived release repair, and PR triage alignment

## 문서 개요

### 목적과 독자

This Task records execution, verification evidence, review disposition, and handoff for WU1–WU3 of [SPEC-0067](../spec.md): `ruff-check` deduplication, Bandit `-ll -ii` alignment, `pure`/`fs` Producer test tiers, `pr-scope` path/code-LOC/high-risk fixes, `test_native_push_guard` repair and CI wiring, derived `release.yml`/`versioned-release.py` and `CHANGELOG.md` repair, and Stage 00/repository doc synchronization.

### 책임과 적용 범위

Infra DevOps owns execution and verification of this Task record under explicit 2026-12-19 user approval.

## 내용 계약

### 입력과 전제

Work runs on branch `ci/devops-qa-release-review-optimization` created from `main` (`10f71d1`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1, WU2, and WU3 of [SPEC-0067-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Infra DevOps executes WU1–WU3 under the user's explicit 2026-12-19 approval of Phase 3 implementation, `CHANGELOG.md` baseline reset, and `SPEC-0067` topic branch commit and PR creation.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved Phase 3 plan, `CHANGELOG.md` reset, and `SPEC-0067` branch commit/PR creation | [SPEC-0067-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0067 | draft -> approved | User explicit 2026-12-19 approval of Phase 3 plan, CHANGELOG reset, and SPEC-0067 PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0067-devops-qa-release-review-optimization/01.tasks/tsk-0001-devops-qa-release-review-optimization.md |
| SPEC-0067-PLAN-0001 | draft -> approved | User explicit 2026-12-19 approval of Phase 3 plan, CHANGELOG reset, and SPEC-0067 PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0067-devops-qa-release-review-optimization/01.tasks/tsk-0001-devops-qa-release-review-optimization.md |
| SPEC-0067-TSK-0001 | draft -> ready -> in-progress | User explicit 2026-12-19 approval of Phase 3 plan, CHANGELOG reset, and SPEC-0067 PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0067-devops-qa-release-review-optimization/01.tasks/tsk-0001-devops-qa-release-review-optimization.md |

#### Execution Log

##### Work Performed

1. **WU1 (Hooks, Runner & Release Producer):** Moved `ruff-check` hook to `stages: [manual]` in `.pre-commit-config.yaml` (eliminating double `ruff check` with `final-index-style`) and aligned `bandit` args to `['-c', 'bandit.yaml', '-ll', '-ii']`; cleaned residual `dev` text in `scripts/harness/install-push-guard.sh`; added `--tier pure` (29 pure Python tests) and `--tier fs` (41 fast Win32 FS tests) to `scripts/qa/run-producer-tests.py`; updated `scripts/setup/versioned-release.py` to resolve derived `project_name` archives (`hermes-producer-plugin-<version>.tar.gz`), accept `# Changelog\n` baseline, and run derived governance/licensing verification instead of template-only `template-distribution --strict`; removed retired `windows-validation` from `scripts/validation/workflow_shape.py`.
2. **WU2 (CI Workflows, Review Metadata & Tests):** Fixed `ci-global.yml` `pr-scope` (`AGENTS.md`/`CLAUDE.md`/`DESIGN.md` excluded from `docs_only`, workspace configs mapped to `portability_required`, code-only LOC sizing excluding docs/locks, expanded `high_risk` list), aligned `windows-producer` pip cache key to `.github/workflows/ci-global.yml`, and wired `test_native_push_guard` cross-platform classes into `windows-portability`; added `PyYAML==6.0.1` to `release.yml` `prepare`; added `test_*.py` to `.github/CODEOWNERS` and expanded `security-lock` in `.github/labeler.yml`; suppressed duplicate-member `UserWarning` in `test_verify_review_bundle.py`, repaired `test_native_push_guard.py` for `main`-only, and expanded `test_run_producer_tests.py`, `test_windows_ci_contract.py`, and `test_versioned_release.py`.
3. **WU3 (Docs, CHANGELOG & SPEC-0067):** Reset `CHANGELOG.md` to clean `# Changelog` baseline; synced `0001-ci-cd-workflow.md`, `0003-git-workflow.md`, `0001-approval-boundaries.md`, `0001-environment-readiness.md`, `.agents/governance/formatting-and-linting.md`, `README.md`, `CONTRIBUTING.md`, `tests/README.md`, `.github/repository-surface.md`, `SPEC-0066-TSK-0001` (`10f71d1`), `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC=67`), and recorded `SPEC-0067`.

##### Blockers and Decisions

- `test_native_push_guard.py`'s `RealPushTests`/`InstallerReviewTests` rely on POSIX `chmod(0o644)` and extensionless PATH shims, so `windows-portability` executes its cross-platform `StdinTests`, `StdinAuthorityTests`, and `StdinValidationTests` classes directly.
- `CHANGELOG.md` uses `# Changelog\n` (single trailing newline) so `final-index-style` and `markdownlint-cli2` pass while `versioned-release.py` (`changelog_at`) normalizes it to `# Changelog\n\n` on first release preparation.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | 7 workflows, strict derived metadata, doc contracts, transitions, relations, cross-links, and doc-governance | Managed Python 3.12 | `python scripts/validation/delivery.py workflows` | 0 | PASS | Workflows (7), metadata, contracts, transitions, relations, cross-links, and doc-governance passed | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | Ruff lint/format, yamllint, `--tier pure` (29 tests), and delivery contract suites (37 tests) | Managed Python 3.12, Ruff 0.16.6, yamllint 1.38.0 | `python scripts/qa/run-producer-tests.py --tier pure -v` | 0 | PASS | 29/29 pure tests OK (0 warnings); delivery contract tests OK; 0 ruff/yamllint issues | true | none |
| EVD-0003 | AC-0003 | WU3 | review | Full diff across hooks, runner, workflows, release producer, tests, CHANGELOG, and docs | solo_owner_review=performed | review | 0 | PASS | Solo owner approved Phase 3 plan, CHANGELOG reset, and SPEC-0067 branch commit/PR | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 establish local verification and solo-owner review for WU1–WU3; hosted PR CI runs after push confirm hosted checks prior to merge.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0003 | Workflows, strict derived metadata, and document governance checks passed | Infra DevOps | Infra DevOps | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003 | Ruff, yamllint, pure Producer tests, and delivery contract tests passed | Infra DevOps | Infra DevOps | none |
| AC-0003 | accept | accepted | EVD-0003 | Local branch committed, pushed, and PR opened targeting `main`; awaiting hosted PR CI and merge decision | Infra DevOps | Infra DevOps | none |

##### Remaining Conditions

Hosted PR CI (`CI Result / selected checks`, `lint-pr`, `Local security and secret checks`, `triage`) must pass before human merge into `main`.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | `main`-only §4/§6, Bandit `-ll -ii`, split Windows jobs | `docs/00.workspace/03.process/0003-git-workflow.md` | R16, §4, §6 | pending PR merge | yes | PASS | Governance Architect | Hosted PR CI confirmation |
| PROM-0002 | Derived `versioned-release.py` archive naming & distribution check | `docs/00.workspace/03.process/0001-ci-cd-workflow.md` | §2, §4 | pending PR merge | yes | PASS | Governance Architect | Hosted PR CI confirmation |
| PROM-0003 | Refined `pr-scope` triage/portability & derived `release.yml` inventory | `.github/repository-surface.md` | Workflow Inventory | pending PR merge | yes | PASS | Infra DevOps | Hosted PR CI confirmation |

##### Next Owner

Project Maintainer reviews the opened PR and hosted CI run before squash-merging into `main`.

## 적용과 확인

### 적용 방법

Track local verification, hosted PR CI checks, and merge completion for SPEC-0067 in this Task.

### 확인 기준

All local validators, lint/format checks, tests, hooks, and hosted PR CI checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [DevOps, QA, release, and review optimization plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
