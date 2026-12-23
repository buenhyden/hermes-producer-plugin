---
title: "Shorten two policy rule index tables"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0075"
initial_authorization: "SPEC-0075-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Shorten two policy rule index tables

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Each rule table of the two policies that every session loads is an index: its Condition and Requirement cells name the rule, and the rule text below the table states it.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

AI agents, which load both policies at session entry, and the documents that cite their rule IDs.

#### Scope

##### In Scope

- The Condition and Requirement cells of the rule tables in [Approval Boundaries](../../00.workspace/04.quality/0001-approval-boundaries.md) and [Agent Bootstrap Governance](../../../.agents/governance/bootstrap.md).

##### Out of Scope

- The rule text, rule IDs, the Enforcement and Evidence cells, and the quoted user instructions.
- The common document contract, the forms and the Registry definitions of the table.
- Rule tables of the other policies.

#### Behavior Contract

##### Inputs and Outputs

The table keeps the five columns of the common contract. Condition states when the rule applies, and Requirement states what is allowed, required or forbidden. A cell points to the text where the detail is, and no rule changes its meaning.

##### Failure Behavior

A row that disagrees with the rule text is a defect of the row, because the text is canonical.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | Each index row agrees with the rule text, and the rule text is unchanged | Worktree repository | Local repository | Before commit | V-002 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The changed-path validation passes with the corrected documents | REQ-0001-FR-0003 |
| AC-0002 | Each index row agrees with the rule text, and the rule text is unchanged | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-policy-rule-index.md) |
| V-002 | AC-0002 | An independent reviewer compares each row with the text, and the diff touches only the two cells of each row and the front matter | Independent review | [Owning Task](01.tasks/tsk-0001-policy-rule-index.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Follows SPEC-0074, which shortened the prompt contracts.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |
