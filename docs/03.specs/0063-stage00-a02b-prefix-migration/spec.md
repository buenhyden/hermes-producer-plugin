---
title: "Migrate all Stage 00 workspace documents to A02B artifact_id prefixes and numbered filenames"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0063"
initial_authorization: "SPEC-0063-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Migrate all Stage 00 workspace documents to A02B artifact_id prefixes and numbered filenames

## 문서 개요

### 목적과 독자

This Spec defines the complete A02B migration of all 19 existing Stage 00 (`docs/00.workspace/`) documents in `hermes-producer-plugin`: renaming every document to a 4-digit numbered filename without prefix (`0001-<slug>.md`), declaring each folder's canonical A02B `artifact_id` (`WS-PRJ-`, `WS-AD-`, `WS-PRC-`, `WS-QUA-`, `WS-ENV-`, `WS-MNT-`), retiring `migration_exceptions.unprefixed_documents` in `architecture-archive-contract.json`, and updating all active repository references while preserving historical Stage 03 links via `scripts/lib/policy_paths.py`.

### 책임과 적용 범위

Governance Architect owns the Stage 00 migration, contract updates, policy relocation map, and validation updates.

## 내용 계약

### 입력과 전제

Follows `SPEC-0062` (`b853579`). Preserves all existing document section anchors, keeps historical closed Stage 03 Spec links intact through `scripts/lib/policy_paths.py`, and keeps deterministic A02B counterexample enforcement active.

### 본문과 규칙

#### Overview

##### Goal

Bring all 19 live `docs/00.workspace/` documents under full A02B `artifact_id` prefix compliance (`migration_exceptions.unprefixed_documents: []`) and consistent 4-digit numbered filenames (`0001-<slug>.md`, without prefix), with zero broken cross-links or stale current references.

###### Owning Requirements

Apply the documentation and governance standards in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, Governance Architect, AI agents, and all Stage 00 / Stage 99 / A02B / policy-relocation validators.

#### Scope

##### In Scope

Scope: 19 renamed `docs/00.workspace/` documents with canonical `artifact_id` frontmatter, `docs/99.templates/01.contracts/architecture-archive-contract.json` (`unprefixed_documents: []`), `docs/99.templates/01.contracts/governance-ownership.json`, `docs/99.templates/registry.json` (`SPEC = 63`, `optional_keys` `artifact_id`, updated targets and contract digests), `scripts/lib/policy_paths.py`, `scripts/lib/registry_role_graphs.py`, `scripts/lib/registry_validation.py`, `scripts/lib/document_validation.py`, `scripts/lib/architecture_archive.py`, updated non-historical path references across the repository, `docs/03.specs/README.md`, and `docs/03.specs/0063-stage00-a02b-prefix-migration/**`.

##### Out of Scope

Excludes rewriting historical closed Stage 03 Spec packages (`docs/03.specs/0001` through `0062`) or altering `CHANGELOG.md` / `docs/98.archive/` historical records.

#### Behavior Contract

##### Inputs and Outputs

All 19 Stage 00 files reside at numbered paths (`0001-<slug>.md` etc.) with valid folder-scoped `artifact_id` values (`WS-PRJ-0001`..`0002`, `WS-AD-0001`, `WS-PRC-0001`..`0009`, `WS-QUA-0001`..`0005`, `WS-ENV-0001`, `WS-MNT-0001`). `architecture-archive-contract.json` carries `unprefixed_documents: []`, and `policy_paths.RELOCATED` resolves every former unprefixed Stage 00 path to its current numbered path.

##### Failure Behavior

Any unprefixed Stage 00 document, prefix/folder mismatch, missing A02B section, stale current reference to a former path, or broken cross-link fails `architecture-archive`, `test_policy_relocation`, `contracts`, or `cross-links` with nonzero exit.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | `test_architecture_archive_contract.py` (live + 4 counterexamples) and `test_policy_relocation.py` pass | Worktree repository | Local repository | After edits | V-001 |
| CHK-002 | `documents.py contracts --mode registry`, `documents.py cross-links`, `docs_ownership.py`, `runtime.py doc-governance`, `runtime.py harness-contract`, and `workspace.py paths`/`path-portability` pass | Worktree repository | Local repository | After edits | V-002 |
| CHK-003 | `ruff format`, Prettier, `readiness.py doc-readiness`, and `lifecycle_events.range_findings` pass | Changed files and commit range | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `test_architecture_archive_contract.py` and `test_policy_relocation.py` exit 0 with `unprefixed_documents: []` | REQ-0001-FR-0003 |
| AC-0002 | Registry, cross-links, governance ownership, root-router, harness, and workspace path validators exit 0 | REQ-0001-FR-0003 |
| AC-0003 | Formatting, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_architecture_archive_contract.py` (5/5) and `test_policy_relocation.py` (11/11) exit 0 | Unit tests | [Owning Task](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md) |
| V-002 | AC-0002 | Registry, cross-links, ownership, doc-governance, harness-contract, and path checks exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md) |
| V-003 | AC-0003 | `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package migrates all 19 Stage 00 workspace documents to numbered filenames and A02B `artifact_id` prefixes.

## 적용과 확인

### 적용 방법

Execute WU1 in [Stage 00 A02B migration plan](plan.md) inside `.worktrees/stage00-a02b-prefix` and record evidence in [SPEC-0063-TSK-0001](01.tasks/tsk-0001-stage00-a02b-prefix-migration.md).

### 확인 기준

All A02B, policy-relocation, contract, link, governance, readiness, formatting, and lifecycle checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance documentation. |
| implements | [Documentation Protocol](../../00.workspace/03.process/0002-documentation-protocol.md) | Migrated Stage 00 policy authority. |

### 외부 근거

- A02B Architecture and Archive Contract (`docs/99.templates/01.contracts/architecture-archive-contract.json`)
