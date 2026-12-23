---
title: "Define the product version policy and settle open governance records"
version: "1.0.1"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0071"
initial_authorization: "SPEC-0071-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Define the product version policy and settle open governance records

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

State where the product version comes from, what a release tag means, and which acceptance decisions the user made.

Governance Architect owns the policy and the records, and SRE Ops the incident index, under the user's instruction of 2026-12-22.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers, AI agents, and the release producer.

#### Scope

##### In Scope

- [Versioning](../../00.workspace/03.process/0009-versioning.md): the product row, three rules and section 6.
- The postmortem decision sentence in the incident index, and the same decision in section 6 of the Documentation Protocol.
- Acceptance decisions and promotion receipts in the Tasks of SPEC-0068, SPEC-0069 and SPEC-0070.
- Four texts that kept a rule SPEC-0068 replaced: the store path in `scripts/README.md`, and the archive move in the Documentation Protocol index, the incident index and the template README.

##### Out of Scope

- Creating, moving or deleting a tag or a release.
- An automated check that compares a tag with the plugin manifest.
- A new SLO policy.

#### Behavior Contract

##### Inputs and Outputs

Follows PR #40 (`5646994`). Locked `producer/` files, `source-lock.json` and existing tags stay unchanged.

- A reader finds one source for the product version, `producer/hermes-plugin/plugin.yaml`, and one meaning for a release tag.
- The incident index cites only a rule that exists.
- Each decision names its evidence and the deciding owner.

##### Failure Behavior

A criterion with an open required failure stays pending.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The policy agrees with the plugin manifest, the lock and the existing tags | Worktree repository and its tags | Local repository | Before commit | V-002 |
| CHK-003 | Each accepted criterion has passed evidence and no open required failure | SPEC-0068, SPEC-0069 and SPEC-0070 Tasks | Local repository | Before commit | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Versioning states one source, one tag rule and one rule for local changes for the Producer product | REQ-0001-FR-0003 |
| AC-0002 | The incident index cites no missing policy | REQ-0001-FR-0003 |
| AC-0003 | The three Tasks record acceptance only for the criteria that their review and evidence support, and the other criteria stay pending with a reason | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0002 | Every member of the changed profile exits 0 | Automated validators | [Owning Task](01.tasks/tsk-0001-product-version-policy.md) |
| V-002 | AC-0001 | The manifest version and the version at each tag match the policy text | Comparison with Git | [Owning Task](01.tasks/tsk-0001-product-version-policy.md) |
| V-003 | AC-0003 | The document readiness check accepts the three Tasks | Automated validators | [Owning Task](01.tasks/tsk-0001-product-version-policy.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Settles items that the audit of SPEC-0070, merged in PR #40, left for the user.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
