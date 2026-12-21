---
title: "Align QA, CI/CD, and governance documentation to main-only GitHub Flow"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0064"
initial_authorization: "SPEC-0064-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Align QA, CI/CD, and governance documentation to main-only GitHub Flow

## 문서 개요

### 목적과 독자

This Spec defines the end-to-end QA, CI/CD, Git hook, security, and governance-documentation optimization for `hermes-producer-plugin`: aligning workflows, Dependabot, security policy, hooks, and Stage 00/README documentation to `main`-only GitHub Flow, removing the obsolete template-only `release-template-pr.yml` workflow, eliminating duplicate jobs across pre-commit and CI stages, activating `ruff check`, single-pass Producer code coverage (`>= 75%`), `test_reuse_licensing`, Python CodeQL, and `producer/` Bandit/secret scanning.

### 책임과 적용 범위

Infra DevOps owns workflow, metadata, hook, and delivery-contract alignment; Governance Architect owns the synchronized Stage 00 policy updates under user approval (`2026-12-19`).

## 내용 계약

### 입력과 전제

Follows `SPEC-0063` (`c657b2f`) and `main` (`3a92fd4`). Preserves all `source-lock.json` pinned Producer source hashes without modifying locked files under `producer/`, keeps read-only validation boundaries intact, and keeps GitHub Actions pinned to immutable 40-character SHAs.

### 본문과 규칙

#### Overview

##### Goal

Deliver a fast, zero-duplication, stage-separated QA and CI/CD pipeline tailored to `hermes-producer-plugin`'s `main`-only GitHub Flow, with all Stage 00 governance policies, repository guides, validators, and contract tests synchronized to the actual implementation.

###### Owning Requirements

Apply the product delivery, security, and documentation governance requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, Infra DevOps, QA Inspector, Governance Architect, AI agents, and all delivery/document/runtime validation scripts.

#### Scope

##### In Scope

Scope: `.github/workflows/{ci-global,ci-security,pr-lint,labeler,release}.yml`, deletion of `.github/workflows/release-template-pr.yml`, `.github/{dependabot,labeler}.yml`, `.github/{SECURITY,repository-surface}.md`, `.github/checks/install-stack-toolchain.sh`, `.pre-commit-config.yaml`, `.ruff.toml`, `.yamllint`, `scripts/harness/{git-hooks/pre-push,protected-branch-push.py}`, `scripts/qa/validate-security.sh`, `scripts/validation/{profiles,final_index_style,validation_impact,workflow_shape,workflow_phase,workflow_roles,repo_metadata,workspace_constants}.py`, `tests/template_contract/delivery/{test_windows_ci_contract,test_protected_branch_push}.py`, Stage 00 & repository docs (`docs/00.workspace/**`, `.agents/governance/formatting-and-linting.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `scripts/README.md`, `tests/README.md`), `docs/99.templates/registry.json` (`SPEC = 64`), `docs/03.specs/README.md`, and `docs/03.specs/0064-qa-cicd-github-flow-optimization/**`.

##### Out of Scope

Excludes modifying locked files under `producer/` or `source-lock.json`, modifying `release/0.4.10`, deleting untracked user files under `.workspace/**`, or asserting unverified GitHub server-side branch-protection state.

#### Behavior Contract

##### Inputs and Outputs

- Every PR workflow targets `branches: [main]` only; `.github/dependabot.yml` targets `main`; `.github/workflows/release-template-pr.yml` is deleted.
- `ci-global.yml` runs `pr-scope` first, then `pre-commit` (`timeout-minutes: 25`, pip cache, narrowed Producer-only leaves, `ruff check` + format) and conditional `windows-validation` (skipped as `N/A` on ordinary docs-only PRs; single-pass Producer unit/SACL/`test_reuse_licensing` tests with Cobertura XML coverage `>= 75%` + native Producer regression) in parallel, aggregated fail-closed by `ci-result`.
- `ci-security.yml` runs PR Gitleaks, scheduled/manual `validate-security.sh` (covering `scripts/`, `producer/`, and 7 root Producer `.py` modules), and CodeQL for `actions, python`.
- `.pre-commit-config.yaml` activates `ruff-check`, avoids Windows Store `python3` stubs, and eliminates duplicate markdown/yaml/shell lint between pre-commit hooks and `--stage commit`.

##### Failure Behavior

Any missing `pr-scope` output, failed or unexpectedly skipped `windows-validation`, Producer coverage below `COVERAGE_THRESHOLD`, `ruff check` or format drift, broken workflow/metadata contract, or direct push to `main` fails closed with nonzero exit.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `delivery.py workflows`, `delivery.py metadata --strict-derived`, `workspace.py script-inventory`, `runtime.py contracts`, `runtime.py doc-governance`, `docs_relations.py`, and `documents.py cross-links` pass | Worktree repository | Local repository | After edits | V-001 |
| CHK-002 | `ruff check .`, `ruff format --check .`, `yamllint .`, `validate-security.sh`, and delivery contract tests pass | Worktree repository | Local repository | After edits | V-002 |
| CHK-003 | Root Producer tests (`test_reuse_licensing` included) generate Cobertura XML passing `check-coverage.sh` (`>= 75%`), and `doc-readiness` + `ws.sh setup` confirm hooks linked and docs compliant | Worktree repository | Local repository | Before PR/merge | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Delivery, metadata, inventory, runtime, router, relation, and cross-link validators exit 0 with 7 active `main`-only workflows | REQ-0001-FR-0003 |
| AC-0002 | `ruff check .`, `ruff format --check .`, `yamllint .`, `validate-security.sh`, commit deduplication, and delivery contract tests exit 0 | REQ-0001-NFR-0001 |
| AC-0003 | Single-pass Producer tests + Cobertura XML pass `check-coverage.sh` (`>= 75%`), local Git hooks report `[OK]`, and `doc-readiness` passes | REQ-0001-FR-0002 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `delivery.py`, `workspace.py`, `runtime.py`, `docs_relations.py`, `documents.py cross-links` exit 0 | Automated CLI checks | [Owning Task](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |
| V-002 | AC-0002 | `ruff`, `yamllint`, `validate-security.sh`, delivery unit tests (9/9) exit 0 | Automated lint & unit tests | [Owning Task](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |
| V-003 | AC-0003 | 85 Producer tests + `check-coverage.sh` (78.96% >= 75%), `ws.sh setup` hooks OK, `doc-readiness` exit 0 | Automated coverage & readiness checks | [Owning Task](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0002 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0002`, `REQ-0001-FR-0003`, and `REQ-0001-NFR-0001`.

###### Historical and Navigation

This package replaces inherited template `dev`/skeleton workflows with `main`-only GitHub Flow and unified QA/CI/CD stage ownership.

## 적용과 확인

### 적용 방법

Execute WU1–WU3 in [QA and CI/CD optimization plan](plan.md) on branch `ci/qa-cicd-github-flow-optimization` from `main` and record verification evidence in [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md).

### 확인 기준

All delivery, metadata, lint, format, security, coverage, hook, and document-readiness checks must exit 0 locally and on hosted PR CI before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository delivery and governance. |
| implements | [CI/CD Workflow Governance](../../00.workspace/03.process/0001-ci-cd-workflow.md) | Updated CI/CD workflow authority. |
| implements | [Git Workflow Governance](../../00.workspace/03.process/0003-git-workflow.md) | Updated `main`-only GitHub Flow authority. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
