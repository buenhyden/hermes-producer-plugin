---
title: "Implement A06-HOOKS Antigravity adapter and capability registry"
version: "1.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-24"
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
3. On 2026-12-24, changed the adapter to deny a terminal call whose command it cannot read, removed the generation fencing from it, and corrected the tests, the Spec, the Plan, Provider Support and `scripts/README.md`.

##### Blockers and Decisions

Live host Antigravity hook invocation remains explicitly `observed_live: false` until observed in an installed Antigravity runtime.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target is an index and states no rule. Provider Support states the adapter, its registration and its limits.
- **Later change.** SPEC-0077 (PR #53) registered the adapter and moved the delivery decision to the Claude guard. A force push to a work branch is no longer denied, so that part of the Behavior Contract in the Spec describes PR #16 only.
- **Contract of the receipt.** The row now names the adapter, because Provider Support does not state the capability registry.
- **Scope change, on the decision of the user of 2026-12-24.** The generation fencing leaves the adapter, because `main()` never passed a store identity. A call whose command is missing, empty, not a string, under an unknown key or given under two keys is denied.
- **Known risk.** The payload of a live host has not been observed. The [hook documentation](https://antigravity.google/docs/hooks) shows the command under `CommandLine`, which the adapter reads. If a host sends another form, every terminal command is denied; remove the entry in `.agents/hooks.json` to recover.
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
| EVD-0008 | AC-0001 | WU1 | automated | RED: the adapter of `cdedbfb05ef9e690c16e50c9bd89a41585b28b8d` with the new test | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 1 | FAIL | Nine forms of an unreadable command were allowed | true | none |
| EVD-0009 | AC-0001 | WU1 | automated | GREEN: the same tests on the changed adapter | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 0 | PASS | All 11 tests passed | true | EVD-0008 |
| EVD-0010 | AC-0001; AC-0002; AC-0003 | WU1 | automated | The documents, runtime, workspace and profiles test modules on `cdedbfb05ef9e690c16e50c9bd89a41585b28b8d` with the change, before the edits of this Task, without the two modules that need the shared pool | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 156 modules passed; 1919 tests, 86 skipped. On Windows, `docs_ownership.py`, `script-inventory`, `paths`, `contracts --mode registry`, `cross-links`, `runtime.py contracts`, Ruff and Prettier passed | true | EVD-0007 |
| EVD-0011 | AC-0001 | WU1 | review | EVD-0004, EVD-0005, EVD-0008 and EVD-0009, repeated in a clone on 2026-12-24 | Independent security reviewer, read-only | review | n/a | PASS | All four results were reproduced: nine failures and 11 passes for the new tests, a missing adapter and 4 passes for the first ones | true | none |
| EVD-0012 | AC-0001; AC-0002; AC-0003 | WU1 | review | The findings of EVD-0007 against the change of EVD-0010, read on 2026-12-24 | Independent security reviewer, read-only | review | n/a | PASS | Approve; both defects are resolved, and so is the advice on a call with two command keys | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally. GitHub shows 7 successful checks on PR #16. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004. EVD-0009 resolves EVD-0008. The independent review in EVD-0011 covers EVD-0004 and EVD-0005. The independent review in EVD-0011 covers EVD-0008 and EVD-0009. EVD-0010 resolves EVD-0007. The independent review in EVD-0012 covers EVD-0007 and EVD-0010.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0009; EVD-0012 | The adapter tests passed (11/11). The user changed this criterion on 2026-12-24; the final approval of the user is open | none | Platform Engineer | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0010; EVD-0012 | Ownership (`PROVIDER-ANTIGRAVITY` active) and script inventory passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0006; EVD-0010; EVD-0012 | Readiness, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |

##### Remaining Conditions

The final approval of the user. PR #16 merged this package.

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
