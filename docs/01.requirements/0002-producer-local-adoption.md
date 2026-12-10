---
title: "Research Producer local adoption requirements"
version: "0.1.0"
type: "sdlc/requirement"
status: "draft"
owner: "Product Manager"
updated: "2026-12-10"
layer: "requirements"
artifact_id: "REQ-0002"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer local adoption requirements

## 문서 개요

### 목적과 독자

This document helps maintainers and reviewers distinguish evidence about the local Producer candidate from the approvals required for production.

### 책임과 적용 범위

The Product Manager owns the listed review scope for the local hermes-producer-plugin candidate. This document does not grant operational authority.

## 내용 계약

### 입력과 전제

Use the pinned Rev 16 inputs and existing evidence. Read the linked records alongside the execution evidence.

### 본문과 규칙

#### Overview

##### Problem and Outcome

Windows operators must be able to review and reproduce the Producer inputs and bundle separately without changing the v3 ingest contract or creating a separately maintained copy of shared code.

##### Stakeholders

Maintainers own file and hash review. A owns shared inputs and Attester; B owns Receiver and Vault. The operations owner decides installation and rollback.

#### Scope

##### In Scope

The scope includes 11 Producer-owned files, the separate v3 prompt, the source lock, the builder and offline tests. It covers only local intake and validation on native Windows.

##### Constraints and Exclusions

Keep the `REQ-0001` initialization record as a draft. Do not use real reports, recipients, credentials, accounts or scheduled jobs in tests. Publication and MIT licensing require separate decisions.

#### Requirements

##### Functional Requirements

| Requirement ID | Statement | Rationale | Acceptance | Priority |
| --- | --- | --- | --- | --- |
| REQ-0002-FR-0001 | Preserve v3 file bytes, hashes and submission contract | Preserve Gateway compatibility and error semantics | AC-0001 | must |
| REQ-0002-FR-0002 | Reference the eight shared inputs from A by exact hash | Prevent a second source of truth for shared code | AC-0002 | must |

| ID | Given | When | Then | Requirement |
| --- | --- | --- | --- | --- |
| AC-0001 | Verified synthetic files | Run the Producer submission path | Existing schema, receipts and retry outcomes are unchanged | REQ-0002-FR-0001 |
| AC-0002 | 11 pinned Producer files and eight shared inputs | Build the bundle twice | All 19 member names and bytes match; A alone owns shared sources | REQ-0002-FR-0002 |

###### Interface References

| Requirement ID | interface_refs | Interface contract | Legacy reference |
| --- | --- | --- | --- |
| REQ-0002-FR-0001 | Existing v3 ingest | [Research Producer ingest boundary](../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) | none |

##### Quality Requirements

| Requirement ID | Attribute | Measure | Unit | Environment | Criterion |
| --- | --- | --- | --- | --- | --- |
| REQ-0002-NFR-0001 | Security | Review and synthetic tests | PASS or FAIL | Isolated native Windows | Ingest only; no receiver, signing or sender credentials and no production data |

#### Traceability

##### Sources

Inputs: REQ-0001 initialization, Rev 16, t_424c5727 attachments 614 and 615, and t_62c01184 attachments 630, 632, 634 and 637. Partial tests do not constitute adoption. Attachment 615 records paths, hashes and candidate owners, not legal rights.

##### Verification Links

| Requirement ID | Architecture owners | Verification evidence |
| --- | --- | --- |
| REQ-0002-FR-0001 | AD-0001 | Compare schemas, bytes, receipts and failure outcomes using synthetic reports. |
| REQ-0002-FR-0002 | AD-0001 | Build twice independently and compare all 19 exact members. |
| REQ-0002-NFR-0001 | AD-0001 | Keep synthetic testing separate from the review of rights and authority. |


## 적용과 확인

### 적용 방법

This draft records the local review scope. Independent verification and the relevant owners’ approvals are required at the applicable gates; local import does not authorize publication, source-of-truth changes or production operation.

### 확인 기준

Verify the exact target, rights and available evidence. Partial and unexecuted checks do not establish a full pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption contract](../03.specs/0042-producer-local-adoption/spec.md) | Review the product boundary and supporting evidence together. |

### 외부 근거

- [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)
- [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately)
