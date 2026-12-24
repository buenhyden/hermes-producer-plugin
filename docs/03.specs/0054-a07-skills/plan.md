---
title: "A07 skills plan"
version: "1.1.0"
type: "sdlc/plan"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0054-PLAN-0001"
parent_ids: ["SPEC-0054"]
initial_authorization: "SPEC-0054-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A07 skills plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

Deliver the 3-provider skill discovery contract, deterministic guard helper, and passing unit tests while preserving the 13 canonical skills without duplication.

##### Constraints

Keep `observed_live: false` for Antigravity live loading, record `anthropic-skills:skill-creator` and `ecc:skill-create` as `installed: false` (`NOT_RUN`), and never copy foreign provider keys into canonical `SKILL.md`.

###### Risks and Mitigations

None; read-only guard validates existing canonical skills cleanly.

###### Escalation

Escalate any unexpected check failure to the user.

#### Dependencies

##### Prerequisites

Work runs in `.worktrees/a07-skills` on branch `feat/a07-skills` from `main` (`59371df`).

PR #16 (`SPEC-0053`, `59371df`) merged into `main`.

##### Shared Resources

`.agents/governance/README.md`, `scripts/README.md`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Add `skill-discovery-contract.json`, `skill_discovery_guard.py`, `test_skill_discovery_guard.py`, update READMEs/registry, author `SPEC-0054`, and after the scope change of 2026-12-24 read the frontmatter as YAML and remove the trigger evaluation and the unchecked copy ban | none | Platform Engineer | `.agents/governance/skill-discovery-contract.json`, `.agents/governance/README.md`, `scripts/lib/skill_discovery_guard.py`, `scripts/README.md`, `tests/template_contract/runtime/test_skill_discovery_guard.py`, `docs/03.specs/0054-a07-skills/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` | AC-0001; AC-0002; AC-0003 | V-001; V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0054-TSK-0001](01.tasks/tsk-0001-a07-skills.md) |

##### Dependency Edges

Contract, guard, tests, and `SPEC-0054` land in one clean commit. The scope change of 2026-12-24 is a second, separate PR.

###### Change and Rollback

Revert the commit of the PR concerned.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Unit tests pass | `test_skill_discovery_guard.py` | Local Python | After edits | V-001 |
| CHK-002 | Live guard CLI, inventory, and contracts pass | Changed files | Local repository | After edits | V-002 |
| CHK-003 | Paths, ruff, Prettier, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | After commit | V-003 |

##### Selected Checks

Run `unittest` on `test_skill_discovery_guard.py`, `skill_discovery_guard.py`, `contracts --mode registry`, `contracts --mode paths`, `workspace.py paths`, `script-inventory`, `ruff`, `prettier`, `readiness.py doc-readiness`, and `lifecycle_events.range_findings`.

##### Evidence Plan

Record every executed command, exit code, and result in [SPEC-0054-TSK-0001](01.tasks/tsk-0001-a07-skills.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none |

###### Durable Meaning

`.agents/governance/skill-discovery-contract.json` owns the 3-provider skill discovery boundary and blueprint-to-skill mapping.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A07 3-provider skill discovery contract and boundary guard](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A07 3-provider skill discovery contract and boundary guard](spec.md) | Direct parent Spec. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A07-SKILLS.md`, `D06`)
