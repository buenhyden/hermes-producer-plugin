---
title: "A09 runner boundary and dependency cooldown policy"
version: "1.1.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0056"
initial_authorization: "SPEC-0056-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A09 runner boundary and dependency cooldown policy

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

This Spec defines the A09-RUNNERS-BOTS (13/19) implementation in `hermes-producer-plugin` (`main`): adopting `.github/dependency-policy.json` (`1.0.0`) as the declaration of the D08 cooldown tiers (`7/7/14/0/2`) and the runner boundary (`self_hosted_registered: false`).

Deliver the machine-readable `.github/dependency-policy.json` contract (`patch/minor 7d`, `major 14d`, `security 0d` immediate review without auto-merge, `trusted 1-3d` default `2d`, `self_hosted_registered: false`). A reviewer applies it before the merge; no script checks it.

###### Owning Requirements

Apply the runner and dependency security rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer and the reviewer of a dependency update.

#### Scope

##### In Scope

Scope: `.github/dependency-policy.json`, `scripts/README.md` (`3.2.17`), `SPEC-0056`, `docs/03.specs/README.md` (`8.0.21`), and `docs/99.templates/registry.json` (`SPEC = 56`).

Scope change on 2026-12-24, approved by the user: `scripts/lib/dependency_cooldown.py` had known defects and no caller outside its test. The module and its test are deleted and leave AC-0001. The policy file stays.

##### Out of Scope

Excludes registering or claiming self-hosted runners (`self_hosted_registered: false`), modifying GitHub account billing/settings, or skipping `T03-PROJECT-INTAKE` (excluded as Template-only).

#### Behavior Contract

##### Inputs and Outputs

Follows `SPEC-0055` (`A08-QUALITY-GIT`, `5afca02`). Preserves existing GitHub-hosted CI workflows without claiming unregistered self-hosted runners.

`.github/dependency-policy.json` declares the cooldown days, the trusted range and the runner boundary. [GitHub Repository Governance](../../00.workspace/03.process/0004-github-repository-governance.md) states how a reviewer applies them.

##### Failure Behavior

Nothing stops a merge before its cooldown ends. The reviewer refuses it under GitHub Repository Governance.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The policy file declares the values of AC-0001 | `.github/dependency-policy.json` | Local repository | After policy edits | V-001 |
| CHK-002 | Script inventory, delivery metadata, and document contracts pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `.github/dependency-policy.json` (`1.0.0`) declares patch and minor 7 days, major 14 days, security 0 days, trusted 1 to 3 days with a default of 2, and `self_hosted_registered: false` | REQ-0001-FR-0003 |
| AC-0002 | `.github/dependency-policy.json`, `scripts/README.md`, and `docs/03.specs/README.md` pass `script-inventory` and `contracts` | REQ-0001-FR-0003 |
| AC-0003 | Selective path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | A read of the policy file shows the values | Selective CLI check and review | [Owning Task](01.tasks/tsk-0001-a09-runners-bots.md) |
| V-002 | AC-0002 | `workspace.py script-inventory` and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a09-runners-bots.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a09-runners-bots.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A09-RUNNERS-BOTS (13/19) implementation in `hermes-producer-plugin`.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for runner and dependency governance. |
| implements | [GitHub Repository Governance](../../00.workspace/03.process/0004-github-repository-governance.md) | Repository security and governance policy. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A09-RUNNERS-BOTS.md`, `D08-runners-dependency-bots.md`)
