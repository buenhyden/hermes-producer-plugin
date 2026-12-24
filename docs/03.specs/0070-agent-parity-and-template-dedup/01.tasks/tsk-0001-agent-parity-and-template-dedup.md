---
title: "Execute agent parity and template deduplication"
version: "1.0.5"
type: "sdlc/task"
status: "cancelled"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0070-TSK-0001"
parent_ids: ["SPEC-0070-PLAN-0001"]
initial_authorization: "SPEC-0070-TSK-0001"
cancellation: {"reason": "The user closed the open work of this repository. Pull request 40 delivered the changes of this package. The remaining run of `test_parallel_dispatch` is no longer planned.", "authorization_ref": "docs/03.specs/0070-agent-parity-and-template-dedup/spec.md", "criteria_disposition": "AC-0002 withdrawn by scope change, never accepted; AC-0001 ended by scope change, accepted before; AC-0003 ended by scope change, accepted before"}
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute agent parity and template deduplication

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU5 of [SPEC-0070-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `fix/agent-parity-and-template-dedup` from `main` (`18c2c22`).

###### Ownership

On 2026-12-22 the user instructed a prompt audit of this repository with edits, equal model tiers and efforts for Codex, Claude and Antigravity, removal of duplicated template sections with the documents that use them, and delivery through PR, merge, `main` update and branch cleanup.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | WU1 to WU5 | [SPEC-0070-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0070 | draft -> approved | User instruction of 2026-12-22 to audit and update the agent surface, align the models and clean up duplicated template sections | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0070-agent-parity-and-template-dedup/01.tasks/tsk-0001-agent-parity-and-template-dedup.md |
| SPEC-0070-PLAN-0001 | draft -> approved | User instruction of 2026-12-22 to audit and update the agent surface, align the models and clean up duplicated template sections | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0070-agent-parity-and-template-dedup/01.tasks/tsk-0001-agent-parity-and-template-dedup.md |
| SPEC-0070-TSK-0001 | draft -> ready -> in-progress | User instruction of 2026-12-22 to audit and update the agent surface, align the models and clean up duplicated template sections | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0070-agent-parity-and-template-dedup/01.tasks/tsk-0001-agent-parity-and-template-dedup.md |
| SPEC-0070-TSK-0001 | in-progress -> cancelled | User instruction received on 2026-12-24: withdraw the remaining criterion AC-0002 of SPEC-0069 and SPEC-0070, record both as cancelled, and merge to main with one documentation PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0070-agent-parity-and-template-dedup/01.tasks/tsk-0001-agent-parity-and-template-dedup.md |

#### Execution Log

##### Work Performed

1. **WU1:** Corrected the statements that two read-only audits found and that were then checked against the source: operations ownership, folder-router delivery, the commit-hook command, Windows script support, the Antigravity hook state, role descriptions and archive paths.
2. **WU2 and WU4:** Adopted WORKSPACE-DOCUMENT-CORE 1.2.0 in the contract, the validators and the bootstrap. Removed the outer sections that only linked back into their own document or repeated the front matter, and dropped from each form the outer sections that its payload already covers. The payload of each changed document compared equal before and after that removal.
3. **WU3:** Set implementation to tier 2 with high effort and operations to tier 2 with medium effort in all three providers, added the tier table and the parity rule, and regenerated the agents.
4. **WU5:** Added the parity test and the cases for optional, empty, misplaced and pointer-only sections, and updated the expectations that pinned the former outer, model and archive paths.
5. **Review:** An independent read-only review returned `request-changes` with six findings. All six are corrected: the evidence rows, the pointer detection, the owners in the Plan, the empty payload, two assertions hidden by a skip, and the sentence about relation tables. Two rechecks closed every finding except the open blocker below, so the verdict is still `request-changes`.

##### Blockers and Decisions

- One agent carried out the five work units in turn, each under the owning role that the Plan names. The review was done by a separate read-only agent.
- Named-file assignment to Governance Architect for the text corrections of WU1, for this change only and with no concurrent writer: `docs/01.requirements/0002-producer-local-adoption.md`, `docs/02.architecture/01.descriptions/0001-producer-ingest-boundary.md`, `docs/02.architecture/02.decisions/0030-pinned-shared-inputs.md`, `.github/repository-surface.md`, `CONTRIBUTING.md`, the READMEs under `.workspace/**` and `docs/90.references`, and the READMEs and `AGENTS.md` files under `docs/01.requirements`, `docs/02.architecture` and `docs/05.operations`.
- Implementation is tier 2 because the tier 3 Codex model is restricted from code changes. Claude implementation roles therefore move from `sonnet` to `opus`, which uses more of the plan's limit.
- **Approved exception (Approval Boundaries R22):** on 2026-12-22, before the merge of PR #40, the repository owner approved a merge without a pass of `test_a_failure_blocks_only_its_dependents`, `test_a_worker_that_cannot_start_fails_alone` and `test_independent_units_overlap_and_integrate_once`. Governing rule: V-002 of this package. Owner: Governance Architect. Rationale: they need two free places in the shared host pool, and the owner decided that the leftover reservation must not be deleted. Compensating control: `main` `18c2c22` fails the same three in the same state, and this change does not touch the dispatcher. Expiry and return condition: when the pool is empty, run the module alone and record the result here.
- **Open blocker:** three tests of `test_parallel_dispatch` need two free places in the shared host pool, and a leftover reservation holds one. The remaining one, `3072f9ff594dd38dc09a8e74`, comes from another run, and the user decided on 2026-12-22 that it must not be deleted. Trigger: the pool is empty and the machine is idle; then run the module alone.
- With the user's approval of 2026-12-22, the repository function `recover` removed these leftover reservations, whose processes and paths no longer existed: `8ca59935b7473cf9ea49fa3b`, `cd497f279bb366e416f40f32`, `2eedc50b8b173b0a250b6be5` and `9ae4a4a4d45508b1e97884ab`. Before the first approval it also removed `68c892a75492f7313409a864`, which a run of this Task had left.
- SPEC-0068 and SPEC-0069 stay `in-progress`: their merges are done, but their acceptance decisions belong to the user.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003 | WU3 | automated | Generated Claude and Codex agents | Windows, Python 3.12 | `python scripts/harness/render-provider-projections.py --check` | 0 | PASS | Projections match their sources | true | none |
| EVD-0002 | AC-0003 | WU5 | automated | Role projections and provider tier table | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_provider_parity` | 0 | PASS | Tier and effort match in the three providers | true | none |
| EVD-0003 | AC-0001 | WU1 | automated | Lifecycle transitions of this change | Windows, Python 3.12 | `python scripts/validation/transitions.py` | 0 | PASS | No finding. Every other script-based member of the validation profiles also passed, each run separately. The six lint and format members run in the commit hook | true | none |
| EVD-0004 | AC-0002 | WU5 | automated | The whole contract suite, 230 modules, after the review corrections | WSL Ubuntu, Python 3.12 | `python3 scripts/qa/contract-shards.py --jobs 4` | 1 | FAIL | 2604 tests ran on a loaded machine. `test_session_capture` failed once and `test_parallel_dispatch` failed 14 times | true | none |
| EVD-0005 | AC-0002 | WU5 | automated | The 56 other modules of the failing group and `test_session_capture`, one process each | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 4 -I{} python3 -m unittest {}` | 0 | PASS | All 57 modules passed, so only `test_parallel_dispatch` remains | true | none |
| EVD-0006 | AC-0002 | WU5 | automated | The parallel dispatch module on unmodified `main` `18c2c22`, run alone | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_parallel_dispatch` | 1 | FAIL | 31 of 34 tests passed. The same three fail on this branch in the same state: a leftover reservation holds one place in the shared host pool | false | none |
| EVD-0007 | AC-0002 | WU5 | automated | The parallel dispatch module on commit `560b1df`, run alone | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_parallel_dispatch` | 1 | FAIL | 30 of 34 tests passed at load 10 with one leftover reservation of another run in the pool. The three tests of EVD-0006 failed, and `test_an_expired_lease_rejects_the_late_result` failed | true | none |
| EVD-0008 | AC-0002 | WU5 | automated | `test_an_expired_lease_rejects_the_late_result` on commit `560b1df`, run alone | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_parallel_dispatch.DispatchTests.test_an_expired_lease_rejects_the_late_result` | 0 | PASS | Passed three times in a row at load 4 | true | none |
| EVD-0009 | AC-0001 | WU1 | automated | Staged input of commit `560b1df` | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | The pre-commit hook ran it. The first attempt stopped because one temporary file could not be read, and the second passed | true | none |
| EVD-0010 | AC-0001 | WU1 | review | The change of PR #40 before its merge | Independent code reviewer, read-only | review | n/a | PASS | The review and its two rechecks left no finding on this criterion. Their open blocker concerns AC-0002 only | true | none |
| EVD-0011 | AC-0003 | WU3 | review | The change of PR #40 before its merge | Independent code reviewer, read-only | review | n/a | PASS | The review and its two rechecks left no finding on this criterion. Their open blocker concerns AC-0002 only | true | none |

##### Resolution Links

EVD-0005 covers every failure of EVD-0004 except `test_parallel_dispatch`. EVD-0008 covers the fourth failure of EVD-0007. The other three are unresolved, and EVD-0006 shows that `main` fails the same three in the same state.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0003; EVD-0009; EVD-0010 | The profile members and the commit hook passed | Repository owner | Governance Architect | none |
| AC-0002 | undecided | pending | none | The user withdrew this criterion on 2026-12-24. It was not met and not accepted | none | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0001; EVD-0002; EVD-0011 | Tier and effort match, and the generated agents match their sources | Repository owner | Governance Architect | none |

##### Remaining Conditions

None. On 2026-12-24 the user cancelled this Task and withdrew AC-0002. The required failures of AC-0002 stay open in the evidence, and the leftover reservations in the shared pool were not removed. The merged changes stay.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | One tier and effort per class in every provider | `.agents/governance/model-policy.md` | Role classes and task profiles | `564699430c9a16a4e76c8120406589115439b81e` | yes | PASS | Repository owner | none |
| PROM-0002 | Outer sections only with their own content | `docs/99.templates/README.md` | Common document outer | `564699430c9a16a4e76c8120406589115439b81e` | yes | Pending | none | Not accepted: the user withdrew AC-0002 |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Agent parity and template deduplication plan](../plan.md) | Direct parent Plan. |
