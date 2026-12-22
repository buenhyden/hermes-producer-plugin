---
title: "Preflight"
version: "5.0.2"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin agent execution", "layer": "agent"}
---
# Preflight

## 문서 개요

### 목적과 독자

Document: Preflight. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: Governance Architect. Subject: hermes-producer-plugin agent execution. Responsibility layer: `agent`.

## 내용 계약

### 입력과 전제

Content: [본문과 규칙](#본문과-규칙).

### 본문과 규칙

#### Purpose and Scope

##### Objective

Prevent execution before authority, ownership, scope, evidence, environment, and rollback are decision-complete.

###### Authority

The Governance Architect owns this policy, as its front matter records.
Amending it is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md), which this policy cites.

##### Applies To

Applies to the procedure that confirms current authority, inputs, dependencies
and recoverability before a Spec Task starts or resumes or its ownership scope
changes.

###### Exclusions

This policy records no separate exclusion. Read-only discovery is covered
under Exceptions, and the decision on a protected action follows
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Before mutation | Verify the owning artifact and exact Spec Package (Requirements). | manual review | The active Spec and Task record inputs before execution begins (Evidence). |
| R2 | Before mutation | Verify the active role, allowed paths, prohibited paths, and required handoffs (Requirements). | manual review | The active Spec and Task record role and owned paths before execution begins (Evidence). |
| R3 | Before mutation | Verify the applicable requirements, architecture dispositions, acceptance criteria, approvals, and non-goals (Requirements). | manual review | The active Spec and Task record inputs and approvals before execution begins (Evidence). |
| R4 | Before mutation | Verify the current worktree state and concurrent ownership (Requirements). | manual review | The active Spec and Task record owned paths before execution begins (Evidence). |
| R5 | Before mutation | Verify the required environment, tools, credentials boundary, and focused validation commands (Requirements). | manual review | The active Spec and Task record the verification plan before execution begins (Evidence). |
| R6 | Before mutation | Verify the required checks' technical timeout/cancellation, retry, concurrency and any billed budget under Budget and Context, with authorized execution permissions before starting; a required check is not silently waived when its environment or actual resource allowance is unavailable; work deadlines and session time/reserve approvals are not prerequisites (Requirements). | manual review | The active Spec and Task record the verification plan before execution begins (Evidence). |
| R7 | Before mutation | Verify the external, protected, paid, or destructive approval boundaries (Requirements). | manual review | The active Spec and Task record approvals before execution begins (Evidence). |
| R8 | Before mutation of a material change | Verify the rollback or recovery route (Requirements). | manual review | The active Spec and Task record rollback before execution begins (Evidence). |
| R9 | Missing authority, ambiguous ownership or corrective scope, inaccessible required evidence, or an unapproved protected action | It stops the affected action; an explicitly authorized policy repair may resolve the conflict it was assigned, following Approval Boundaries for the decision; record the blocker in the owning Spec Task and continue independent approved work (Mechanisms). | manual review | The blocker recorded in the owning Spec Task (Mechanisms). |
| R10 | A refusal or budget limit | Do not rephrase commands or use wrappers to evade it (Mechanisms). | none | none |
| R11 | Before execution begins | The active Spec and Task record inputs, role, owned paths, approvals, verification plan, risks, and rollback (Evidence). | manual review | The active Spec and Task (Evidence). |
| R12 | Preflight verification | Confirm every checked item resolves to a current path and that the selected role and applicable Scope Gate, Authorization Gate, or Integration Gate match the planned mutation (Verification). | Scope Gate, Authorization Gate, or Integration Gate | none |
| R13 | Read-only discovery that does not mutate external state or protected local data | It may proceed without implementation approval; its findings do not authorize implementation (Exceptions). | none | none |

The rule text below is canonical; this table is its index.

Before mutation, verify:

- the owning artifact and exact Spec Package;
- active role, allowed paths, prohibited paths, and required handoffs;
- applicable requirements, architecture dispositions, acceptance criteria, approvals, and non-goals;
- current worktree state and concurrent ownership;
- required environment, tools, credentials boundary, and focused validation commands;
- the required checks' technical timeout/cancellation, retry, concurrency and any billed budget under
  [Budget and Context](./budget-and-context.md), with authorized execution
  permissions before starting; a required check is not silently waived when
  its environment or actual resource allowance is unavailable; work deadlines
  and session time/reserve approvals are not prerequisites;
- external, protected, paid, or destructive approval boundaries;
- rollback or recovery route for material changes.

##### Exceptions

Read-only discovery may proceed without implementation approval when it does not mutate external state or protected local data. Its findings do not authorize implementation.

###### Approval and Review

Read-only discovery needs no implementation approval, so this policy names
no approver for it. It records no separate review or withdrawal step.

#### Enforcement

##### Mechanisms

Missing authority, ambiguous ownership or corrective scope, inaccessible
required evidence, or an unapproved protected action stops the affected action.
An explicitly authorized policy repair may resolve the conflict it was assigned;
follow [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) for the decision. Record
the blocker in the owning Spec Task and continue independent approved work.
Do not rephrase commands or use wrappers to evade a refusal or budget limit.

###### Evidence

The active Spec and Task record inputs, role, owned paths, approvals,
verification plan, risks, and rollback before execution begins.

###### Verification

Confirm every checked item resolves to a current path and that the selected
role and applicable Scope Gate, Authorization Gate, or Integration Gate match
the planned mutation.

##### Limits

This policy names no automated mechanism for rules without a named mechanism
in Mechanisms.

#### Ownership

##### Owner

The Governance Architect writes this policy, as its front matter records.
The active Spec and Task record the preflight evidence before execution
begins, as Enforcement states.
This policy names no separate reviewer or approver for itself beyond the
amendment basis under Authority.

##### Review Triggers

The front matter `version` and `updated` fields identify the current revision.
This policy records no separate migration or adoption step.

###### Related Documents

- [Role activation](./role-activation.md)
- [Approval boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [SDLC Gates](../../docs/00.workspace/03.process/0007-sdlc-gates.md)
- [Postflight](../../docs/00.workspace/04.quality/0004-postflight.md)

## 적용과 확인

### 적용 방법

Application: [Rules](#rules).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [Related Documents](#related-documents).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
