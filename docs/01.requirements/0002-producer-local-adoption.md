---
title: "Research Producer local adoption requirements"
version: "0.2.1"
type: "sdlc/requirement"
status: "draft"
owner: "Product Manager"
updated: "2026-12-23"
layer: "requirements"
artifact_id: "REQ-0002"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer local adoption requirements

## 내용 계약

### 본문과 규칙

#### Overview

##### Problem and Outcome

Windows operators must be able to review and reproduce the Producer inputs and bundle separately without changing the v3 ingest contract or keeping two maintained copies of shared code. The plugin, the shared modules and the Attester need one source, because the split between two repositories let them drift.

##### Stakeholders

Maintainers own file and hash review. A owns the operation of the Attester, and until the handover the source of the shared inputs and of the Attester; B owns Receiver and Vault. The operations owner decides installation and rollback.

#### Scope

##### In Scope

The scope includes 12 Producer-owned files, the separate v3 prompt, the source lock, the builder and offline tests. It covers local intake and validation on native Windows. The source and the release of the Attester and the unused Publisher are also in scope, validated on Linux.

##### Constraints and Exclusions

Keep the `REQ-0001` initialization record as a draft. Do not use real reports, recipients, credentials, accounts or scheduled jobs in tests. Publication requires a separate decision. The user put the Attester, the Publisher and the research prompt under MIT on 2026-12-23. [ADR-0031](../02.architecture/02.decisions/0031-canonical-hermes-source.md) defines the handover.

The operation of the Attester, its signing key and its accounts stay with A and outside this project. This narrows the `REQ-0001` intake statement, which places the whole Attester outside.

This draft records the local review scope. Independent verification and the relevant owners’ approvals are required at the applicable gates; local import does not authorize publication, source-of-truth changes or production operation. Verify the exact target, rights and available evidence. Partial and unexecuted checks do not establish a full pass.

#### Requirements

##### Functional Requirements

| Requirement ID | Statement | Rationale | Acceptance | Priority |
| --- | --- | --- | --- | --- |
| REQ-0002-FR-0001 | Preserve v3 file bytes, hashes and submission contract | Preserve Gateway compatibility and error semantics | AC-0001 | must |
| REQ-0002-FR-0002 | Keep one authoritative copy of each shared module: until the handover the file of A by exact hash, and after it the file here | Prevent a second source of truth for shared code | AC-0002 | must |
| REQ-0002-FR-0003 | Hold the source of the plugin, the shared modules, the Attester and the Publisher in this repository | Test a shared change against both consumers and release both from one tag | AC-0003 | must |

| ID | Given | When | Then | Requirement |
| --- | --- | --- | --- | --- |
| AC-0001 | Verified synthetic files | Run the Producer submission path | Existing schema, receipts and retry outcomes are unchanged | REQ-0002-FR-0001 |
| AC-0002 | 12 pinned Producer files and eight shared inputs | Build the bundle twice | All 20 member names and bytes match; each shared source has one owner | REQ-0002-FR-0002 |
| AC-0003 | The handover is done | Build and test both components | The build reads no file of A | REQ-0002-FR-0003 |

###### Interface References

| Requirement ID | interface_refs | Interface contract | Legacy reference |
| --- | --- | --- | --- |
| REQ-0002-FR-0001 | Existing v3 ingest | [Research Producer ingest boundary](../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) | none |

##### Quality Requirements

| Requirement ID | Attribute | Measure | Unit | Environment | Criterion |
| --- | --- | --- | --- | --- | --- |
| REQ-0002-NFR-0001 | Security | Review and synthetic tests | PASS or FAIL | Isolated native Windows | Ingest only; no receiver, signing or sender credentials and no production data |
| REQ-0002-NFR-0002 | Security | Bundle check and review | PASS or FAIL | Isolated Linux and Windows | The plugin bundle holds no Attester code, and this repository holds no operational key; the published synthetic test vector is allowed |

#### Traceability

##### Sources

Inputs: REQ-0001 initialization, Rev 16, t_424c5727 attachments 614 and 615, and t_62c01184 attachments 630, 632, 634 and 637. Partial tests do not constitute adoption. Attachment 615 records paths, hashes and candidate owners, not legal rights.

##### Verification Links

| Requirement ID | Architecture owners | Verification evidence |
| --- | --- | --- |
| REQ-0002-FR-0001 | AD-0001 | Compare schemas, bytes, receipts and failure outcomes using synthetic reports. |
| REQ-0002-FR-0002 | AD-0001 | Build twice independently and compare all 20 exact members. |
| REQ-0002-FR-0003 | AD-0001 | Compare both repositories file by file and build without A. |
| REQ-0002-NFR-0001 | AD-0001 | Keep synthetic testing separate from the review of rights and authority. |
| REQ-0002-NFR-0002 | AD-0001 | List the bundle members and review the moved signing program. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer ingest boundary](../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) | Review the product boundary with these requirements. |
