---
title: "QA, CI/CD, and governance documentation optimization plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Infra DevOps"
updated: "2026-12-19"
layer: "specs"
artifact_id: "SPEC-0064-PLAN-0001"
parent_ids: ["SPEC-0064"]
initial_authorization: "SPEC-0064-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# QA, CI/CD, and governance documentation optimization plan

## 문서 개요

### 목적과 독자

This Plan sequences the work units to align CI/CD workflows, local Git hooks, static linting (`ruff check`), single-pass Producer code coverage, security scanning, validation contracts, and Stage 00/repository documentation to `main`-only GitHub Flow for [SPEC-0064](spec.md).

### 책임과 적용 범위

Infra DevOps and Governance Architect coordinate workflow, validator, hook, and documentation updates under this plan.

## 내용 계약

### 입력과 전제

Work runs on branch `ci/qa-cicd-github-flow-optimization` created from `main` (`3a92fd4`), keeping `release/0.4.10` untouched.

### 본문과 규칙

#### Overview

##### Outcome

Zero duplicate jobs across commit/PR/release stages, `main`-only GitHub Flow reflected uniformly across `.github/**`, hooks, validators, and docs, `ruff check` + single-pass Producer coverage (`>= 75%`) + `test_reuse_licensing` + `producer/` security scanning active, and all local and hosted CI checks green.

##### Constraints

Keep all `source-lock.json` locked files under `producer/` untouched, keep third-party Actions SHA-pinned with `# vX.Y.Z` comments, bump `version` and `updated` on every modified governed Markdown document, and group commits cleanly by logical work unit.

###### Risks and Mitigations

High-risk surface (CI trust boundaries, hooks, Stage 00 policies): mitigate by running all delivery, metadata, runtime, contract, lint, security, and coverage checks locally and verifying hosted PR CI before merge; owner review (`solo_owner_review=performed`) recorded in the owning Task.

###### Escalation

Stop and escalate to the user if any hosted CI check fails or if server-side GitHub settings block PR merge.

#### Dependencies

##### Prerequisites

User explicit approval (`2026-12-19`) for `main`-only GitHub Flow, deleting `release-template-pr.yml`, enabling `ruff check` and product coverage, updating Stage 00 docs/validators, and installing local Git hooks.

##### Shared Resources

`.github/**`, `.pre-commit-config.yaml`, `.ruff.toml`, `.yamllint`, `scripts/harness/**`, `scripts/qa/validate-security.sh`, `scripts/validation/**`, `tests/template_contract/delivery/**`, `docs/00.workspace/**`, `.agents/governance/formatting-and-linting.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `scripts/README.md`, `tests/README.md`, `docs/99.templates/registry.json`, `docs/03.specs/README.md`, and `docs/03.specs/0064-qa-cicd-github-flow-optimization/**`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Align `.github/**` workflows/metadata to `main`-only GitHub Flow, delete `release-template-pr.yml`, add `pr-scope`, caching, `test_reuse_licensing`, single-pass Producer coverage, and Python CodeQL | none | Infra DevOps | `.github/**` | AC-0001; AC-0003 | V-001; V-003 |
| WU2 | Enable `ruff check`, fix Windows Git hook Python resolution, eliminate commit/PR duplication, expand `validate-security.sh` to `producer/` & root modules, and synchronize validators & delivery contract tests | WU1 | Infra DevOps | `.pre-commit-config.yaml`, `.ruff.toml`, `.yamllint`, `scripts/harness/**`, `scripts/qa/validate-security.sh`, `scripts/validation/**`, `tests/template_contract/delivery/**` | AC-0001; AC-0002 | V-001; V-002 |
| WU3 | Synchronize Stage 00 governance policies, `.agents/governance/formatting-and-linting.md`, repository READMEs/guides, `registry.json` (`SPEC=64`), and `SPEC-0064` package | WU2 | Governance Architect | `docs/00.workspace/**`, `.agents/governance/formatting-and-linting.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `scripts/README.md`, `tests/README.md`, `docs/99.templates/registry.json`, `docs/03.specs/**` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |
| WU2 | [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |
| WU3 | [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |

##### Dependency Edges

WU1–WU3 land as logical commits on `ci/qa-cicd-github-flow-optimization` and integrate into `main` via a single reviewed squash-merge PR after hosted CI passes.

###### Change and Rollback

Revert the merged PR commit on `main` via a new PR if rollback is ever required; local Git hooks can be reinstalled or refreshed via `bash scripts/harness/install-push-guard.sh`.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Delivery, metadata, inventory, runtime, doc-governance, relations, and cross-links pass | Worktree repository | Local repository | After WU1–WU3 | V-001 |
| CHK-002 | `ruff check`, `ruff format --check`, `yamllint`, `validate-security.sh`, and delivery unit tests pass | Worktree repository | Local repository | After WU2–WU3 | V-002 |
| CHK-003 | Producer tests + Cobertura XML pass `check-coverage.sh` (`>= 75%`), `ws.sh setup` hooks OK, and `doc-readiness` passes | Worktree repository | Local repository | Before PR/merge | V-003 |

##### Selected Checks

Run `delivery.py workflows`, `delivery.py metadata --strict-derived`, `workspace.py script-inventory`, `runtime.py contracts`, `runtime.py doc-governance`, `docs_relations.py`, `documents.py cross-links`, `readiness.py doc-readiness`, `ruff check .`, `ruff format --check .`, `yamllint .`, `validate-security.sh`, delivery contract tests, Producer unittest + Cobertura XML + `check-coverage.sh`, and `ws.sh setup`.

##### Evidence Plan

Record all actual executed commands, outputs, exit codes, and review disposition in [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Git Workflow Governance](../../00.workspace/03.process/0003-git-workflow.md) | `main`-only GitHub Flow, PR checks, and push guard aligned | V-001 | [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |
| PROM-0002 | AC-0002 | Governance Architect | [CI/CD Workflow Governance](../../00.workspace/03.process/0001-ci-cd-workflow.md) | Parallel `pr-scope`/`pre-commit`/conditional `windows-validation`, Python CodeQL, and `producer/` security scanning aligned | V-002 | [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |
| PROM-0003 | AC-0003 | Governance Architect | [Agent Quality and Safety Standards](../../00.workspace/04.quality/0005-quality-standards.md) | Single-pass Producer line coverage (`>= 75%`) and `ruff check` recorded | V-003 | [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) |

###### Durable Meaning

`hermes-producer-plugin` operates on `main`-only GitHub Flow with deduplicated stage checks, active Python static lint (`ruff check`), single-pass Producer code coverage (`>= 75%`), `test_reuse_licensing`, and product-wide security scanning.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Align QA, CI/CD, and governance documentation to main-only GitHub Flow](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1–WU3 in [SPEC-0064-TSK-0001](01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task before PR merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Align QA, CI/CD, and governance documentation to main-only GitHub Flow](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
