---
title: "Stage 00 A02B migration plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0063-PLAN-0001"
parent_ids: ["SPEC-0063"]
initial_authorization: "SPEC-0063-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Stage 00 A02B migration plan

## 문서 개요

### 목적과 독자

This Plan sequences renaming all 19 `docs/00.workspace/` documents to numbered filenames (`0001-<slug>.md`), adding canonical A02B `artifact_id` values, retiring `unprefixed_documents`, updating `policy_paths.py`, `registry.json`, and all active references for [SPEC-0063](spec.md).

### 책임과 적용 범위

Governance Architect owns the migration, validator alignment, and verification under this plan.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/stage00-a02b-prefix` on branch `feat/stage00-a02b-prefix-migration` from `main` (`b853579`).

### 본문과 규칙

#### Overview

##### Outcome

Zero unprefixed Stage 00 documents remain, every Stage 00 document has a numbered filename without prefix (`0001-<slug>.md`) and a folder-matching `artifact_id`, and all local and hosted CI checks pass.

##### Constraints

Keep historical Stage 03 links valid through `scripts/lib/policy_paths.py`, bump `version` on every modified governed Markdown document, keep `task.template.md` at shared version `0.1.0`, and keep distinct-`type` profile resolution safe without weakening duplicate-profile ambiguity checks.

###### Risks and Mitigations

Run `test_architecture_archive_contract.py`, `test_policy_relocation.py`, `documents.py contracts`, `documents.py cross-links`, and `lifecycle_events.range_findings` before pushing.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

PR #25 (`SPEC-0062`, `b853579`) merged into `main`.

##### Shared Resources

`docs/00.workspace/**`, `docs/99.templates/registry.json`, `docs/99.templates/01.contracts/{architecture-archive-contract,governance-ownership}.json`, `scripts/lib/{policy_paths,registry_role_graphs,registry_validation,document_validation,architecture_archive}.py`, active repository routers/docs/tests, `docs/03.specs/README.md`, and `docs/03.specs/0063-stage00-a02b-prefix-migration/**`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Rename 19 Stage 00 files via `git mv`, add A02B `artifact_id`, retire `unprefixed_documents`, update `policy_paths.py`, `registry.json`, validators, and active references, and author `SPEC-0063` | none | Governance Architect | `docs/00.workspace/**`, `docs/99.templates/**`, `scripts/**`, `tests/**`, `.agents/**`, `.claude/**`, `.codex/**`, `.github/**`, `.workspace/**`, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`, `docs/{01.requirements,02.architecture,03.specs,05.operations,90.references,98.archive}/**` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0063-TSK-0001](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md) |

##### Dependency Edges

All renames, contract updates, reference updates, and `SPEC-0063` land in one atomic commit so `git` tracks renames cleanly and no intermediate commit has broken links.

###### Change and Rollback

Revert the single PR commit cleanly if rollback is ever required.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | A02B contract + 4 counterexamples and policy relocation tests pass | Worktree repository | Local repository | After edits | V-001 |
| CHK-002 | Registry, cross-links, ownership, doc-governance, harness-contract, and workspace path checks pass | Worktree repository | Local repository | After edits | V-002 |
| CHK-003 | Formatting, `doc-readiness`, and `lifecycle_events.range_findings` pass | Changed files and commit range | Local repository | After commit | V-003 |

##### Selected Checks

Run `test_architecture_archive_contract.py`, `test_policy_relocation.py`, `test_diagnostic_emission_registry.py`, `test_diagnostic_emission_resolution.py`, `documents.py contracts --mode registry`, `documents.py cross-links`, `docs_ownership.py`, `runtime.py doc-governance`, `runtime.py harness-contract`, `workspace.py paths`, `workspace.py path-portability`, `ruff format --check`, `prettier --check`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0063-TSK-0001](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Documentation Protocol](../../00.workspace/03.process/0002-documentation-protocol.md) | All 19 Stage 00 docs renamed to `0001-<slug>.md` with A02B `artifact_id` and `unprefixed_documents: []` | V-001 | [SPEC-0063-TSK-0001](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md) |

###### Durable Meaning

Stage 00 documents uniformly follow 4-digit numbered filenames without prefix (`0001-<slug>.md`) and folder-scoped A02B `artifact_id` prefixes (`WS-*-XXXX`).

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Migrate all Stage 00 workspace documents to A02B artifact_id prefixes and numbered filenames](spec.md) | Bind the plan to its approved Spec. |

## 적용과 확인

### 적용 방법

Execute WU1 in [SPEC-0063-TSK-0001](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md) and verify with the selected checks above.

### 확인 기준

Every check in Verification Plan must exit 0 and be recorded in the owning Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Migrate all Stage 00 workspace documents to A02B artifact_id prefixes and numbered filenames](spec.md) | Direct parent Spec. |

### 외부 근거

- A02B Architecture and Archive Contract (`docs/99.templates/01.contracts/architecture-archive-contract.json`)
