---
title: "Delete the unused helpers and cancel their Specs"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0078"
initial_authorization: "SPEC-0078-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Delete the unused helpers and cancel their Specs

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Remove four helper modules that no code outside their own tests called, and cancel and remove five Spec Packages: the four that introduced those modules, and SPEC-0043, a draft whose duties current documents hold.

Platform Engineer writes every file of this change. The Task assigns the files whose default writer is another role.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers and AI agents.

#### Scope

##### In Scope

- `native_parallel_coordinator.py`, `selective_quality_gate.py`, `provider_observability.py` and `cutover_readiness.py` in `scripts/lib/`, with their four test modules.
- The rows for them in `scripts/README.md` and two passages of Workspace Maintenance.
- The folders of SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058, and every link to them.
- The criteria of SPEC-0059 that named the four modules and their tests.

##### Out of Scope

- `question_budget.py` and other helpers of SPEC-0044 to SPEC-0067.

#### Behavior Contract

##### Inputs and Outputs

- No remaining code, hook or workflow changes. Four direct commands and four test modules are gone.
- The Task records the disposition of each criterion of the five packages. Git history keeps the packages at `7b86687`.

##### Failure Behavior

A remaining caller fails the import or the script inventory check.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | No tracked file outside Stage 03 names a deleted module | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | No document links to a removed package | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The governance modules that SPEC-0059 keeps pass | Worktree repository | Local repository | Before commit | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The four modules and their tests are gone, and no current document outside Stage 03 names them | REQ-0001-FR-0003 |
| AC-0002 | The five packages are gone, each file restores byte for byte from `7b86687` on `origin/main`, and no document links to them | REQ-0001-FR-0003 |
| AC-0003 | SPEC-0059 names no deleted module in its criteria or checks, and its remaining checks pass | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | The search finds no name, and the contract modules pass on Linux | Search and contract tests | [Owning Task](01.tasks/tsk-0001-cancel-unused-helpers.md) |
| V-002 | AC-0002 | The restored files equal the originals, and the link check exits 0 | Restore comparison and link check | [Owning Task](01.tasks/tsk-0001-cancel-unused-helpers.md) |
| V-003 | AC-0003 | The nine remaining modules pass | Contract tests | [Owning Task](01.tasks/tsk-0001-cancel-unused-helpers.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
