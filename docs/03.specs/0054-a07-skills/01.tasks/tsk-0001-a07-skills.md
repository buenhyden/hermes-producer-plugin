---
title: "Implement A07-SKILLS discovery contract and boundary guard"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-14"
layer: "specs"
artifact_id: "SPEC-0054-TSK-0001"
parent_ids: ["SPEC-0054-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A07-SKILLS discovery contract and boundary guard

## 문서 개요

### 목적과 독자

This Task records the A07-SKILLS (11/19) implementation changes, selective verification evidence, and handoff to `A08-QUALITY-GIT` (12/19) for [SPEC-0054](../spec.md).

### 책임과 적용 범위

Platform Engineer owns this task record and handoff.

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a07-skills` on branch `feat/a07-skills` from `main` (`59371df`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0054-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Platform Engineer executes WU1 under the user's explicit sequential derived governance instruction.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0054-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0054 | docs/03.specs/0054-a07-skills/spec.md | User instruction (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0054-PLAN-0001 | docs/03.specs/0054-a07-skills/plan.md | User instruction | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `.agents/governance/skill-discovery-contract.json` (`1.0.0`) documenting Antigravity direct `.agents/skills` reuse (`reuse_canonical: true`, `duplicate_copy_forbidden: true`, `observed_live: false`), forbidden foreign keys (`disable-model-invocation`, `explicit-only`), uninstalled external creator skills (`anthropic-skills:skill-creator`, `ecc:skill-create`: `NOT_RUN`), and blueprint mappings to existing canonical skills.
2. Implemented `scripts/lib/skill_discovery_guard.py`, added 4 unit tests in `tests/template_contract/runtime/test_skill_discovery_guard.py`, and updated `.agents/governance/README.md` (`4.0.4`), `scripts/README.md` (`3.2.15`), `docs/03.specs/README.md` (`8.0.19`), and `docs/99.templates/registry.json` (`SPEC = 54`).

##### Blockers and Decisions

`anthropic-skills:skill-creator` and `ecc:skill-create` are not installed in this environment and remain recorded as `installed: false` (`NOT_RUN`); Antigravity live skill discovery remains `observed_live: false`.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Skill discovery guard unit tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_skill_discovery_guard.py` | 0 | PASS | 4/4 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Live skill discovery guard, inventory, and contracts | Local Windows Python 3.13 | `python -X utf8 scripts/lib/skill_discovery_guard.py` | 0 | PASS | `skill_discovery_guard: OK` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally; hosted CI will confirm full-history and Linux/Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Skill discovery guard unit tests passed (4/4) | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002 | Live guard, script inventory, and contracts passed | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003 | Readiness, ruff, and Prettier passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | 3-provider skill discovery contract | .agents/governance/README.md | Documents index (`4.0.4`) | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges A07-SKILLS after hosted CI passes and hands off to `A08-QUALITY-GIT` (12/19).

## 적용과 확인

### 적용 방법

Track all A07-SKILLS verification evidence and handoff conditions in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A07 skills plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A07-SKILLS.md`, `D06`)
