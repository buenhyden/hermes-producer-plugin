---
title: "Research Producer ingest boundary"
version: "0.1.1"
type: "sdlc/architecture-description"
status: "draft"
owner: "System Architect"
updated: "2026-12-10"
layer: "architecture"
artifact_id: "AD-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer ingest boundary

## 문서 개요

### 목적과 독자

This document helps maintainers and reviewers distinguish evidence about the local Producer candidate from the approvals required for production.

### 책임과 적용 범위

The System Architect owns the listed review scope for the local hermes-producer-plugin candidate. This document does not grant operational authority.

## 내용 계약

### 입력과 전제

Use the pinned Rev 16 inputs and existing evidence. Read the linked records alongside the execution evidence.

### 본문과 규칙

#### Context and Boundaries

##### System Boundary

Windows Producer submits collection evidence and local report content to the existing Gateway ingest endpoint. `hy-home.docker` (A) owns storage, signing and n8n delivery. B owns reception, Vault and required Export ACKs.

##### Constraints

This is a native Windows, standard-library-first Producer. It uses ingest authorization only, not receiver, attester or sender credentials.

#### Structure

##### Building Blocks

The Producer owns 11 files. The eight shared files are verified build inputs from A, not source copies maintained here. The 19-member ZIP does not include the separate v3 prompt.

##### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| v3 ingest | Windows Producer | A Gateway | Existing file SHA, v3 payload and durable receipt | Preserve existing error and retry classifications |
| Pinned shared inputs | A canonical source | Offline builder | Exact hashes of eight files | Fail before producing output on mismatch |

#### Runtime Behavior

##### Normal Flow

Collect sources, normalize local report bytes, hash and submit under the existing contract, then handle the durable receipt. A signing and B ACKs are separate boundaries. Producer does not write ACKs.

##### Failure and Recovery

Preserve existing meanings for file conflicts, source-validation failures and uncertain submissions. Installation rolls back only to an approved previous bundle and never causes an automatic resubmission.

#### Quality Scenarios

##### Scenarios

Two builds with identical inputs must produce identical ZIPs and 19 matching member hashes. Stop before writes on contention, reparse points or hash mismatches.

##### Trade-offs

External shared-input pins add a build dependency but prevent drift from the Attester consumer.

#### Decisions and Adoption

##### Decisions

[Pin shared inputs instead of forking](../02.decisions/0030-pinned-shared-inputs.md) is a proposal pending approval.

##### Adoption Boundaries

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [REQ-0002 — Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md) | Governing requirement for the architecture description; local review only, not authorization for production adoption. |

###### Requirement Disposition

| Requirement ID | Architecture owners | Design disposition |
| --- | --- | --- |
| REQ-0001-FR-0001 | AD-0001 | Preserve the reviewed intake as evidence, not as operating approval. |
| REQ-0001-FR-0002 | AD-0001 | Keep the v3 ingest contract and reproduce the 19 pinned ZIP members. |
| REQ-0001-FR-0003 | AD-0001 | Use the registered form and trace links for every governed record. |
| REQ-0001-NFR-0001 | AD-0001 | Keep the Producer ingest-only; no receiver, signing, publishing or sender authority. |
| REQ-0001-NFR-0002 | AD-0001 | Use only authorized source metadata and synthetic data for local QA. |
| REQ-0001-NFR-0003 | AD-0001 | Keep validation local and capture non-sensitive status and bundle digests. |
| REQ-0002-FR-0001 | AD-0001 | Preserve report bytes, hashes, receipts and failure semantics. |
| REQ-0002-FR-0002 | AD-0001 | Consume the eight shared files from A only as hash-pinned inputs. |
| REQ-0002-NFR-0001 | AD-0001 | Use ingest privileges only; do not read production data during local QA. |

## 적용과 확인

### 적용 방법

This draft records the local review scope. Independent verification and the relevant owners’ approvals are required at the applicable gates; local import does not authorize publication, source-of-truth changes or production operation.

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
