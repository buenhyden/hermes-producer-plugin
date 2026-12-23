---
title: "Execute policy rule index"
version: "1.0.1"
type: "sdlc/task"
status: "completed"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0075-TSK-0001"
parent_ids: ["SPEC-0075-PLAN-0001"]
initial_authorization: "SPEC-0075-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute policy rule index

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0075-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `docs/policy-rule-index` from `main` (`0f07144`).

###### Ownership

User instruction received on 2026-12-23: proceed under the common contract and merge to main with a separate PR, in answer to the proposal to shorten the rule tables of the approval policy and the bootstrap document.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The rule tables of two policies | [SPEC-0075-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0075 | draft -> approved | User instruction received on 2026-12-23: proceed under the common contract and merge to main with a separate PR, in answer to the proposal to shorten the rule tables of the approval policy and the bootstrap document | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0075-policy-rule-index/01.tasks/tsk-0001-policy-rule-index.md |
| SPEC-0075-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: proceed under the common contract and merge to main with a separate PR, in answer to the proposal to shorten the rule tables of the approval policy and the bootstrap document | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0075-policy-rule-index/01.tasks/tsk-0001-policy-rule-index.md |
| SPEC-0075-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: proceed under the common contract and merge to main with a separate PR, in answer to the proposal to shorten the rule tables of the approval policy and the bootstrap document | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0075-policy-rule-index/01.tasks/tsk-0001-policy-rule-index.md |

#### Execution Log

##### Work Performed

1. **WU1:** Shortened the Condition and Requirement cells of 23 rows in Approval Boundaries and 16 rows in Bootstrap. Each Requirement cell still says what is allowed, required or forbidden, as the common contract defines the column.

##### Blockers and Decisions

- The first draft had cells that only named a place in the text. They did not state a requirement, so they were rewritten to follow the common contract.
- The independent review found rows that were weaker or stricter than the text or that lost a useful limit. Fifteen rows are corrected.
- Registry text inherited from the template names a SPEC-0075 of the template repository in five places. It is not this package.
- `test_parallel_dispatch` and `test_parallel_codex_standin` were not run. They need the WSL reservation pool, and the user asked that no reservation be removed.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU1 | automated | The 17 contract modules that read either policy | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 0 | PASS | All 17 modules passed | true | none |
| EVD-0002 | AC-0002 | WU1 | review | Both policies and this package | Independent code reviewer, read-only | review | n/a | PASS | The reviewer compared every row with the text and confirmed that the text, rule IDs, other cells and quoted instructions are unchanged. The last two corrections, a size in the Plan and the writer clause of R16, follow the reviewer's own wording | true | none |
| EVD-0003 | AC-0001 | WU1 | automated | The staged change of commit `0927781`, run by the pre-commit hook | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every selected member passed | true | none |
| EVD-0004 | AC-0001 | WU1 | review | Both policies and this package | Independent code reviewer, read-only | review | n/a | PASS | The review in EVD-0002 also covered the package documents of this criterion | true | none |

##### Resolution Links

Not applicable: no recorded failure is resolved by a later row.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0003; EVD-0004 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0001; EVD-0002 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |

##### Remaining Conditions

None. The PR checks passed, and PR #48 merged as `8edb307192d37b7035b117049948ef48952a5c86`. On 2026-12-23 the user gave the final approval of SPEC-0075.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | The rule table is an index and the text is canonical | `docs/00.workspace/04.quality/0001-approval-boundaries.md` | Requirements | `8edb307192d37b7035b117049948ef48952a5c86` | not-needed | PASS | Repository owner | none |
| PROM-0002 | The rule table is an index and the text is canonical | `.agents/governance/bootstrap.md` | Requirements | `8edb307192d37b7035b117049948ef48952a5c86` | not-needed | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Policy rule index plan](../plan.md) | Direct parent Plan. |
