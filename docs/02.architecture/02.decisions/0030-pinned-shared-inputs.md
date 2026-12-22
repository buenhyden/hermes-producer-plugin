---
title: "Pin shared inputs instead of forking"
version: "0.2.1"
type: "sdlc/architecture-decision"
status: "proposed"
owner: "System Architect"
updated: "2026-12-22"
layer: "architecture"
artifact_id: "ADR-0030"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Pin shared inputs instead of forking

## 문서 개요

### 목적과 독자

This document helps maintainers and reviewers distinguish evidence about the local Producer candidate from the approvals required for production.

### 책임과 적용 범위

The System Architect owns the listed review scope for the local hermes-producer-plugin candidate. This document does not grant operational authority.

## 내용 계약

### 입력과 전제

Use the pinned Rev 16 inputs and existing evidence. Read the linked records alongside the execution evidence.

### 본문과 규칙

#### Context

##### Problem and Drivers

Move only Producer ownership without changing the shared source used by A Attester or the Gateway contract.

##### Decision Scope

The proposal covers the 12 Producer files, eight shared dependencies, the prompt and build ownership. It does not authorize an operational cutover.

#### Options

##### Considered Options

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Keep all in A | No migration cost | No independent Producer development | Safe current state |
| Fork shared inputs | Self-contained build | Competing sources of truth and Attester drift | Rejected |
| Pin from A | Preserves the single shared source of truth | Requires trusted inputs and confirmed rights | Proposed |

##### Trade-offs

Production use of a shared-module change requires a fresh pin from A and
consumer regression checks. A local review candidate may append a separately
hashed patch to the original verified bytes, provided its assembled hash and
remaining rights and release decisions are recorded; it does not replace A's
source or authorize distribution.

#### Decision

##### Chosen Option

Use the A commit that `source-lock.json` records as `source_commit`, and its file hashes, for assembly. This pin is not an operational release or a grant of distribution rights.

##### Authority and Effect

The decision remains proposed. A is canonical until an approved release and A/B handover.

#### Consequences

##### Impacts

Do not place the eight shared files in the local product source tree. Verify distribution rights for each file included in a ZIP separately.

The owner subsequently confirmed permission to modify and redistribute all eight
locked shared files under MIT. The owner also reported operational handover;
that report is distinct from a release-specific promotion receipt and evidence
of execution. See the owning Task for the scope and chronology.

The lock is the single file-level source of repository, commit, path, byte size
and digest. Its 12 `producer` rows are owned here, its eight `shared` rows are
owned by Docker, and its `review_prompt` row is a separate input. The builder
flattens the 20 product members to `research-report/<filename>`; the prompt is
not a ZIP member. `build_review_bundle.py`,
`tests/application/producer/prepare_ci_shared.py`, and
`tests/application/producer/windows/_bundle.py` consume the lock. The review
bundle is not an installer or release.

| Locked shared file | Producer-side direct consumer or dependency |
| --- | --- |
| `publisher/_private_records_nt.py` | `private_records.py` on Windows |
| `publisher/_private_records_posix.py` | `private_records.py` on POSIX |
| `publisher/acl_policy.py` | `tools.py`, `operator_file.py`, `report_file.py`, `secret_file.py`, `winfs.py` and the Windows records backend |
| `publisher/gateway_receipt.py` | `tools.py` |
| `publisher/private_records.py` | `tools.py` and `source_collection.py` |
| `publisher/source_check.py` | `source_collection.py` |
| `publisher/source_fetch.py` | `source_collection.py` and `source_transport.py` |
| `publisher/winfs.py` | `operator_file.py`, `report_file.py`, `secret_file.py` and the Windows records backend |

This is the Producer-side import view, not an exhaustive inventory of Docker's
Attester and deployment consumers. Docker owns that inventory and its regression.

In the source layout, `source_transport.py` and `tools.py` include `publisher`
fallback imports, and Producer-owned `publisher/source_collection.py` depends
on both Producer-owned and shared modules. The assembled flat package instead
uses relative imports. Thus a claim that the plugin has no `publisher` imports,
or that moving only eight plugin-directory files closes the dependency graph,
is inconsistent with the candidate. Docker owns correction of its own handover
documentation and must retain its Attester consumers and shared canonical files.

In a past comparison, before the current pin, the Git blobs for all eight shared
files at Docker main `e82a1b2f006adf03e8b8ad575dbfea31b4933cd3` matched the
commit `ce993b1ce1090201e09f7004d47f8b9be3d97b9d` that was locked then, including `winfs.py`.
That comparison does not establish a new production pin. Keep the separately
hashed local Administrator SID patch for review until Docker incorporates an
equivalent fix, its consumers pass regression, and a new pin is verified. The
modified candidate is not byte-identical to the original 0.4.8 inputs.

##### Follow-up

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer ingest boundary](../01.descriptions/0001-producer-ingest-boundary.md) | Owns the dependency and role boundaries. |

## 적용과 확인

### 적용 방법

This draft records the local review scope. Independent verification and the relevant owners’ approvals are required at the applicable gates; local import does not authorize publication, source-of-truth changes or production operation.

### 확인 기준

Verify the exact target, rights and available evidence. Partial and unexecuted checks do not establish a full pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer ingest boundary](../01.descriptions/0001-producer-ingest-boundary.md) | Review the product boundary and supporting evidence together. |

### 외부 근거

- [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)
- [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately)
