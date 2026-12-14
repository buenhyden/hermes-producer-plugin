---
title: "A07 3-provider skill discovery contract and boundary guard"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0054"
initial_authorization: "SPEC-0054-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# A07 3-provider skill discovery contract and boundary guard

## 문서 개요

### 목적과 독자

This Spec defines the A07-SKILLS (11/19) implementation in `hermes-producer-plugin` (`main`): adopting `.agents/governance/skill-discovery-contract.json` (`1.0.0`) and implementing `scripts/lib/skill_discovery_guard.py` with unit tests to preserve the 13 canonical `.agents/skills/*/SKILL.md` skills for Antigravity reuse without duplicating skill copies or leaking foreign provider keys.

### 책임과 적용 범위

Platform Engineer owns `scripts/lib/skill_discovery_guard.py` and its unit tests; Governance Architect owns `.agents/governance/skill-discovery-contract.json`.

## 내용 계약

### 입력과 전제

Follows `SPEC-0053` (`A06-HOOKS`, `59371df`). Preserves the 13 canonical `.agents/skills/` definitions and explicitly records that `anthropic-skills:skill-creator` and `ecc:skill-create` are not installed (`NOT_RUN`).

### 본문과 규칙

#### Overview

##### Goal

Deliver a declarative 3-provider skill discovery contract and deterministic guard verifying canonical `.agents/skills/` reuse by Antigravity, zero duplicate/shadowing skill names, rejection of foreign provider keys (`disable-model-invocation`, `explicit-only`) in canonical `SKILL.md` frontmatter, valid blueprint-to-skill owner mappings, and positive/negative/missing-tool trigger evaluation.

###### Owning Requirements

Apply the skill discovery and governance rules in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Platform Engineer, Governance Architect, and subsequent quality/cutover stages (`A08`–`A13`).

#### Scope

##### In Scope

Scope: `.agents/governance/skill-discovery-contract.json`, `.agents/governance/README.md` (`4.0.4`), `scripts/lib/skill_discovery_guard.py`, `scripts/README.md` (`3.2.15`), `tests/template_contract/runtime/test_skill_discovery_guard.py`, `SPEC-0054`, `docs/03.specs/README.md` (`8.0.19`), and `docs/99.templates/registry.json` (`SPEC = 54`).

##### Out of Scope

Excludes live Antigravity host skill loading (`observed_live: false`), claiming installation of `anthropic-skills:skill-creator` or `ecc:skill-create`, adding redundant skills, and P17 cutover.

#### Behavior Contract

##### Inputs and Outputs

`skill_discovery_guard.py` loads `.agents/governance/skill-discovery-contract.json`, scans `.agents/skills/*/SKILL.md`, checks frontmatter `name`/`description`, duplicate names, forbidden foreign provider keys, and blueprint owner targets, and exposes `evaluate_skill_trigger` for positive/negative/missing-tool boundary checks.

##### Failure Behavior

Returns structured `SkillFinding` diagnostics (`MISSING_CANONICAL_ROOT`, `MISSING_SKILL_MD`, `INVALID_FRONTMATTER`, `DUPLICATE_SKILL_NAME`, `FOREIGN_PROVIDER_KEY`, `MISSING_BLUEPRINT_OWNER`) and exits nonzero on violations.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | Skill discovery guard unit tests pass | `tests/template_contract/runtime/test_skill_discovery_guard.py` | Local Python | After edits | V-001 |
| CHK-002 | Live guard CLI, script inventory, and document contracts pass | Changed files | Local repository | Before push/PR | V-002 |
| CHK-003 | Ruff, Prettier, paths, doc-readiness, and lifecycle transitions pass | Changed files | Local repository | Before push/PR | V-003 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `skill_discovery_guard.py` passes all 4 unit tests covering live 13 skills, foreign provider key rejection, duplicate/missing-owner rejection, and trigger boundaries | REQ-0001-FR-0003 |
| AC-0002 | `.agents/governance/skill-discovery-contract.json`, `scripts/README.md`, and `docs/03.specs/README.md` pass `script-inventory` and `contracts` | REQ-0001-FR-0003 |
| AC-0003 | Selective path, formatting, readiness, and lifecycle-transition checks exit 0 | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | `test_skill_discovery_guard.py` passes all 4 tests | Unit tests | `tests/template_contract/runtime/test_skill_discovery_guard.py` |
| V-002 | AC-0002 | `skill_discovery_guard.py`, `workspace.py script-inventory`, and `contracts --mode paths` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a07-skills.md) |
| V-003 | AC-0003 | `workspace.py paths`, `ruff`, `prettier`, `doc-readiness`, and `lifecycle_events.range_findings` exit 0 | Selective CLI checks | [Owning Task](01.tasks/tsk-0001-a07-skills.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |
| REQ-0001-FR-0003 | AD-0001 | AC-0003 | V-003 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for `REQ-0001-FR-0003`.

###### Historical and Navigation

This package records the A07-SKILLS (11/19) implementation in `hermes-producer-plugin`.

## 적용과 확인

### 적용 방법

Execute WU1 in [A07 skills plan](plan.md) inside `.worktrees/a07-skills` and record observed evidence in [SPEC-0054-TSK-0001](01.tasks/tsk-0001-a07-skills.md).

### 확인 기준

All selective unit, inventory, contract, formatting, readiness, and lifecycle-transition checks must exit 0.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for skill governance. |
| implements | [Governed Skills Catalog](../../../.agents/skills/README.md) | Canonical skills catalog preserved by this contract. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A07-SKILLS.md`, `D06-hooks-skills.md`)
