---
title: "Pin shared inputs instead of forking"
version: "0.1.2"
type: "sdlc/architecture-decision"
status: "proposed"
owner: "System Architect"
updated: "2026-12-10"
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

The proposal covers the 11 Producer files, eight shared dependencies, the prompt and build ownership. It does not authorize an operational cutover.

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

Use A commit `ce993b1ce1090201e09f7004d47f8b9be3d97b9d` and the file hashes for assembly. This pin is not an operational release or a grant of distribution rights.

##### Authority and Effect

The decision remains proposed. A is canonical until an approved release and A/B handover.

#### Consequences

##### Impacts

Do not place the eight shared files in the local product source tree. Verify distribution rights for each file included in a ZIP separately.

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
