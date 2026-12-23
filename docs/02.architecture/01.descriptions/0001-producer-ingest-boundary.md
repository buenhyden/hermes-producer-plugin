---
title: "Research Producer ingest boundary"
version: "0.2.1"
type: "sdlc/architecture-description"
status: "draft"
owner: "System Architect"
updated: "2026-12-23"
layer: "architecture"
artifact_id: "AD-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer ingest boundary

## 내용 계약

### 본문과 규칙

#### Context and Boundaries

##### System Boundary

Windows Producer submits collection evidence and local report content to the existing Gateway ingest endpoint. `hy-home.docker` (A) owns storage, signing and n8n delivery. B owns reception, Vault and required Export ACKs. ADR-0031 proposes to move the source of the Attester here; A keeps its operation and its key.

##### Constraints

Use the pinned Rev 16 inputs. This is a native Windows, standard-library-first Producer. It uses ingest authorization only, not receiver, attester or sender credentials.

#### Structure

##### Building Blocks

The Producer owns 12 files. Until the handover of ADR-0031, the eight shared files are verified build inputs from A, not source copies maintained here. The Attester then becomes a second component with its own archive, and no Attester code enters the ZIP. The 20-member ZIP does not include the separate v3 prompt.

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

Two builds with identical inputs must produce identical ZIPs and 20 matching member hashes. Stop before writes on contention, reparse points or hash mismatches.

##### Trade-offs

External shared-input pins add a build dependency and did not prevent drift between the two repositories. One source for both components replaces them.

#### Decisions and Adoption

##### Decisions

[Keep the canonical Hermes source here](../02.decisions/0031-canonical-hermes-source.md) is a proposal pending approval. [Pin shared inputs instead of forking](../02.decisions/0030-pinned-shared-inputs.md) describes the pin until the handover and is not to be accepted.

##### Adoption Boundaries

Independent verification and the relevant owners’ approvals are required at the applicable gates. This document authorizes no publication, tag, installation or production operation, and ADR-0031 alone states when the source changes hands. Verify the exact target, rights and available evidence. Partial and unexecuted checks do not establish a full pass.

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [REQ-0002 — Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md) | Governing requirement for the architecture description; local review only, not authorization for production adoption. |

###### Requirement Disposition

| Requirement ID | Architecture owners | Design disposition |
| --- | --- | --- |
| REQ-0001-FR-0001 | AD-0001 | Preserve the reviewed intake as evidence, not as operating approval. |
| REQ-0001-FR-0002 | AD-0001 | Keep the v3 ingest contract and reproduce the 20 pinned ZIP members. |
| REQ-0001-FR-0003 | AD-0001 | Use the registered form and trace links for every governed record. |
| REQ-0001-NFR-0001 | AD-0001 | Keep the Producer ingest-only; no receiver, signing, publishing or sender authority. |
| REQ-0001-NFR-0002 | AD-0001 | Use only authorized source metadata and synthetic data for local QA. |
| REQ-0001-NFR-0003 | AD-0001 | Keep validation local and capture non-sensitive status and bundle digests. |
| REQ-0002-FR-0001 | AD-0001 | Preserve report bytes, hashes, receipts and failure semantics. |
| REQ-0002-FR-0002 | AD-0001 | Consume a shared file of A only as a hash-pinned input until the handover. |
| REQ-0002-FR-0003 | AD-0001 | Hold both components and their shared modules in one source tree. |
| REQ-0002-NFR-0001 | AD-0001 | Use ingest privileges only; do not read production data during local QA. |
| REQ-0002-NFR-0002 | AD-0001 | Keep the Attester a separate component without an operational key. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md) | Review the product boundary and supporting evidence together. |
