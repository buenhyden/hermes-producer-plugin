---
title: "Research Producer local adoption plan"
version: "0.2.0"
type: "sdlc/plan"
status: "draft"
owner: "Delivery Lead"
updated: "2026-12-11"
layer: "specs"
artifact_id: "SPEC-0043-PLAN-0001"
parent_ids: ["SPEC-0043"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer local adoption plan

## 문서 개요

### 목적과 독자

This document helps maintainers and reviewers distinguish evidence about the local Producer candidate from the approvals required for production.

### 책임과 적용 범위

The Delivery Lead owns the listed review scope for the local hermes-producer-plugin candidate. This document does not grant operational authority.

## 내용 계약

### 입력과 전제

Use the pinned Rev 16 inputs and existing evidence. Read the linked records alongside the execution evidence.

### 본문과 규칙

#### Overview

##### Outcome

Review the registered documents and pinned candidate for local intake. Verify operational adoption and actual execution separately.

##### Constraints

Require a single writer, physical NTFS paths, an exact allowlist, original bytes and restore evidence outside D:, and a complete postflight comparison.

###### Risks and Mitigations

Test NTFS contention, path collisions and permission changes using target preflight and isolated restore evidence. Stop publication and cutover if file rights or operational scope are unclear.

###### Escalation

Route document and repository scope to the Delivery Lead, licensing decisions to the rights holders, and operational handover and rollback to the designated operations owner.

#### Dependencies

##### Prerequisites

Reuse initialization evidence 630, candidate 634, preflight 632 and the partial run 454 evidence in 637 and 638. Recheck the target immediately before any intake.

##### Shared Resources

Keep the eight shared files from A in the isolated C: build inputs, outside the D: intake set.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Pinned intake and Producer regression verification | none | Developer | Pinned 32 paths and `tests/application/producer/`; test outputs isolated on C: | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |
| WU2 | Reconcile the existing candidate with the migration brief and prepare a release-specific installation and recovery path | WU1 | Developer | Root product documentation, ADR-0030, release runbook, this Spec, Plan and Task; Windows input-package path validation and focused regression; Windows CI workflow, its workflow validator and focused delivery tests; `tests/application/producer/windows/test_private_records_nt.py`; `verify_review_bundle.py`, `verify_installed_producer.py`, `windows_producer_filesystem.py`, `producer_transaction_recovery.py`, `producer_transaction_journal.py`, `install_producer_windows.py` and their root-level tests | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0043-TSK-0001](01.tasks/tsk-0001-qualify-local-import.md) |
| WU2 | [SPEC-0043-TSK-0001](01.tasks/tsk-0001-qualify-local-import.md) |

##### Dependency Edges

Existing initialization and design drafts precede t_62c01184 intake and review, which precede t_516a5bac rights and cutover. Do not create production jobs or temporary schedules.

The owner has since confirmed MIT redistribution rights for the locked eight
inputs and reported handover. Do not repeat those confirmations as open work.
Release-specific installation, loaded-version and natural-run evidence, and the
Docker-side shared fix and consumer regression remain separate dependencies.

###### Change and Rollback

If the evidence changes, do not undo derived initialization. Restore only the authorized intake files after rechecking their hashes.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Pinned inputs | 634 | C: offline | Candidate changes | V-001 |
| CHK-002 | Contract and restore | Synthetic inputs | Native Windows | Before intake | V-002 |
| CHK-003 | Rights and handover | Release and rollback pins | Human review | Before publication or cutover | V-003 |

##### Selected Checks

Check the document registry, relationships and paths, the exact 19 product members and v3 contract, and file, permission and failure recovery independently. Run `tests/application/producer/run_windows_bundle_tests.py` with native Windows Python and standard-library `unittest`. It reads the test stack, pinned `source-lock.json` and separate shared inputs from A. Keep outputs outside the checkout in C: scratch. The tests in `tests/template_contract/` do not replace product tests.

##### Evidence Plan

Do not present historic test output as a new run. Record exact files, commands, verdicts and unexecuted checks in the Task.

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Ops Manager | [Research Producer release and rollback](../../05.operations/03.runbooks/0001-producer-release-and-rollback.md) | Link approved pins and rollback path | V-001, V-003 | [SPEC-0043-TSK-0001](01.tasks/tsk-0001-qualify-local-import.md) |

###### Durable Meaning

The Spec owns the product contract, the ADR owns the decision, and the Task owns the execution verdict and handover record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption contract](spec.md) | Require a reviewed Spec before proceeding. |

## 적용과 확인

### 적용 방법

This is an internal review draft. The owning Task defines the authority for pinned local intake and product regression. Check publication, cutover and operational requirements separately.

### 확인 기준

Verify the exact target, rights and available evidence. Partial and unexecuted checks do not establish a full pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption contract](spec.md) | Review the product boundary and supporting evidence together. |

### 외부 근거

- [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)
- [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately)
