---
title: "Repair the derived contract suite and the Claude agent template"
version: "1.1.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0069"
initial_authorization: "SPEC-0069-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Repair the derived contract suite and the Claude agent template

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Make every failure of the contract suite in this repository mean a real defect, and give each Claude subagent an explicit instruction to follow its canonical role.

Governance Architect owns the template, Platform Engineer the scripts, and QA Inspector the contract tests, under the user's instructions of 2026-12-22.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, AI agents, and users of the documentation build.

#### Scope

##### In Scope

- The contract modules that still failed on Linux at `0c0ed11`, and the defects they expose.
- The Claude agent adapter template and the 18 agents generated from it.
- Four environment notes in `scripts/AGENTS.md`.

The user closed the open work of this repository. Pull requests 39, 41 and 52 delivered the changes of this package. The remaining run of two contract modules is no longer planned.

- Scope change on 2026-12-24: the user withdrew AC-0002. It was never accepted.
- Scope change on 2026-12-24: AC-0001 ends with this package. The user had accepted it.
- Scope change on 2026-12-24: AC-0003 ends with this package. The user had accepted it.

##### Out of Scope

- Running release preparation or bootstrap here: both refuse a derived workspace.
- Removing template-only scripts that have no consumer here.

#### Behavior Contract

##### Inputs and Outputs

Follows PR #38 (`0c0ed11`), which left about 28 contract modules failing. Locked `producer/` files and `source-lock.json` stay unchanged.

- Each generated Claude agent tells its reader to read and follow the linked role file.
- `ws.sh docs` validates documents without failing on the shared identity module's relative import.
- The Stage 01 README index matches the output of its generator.
- A test that needs a template identity, a template document or an absent tool is skipped with that reason. The template repository still runs the first two kinds.

##### Failure Behavior

A skip applies only when `.project-template.json` declares a derived workspace, or when the named tool is missing.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | Every contract module runs without a failure on Linux, and each skip names what is absent | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The generated agents match their template | Worktree repository | Local repository | Before commit | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The changed-path validation passes with the new notes and index | REQ-0001-FR-0003 |
| AC-0002 | The contract suite has no failure on Linux, without a weakened assertion | REQ-0001-NFR-0001 |
| AC-0003 | Each Claude agent carries the role instruction and matches its template | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md) |
| V-002 | AC-0002 | Each contract module exits 0 on Linux | Automated tests | [Owning Task](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md) |
| V-003 | AC-0003 | The projection check exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-NFR-0001 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Continues the test repair of SPEC-0068, merged in PR #38.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
