---
title: "Implement A04A-MEMORY-LAYOUT 3-DB contract and resolver"
version: "1.0.4"
type: "sdlc/task"
status: "completed"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0051-TSK-0001"
parent_ids: ["SPEC-0051-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A04A-MEMORY-LAYOUT 3-DB contract and resolver

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0051-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a04a-memory-layout` on branch `feat/a04a-memory-layout` from `main` (`6632fea`).

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0051-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0051 | docs/03.specs/0051-a04a-memory-layout/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0051-PLAN-0001 | docs/03.specs/0051-a04a-memory-layout/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `.agents/governance/shared-memory-contract.json` (`2.0.0`) declaring the canonical 3-DB `.workspace-memory/` layout (`memory.sqlite3`, `capture.sqlite3`, `analysis.sqlite3`, `identity.json`), `temporary_root = ".workspace/**"`, `worktree_root = ".worktrees"`, 5 lowercase states, allowed transitions, 3 providers (`codex`, `claude`, `antigravity`), and single `generation` field.
2. Implemented `scripts/lib/memory_layout.py` providing `resolve_layout`, `validate_state_transition`, `check_target_collision` (`TARGET_COLLISION`), and `plan_generation_rotation`.
3. Bound `SHARED-MEMORY-LAYOUT` (`active`) in `governance-ownership.json`, updated `.agents/governance/README.md` (`4.0.2`) and `scripts/README.md` (`3.2.12`), and added `tests/template_contract/runtime/test_memory_layout.py`.

##### Blockers and Decisions

No blocking conflicts. Legacy `_workspace/**` remains untouched until final stage consumption.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target is an index and states no rule. The Workspace Control Plane description has stated the three-store layout since PR #24. The state transitions are only in `shared-memory-contract.json`.
- **Correction.** The commit set `temporary_root` to the folder name without the wildcard. SPEC-0060 changed the contract value to `.workspace/**` and also changed this record and the Spec. They keep that form, because the path check rejects the bare folder name in a document.
- **Open finding.** `scripts/lib/memory_layout.py` has no caller outside its test.
- **Limit of the first evidence.** EVD-0002 ran no script inventory, and EVD-0003 ran neither ruff nor Prettier, although the decisions name them. No row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Layout resolver, state transitions, and collision tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_memory_layout.py` | 0 | PASS | 3/3 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Governance ownership and script inventory | Local Windows Python 3.13 | `python -X utf8 scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Contracts, paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-23 after the change: the parent of `639208263f08b20902cba9fc72adb9c35cd1e750` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_memory_layout.py` | 1 | FAIL | The module under test does not exist | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-23: the same tests on `639208263f08b20902cba9fc72adb9c35cd1e750` | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_memory_layout.py` | 0 | PASS | All 3 tests passed | true | EVD-0004 |
| EVD-0006 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0007 | AC-0001; AC-0002 | WU1 | review | The commit of PR #14 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve: the missing caller does not block | true | none |
| EVD-0008 | AC-0001 | WU1 | review | EVD-0004 and EVD-0005, reproduced on 2026-12-23 in clones | Independent code reviewer | review | n/a | PASS | Before the commit the module is missing and the run exits 1; at the commit all 3 tests pass. The reviewer ran Linux, the rows ran on Windows | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally. GitHub shows 7 successful checks on PR #14. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004. The independent review in EVD-0008 covers EVD-0004 and EVD-0005.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0005; EVD-0007; EVD-0008 | 3-DB layout contract (`2.0.0`), resolver, transitions, and `TARGET_COLLISION` passed. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0007 | Ownership and script inventory passed. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003; EVD-0006 | Readiness, ruff, and Prettier passed. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |

##### Remaining Conditions

None. On 2026-12-23 the user gave the final approval of SPEC-0051 and accepted the open findings in Blockers and Decisions as they are.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Shared memory 3-DB layout contract (`2.0.0`) | `docs/00.workspace/02.architecture/01.descriptions/0001-workspace-control-plane.md` | Data and state table | 97e51979603984f97bdc9e1fcd62a21a2c051973 | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04A memory layout plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04A-MEMORY-LAYOUT.md`, `D16`)
