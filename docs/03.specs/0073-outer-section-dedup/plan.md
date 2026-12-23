---
title: "Outer section deduplication plan"
version: "1.1.0"
type: "sdlc/plan"
status: "approved"
owner: "Docs Governance"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0073-PLAN-0001"
parent_ids: ["SPEC-0073"]
initial_authorization: "SPEC-0073-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Outer section deduplication plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

A reader finds each kind of content under one heading, in the forms and in the documents that use them.

##### Constraints

Keep evidence rows, decisions, approvals and every fact that only a removed section held.

###### Risks and Mitigations

A scripted removal can drop real content. List every removed sentence that its document no longer holds, and read that list before the commit.

###### Escalation

Stop and report a change that would alter an approval, a result or a policy meaning.

#### Dependencies

##### Prerequisites

Work runs on branch `docs/template-outer-dedup` from `main` (`3cc92c5`), on the user's instruction of 2026-12-23.

##### Shared Resources

`docs/**`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/SECURITY.md`, `.github/ISSUE_TEMPLATE/**` and `tests/template_contract/documents/**`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Forms and documents without repeated sections or bilingual headings | none | Docs Governance | `docs/**`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/SECURITY.md`, `.github/ISSUE_TEMPLATE/**` | AC-0001 | V-001 |
| WU2 | A test that finds a repeated section | WU1 | QA Inspector | `tests/template_contract/documents/**` | AC-0002 | V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0073-TSK-0001](01.tasks/tsk-0001-outer-section-dedup.md) |
| WU2 | [SPEC-0073-TSK-0001](01.tasks/tsk-0001-outer-section-dedup.md) |

##### Dependency Edges

WU2 depends on WU1.

###### Change and Rollback

Revert through a new PR.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | No form or current document repeats an outer section in its body | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The document contract modules run on Linux without a new failure | Worktree repository | Local repository | Before merge | V-003 |

##### Selected Checks

Every member of the changed validation profile, the new test, and the contract modules on Linux.

##### Evidence Plan

Record commands and results in [SPEC-0073-TSK-0001](01.tasks/tsk-0001-outer-section-dedup.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Documentation Protocol](../../00.workspace/03.process/0002-documentation-protocol.md) | Forms and the documents that use them | V-002 | [SPEC-0073-TSK-0001](01.tasks/tsk-0001-outer-section-dedup.md) |

###### Durable Meaning

Documentation Protocol section 4 (R83) holds the lasting rule, and the Stage 99 README explains how the forms apply it. The first target was the Stage 99 README. It changed on 2026-12-23, because a package promotes into the Stage 00, 01 or 02 rule and not into Stage 99.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Remove outer sections that repeat the body](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Remove outer sections that repeat the body](spec.md) | Direct parent Spec. |
