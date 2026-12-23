---
title: "Remove outer sections that repeat the body"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Docs Governance"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0073"
initial_authorization: "SPEC-0073-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Remove outer sections that repeat the body

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Finish the clean-up that SPEC-0070 began: a form or a document states each kind of content once, in its body, and a heading does not give the same title in Korean and in English.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, AI agents, and every reader of a governed document.

#### Scope

##### In Scope

- The Markdown forms under `docs/99.templates/02.templates/`.
- The Spec, Plan and Task documents, which SPEC-0070 left out, and the four product documents that carry all outer sections.
- The bilingual headings of the PR template, the security policy and the two issue forms.
- One test that finds a repeated section.

##### Out of Scope

- The common document contract, the Registry form definitions and the validators.
- Evidence rows, decisions and approvals in existing Tasks, and archived records.
- Workflow and job names, because check settings and run history refer to them.
- Forms whose document type has no current document, except where a body section repeats an outer one.

#### Behavior Contract

##### Inputs and Outputs

Follows PR #43 (`3cc92c5`). WORKSPACE-DOCUMENT-CORE stays at 1.2.0, which already makes these sections optional.

- A form offers an outer section only when its body has no section for the same content.
- A form whose type has current documents offers no purpose, scope, input, use or check section that none of them uses.
- `관련 문서` stays wherever it holds typed relations, because the relation reader reads only that section.
- Text that only the removed section held moves into the matching body section.
- The policy forms name the subheadings that every current policy uses.

##### Failure Behavior

A form or a governed document that repeats an outer section in its body fails `test_outer_section_twins`. The test reads no Spec Package, because tests may not depend on live ones; the same function was run on the packages by hand.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | No form or current document repeats an outer section in its body | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The document contract modules run on Linux without a new failure | Worktree repository | Local repository | Before merge | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The changed-path validation passes with the corrected documents | REQ-0001-FR-0003 |
| AC-0002 | No form or current document repeats an outer section in its body, and the contract modules show no new failure | REQ-0001-NFR-0001 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-outer-section-dedup.md) |
| V-002 | AC-0002 | The new test exits 0, and the Task records the same check of the Spec Packages | Automated tests | [Owning Task](01.tasks/tsk-0001-outer-section-dedup.md) |
| V-003 | AC-0002 | The contract modules exit 0 on Linux, or fail as on `main` | Automated tests | [Owning Task](01.tasks/tsk-0001-outer-section-dedup.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Continues SPEC-0070, merged in PR #40.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |
