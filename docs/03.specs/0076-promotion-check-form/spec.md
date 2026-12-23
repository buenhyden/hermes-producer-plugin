---
title: "Read the current Plan form in the promotion check"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0076"
initial_authorization: "SPEC-0076-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Read the current Plan form in the promotion check

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

A Task whose work is accepted can reach `completed`: the promotion check reads the Plan form that current Spec Packages use.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Owners who complete a Task, and the readiness and document checks that call the promotion check.

#### Scope

##### In Scope

- `scripts/lib/plan_promotion.py`, its caller in `scripts/lib/task_promotion.py`, and their contract test.
- The completion of the Tasks of SPEC-0071, SPEC-0072, SPEC-0074 and SPEC-0075.

##### Out of Scope

- The stages that a package may promote into. Documentation Protocol states that a Registry-realized contract is promoted to the Stage 00, 01 or 02 rule that delegates it, so a target in Stage 99 stays rejected.
- The common document contract, the forms and the Registry definitions.
- The Tasks of SPEC-0068, SPEC-0069, SPEC-0070 and SPEC-0073, which have other open conditions.

#### Behavior Contract

##### Inputs and Outputs

The check still accepts every form that it accepted before. For a current Plan it also reads:

- a Spec-local origin such as `AC-0001`;
- a target written as one relative link, resolved from the folder of the Plan;
- a receipt Task written as a link to its own file under `01.tasks/`;
- `HEAD` as the end of the reachability test, when a common Task records no Final candidate.

##### Failure Behavior

An absolute path, a URL, a path outside the repository, a missing target, or a Task link whose file is another Task is a finding. The target commit must be an ancestor of `HEAD`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The promotion check accepts the current Plan form and rejects a broken row | Synthetic package | Local repository | Before commit | V-002 |
| CHK-003 | The contract modules that use the promotion check pass on Linux | Worktree repository | Local repository | Before merge | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | The changed-path validation passes with the corrected documents | REQ-0001-FR-0003 |
| AC-0002 | The promotion check accepts the current Plan form, rejects a broken row, and keeps the result of every earlier form | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-promotion-check-form.md) |
| V-002 | AC-0002 | The promotion module exits 0, and the tests of the current form fail on the former code | Automated tests | [Owning Task](01.tasks/tsk-0001-promotion-check-form.md) |
| V-003 | AC-0002 | The contract modules that use the check exit 0 on Linux | Automated tests | [Owning Task](01.tasks/tsk-0001-promotion-check-form.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Follows SPEC-0075. The Tasks of SPEC-0071, SPEC-0072 and SPEC-0074 name this package as the change that let them complete.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |
