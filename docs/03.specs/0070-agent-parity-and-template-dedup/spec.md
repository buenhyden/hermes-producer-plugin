---
title: "Align agent models and remove duplicated document sections"
version: "1.1.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0070"
initial_authorization: "SPEC-0070-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Align agent models and remove duplicated document sections

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Give each model class the same tier and effort in Claude, Codex and Antigravity, remove sections and headings that repeat in the forms and the documents that use them, and correct agent-facing text that no longer matches the repository.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, AI agents, and every reader of a governed document.

#### Scope

##### In Scope

- The class tables of the three providers, the rule that keeps them equal, and the generated agents.
- WORKSPACE-DOCUMENT-CORE 1.2.0, its validators, the Markdown forms and the documents that carry the outer.
- Stale or conflicting statements in policies, roles, Skills, knowledge, prompts, hooks metadata and READMEs.

The user closed the open work of this repository. Pull request 40 delivered the changes of this package. The remaining run of `test_parallel_dispatch` is no longer planned.

- Scope change on 2026-12-24: the user withdrew AC-0002. It was never accepted.
- Scope change on 2026-12-24: AC-0001 ends with this package. The user had accepted it.
- Scope change on 2026-12-24: AC-0003 ends with this package. The user had accepted it.

##### Out of Scope

- Changing a prohibition, an approval gate or a permission.
- Rewriting closed Spec Packages or archived records.

#### Behavior Contract

##### Inputs and Outputs

Follows PR #39 (`18c2c22`). Locked `producer/` files and `source-lock.json` stay unchanged.

- A class maps to one tier and one effort for all three providers.
- A document needs only `본문과 규칙`; any other outer section appears only with its own content, in the registered order.
- A document valid under 1.1.1 stays valid unless an outer section only links back into the same document, that is, holds self links and at most three other words.

##### Failure Behavior

A class that differs between providers fails `test_provider_parity`. A section that only links back into its own document fails with `DOC_COMMON_DOCUMENT`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | Every contract module runs without a failure on Linux | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | Class tiers and efforts match across providers, and generated agents match their sources | Worktree repository | Local repository | Before commit | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The changed-path validation passes with the corrected documents | REQ-0001-FR-0003 |
| AC-0002 | The contract suite passes on Linux with the new form edition | REQ-0001-NFR-0001 |
| AC-0003 | Tier and effort match for each class, and the 36 generated agents match their sources | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |
| V-002 | AC-0002 | Each contract module exits 0 on Linux | Automated tests | [Owning Task](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |
| V-003 | AC-0003 | The parity test and the projection check exit 0 | Automated tests | [Owning Task](01.tasks/tsk-0001-agent-parity-and-template-dedup.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Continues the agent-surface update of SPEC-0068 and SPEC-0069, merged in PRs #38 and #39.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |
