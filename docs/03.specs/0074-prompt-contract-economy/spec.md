---
title: "Shorten and correct the prompt contracts"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0074"
initial_authorization: "SPEC-0074-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Shorten and correct the prompt contracts

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

The three prompt contracts state each rule once, in the words that change what a reader does, and agree with the scripts that they describe.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

AI agents that delegate, resume or draft a commit message, and the maintainers of those surfaces.

#### Scope

##### In Scope

- The four documents under `.agents/prompts/`.
- The draft that `scripts/harness/dispatch-subagent.sh` writes, and one test that compares it with the contract.

##### Out of Scope

- The handoff checker, the request hook, and the record formats that they accept.
- Roles, Skills, policies and approval rules.
- A measurement of model behavior with the new text.

#### Behavior Contract

##### Inputs and Outputs

Builds on SPEC-0073. The form `TPL-GOVERNANCE-PROMPT` and its seven sections stay.

- A rule that the checker enforces or that a linked owner states is not repeated, unless the reader needs it before the check runs.
- The handoff contract gives the fallback for a surface where the request hook returns nothing, which includes native Windows.
- The scoped task contract keeps one row for each field, and the dispatch draft lists the same fields.
- The commit message contract asks for a missing intent instead of letting the drafter invent it.

##### Failure Behavior

A dispatch draft that lacks a field of the scoped task contract fails `test_knowledge_prompt_consumption`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The dispatch draft lists every scoped task field | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The runtime contract modules run on Linux without a new failure | Worktree repository | Local repository | Before merge | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The changed-path validation passes with the corrected documents | REQ-0001-FR-0003 |
| AC-0002 | The dispatch draft lists every scoped task field, and the runtime contract modules show no new failure | REQ-0001-NFR-0001 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-prompt-contract-economy.md) |
| V-002 | AC-0002 | The prompt consumption module exits 0 | Automated tests | [Owning Task](01.tasks/tsk-0001-prompt-contract-economy.md) |
| V-003 | AC-0002 | The contract modules exit 0 on Linux, or fail as on `main` | Automated tests | [Owning Task](01.tasks/tsk-0001-prompt-contract-economy.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Follows SPEC-0072, which checked the other agent surfaces.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |
