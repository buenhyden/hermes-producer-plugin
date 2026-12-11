---
title: "Research Producer local adoption contract"
version: "0.2.0"
type: "sdlc/spec"
status: "draft"
owner: "Delivery Lead"
updated: "2026-12-10"
layer: "specs"
artifact_id: "SPEC-0043"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer local adoption contract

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

##### Goal

Import the approved local candidate over the initialized D: checkout without changing existing v3 submission semantics or A's shared source of truth.

###### Owning Requirements

Apply the existing ingest and single-source-of-truth requirements in [Research Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md).

##### Consumers

Windows Producer maintainers and reviewers, the A Gateway and Attester owners, and the B Receiver owner.

#### Scope

##### In Scope

Scope: 11 Producer files, one v3 prompt, three builder, lock and builder-test files, native Windows product tests under `tests/application/producer/`, and file-by-file import and recovery verification.

##### Out of Scope

Excludes live Gateway changes, B Vault and ACKs, credentials, schedule changes,
direct delivery, and unauthorized publication or cutover. The owner confirmed
MIT redistribution permission for the eight shared inputs; that confirmation
does not itself establish release-specific operational acceptance.

#### Behavior Contract

##### Inputs and Outputs

Bind offline inputs to the source lock. Retain the existing submission `schema_version` and byte hashes. Produce a reproducible 19-member ZIP and evidence, with the prompt kept outside the ZIP.

The lock retains the original source hash and size for every input. A reviewed
local Producer compatibility change is identified separately by `local_sha256`
and `local_bytes`; the bundle verifies the local pin and shared inputs remain
bound to their original pins. The Windows metrics permission fix does not change
report or submission bytes. For local review, the assembly also appends a
separately pinned SID-resolution patch to the verified shared `winfs.py` and
checks the resulting byte hash. This candidate is not an approved production
release. The owner's shared-input rights confirmation is recorded in the Task.

##### Failure Behavior

Stop on tampering, conflicts, ambiguous rollback criteria, failed required checks or unauthorized inputs. Do not add a separate production resend for failed persistence or an uncertain submission. Test normal submissions, missing source or mismatched bytes, identical requests in one execution, definitive rejection and uncertain responses separately.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Assemble pinned inputs only | Source lock and attachment 634 | C: offline | Candidate changes | V-001 |
| CHK-002 | v3 contract and file recovery | Synthetic inputs and exact candidate | C: native Windows | Before local intake approval | V-002 |
| CHK-003 | Owner handover and rights | Exact release and rights matrix | Human review | Before publication or cutover | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Preserve the v3 schema, bytes, receipts and failure outcomes | REQ-0002-FR-0001 |
| AC-0002 | Exactly 19 members; no independent shared source in D: | REQ-0002-FR-0002 |
| AC-0003 | Ingest-only behavior and file-by-file scope review | REQ-0002-NFR-0001 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0002 | 19 exact hashes and two identical ZIPs | Offline assembly | t_62c01184 attachments 634, 637 and 670 |
| V-002 | AC-0001 | v3 product regression and isolated failure recovery | Native Windows synthetic tests and independent review | [Owning Task](01.tasks/tsk-0001-qualify-local-import.md), t_62c01184 attachments 665–667 |
| V-003 | AC-0003 | File-specific rights and operational handover | Owner approval | t_516a5bac remains open |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0002-FR-0001 | AD-0001 | AC-0001 | V-002 |
| REQ-0002-FR-0002 | AD-0001 | AC-0002 | V-001 |
| REQ-0002-NFR-0001 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) defines the architecture boundary. Attachments 637 and 638 record partial test results.

###### Historical and Navigation

REQ-0001 is the initialization intake record. This Spec is a separate adoption candidate and does not confer lifecycle status or operational authority.

## 적용과 확인

### 적용 방법

This is an internal review draft. The pinned local intake does not authorize publication, cutover or production execution.

### 확인 기준

Verify the exact target, rights and available evidence. Partial and unexecuted checks do not establish a full pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md) | Review the product boundary and supporting evidence together. |

### 외부 근거

- [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)
- [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately)
