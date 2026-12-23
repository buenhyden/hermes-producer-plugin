---
title: "A09 runners bots plan"
version: "1.0.1"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0056-PLAN-0001"
parent_ids: ["SPEC-0056"]
initial_authorization: "SPEC-0056-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A09 runners bots plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

Deliver `.github/dependency-policy.json`, `scripts/lib/dependency_cooldown.py`, and 5 passing unit/CLI tests enforcing D08 cooldown tiers and bot trust boundaries.

##### Constraints

Keep `self_hosted_registered: false`, never allow security 0-day to imply auto-merge, and fail closed on untrusted release timestamps.

###### Risks and Mitigations

None; declarative policy and pure evaluator helper.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

Work runs in `.worktrees/a09-runners-bots` on branch `feat/a09-runners-bots` from `main` (`5afca02`).

PR #18 (`SPEC-0055`, `5afca02`) merged into `main`.

##### Shared Resources

`scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `.github/dependency-policy.json`, `dependency_cooldown.py`, `test_dependency_cooldown.py`, update READMEs/registry, and author `SPEC-0056` | none | Platform Engineer | `.github/dependency-policy.json`, `scripts/lib/dependency_cooldown.py`, `scripts/README.md`, `tests/template_contract/runtime/test_dependency_cooldown.py`, `docs/03.specs/0056-a09-runners-bots/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0056-TSK-0001](01.tasks/tsk-0001-a09-runners-bots.md) |

##### Dependency Edges

Policy, evaluator, tests, README updates, and `SPEC-0056` land in one clean commit.

###### Change and Rollback

Revert the single PR commit cleanly.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit and CLI tests pass | `test_dependency_cooldown.py` | Local Python | After edits | V-001 |
| CHK-002 | Inventory and contracts pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_dependency_cooldown.py`, `contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0056-TSK-0001](01.tasks/tsk-0001-a09-runners-bots.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Docs Governance | [Scripts & Utilities](../../../scripts/README.md) | Register `lib/dependency_cooldown.py` (`3.2.17`) | V-002 | [SPEC-0056-TSK-0001](01.tasks/tsk-0001-a09-runners-bots.md) |

###### Durable Meaning

`.github/dependency-policy.json` owns the repository dependency cooldown and runner boundary parameters; `scripts/lib/dependency_cooldown.py` evaluates them deterministically.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A09 runner boundary, dependency cooldown policy, and bot trust guard](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A09 runner boundary, dependency cooldown policy, and bot trust guard](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A09-RUNNERS-BOTS.md`, `D08`)
