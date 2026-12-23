---
title: "Execute promotion check form"
version: "1.0.1"
type: "sdlc/task"
status: "completed"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0076-TSK-0001"
parent_ids: ["SPEC-0076-PLAN-0001"]
initial_authorization: "SPEC-0076-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute promotion check form

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 and WU2 of [SPEC-0076-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `fix/promotion-check-form` from `main` (`8edb307`).

###### Ownership

User instruction received on 2026-12-23: give SPEC-0075 the final approval, change the completion check code to match the current Plan form, and merge to main with a separate PR.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | Two scripts, one test module, four Task records, and the Stage 03 index and issued number of this package | [SPEC-0076-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0076 | draft -> approved | User instruction received on 2026-12-23: give SPEC-0075 the final approval, change the completion check code to match the current Plan form, and merge to main with a separate PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0076-promotion-check-form/01.tasks/tsk-0001-promotion-check-form.md |
| SPEC-0076-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: give SPEC-0075 the final approval, change the completion check code to match the current Plan form, and merge to main with a separate PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0076-promotion-check-form/01.tasks/tsk-0001-promotion-check-form.md |
| SPEC-0076-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: give SPEC-0075 the final approval, change the completion check code to match the current Plan form, and merge to main with a separate PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0076-promotion-check-form/01.tasks/tsk-0001-promotion-check-form.md |

#### Execution Log

##### Work Performed

1. **WU1:** The promotion check now reads a Spec-local criterion, a linked target and a linked receipt Task, and it tests reachability from `HEAD` when a common Task has no Final candidate.
2. **WU2:** Completed the Tasks of SPEC-0071, SPEC-0072, SPEC-0074 and SPEC-0075, and recorded the user's final approval of SPEC-0075.

##### Blockers and Decisions

- SPEC-0073 stays `in-progress`. Its Plan promotes into `docs/99.templates/README.md`, and Documentation Protocol does not let a package promote into Stage 99. The target needs a Stage 00 rule, which is a policy decision.
- SPEC-0068, SPEC-0069 and SPEC-0070 stay `in-progress` for the conditions in their Tasks.
- **Later on 2026-12-23:** The two items above describe the state at PR #49. The user then moved the SPEC-0073 target to Documentation Protocol and approved the RED exemption of SPEC-0068 and SPEC-0069. Each of those Tasks records its own state.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU1 | automated | RED: the module with the new tests, on the former code of `main` | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.lifecycle.test_generation_nine_promotion` | 1 | FAIL | Five of the seven new tests failed. The test of the real entry point failed on its assertion, and four stopped because the check had no parameter for the Plan path. The other two guard a rejection that the former code already made | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | The module after the change; the result is the same on Windows | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.lifecycle.test_generation_nine_promotion` | 0 | PASS | All 23 tests passed. Without the Plan path in the caller, the entry point test fails | true | EVD-0001 |
| EVD-0003 | AC-0002 | WU1 | automated | The 26 contract modules that use the promotion check or its readers | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 6 -I{} python3 -m unittest {}` | 0 | PASS | All 26 modules passed | true | none |
| EVD-0004 | AC-0002 | WU1 | review | The two scripts and their test module | Independent code reviewer, read-only | review | n/a | PASS | Approve. The reviewer found no bypass and no changed result for an earlier form. It asked for a test of the real entry point and of the `HEAD` fallback, and both are added | true | none |
| EVD-0005 | AC-0001 | WU2 | review | The four completed Tasks and this package | Independent code reviewer, read-only | review | n/a | PASS | Approve. Three inexact statements are corrected | true | none |
| EVD-0006 | AC-0001 | WU2 | automated | The staged change of commit `d77fb94`, run by the pre-commit hook | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every selected member passed | true | none |

##### Resolution Links

EVD-0002 resolves EVD-0001. The independent review in EVD-0004 covers EVD-0001 and EVD-0002.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0005; EVD-0006 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003; EVD-0004 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Platform Engineer | none |

##### Remaining Conditions

None. The PR checks passed, and PR #49 merged as `1deb6f35a43b9de0a4682c4b04b8500bb26cadae`. On 2026-12-23 the user gave the final approval of SPEC-0076.

#### Handoff

##### Promotion Receipt

This package promotes nothing: the script and its tests hold the behavior, and Documentation Protocol already states the promotion rule.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Promotion check form plan](../plan.md) | Direct parent Plan. |
