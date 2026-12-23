---
title: "Unused helper removal plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0078-PLAN-0001"
parent_ids: ["SPEC-0078"]
initial_authorization: "SPEC-0078-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Unused helper removal plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

The four unused helpers and the five cancelled packages are gone, and no current document needs them.

##### Constraints

Change no other module, and remove a package only after its files restore byte for byte.

###### Risks and Mitigations

A caller could name a module in a form that the search misses. The contract modules run on Linux without the files.

###### Escalation

Stop and report a remaining caller or a check that needs a new policy decision.

#### Dependencies

##### Prerequisites

Work runs on branch `chore/cancel-unused-specs` from `main` (`7b86687`).

User instruction received on 2026-12-23: cancel SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058, delete the four unused modules of the last four Specs with their tests, correct the related documents, and merge to main with a separate PR.

User instruction received on 2026-12-23: SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058 have no legal, audit or recovery reason to be kept, so delete their five document folders; take the four deleted modules and their tests out of the criteria of SPEC-0059; exempt the module deletion from the RED record; and merge this with the module deletion to main in a separate PR.

##### Shared Resources

`scripts/README.md` and `docs/03.specs/README.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Delete the modules and correct the documents | none | Platform Engineer | `scripts/**`, `tests/template_contract/**`, `docs/00.workspace/06.maintenance/0001-workspace-maintenance.md` | AC-0001 | V-001 |
| WU2 | Remove the five packages and rewire their links | WU1 | Platform Engineer | `docs/03.specs/**`, `docs/01.requirements/0002-producer-local-adoption.md`, `docs/02.architecture/02.decisions/0030-pinned-shared-inputs.md`, `docs/05.operations/03.runbooks/0001-producer-release-and-rollback.md`, `docs/99.templates/registry.json` (issued SPEC number) | AC-0002 | V-002 |
| WU3 | Narrow the criteria of SPEC-0059 | WU1 | Platform Engineer | `docs/03.specs/0059-a13-accept/**` | AC-0003 | V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0078-TSK-0001](01.tasks/tsk-0001-cancel-unused-helpers.md) |
| WU2 | [SPEC-0078-TSK-0001](01.tasks/tsk-0001-cancel-unused-helpers.md) |
| WU3 | [SPEC-0078-TSK-0001](01.tasks/tsk-0001-cancel-unused-helpers.md) |

##### Dependency Edges

WU2 and WU3 follow from the deletion in WU1.

###### Change and Rollback

Revert through a new PR. Git history keeps the modules and the packages at `7b86687`.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | No tracked file outside Stage 03 names a deleted module | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | No document links to a removed package | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The governance modules that SPEC-0059 keeps pass | Worktree repository | Local repository | Before commit | V-003 |

##### Selected Checks

Every member of `bash scripts/ws.sh validate --profile changed --base HEAD`, and the contract modules on Linux.

##### Evidence Plan

Record commands and results in [SPEC-0078-TSK-0001](01.tasks/tsk-0001-cancel-unused-helpers.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none |

###### Durable Meaning

This package adds no durable rule.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Delete the unused helpers and cancel their Specs](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Delete the unused helpers and cancel their Specs](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
