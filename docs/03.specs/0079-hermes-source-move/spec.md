---
title: "Move the Hermes source here"
version: "1.0.2"
type: "sdlc/spec"
status: "approved"
owner: "System Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0079"
initial_authorization: "SPEC-0079-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Move the Hermes source here

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Make this repository the only source of the Hermes plugin, its shared modules, the Attester and the Publisher.

System Architect owns the decision and the boundary, Developer the moved code and its tests, and Platform Engineer the hosted checks and the release, under the user's instruction received on 2026-12-23.

###### Owning Requirements

Apply [Research Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md).

##### Consumers

The plugin on the Windows server, the Attester on the Linux server, and `hy-home.docker` (A), which will pin a tag of this repository.

#### Scope

##### In Scope

- The decision, the requirement and the architecture text that name the owner of the source.
- The files of groups A, B, C and F in the [plan of A](https://github.com/buenhyden/hy-home.docker/blob/a25cc96/docs/03.specs/0005-hermes-source-move/plan.md), with their tests.
- The build, `source-lock.json`, `REUSE.toml`, the hosted checks and the product version rule.
- One tag with a plugin bundle, an Attester archive and the SHA-256 of both.

##### Out of Scope

- The n8n workflow, the Gateway, the routes, the systemd units and the alert rules. They stay in A.
- Any change to what the plugin submits or what the Attester signs.
- Keys, tokens and accounts.
- The installation on either server and the removal in A.
- The removal of the Publisher.

#### Behavior Contract

##### Inputs and Outputs

- Input: one commit of A that the Task names. Every moved file is copied from it, except `tools.py` and the Windows tests, whose version here is kept.
- Output: a build that reads only this repository, and a tag that carries both components.
- The plugin bundle keeps its 20 members. The build and the verifier compare them with a fixed list of names, so no Attester module can take the place of another member.
- Each difference between the new bundle and `v0.4.11` has a reason in the Task.

##### Failure Behavior

A moved test that fails, or a difference that nobody can explain, stops the move before the handover. ADR-0031 defines the handover. After it A keeps a frozen copy for rollback until it removes the files.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | One copy of each file | Git trees of both repositories | Bytes, not behavior | WU3 | V-002 |
| CHK-003 | Every moved test runs on its system | Hosted jobs | No real submission or signature | WU3, WU4 | V-003 |
| CHK-004 | The tag is reproducible and explained | Release files | No installation | WU4 | V-004 |
| CHK-005 | The build and the tests need no file of A | Offline build and test run | Local and hosted | WU3 | V-005 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | ADR-0031, the requirement and the architecture description name this repository as the source, and ADR-0031 is accepted with a current adopter | REQ-0002-FR-0003 |
| AC-0002 | Each moved file has one authoritative copy, and the frozen copy in A has the same bytes, except the files whose difference the Task lists | REQ-0002-FR-0002 |
| AC-0003 | Every moved test passes on its system at the merge and on the commit to be tagged, and the bundle check refuses an Attester module | REQ-0002-NFR-0002 |
| AC-0004 | Two builds of the tag give the same plugin bundle and Attester archive, and each difference from `v0.4.11` is explained | REQ-0002-FR-0001 |
| AC-0005 | The build and the tests of both components read no file of A | REQ-0002-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators and review | [Owning Task](01.tasks/tsk-0001-hermes-source-move.md) |
| V-002 | AC-0002 | File counts and hashes of both repositories | Automated comparison and review | [Owning Task](01.tasks/tsk-0001-hermes-source-move.md) |
| V-003 | AC-0003 | Hosted Windows and Linux jobs | Automated tests and security review | [Owning Task](01.tasks/tsk-0001-hermes-source-move.md) |
| V-004 | AC-0004 | Two builds and the list of differences | Automated comparison and review | [Owning Task](01.tasks/tsk-0001-hermes-source-move.md) |
| V-005 | AC-0005 | A build and a test run without a copy of A | Automated run and review | [Owning Task](01.tasks/tsk-0001-hermes-source-move.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0002-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0002-FR-0002 | AD-0001 | AC-0002 | V-002 |
| REQ-0002-FR-0003 | AD-0001 | AC-0005 | V-005 |
| REQ-0002-NFR-0002 | AD-0001 | AC-0003 | V-003 |
| REQ-0002-FR-0001 | AD-0001 | AC-0004 | V-004 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the disposition for these requirements.

###### Historical and Navigation

Follows the cancelled SPEC-0043, which imported the plugin files under a pin from A. Git history keeps it at `7b86687`.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption requirements](../../01.requirements/0002-producer-local-adoption.md) | Owning requirement for the source and the bundle. |
| implements | [Keep the canonical Hermes source here](../../02.architecture/02.decisions/0031-canonical-hermes-source.md) | The decision that this package carries out. |

### 외부 근거

- [Hermes Source Move of hy-home.docker](https://github.com/buenhyden/hy-home.docker/blob/a25cc96/docs/03.specs/0005-hermes-source-move/spec.md)
- Stage 99 Document Registry (`docs/99.templates/registry.json`)
