---
title: "A06 hooks plan"
version: "1.1.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0053-PLAN-0001"
parent_ids: ["SPEC-0053"]
initial_authorization: "SPEC-0053-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A06 hooks plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

Deliver the Antigravity hook adapter, 3-provider hook capability registry, active `PROVIDER-ANTIGRAVITY` ownership binding, and passing unit/CLI tests.

##### Constraints

Keep `observed_live: false` until observed in an installed Antigravity host, never emit permission escalation keys, and preserve existing Claude/Codex hooks.

###### Risks and Mitigations

A live Antigravity host could send the command in a form other than the documented `CommandLine`. The adapter then denies every terminal command. Remove the entry in `.agents/hooks.json` to recover, and correct the key.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

Work runs in `.worktrees/a06-hooks` on branch `feat/a06-hooks` from `main` (`1f18778`).

PR #15 (`SPEC-0052`, `1f18778`) merged into `main`.

##### Shared Resources

`.agents/governance/README.md`, `docs/99.templates/01.contracts/governance-ownership.json`, `scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `antigravity-hook-adapter.py`, `hook-capability-registry.json`, activate `PROVIDER-ANTIGRAVITY`, add `test_antigravity_hook_adapter.py`, update READMEs, author `SPEC-0053`, and after the scope change of 2026-12-24 deny an unreadable command and remove the generation fencing | none | Platform Engineer | `scripts/harness/antigravity-hook-adapter.py`, `.agents/governance/hook-capability-registry.json`, `.agents/governance/README.md`, `docs/99.templates/01.contracts/governance-ownership.json`, `.agents/governance/provider-support.md`, `scripts/README.md`, `tests/template_contract/runtime/test_antigravity_hook_adapter.py`, `docs/03.specs/0053-a06-hooks/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0053-TSK-0001](01.tasks/tsk-0001-a06-hooks.md) |

##### Dependency Edges

Adapter, capability registry, ownership activation, tests, and `SPEC-0053` land in one clean commit. The scope change of 2026-12-24 is a second, separate PR.

###### Change and Rollback

Revert the commit of the PR concerned.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit and CLI tests pass | `test_antigravity_hook_adapter.py` | Local Python | After edits | V-001 |
| CHK-002 | Ownership, inventory, and contracts pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_antigravity_hook_adapter.py`, `docs_ownership.py`, `contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0053-TSK-0001](01.tasks/tsk-0001-a06-hooks.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Provider Support](../../../.agents/governance/provider-support.md) | State the adapter and its limits | V-002 | [SPEC-0053-TSK-0001](01.tasks/tsk-0001-a06-hooks.md) |

###### Durable Meaning

`.agents/governance/hook-capability-registry.json` owns the 3-provider hook capability matrix; `scripts/harness/antigravity-hook-adapter.py` implements the Antigravity native hook protocol.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A06 Antigravity hook adapter and 3-provider hook capability registry](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A06 Antigravity hook adapter and 3-provider hook capability registry](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A06-HOOKS.md`, `D06`)
