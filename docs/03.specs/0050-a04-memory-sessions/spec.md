---
title: "A04 Antigravity hook event check and normalization"
version: "1.1.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0050"
initial_authorization: "SPEC-0050-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A04 Antigravity hook event check and normalization

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

This Spec defines the A04-MEMORY-SESSIONS (7/19) implementation in `hermes-producer-plugin` (`main`): the check and normalization of Antigravity hook events.

Implement `scripts/lib/memory_state_guard.py` as the event check of the Antigravity hook adapter.

###### Owning Requirements

Apply the memory and session governance boundaries in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer and `scripts/harness/antigravity-hook-adapter.py`.

#### Scope

##### In Scope

Scope: `scripts/lib/memory_state_guard.py`, `tests/template_contract/runtime/test_memory_state_guard.py`, `scripts/README.md` (`3.2.11`), `SPEC-0050`, `docs/03.specs/README.md` (`8.0.15`), and `docs/99.templates/registry.json` (`SPEC = 50`).

Scope change on 2026-12-24, approved by the user: the store states, the write fencing, the read-only database inspection and the candidate TTL had known defects or no caller outside the tests. They are deleted with their tests and leave AC-0001. `check_target_collision` in `scripts/lib/memory_layout.py` was the only caller of the inspection, and only its test called it, so it is deleted too.

##### Out of Scope

Excludes `A04A-MEMORY-LAYOUT` 3-DB migration and `_workspace/**` path migration, live Antigravity runtime observation, and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

Follows `SPEC-0049` (`A03-NATIVE`, `9085a91`).

`normalize_antigravity_event` maps official Antigravity events with canonical workspace root matching and nullable unobserved fields.

##### Failure Behavior

Reject legacy Gemini CLI events (`BeforeAgent`, `BeforeTool`), unknown events, and unmatched workspace roots with `StoreGuardError`.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The Antigravity event test passes | `tests/template_contract/runtime/test_memory_state_guard.py` | Local Python | After runtime edits | V-001 |
| CHK-002 | Script inventory, ruff format, Prettier, contracts, and doc-readiness pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Single-commit lifecycle transitions pass with zero diagnostics | `9085a91..HEAD` | Local Git | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `memory_state_guard.py` normalizes a valid Antigravity hook event, and refuses a legacy Gemini CLI event, an unknown event and an unmatched workspace root | REQ-0001-FR-0003 |
| AC-0002 | `scripts/README.md` (`3.2.11`) and `docs/03.specs/README.md` (`8.0.15`) pass script inventory and contract checks | REQ-0001-FR-0003 |
| AC-0003 | Ruff, Prettier, doc-readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_memory_state_guard.py` passes | Unit tests | `tests/template_contract/runtime/test_memory_state_guard.py` |
| V-002 | AC-0002 | `workspace.py script-inventory`, `contracts --mode registry`, and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a04-memory-sessions.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a04-memory-sessions.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A04-MEMORY-SESSIONS (7/19) implementation in `hermes-producer-plugin`.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for memory/session safety boundaries. |
| implements | [Memory and Context](../../../.agents/governance/memory-and-context.md) | Memory and context governance authority. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04-MEMORY-SESSIONS.md`, `D04-shared-memory-sessions.md`, `D16-memory-layout-workspace-migration.md`)
