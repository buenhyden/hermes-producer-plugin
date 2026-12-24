---
title: "Execute derived contract suite repair and agent template update"
version: "1.0.6"
type: "sdlc/task"
status: "cancelled"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0069-TSK-0001"
parent_ids: ["SPEC-0069-PLAN-0001"]
initial_authorization: "SPEC-0069-TSK-0001"
cancellation: {"reason": "The user closed the open work of this repository. Pull requests 39, 41 and 52 delivered the changes of this package. The remaining run of two contract modules is no longer planned.", "authorization_ref": "docs/03.specs/0069-derived-contract-suite-and-agent-template/spec.md", "criteria_disposition": "AC-0002 withdrawn by scope change, never accepted; AC-0001 ended by scope change, accepted before; AC-0003 ended by scope change, accepted before"}
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute derived contract suite repair and agent template update

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU3 of [SPEC-0069-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `fix/derived-contract-tests-and-agent-template` from `main` (`0c0ed11`).

###### Ownership

On 2026-12-22 the user approved four notes for `scripts/AGENTS.md` with a commit on a new branch and a PR to `main`, and then instructed the handling of the Linux tests, the Claude agent template and the temporary files. Later the same day the user instructed the commit, PR, merge, `main` update and branch cleanup.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The notes, the Linux tests, the template sentence and its rule in Provider Support | [SPEC-0069-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0069 | draft -> approved | User instructions of 2026-12-22 to add the four router notes and to handle the Linux tests and the Claude agent template | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0069-derived-contract-suite-and-agent-template/01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md |
| SPEC-0069-PLAN-0001 | draft -> approved | User instructions of 2026-12-22 to add the four router notes and to handle the Linux tests and the Claude agent template | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0069-derived-contract-suite-and-agent-template/01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md |
| SPEC-0069-TSK-0001 | draft -> ready -> in-progress | User instructions of 2026-12-22 to add the four router notes and to handle the Linux tests and the Claude agent template | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0069-derived-contract-suite-and-agent-template/01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md |
| SPEC-0069-TSK-0001 | in-progress -> cancelled | User instruction received on 2026-12-24: withdraw the remaining criterion AC-0002 of SPEC-0069 and SPEC-0070, record both as cancelled, and merge to main with one documentation PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0069-derived-contract-suite-and-agent-template/01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md |

#### Execution Log

##### Work Performed

1. **WU1:** Added the four notes. Ran the README index generator on a copy, which showed two Stage 01 rows in the wrong order, and corrected them.
2. **WU2:** `document_diagnostics.py` loaded `document_identity.py` by file path when `scripts/lib` was not on the import path, so its relative import failed and `ws.sh docs` stopped; it now imports the module through its package. The profile synthesis test now writes the adopted common outer and reads native payloads as the renderer does. Expectations that named former jobs, commands, leaves or review wording follow the current sources. Tests that need a template identity, template documents, template history or Node.js are skipped with that reason. The release-template workflow cases moved to a test of their own, so the other cases of that test run here again. The permission test now expects direct tag and release commands to ask, which PR #38 changed without updating it.
3. **WU3:** Added `Read and follow that role file.` to the template and regenerated the 18 agents. On the user instruction of 2026-12-23, Provider Support states the rule in one sentence, and the promotion of this package now names that policy.

##### Blockers and Decisions

- **Corrected on 2026-12-22:** `render-release-pr-body.py` and `release_pr_body.py` are used by the current `release.yml`, not only by the retired release-template workflow. They do not match the PR form, so the release preparation fails (EVD-0005). The skip of their four tests hid this. The repair restores those tests and aligns the text that the renderer replaces.
- Two timeout tests in `test_execution_resources.py` allowed 0.1 and 2 seconds and failed on a loaded machine before the payload started. They now allow 1 and 5 seconds and still require the timeout result.
- `test_parallel_dispatch` is timing-sensitive: it fails when other CI jobs load the machine, on unmodified `main` as well. Such a failure can leave a reservation in the host admission pool, and later runs then fail even on an idle machine. The pool keeps a foreign workspace's reservation by design, as [Environment Readiness](../../../00.workspace/05.environment/0001-environment-readiness.md) and its test state, so the code is unchanged. Each leftover was removed with the module's own `recover` function after its creator and unit were confirmed dead and its paths absent. Whether the pool should release a dead reservation that owns nothing is left to the user.
- **RED exemption, approved by the user on 2026-12-23.** Reason: the failures before the change were seen but not recorded as evidence rows. Owner: Governance Architect. Alternate evidence: EVD-0010 shows the failure on the commit before the change, EVD-0011 shows the pass on `main`, and EVD-0012 reviews both. The runs were made on 2026-12-23, after the change, in one clone and with the same command. The compared revisions also contain the later pull requests up to #49.
- The Plan first promoted into the Claude agent template in Stage 99, which Documentation Protocol does not allow. The user moved the target to Provider Support on 2026-12-23.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003 | WU3 | automated | Generated Claude and Codex agents | Windows, Python 3.12 | `python scripts/harness/render-provider-projections.py --check` | 0 | PASS | Projections match their sources and the template | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | 228 contract modules, one process each | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 0 | PASS | 225 passed in one run. The other three passed after the evidence table was filled in or the machine load dropped. Cases for absent template documents, template identity and Node.js are skipped | true | none |
| EVD-0003 | AC-0002 | WU2 | automated | The parallel dispatch module, run alone | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_parallel_dispatch` | 0 | PASS | All 34 tests passed with the machine idle at the start (load 2.5) and leftover reservations recovered. Earlier runs on a loaded machine failed 1 to 7 tests | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | Lifecycle transitions of this change | Windows, Python 3.12 | `python scripts/validation/transitions.py` | 0 | PASS | No finding; every other member of the changed profile also passed, each run separately | true | none |
| EVD-0005 | AC-0002 | WU2 | automated | The release PR body command of `release.yml` with the current PR template, on `main` `5646994` | Windows, Python 3.12 | `python scripts/setup/render-release-pr-body.py --template .github/PULL_REQUEST_TEMPLATE.md` | 1 | FAIL | The renderer looks for template text that the PR form no longer has, so the prepare job of the release workflow stops after it pushes its branch. Four tests that detect this were skipped by WU2 | true | none |
| EVD-0006 | AC-0001 | WU1 | review | PR #39 (`18c2c22`) and the current files | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported | true | none |
| EVD-0007 | AC-0003 | WU3 | review | PR #39 (`18c2c22`) and the current files | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported | true | none |
| EVD-0008 | AC-0002 | WU2 | automated | The delivery workflow module on `main` `fc05c15`, with the four tests that WU2 had skipped | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.delivery.test_delivery_workflows` | 0 | PASS | The module passed. SPEC-0072 (PR #42) repaired the renderer and removed the skips | true | EVD-0005 |
| EVD-0009 | AC-0002 | WU2 | automated | 229 contract modules on `main` `fc05c15` | WSL Ubuntu, Python 3.12, a time limit of 1500 seconds for each module | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 0 | PASS | All 229 modules passed. `test_parallel_dispatch` and `test_parallel_codex_standin` did not run, because two leftover reservations hold the shared pool | true | none |
| EVD-0010 | AC-0002 | WU2 | automated | RED, observed after the change: 16 of the 20 test modules that PR #39 changed, on `0c0ed11`, the commit before it. The environment readiness, execution resource and two bootstrap modules were not run | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 123 | FAIL | All 16 modules failed | true | none |
| EVD-0011 | AC-0002 | WU2 | automated | The 16 modules in the same clone on `main` `1deb6f3` | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 0 | PASS | All 16 modules exited 0. 51 of 246 tests were skipped, and one module ran only skips. SPEC-0072, not PR #39, repaired the delivery workflow module | true | EVD-0010 |
| EVD-0012 | AC-0002 | WU2 | review | The exemption, EVD-0005, EVD-0008, EVD-0010, EVD-0011 and the raw output | Independent code reviewer, read-only | review | n/a | PASS | Approve. The output supports the rows, and EVD-0008 observes the same guarantee as EVD-0005. The reviewer asked for the module selection and the skip counts, which the rows now state | true | none |
| EVD-0013 | AC-0003 | WU3 | automated | Generated Claude and Codex agents, and a search of the 18 Claude agents for the sentence | Windows, Python 3.12 | `python scripts/harness/render-provider-projections.py --check` | 0 | PASS | Projections match their sources and the template, and all 18 Claude agents carry the sentence | true | none |
| EVD-0014 | AC-0003 | WU3 | review | The rule in Provider Support, the template, the 18 agents and the changed Plan | Independent code reviewer, read-only | review | n/a | PASS | Approve. The rule, the target and the version are right, and all 18 agents carry the sentence. The reviewer asked for one false clause in the Plan and the wording of the rule to be corrected, and both are | true | none |
| EVD-0015 | AC-0003 | WU3 | automated | The 25 contract modules that read the governance or agent files, with the rule in place | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 8 -I{} python3 -m unittest {}` | 0 | PASS | All 25 modules exited 0 | true | none |

##### Resolution Links

EVD-0008 resolves EVD-0005, and EVD-0011 resolves EVD-0010. The independent review in EVD-0012 covers these four rows. The run in EVD-0002 did not exit 0 as a whole: 225 of 228 modules passed, and the other three passed only in later runs, so that row does not show one clean run. EVD-0009 is a clean run of 229 modules on the repaired revision, without the two modules that need the shared pool.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0004; EVD-0006 | Every member of the changed profile passed | Repository owner | Governance Architect | none |
| AC-0002 | undecided | pending | none | The user withdrew this criterion on 2026-12-24. It was not met and not accepted | none | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0001; EVD-0007; EVD-0013; EVD-0014; EVD-0015 | The generated agents matched the template | Repository owner | Governance Architect | none |

##### Remaining Conditions

None. On 2026-12-24 the user cancelled this Task and withdrew AC-0002. The required failures of AC-0002 stay open in the evidence, and the leftover reservations in the shared pool were not removed. The merged changes stay.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Claude agents read and follow their role file | `.agents/governance/provider-support.md` | Provider Mapping | `4f15f9db0c65eb322a8cd3c1bc5a2017b3c73933` | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Derived contract suite and agent template plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
