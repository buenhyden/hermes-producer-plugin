---
title: "Implement A06-HOOKS Antigravity adapter and capability registry"
version: "1.0.2"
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
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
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

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target is an index and states no rule. Provider Support states the adapter, its registration and its limits.
- **Later change.** SPEC-0077 (PR #53) registered the adapter and moved the delivery decision to the Claude guard. A force push to a work branch is no longer denied, so that part of the Behavior Contract in the Spec describes PR #16 only.
- **Contract of the receipt.** The row now names the adapter, because Provider Support does not state the capability registry.
- **Open finding.** `main()` of the adapter passes no store identity or writer generation, so only the unit test uses the generation fencing.
- **Open finding.** The adapter allows a call when the command is under a key that it does not know. The payload of a live host has not been observed.
- **Limit of the first evidence.** Some decisions name more checks than their rows ran, and no row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Antigravity hook adapter unit and CLI tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_antigravity_hook_adapter.py` | 0 | PASS | 4/4 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Governance ownership (`PROVIDER-ANTIGRAVITY` active) and script inventory | Local Windows Python 3.13 | `python -X utf8 scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Contracts, paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-23 after the change: the parent of `59371dffe5ab0daa2fe475ab433dd6437a1beb47` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_antigravity_hook_adapter.py` | 1 | FAIL | The adapter does not exist | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-23: the same tests on `59371dffe5ab0daa2fe475ab433dd6437a1beb47` | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_antigravity_hook_adapter.py` | 0 | PASS | All 4 tests passed | true | EVD-0004 |
| EVD-0006 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0007 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #16 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: `main()` cannot reach the generation fencing, and an unknown command key is allowed | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally. GitHub shows 7 successful checks on PR #16. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0005 | Hook adapter unit and CLI tests passed (4/4). The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0002 | undecided | pending | EVD-0002 | Ownership (`PROVIDER-ANTIGRAVITY` active) and script inventory passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0006 | Readiness, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. The review does not approve the implementation, so the package cannot be completed before the defects are resolved or the user decides otherwise. PR #16 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Antigravity hook adapter, its registration and its limits | `.agents/governance/provider-support.md` | Hook table | 7b86687ed736d2b8acd9d94c806feea9e1229b78 | yes | PASS | none | Final approval of the user |

##### Next Owner

Platform Engineer completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A06 hooks plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A06-HOOKS.md`, `D06`)
