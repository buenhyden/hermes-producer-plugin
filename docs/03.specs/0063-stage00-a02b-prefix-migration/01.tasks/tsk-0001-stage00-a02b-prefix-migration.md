---
title: "Execute Stage 00 A02B artifact_id and numbered filename migration"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0063-TSK-0001"
parent_ids: ["SPEC-0063-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute Stage 00 A02B artifact_id and numbered filename migration

## 문서 개요

### 목적과 독자

This Task records the Stage 00 A02B migration of all 19 `docs/00.workspace/` documents, contract/validator updates, reference updates, and verification evidence for [SPEC-0063](../spec.md).

### 책임과 적용 범위

Governance Architect owns this task record.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/stage00-a02b-prefix` on branch `feat/stage00-a02b-prefix-migration` from `main` (`b853579`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0063-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-14 instruction to migrate all 19 existing `docs/00.workspace/` documents to A02B `artifact_id` prefixes and numbered filenames without prefix (`0001-<slug>.md`).

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User requested full Stage 00 A02B migration with numbered filenames (prefix excluded) | [SPEC-0063-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0063 | docs/03.specs/0063-stage00-a02b-prefix-migration/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0063-PLAN-0001 | docs/03.specs/0063-stage00-a02b-prefix-migration/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Renamed all 19 Stage 00 documents via `git mv` to 4-digit numbered filenames without prefix (`0001-<slug>.md` etc.) and added canonical A02B `artifact_id` values (`WS-PRJ-0001..0002`, `WS-AD-0001`, `WS-PRC-0001..0009`, `WS-QUA-0001..0005`, `WS-ENV-0001`, `WS-MNT-0001`) with bumped `version` and `updated: "2026-12-14"`.
2. Retired `migration_exceptions.unprefixed_documents` (`[]`) in `docs/99.templates/01.contracts/architecture-archive-contract.json`, updated `docs/99.templates/01.contracts/governance-ownership.json`, and updated both adopted contract digests in `docs/99.templates/registry.json` and `scripts/lib/registry_role_graphs.py`.
3. Updated `scripts/lib/policy_paths.py` (`_CURRENT`, `RELOCATED`, `names_approval_authority`) so all historical closed Stage 03 links resolve transparently, updated `registry_validation.py`, `document_validation.py`, and `architecture_archive.py` to disambiguate distinct-`type` Markdown profiles in numbered folders, and updated all active repository references across 134 files.

##### Blockers and Decisions

Preserved existing `governance/rule`, `governance/control`, `governance/workflow`, and `governance/workspace-*` `type` classifiers and H4 section anchors so zero cross-document anchors break while retiring `unprefixed_documents` completely.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | A02B contract (live + 4 counterexamples) and policy relocation (11 tests) | Local Windows Python 3.13 | `python -m unittest discover -s tests/template_contract/documents -p test_architecture_archive_contract.py` | 0 | PASS | 5/5 OK and 11/11 OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Registry, cross-links, ownership, doc-governance, harness-contract, workspace paths/portability | Local Windows Python 3.13 | `python scripts/validation/documents.py cross-links` | 0 | PASS | diagnostics=0, all internal links valid | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Formatting (`ruff`, `prettier`), `doc-readiness`, diagnostic emission tests, and `lifecycle_events.range_findings` | Local Windows Python 3.13 & Prettier | `python scripts/validation/readiness.py doc-readiness` | 0 | PASS | All checks exit 0 | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the Stage 00 A02B migration locally; hosted CI will confirm full Linux and Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | A02B contract and policy relocation tests passed | Governance Architect | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0002 | Registry, cross-links, ownership, governance, harness, and path checks passed | Governance Architect | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0003 | Formatting, doc-readiness, and lifecycle checks passed | Governance Architect | Governance Architect | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Stage 00 numbered filenames and A02B `artifact_id` prefixes | `docs/00.workspace/**` & `architecture-archive-contract.json` | 19 Stage 00 documents (`unprefixed_documents: []`) | pending PR commit | yes | PASS | Governance Architect | Pending PR merge |

##### Next Owner

Governance Architect merges PR after hosted CI passes and cleans up `.worktrees/stage00-a02b-prefix`.

## 적용과 확인

### 적용 방법

Track all Stage 00 A02B migration verification evidence in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Stage 00 A02B migration plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- A02B Architecture and Archive Contract (`docs/99.templates/01.contracts/architecture-archive-contract.json`)
