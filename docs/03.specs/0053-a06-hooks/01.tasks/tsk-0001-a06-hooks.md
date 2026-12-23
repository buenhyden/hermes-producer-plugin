---
title: "Implement A06-HOOKS Antigravity adapter and capability registry"
version: "1.0.1"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0053-TSK-0001"
parent_ids: ["SPEC-0053-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A06-HOOKS Antigravity adapter and capability registry

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0053-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a06-hooks` on branch `feat/a06-hooks` from `main` (`1f18778`).

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0053-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0053 | docs/03.specs/0053-a06-hooks/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0053-PLAN-0001 | docs/03.specs/0053-a06-hooks/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Implemented `scripts/harness/antigravity-hook-adapter.py` enforcing strict JSON parsing (`<= 1 MiB`, no duplicate keys), generation/state fencing, `PreToolUse` allow/deny on forbidden delivery commands (`git push --force`, `-f`, `gh pr merge --admin`) without permission escalation keys, `{}` on `PostToolUse`, and `{"decision": "stop"}` on `Stop`.
2. Created `.agents/governance/hook-capability-registry.json` (`1.0.0`, `observed_live: false`), activated `PROVIDER-ANTIGRAVITY` in `docs/99.templates/01.contracts/governance-ownership.json`, updated `.agents/governance/README.md` (`4.0.3`) and `scripts/README.md` (`3.2.14`), and added `tests/template_contract/runtime/test_antigravity_hook_adapter.py`.

##### Blockers and Decisions

Live host Antigravity hook invocation remains explicitly `observed_live: false` until observed in an installed Antigravity runtime.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Antigravity hook adapter unit and CLI tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_antigravity_hook_adapter.py` | 0 | PASS | 4/4 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Governance ownership (`PROVIDER-ANTIGRAVITY` active) and script inventory | Local Windows Python 3.13 | `python -X utf8 scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Contracts, paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally; hosted CI will confirm full-history and Linux/Windows portability checks on the PR.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001 | Hook adapter unit and CLI tests passed (4/4) | Platform Engineer | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002 | Ownership (`PROVIDER-ANTIGRAVITY` active) and script inventory passed | Platform Engineer | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003 | Readiness, ruff, and Prettier passed | Platform Engineer | Platform Engineer | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | 3-provider hook capability registry | .agents/governance/README.md | Documents index (`4.0.3`) | pending PR commit | yes | PASS | Platform Engineer | Pending PR merge |

##### Next Owner

Platform Engineer merges A06-HOOKS after hosted CI passes and hands off to `A07-SKILLS` (11/19).

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A06 hooks plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A06-HOOKS.md`, `D06`)
