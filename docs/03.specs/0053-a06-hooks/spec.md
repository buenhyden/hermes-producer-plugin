---
title: "A06 Antigravity hook adapter and 3-provider hook capability registry"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0053"
initial_authorization: "SPEC-0053-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A06 Antigravity hook adapter and 3-provider hook capability registry

## 문서 개요

### 목적과 독자

This Spec defines the A06-HOOKS (10/19) implementation in `hermes-producer-plugin` (`main`): implementing `scripts/harness/antigravity-hook-adapter.py`, adopting `.agents/governance/hook-capability-registry.json`, and activating `PROVIDER-ANTIGRAVITY` in `governance-ownership.json`.

### 책임과 적용 범위

Platform Engineer owns `scripts/harness/antigravity-hook-adapter.py` and its unit tests; Governance Architect owns `.agents/governance/hook-capability-registry.json`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0052` (`A05-PARALLEL-ROLES`, `1f18778`). Preserves existing Claude/Codex hooks and Git hooks without modifying user global settings.

### 본문과 규칙

#### Overview

##### Goal

Deliver a strict-JSON Antigravity native hook adapter (`PreToolUse` allow/deny without permission escalation, `PostToolUse` `{}`, `Stop` `{"decision": "stop"}`, generation fencing) and a 3-provider hook capability registry, activating `PROVIDER-ANTIGRAVITY` in `governance-ownership.json`.

###### Owning Requirements

Apply the hook and provider boundary rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, `scripts/validation/docs_ownership.py`, and subsequent skill/quality stages (`A07`–`A08`).

#### Scope

##### In Scope

Scope: `scripts/harness/antigravity-hook-adapter.py`, `.agents/governance/hook-capability-registry.json`, `.agents/governance/README.md` (`4.0.3`), `docs/99.templates/01.contracts/governance-ownership.json` (`PROVIDER-ANTIGRAVITY` active), `scripts/README.md` (`3.2.14`), `tests/template_contract/runtime/test_antigravity_hook_adapter.py`, `SPEC-0053`, `docs/03.specs/README.md` (`8.0.18`), and `docs/99.templates/registry.json` (`SPEC = 53`).

##### Out of Scope

Excludes live host Antigravity hook firing (`observed_live: false` until observed on an installed host), modifying user global provider config, and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

`antigravity-hook-adapter.py` reads up to 1 MiB of strict JSON (no duplicate keys), normalizes the event via `memory_state_guard.normalize_antigravity_event`, enforces store state/generation fencing, denies `git push --force` / `-f` / `gh pr merge --admin` on `PreToolUse`, never emits `auto_approve` or `permissionOverrides`, returns `{}` on `PostToolUse`, returns `{"decision": "stop"}` on `Stop`, and emits pure JSON on stdout.

##### Failure Behavior

Reject malformed JSON, oversized payloads, duplicate keys, legacy `gemini-cli` events, stale generations, and forbidden delivery commands with `{"decision": "deny", "reason": "..."}` on `PreToolUse`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Hook adapter unit and CLI subprocess tests pass | `tests/template_contract/runtime/test_antigravity_hook_adapter.py` | Local Python | After edits | V-001 |
| CHK-002 | `docs_ownership.py` (`PROVIDER-ANTIGRAVITY` active), `script-inventory`, and `contracts` pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Ruff, Prettier, paths, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `antigravity-hook-adapter.py` passes all 4 unit/CLI tests covering allow/deny, malformed/duplicate JSON, stale generation, empty `PostToolUse`, and `Stop` | REQ-0001-FR-0003 |
| AC-0002 | `hook-capability-registry.json` and `governance-ownership.json` (`PROVIDER-ANTIGRAVITY` active) pass `docs_ownership.py` and `script-inventory` | REQ-0001-FR-0003 |
| AC-0003 | Selective contract, path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_antigravity_hook_adapter.py` passes all 4 tests | Unit and CLI tests | `tests/template_contract/runtime/test_antigravity_hook_adapter.py` |
| V-002 | AC-0002 | `docs_ownership.py`, `workspace.py script-inventory`, and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a06-hooks.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a06-hooks.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A06-HOOKS (10/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A06 hooks plan](plan.md) inside `.worktrees/a06-hooks` and record observed evidence in [SPEC-0053-TSK-0001](01.tasks/tsk-0001-a06-hooks.md).

### 확인 기준

All selective unit, ownership, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for hook governance. |
| implements | [Provider Support Matrix](../../../.agents/governance/provider-support.md) | Provider support authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A06-HOOKS.md`, `D06-hooks-skills.md`, `D03-native-providers-brief-sandbox.md`)
