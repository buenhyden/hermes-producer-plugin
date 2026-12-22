---
title: "Execute derived contract suite repair and agent template update"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-22"
layer: "specs"
artifact_id: "SPEC-0069-TSK-0001"
parent_ids: ["SPEC-0069-PLAN-0001"]
initial_authorization: "SPEC-0069-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute derived contract suite repair and agent template update

## 문서 개요

### 목적과 독자

This Task records the execution and evidence of WU1 to WU3 of [SPEC-0069](../spec.md).

### 책임과 적용 범위

Governance Architect owns this record.

## 내용 계약

### 입력과 전제

Work runs on branch `fix/derived-contract-tests-and-agent-template` from `main` (`0c0ed11`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU3 of [SPEC-0069-PLAN-0001](../plan.md).

##### Inputs and Authority

###### Ownership

On 2026-12-22 the user approved four notes for `scripts/AGENTS.md` with a commit on a new branch and a PR to `main`, and then instructed the handling of the Linux tests, the Claude agent template and the temporary files. Later the same day the user instructed the commit, PR, merge, `main` update and branch cleanup.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The notes, the Linux tests and the template sentence | [SPEC-0069-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0069 | draft -> approved | User instructions of 2026-12-22 to add the four router notes and to handle the Linux tests and the Claude agent template | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0069-derived-contract-suite-and-agent-template/01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md |
| SPEC-0069-PLAN-0001 | draft -> approved | User instructions of 2026-12-22 to add the four router notes and to handle the Linux tests and the Claude agent template | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0069-derived-contract-suite-and-agent-template/01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md |
| SPEC-0069-TSK-0001 | draft -> ready -> in-progress | User instructions of 2026-12-22 to add the four router notes and to handle the Linux tests and the Claude agent template | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0069-derived-contract-suite-and-agent-template/01.tasks/tsk-0001-derived-contract-suite-and-agent-template.md |

#### Execution Log

##### Work Performed

1. **WU1:** Added the four notes. Ran the README index generator on a copy, which showed two Stage 01 rows in the wrong order, and corrected them.
2. **WU2:** `document_diagnostics.py` loaded `document_identity.py` by file path when `scripts/lib` was not on the import path, so its relative import failed and `ws.sh docs` stopped; it now imports the module through its package. The profile synthesis test now writes the adopted common outer and reads native payloads as the renderer does. Expectations that named former jobs, commands, leaves or review wording follow the current sources. Tests that need a template identity, template documents, template history or Node.js are skipped with that reason. The release-template workflow cases moved to a test of their own, so the other cases of that test run here again. The permission test now expects direct tag and release commands to ask, which PR #38 changed without updating it.
3. **WU3:** Added `Read and follow that role file.` to the template and regenerated the 18 agents.

##### Blockers and Decisions

- `render-release-pr-body.py` and `release_pr_body.py` serve only the retired release-template workflow and no longer match this repository's PR form. Their tests are skipped here; removing the scripts needs a decision.
- Two timeout tests in `test_execution_resources.py` allowed 0.1 and 2 seconds and failed on a loaded machine before the payload started. They now allow 1 and 5 seconds and still require the timeout result.
- `test_parallel_dispatch` is timing-sensitive: it fails when other CI jobs load the machine, on unmodified `main` as well. Such a failure can leave a reservation in the host admission pool, and later runs then fail even on an idle machine. The pool keeps a foreign workspace's reservation by design, as [Environment Readiness](../../../00.workspace/05.environment/0001-environment-readiness.md) and its test state, so the code is unchanged. Each leftover was removed with the module's own `recover` function after its creator and unit were confirmed dead and its paths absent. Whether the pool should release a dead reservation that owns nothing is left to the user.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003 | WU3 | automated | Generated Claude and Codex agents | Windows, Python 3.12 | `python scripts/harness/render-provider-projections.py --check` | 0 | PASS | Projections match their sources and the template | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | 228 contract modules, one process each | WSL Ubuntu, Python 3.12 | `xargs -a modules.txt -P 5 -I{} python3 -m unittest {}` | 0 | PASS | 225 passed in one run. The other three passed after the evidence table was filled in or the machine load dropped. Cases for absent template documents, template identity and Node.js are skipped | true | none |
| EVD-0003 | AC-0002 | WU2 | automated | The parallel dispatch module, run alone | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_parallel_dispatch` | 0 | PASS | All 34 tests passed with the machine idle at the start (load 2.5) and leftover reservations recovered. Earlier runs on a loaded machine failed 1 to 7 tests | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | Lifecycle transitions of this change | Windows, Python 3.12 | `python scripts/validation/transitions.py` | 0 | PASS | No finding; every other member of the changed profile also passed, each run separately | true | none |

##### Resolution Links

Not applicable: no recorded failure is resolved by a later row.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | none | Pending review | none | Governance Architect | none |
| AC-0002 | undecided | pending | none | Pending review | none | Governance Architect | none |
| AC-0003 | undecided | pending | none | Pending review | none | Governance Architect | none |

##### Remaining Conditions

Hosted PR checks and the merge.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Claude agents read their role file | `docs/99.templates/02.templates/92.runtime/claude-agent.template.md` | Native payload | pending PR merge | yes | Pending | none | Review |

##### Next Owner

The user decides on the pool behavior and the unused release scripts.

## 적용과 확인

### 적용 방법

Track the review, commit and PR of SPEC-0069 in this Task.

### 확인 기준

CHK-001 to CHK-003 pass.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Derived contract suite and agent template plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
