---
title: "Implement A03-NATIVE provider matrix and question budget"
version: "1.1.2"
type: "sdlc/task"
status: "completed"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0049-TSK-0001"
parent_ids: ["SPEC-0049-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A03-NATIVE provider matrix and question budget

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0049-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a03-native` on branch `feat/a03-native` from `main` (`50c825d`).

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0049-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0049 | docs/03.specs/0049-a03-native/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0049-PLAN-0001 | docs/03.specs/0049-a03-native/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `.agents/governance/interaction-policy.json` (`schema_version: "2.0.0"`) setting `max_questions_per_task = 5`, `budget_scope = "task"`, `count_question_items_not_calls = true`, `on_exhausted = "block_affected_mutations"`, and `plain_text_bypass = false`.
2. Implemented `scripts/lib/question_budget.py` enforcing atomic item reservation, semantic deduplication of answered items, idempotent retry, conservative `unknown` state conservation, explicit `confirmed_not_emitted` release, and locked persistence via `workspace_platform`.
3. Updated `.agents/governance/provider-support.md` (`8.2.2 -> 8.3.0`) adding Antigravity (`provider_id: antigravity`) separately from legacy `gemini-cli`, preserving Claude/Codex surfaces, and marking live Antigravity hook/sandbox runtime as `NOT_RUN`.
4. Added `INTERACTION-POLICY` (`active`) to `docs/99.templates/01.contracts/governance-ownership.json`, registered `lib/question_budget.py` in `scripts/README.md` (`3.2.10`), and added `tests/template_contract/runtime/test_question_budget.py`.
5. On 2026-12-24, deleted `scripts/lib/question_budget.py` and `tests/template_contract/runtime/test_question_budget.py`, and took the module out of the Spec, the Plan, `governance-ownership.json` and `scripts/README.md`.
6. On 2026-12-24, withdrew the question budget: deleted `.agents/governance/interaction-policy.json`, its ownership entry and its row in `.agents/governance/README.md`, and took it out of the Spec and the Plan.

##### Blockers and Decisions

Live Antigravity hook loading, PreToolUse deny behavior, and OS terminal sandbox enforcement remain `NOT_RUN` until observed in an installed Antigravity runtime (`A06-HOOKS`).

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Limit of the promotion.** Provider Support states the Antigravity matrix.
- **Defects removed with the module.** The review found three: `transition` could return used budget, `load` and `save` locked each call and not the whole cycle, and `from_dict` trusted the limit in the file.
- **Question budget withdrawn, on the decision of the user of 2026-12-24.** The ownership entry named Provider Support as the owner of a rule that the document never stated, and no script enforced the values. The policy file and the entry are deleted, which closes that finding. AC-0001 keeps its ID and now records the withdrawal.
- **Module deleted, on the decision of the user of 2026-12-24.** The coordinator of SPEC-0052 was its only caller, and PR #54 deleted it. Restore the module with a revert of PR #70.
- **Limit of EVD-0010.** Its result covers the 156 modules that passed. The other two failed on `main` before this change too, as SPEC-0070-TSK-0001 and SPEC-0073-TSK-0001 record. EVD-0009 to EVD-0012 describe the tree before the withdrawal.
- **Effect on SPEC-0059.** Its accepted run covers nine test modules, one of them the deleted test. That package is completed, so its criteria stay as accepted; eight of the nine modules remain.
- **RED.** The deletion adds no behavior, so it has no failing test of its own. EVD-0005 and EVD-0006 describe the deleted test.
- **Limit of the first evidence.** EVD-0004 ran only document readiness, although the decision on AC-0003 also names inventory, ruff and Prettier. No row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Question budget unit tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_question_budget.py` | 0 | PASS | 6/6 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Governance ownership check including `INTERACTION-POLICY` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0003 | AC-0002 | WU1 | automated | Stage 99 Registry and changed docs | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode paths --path .agents/governance/provider-support.md --path docs/03.specs/README.md --path scripts/README.md --path docs/03.specs/0049-a03-native/spec.md --path docs/03.specs/0049-a03-native/plan.md --path docs/03.specs/0049-a03-native/01.tasks/tsk-0001-a03-native.md` | 0 | PASS | `validated=6`, `diagnostics=0` | true | none |
| EVD-0004 | AC-0003 | WU1 | automated | Script inventory, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | RED, observed on 2026-12-23 after the change: the parent of `9085a912161874b7248d16fcbb29cb9effeaa846` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_question_budget.py` | 1 | FAIL | The module under test does not exist | true | none |
| EVD-0006 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-23: the same tests on `9085a912161874b7248d16fcbb29cb9effeaa846` | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_question_budget.py` | 0 | PASS | All 6 tests passed | true | EVD-0005 |
| EVD-0007 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0008 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #12 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: the refund path, the lost update, the unbound ledger and the missing caller | true | none |
| EVD-0009 | AC-0001; AC-0002; AC-0003 | WU1 | automated | `8e64d971223177113a1a6101f41618596a1ba334` with the module deleted and the criteria narrowed, before the edits of this Task | Windows, Python 3.12 | `python scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0`. `script-inventory`, `contracts --mode registry`, `cross-links` and Prettier also passed | true | EVD-0008 |
| EVD-0010 | AC-0003 | WU1 | automated | The documents, runtime, workspace and profiles test modules on the tree of EVD-0009 | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 156 of 158 modules passed; 1918 tests, 94 skipped. `test_parallel_dispatch` and `test_parallel_codex_standin` failed, because two reservations of other work occupy the shared pool | true | none |
| EVD-0011 | AC-0001 | WU1 | review | EVD-0005 and EVD-0006, repeated in a clone on 2026-12-24 | Independent reviewer, read-only | review | n/a | PASS | Both results were reproduced: an import error on the parent, and 6 passing tests on the commit | true | none |
| EVD-0012 | AC-0001; AC-0002; AC-0003 | WU1 | review | The findings of EVD-0008 against the tree of EVD-0009, read on 2026-12-24 | Independent reviewer, read-only | review | n/a | PASS | Approve; the four defects are gone with the module. The open finding on the ownership entry stays | true | none |
| EVD-0013 | AC-0001; AC-0002; AC-0003 | WU1 | automated | `89d8ff5fcf99865d6f7a015885d996f21fee795d` with the change that withdraws the question budget, before the completion of this Task | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | The pre-commit hook passed. `git grep` finds no trace of the rule in the folders of V-001. `docs_ownership.py`, `script-inventory`, `paths`, `contracts --mode registry` and `cross-links` passed | true | EVD-0008 |
| EVD-0014 | AC-0003 | WU1 | automated | The documents, runtime, workspace and profiles test modules on the tree of EVD-0013, without the two modules that need the shared pool | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 156 modules passed; 1918 tests, 86 skipped | true | none |
| EVD-0015 | AC-0001; AC-0002; AC-0003 | WU1 | review | The findings of EVD-0008 against the change of EVD-0013, read on 2026-12-24 | Independent reviewer, read-only | review | n/a | PASS | Approve; the defects left with the module and the ownership finding with its entry. Provider Support still documents Antigravity | true | none |

##### Resolution Links

EVD-0001 through EVD-0004 verify all changed policy, code, ownership, inventory, formatting, and readiness checks locally. GitHub shows 7 successful checks on PR #12. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0006 resolves EVD-0005. The independent review in EVD-0011 covers EVD-0005 and EVD-0006. EVD-0009 resolves EVD-0008: the deletion removes the defects. The independent review in EVD-0012 covers EVD-0008 and EVD-0009. EVD-0013 observes the later withdrawal and also resolves EVD-0008. The independent review in EVD-0015 covers EVD-0008 and EVD-0013.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0013; EVD-0015 | No current policy, contract, script or test declares the budget. The user accepted it on 2026-12-24 | Repository owner | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0013; EVD-0015 | Provider Support documents Antigravity separately from legacy `gemini-cli`. The user accepted it on 2026-12-24 | Repository owner | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0013; EVD-0014; EVD-0015 | The selected checks passed. The user accepted it on 2026-12-24 | Repository owner | Governance Architect | none |

##### Remaining Conditions

None. On 2026-12-24 the user gave the final approval of SPEC-0049.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Antigravity provider matrix and legacy `gemini-cli` boundary | `.agents/governance/provider-support.md` | Native File Support (`8.3.0`) | 9085a912161874b7248d16fcbb29cb9effeaa846 | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A03 native provider plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A03-NATIVE.md`, `D03-native-providers-brief-sandbox.md`)
