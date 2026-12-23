---
title: "Implement A03-NATIVE provider matrix and question budget"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-23"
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

##### Blockers and Decisions

Live Antigravity hook loading, PreToolUse deny behavior, and OS terminal sandbox enforcement remain `NOT_RUN` until observed in an installed Antigravity runtime (`A06-HOOKS`).

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Limit of the promotion.** Provider Support states the Antigravity matrix. No policy text states the question budget; only `.agents/governance/interaction-policy.json` holds its values.
- **Open defect.** `transition` in `scripts/lib/question_budget.py` lets a record go from `answered`, or from `unknown` through `reserved`, to `confirmed_not_emitted`, which returns used budget.
- **Open defect.** `load` and `save` lock each call and not the whole cycle, so two agents can lose an update.
- **Open defect.** `from_dict` trusts the limit and the states in the file, so nothing binds the ledger to the policy.
- **Open finding.** `governance-ownership.json` names Provider Support as the owner of the budget rule, which that document does not state.
- **No caller.** The coordinator of SPEC-0052 was the only caller. PR #54 deleted it, so only the test calls the module, and nothing enforces the budget at run time. The user decides whether to keep it.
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

##### Resolution Links

EVD-0001 through EVD-0004 verify all changed policy, code, ownership, inventory, formatting, and readiness checks locally. GitHub shows 7 successful checks on PR #12. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0006 resolves EVD-0005.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0006 | Task question budget (`2.0.0`, max 5) passed all 6 unit tests. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0003 | Provider Support Matrix `8.3.0` and `INTERACTION-POLICY` ownership validated. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0003 | undecided | pending | EVD-0004; EVD-0007 | Readiness, inventory, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. The review does not approve the implementation, so the package cannot be completed before the defects are resolved or the user decides otherwise. PR #12 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Antigravity provider matrix and legacy `gemini-cli` boundary | `.agents/governance/provider-support.md` | Native File Support (`8.3.0`) | 9085a912161874b7248d16fcbb29cb9effeaa846 | yes | PASS | none | Final approval of the user |

##### Next Owner

Governance Architect completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A03 native provider plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A03-NATIVE.md`, `D03-native-providers-brief-sandbox.md`)
