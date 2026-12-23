---
title: "Execute prompt contract economy"
version: "1.0.3"
type: "sdlc/task"
status: "completed"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0074-TSK-0001"
parent_ids: ["SPEC-0074-PLAN-0001"]
initial_authorization: "SPEC-0074-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute prompt contract economy

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 and WU2 of [SPEC-0074-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `docs/prompt-contracts`, after PR #44.

###### Ownership

User instruction received on 2026-12-23: analyze the prompts under .agents/prompts, improve and update them, and consider token use, purpose, role and currency.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | medium | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | Four prompt documents, one script and one test | [SPEC-0074-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0074 | draft -> approved | User instruction received on 2026-12-23: analyze the prompts under .agents/prompts, improve and update them, and consider token use, purpose, role and currency | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0074-prompt-contract-economy/01.tasks/tsk-0001-prompt-contract-economy.md |
| SPEC-0074-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: analyze the prompts under .agents/prompts, improve and update them, and consider token use, purpose, role and currency | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0074-prompt-contract-economy/01.tasks/tsk-0001-prompt-contract-economy.md |
| SPEC-0074-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: analyze the prompts under .agents/prompts, improve and update them, and consider token use, purpose, role and currency | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0074-prompt-contract-economy/01.tasks/tsk-0001-prompt-contract-economy.md |

#### Execution Log

##### Work Performed

1. **WU1, handoff:** The contract fell from 13.7 to about 8.7 KB. The four full command lines became one table, and rules that the checker enforces or that SDLC and Memory and Context own are links. The fallback now covers a hook that returns nothing.
2. **WU1, scoped task:** The contract fell from 6.7 to about 5.0 KB. The two rows for excluded work are one row, and repeated limits are gone.
3. **WU1, commit message:** The contract fell from 4.0 to about 2.8 KB. The drafter asks for a missing intent, and attribution lines are outside the draft.
4. **WU1, index:** Each row says when to use the contract instead of repeating its title.
5. **WU2:** Six field labels of the contract had no match in the dispatch draft; the goal, the approval context, the redaction state and the source extent were absent. The draft now lists all twelve fields, and a test compares the two.

##### Blockers and Decisions

- The independent review found two false statements in the first draft: the binding procedure was limited to handoffs, and the Windows fallback waited for a report that never comes. Both are corrected.
- The script and its test are in scope because the script writes the prompt that `scoped-task.md` defines; the instruction names the contracts.
- `test_parallel_dispatch` and `test_parallel_codex_standin` were not run. They need the WSL reservation pool that other sessions share, and the user asked that no reservation be removed.
- The effect on model behavior was not measured.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU2 | automated | RED: the new test on the former dispatch draft | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_knowledge_prompt_consumption` | 1 | FAIL | Six field labels of the contract had no match in the draft | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | The new test on the corrected draft | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_knowledge_prompt_consumption` | 0 | PASS | All 8 tests passed | true | EVD-0001 |
| EVD-0003 | AC-0002 | WU2 | automated | 141 runtime, workspace, document and prompt consumer modules; the three that timed out on the busy host run again alone | WSL Ubuntu, Python 3.12 | `python3 -m unittest <module>` | 0 | PASS | 138 modules passed at once and three passed alone | true | none |
| EVD-0004 | AC-0001 | WU1 | review | The prompt contracts, the dispatch draft, the test and this package | Independent code reviewer, read-only | review | n/a | PASS | Approve. Its one finding on the promotion target and its wording advice are applied | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | The staged change of commit `6d25217`, run by the pre-commit hook | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every member of the changed profile passed | true | none |
| EVD-0006 | AC-0002 | WU2 | review | The dispatch draft and its test before the commit of PR #45 | Independent code reviewer, read-only | review | n/a | PASS | The review in EVD-0004 also covered this Work Unit; its result is recorded here on 2026-12-23 for the criterion | true | none |

##### Resolution Links

EVD-0002 resolves EVD-0001. The independent review in EVD-0006 covers EVD-0001 and EVD-0002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0004; EVD-0005 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003; EVD-0006 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |

##### Remaining Conditions

None. The PR checks passed, and PR #45 merged as `fc05c15234bfcab21f7bb75abcdcc8a7b560a919`. On 2026-12-23 the user approved SPEC-0071 to SPEC-0074. The Task is completed after SPEC-0076 made the completion check read the Plan form that this package uses.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | The dispatch draft lists every field of the scoped task contract | `.agents/prompts/scoped-task.md` | Related Documents | `fc05c15234bfcab21f7bb75abcdcc8a7b560a919` | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Prompt contract economy plan](../plan.md) | Direct parent Plan. |
