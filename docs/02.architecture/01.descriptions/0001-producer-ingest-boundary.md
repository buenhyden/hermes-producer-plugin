---
title: "Research Producer ingest boundary"
version: "0.3.0"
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

Windows Producer submits collection evidence and local report content to the existing Gateway ingest endpoint. `hy-home.docker` (A) owns storage, signing and n8n delivery. B owns reception, Vault and required Export ACKs. The source of the Attester is here under ADR-0031; A keeps its operation and its key.

##### Constraints

The plugin is a native Windows, standard-library-only Producer. It uses ingest authorization only, not receiver, attester or sender credentials. The Attester runs on Linux and needs the locked packages of `producer/attester/requirements.lock`.

#### Structure

##### Building Blocks

The plugin has 9 files in `producer/hermes-plugin/` and takes 11 modules from `producer/publisher/`. The 20-member ZIP holds exactly these and not the separate v3 prompt. The Attester is a second component: `producer/attester/install.py` builds its release from `producer/publisher/`, whose five shared modules it also uses. The unused Publisher stays because the Attester starts through its entry point. No Attester-only module enters the ZIP.

##### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| v3 ingest | Windows Producer | A Gateway | Existing file SHA, v3 payload and durable receipt | Preserve existing error and retry classifications |
| Bundle lock | `source-lock.json` | Offline builder, verifier and installer | Exact size and hash of the 20 fixed members | Fail before producing output on mismatch |
| Attester release | `git archive <commit> -- producer` | `install-attester.sh` in A, through `install.py` | Root-only archive that names its commit, locked packages with hashes | Refuse before writing a release |

#### Runtime Behavior

##### Normal Flow

Collect sources, normalize local report bytes, hash and submit under the existing contract, then handle the durable receipt. A signing and B ACKs are separate boundaries. Producer does not write ACKs.

##### Failure and Recovery

Preserve existing meanings for file conflicts, source-validation failures and uncertain submissions. Installation rolls back only to an approved previous bundle and never causes an automatic resubmission.

#### Quality Scenarios

##### Scenarios

Two builds with identical inputs must produce identical ZIPs and 20 matching member hashes. Stop before writes on contention, reparse points or hash mismatches.

##### Trade-offs

One source for both components means that a change to a shared module is tested against both, and that one release tag covers both. The earlier pin of shared files from A did not prevent drift.

#### Decisions and Adoption

##### Decisions

[Keep the canonical Hermes source here](../02.decisions/0031-canonical-hermes-source.md) is accepted.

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
| REQ-0002-FR-0002 | AD-0001 | Keep each shared module once, in `producer/publisher/`. |
| REQ-0002-FR-0003 | AD-0001 | Hold both components and their shared modules in one source tree. |
| REQ-0002-NFR-0001 | AD-0001 | Use ingest privileges only; do not read production data during local QA. |
| REQ-0002-NFR-0002 | AD-0001 | Keep the Attester a separate component without an operational key. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md) | Review the product boundary and supporting evidence together. |
