---
title: "Antigravity push guard plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0077-PLAN-0001"
parent_ids: ["SPEC-0077"]
initial_authorization: "SPEC-0077-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Antigravity push guard plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

Antigravity has a registered delivery guard, and the policy states what it does not cover.

##### Constraints

Add no other hook, and keep the two delivery limits as strict as in the Claude guard.

###### Risks and Mitigations

A hook that denies a safe command would block work in Antigravity. The matcher names only `run_command`, and the test runs a safe command through the registered script.

###### Escalation

Stop and report a failing check or a change that needs a new policy decision.

#### Dependencies

##### Prerequisites

Work runs on branch `feat/antigravity-push-guard` from `main` (`0dff017`).

User instruction received on 2026-12-23: register the Antigravity push protection as separate work.

##### Shared Resources

`.agents/hooks.json`, `scripts/harness/antigravity-hook-adapter.py` and `.agents/governance/provider-support.md`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | State the registration and record the package | WU2 | Governance Architect | `.agents/README.md`, `.agents/governance/provider-support.md`, `docs/00.workspace/05.environment/0001-environment-readiness.md`, `README.md`, `docs/03.specs/**`, `docs/99.templates/registry.json` (issued SPEC number) | AC-0001 | V-001 |
| WU2 | Register the hook and test the registered command | none | Platform Engineer | `.agents/hooks.json`, `.agents/governance/hook-capability-registry.json`, `scripts/**`, `tests/template_contract/**` | AC-0002 | V-002 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0077-TSK-0001](01.tasks/tsk-0001-antigravity-push-guard.md) |
| WU2 | [SPEC-0077-TSK-0001](01.tasks/tsk-0001-antigravity-push-guard.md) |

##### Dependency Edges

WU1 describes the result of WU2.

###### Change and Rollback

Revert through a new PR. Removing `.agents/hooks.json` turns the guard off.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The registered command denies a push to `main` | Worktree repository | Local repository | Before commit | V-002 |

##### Selected Checks

Every member of `bash scripts/ws.sh validate --profile changed --base HEAD`, and the contract modules that read the changed files on Linux.

##### Evidence Plan

Record commands and results in [SPEC-0077-TSK-0001](01.tasks/tsk-0001-antigravity-push-guard.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0001 | Governance Architect | [Provider Support](../../../.agents/governance/provider-support.md) | none | V-001 | [SPEC-0077-TSK-0001](01.tasks/tsk-0001-antigravity-push-guard.md) |

###### Durable Meaning

Provider Support holds the lasting description; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Register the Antigravity push guard](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Register the Antigravity push guard](spec.md) | Direct parent Spec. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
