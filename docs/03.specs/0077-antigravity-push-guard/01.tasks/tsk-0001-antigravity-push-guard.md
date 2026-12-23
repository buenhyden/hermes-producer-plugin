---
title: "Execute Antigravity push guard"
version: "1.0.1"
type: "sdlc/task"
status: "completed"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0077-TSK-0001"
parent_ids: ["SPEC-0077-PLAN-0001"]
initial_authorization: "SPEC-0077-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute Antigravity push guard

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 and WU2 of [SPEC-0077-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `feat/antigravity-push-guard` from `main` (`0dff017`).

###### Ownership

User instruction received on 2026-12-23: register the Antigravity push protection as separate work.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | One hook file, the adapter, two validation scripts, four test modules, the hook registry, and the documents that name the adapter | [SPEC-0077-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0077 | draft -> approved | User instruction received on 2026-12-23: register the Antigravity push protection as separate work | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0077-antigravity-push-guard/01.tasks/tsk-0001-antigravity-push-guard.md |
| SPEC-0077-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: register the Antigravity push protection as separate work | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0077-antigravity-push-guard/01.tasks/tsk-0001-antigravity-push-guard.md |
| SPEC-0077-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: register the Antigravity push protection as separate work | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0077-antigravity-push-guard/01.tasks/tsk-0001-antigravity-push-guard.md |

#### Execution Log

##### Work Performed

1. **WU1:** Provider Support, Environment Readiness the root README, `scripts/README.md` and `.agents/README.md` state the registration. Provider Support also states that Antigravity ignores a failed hook.
2. **WU2:** Added `.agents/hooks.json` with one `PreToolUse` hook on `run_command`. The adapter now takes the repository root from its own location, because the documentation does not name the directory in which a hook starts. The two checks of `.agents/` now permit `hooks.json` as an optional file.
3. **WU2, after the first review:** The adapter writes ASCII JSON, so a denial that names a non-ASCII branch stays readable. An internal error asks, and an undecided line uses `force_ask`, which "Always Allow" does not answer. The timeout is 30 seconds. The own patterns of the adapter are gone: they refused safe commands such as a push followed by `rm -f`, and a force push is a conduct rule in Approval Boundaries.

##### Blockers and Decisions

- The hook has not run in Antigravity itself: `observed_live` stays `false`. The tests run the registered script with a payload in the documented form.
- The Antigravity App loads the hook only after the user trusts the folder. The CLI has its own trust prompt.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU2 | automated | RED: the module with the two new tests, before the registration | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 1 | FAIL | `.agents/hooks.json` did not exist, and the adapter denied a safe command when it started outside the repository | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | The module after the corrections of the review | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 0 | PASS | All 10 tests passed | true | EVD-0001 |
| EVD-0003 | AC-0002 | WU2 | automated | The 111 contract modules that read a changed file, without the two that need a free reservation pool | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 8 -I{} python3 -m unittest {}` | 0 | PASS | 110 modules passed in one run. `test_docs_build` failed on an unfilled row of this Task and passed after the row was written | true | none |
| EVD-0004 | AC-0002 | WU2 | review | The hook file, the adapter, the two checks and the tests | Independent security reviewer, read-only | review | n/a | PASS | The first two verdicts were request-changes. The reviewer then confirmed the code and the policy text, and asked for four small corrections of the test environment, the Spec and this Task. All four are made | true | none |
| EVD-0005 | AC-0002 | WU2 | automated | RED: the test of the registered command, with the former output encoding put back | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 1 | FAIL | The denial of a push that names a non-ASCII branch was not readable | true | none |
| EVD-0006 | AC-0002 | WU2 | automated | The module after the corrections of the review | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 0 | PASS | All 10 tests passed | true | EVD-0005 |
| EVD-0007 | AC-0001 | WU1 | review | Provider Support, the registry, the READMEs and this package | Independent security reviewer, read-only | review | n/a | PASS | The policy text is correct after the corrections, and nothing outside the Specs still says that the hook is not registered | true | none |
| EVD-0008 | AC-0002 | WU2 | review | EVD-0005 and EVD-0006, reproduced on 2026-12-23 in a clone of `99130de` | Independent code reviewer | review | n/a | PASS | With the former output encoding the module exits 1, and with the correction all 10 tests pass. The reviewer did not see the versions of the test before the squash merge | true | none |

##### Resolution Links

EVD-0002 resolves EVD-0001, and EVD-0006 resolves EVD-0005. The independent review in EVD-0004 covers EVD-0001 and EVD-0002. The independent review in EVD-0008 covers EVD-0005 and EVD-0006.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0007 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003; EVD-0004; EVD-0006; EVD-0008 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Platform Engineer | none |

##### Remaining Conditions

None. The PR checks that ran passed, and PR #53 merged as `7b86687ed736d2b8acd9d94c806feea9e1229b78`. On 2026-12-23 the user gave the final approval of SPEC-0077. The hook has not run in Antigravity itself, and the registry still says so.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | The Antigravity delivery guard is registered and fails open | `.agents/governance/provider-support.md` | Provider Mapping | 7b86687ed736d2b8acd9d94c806feea9e1229b78 | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Antigravity push guard plan](../plan.md) | Direct parent Plan. |
