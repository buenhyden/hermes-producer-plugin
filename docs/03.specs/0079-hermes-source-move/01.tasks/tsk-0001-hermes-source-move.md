---
title: "Execute the Hermes source move"
version: "1.1.1"
type: "sdlc/task"
status: "in-progress"
owner: "System Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0079-TSK-0001"
parent_ids: ["SPEC-0079-PLAN-0001"]
initial_authorization: "SPEC-0079-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute the Hermes source move

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU4 of [SPEC-0079-PLAN-0001](../plan.md).

##### Inputs and Authority

WU1 runs on branch `docs/canonical-hermes-source` from `main` (`7b86687`).

###### Ownership

User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec.

Earlier that day the user decided that this repository becomes the source, that the Attester moves with it, that the unused Publisher moves unchanged, that the newer prompt of A replaces the one here, and that the Attester, the Publisher and the prompt are licensed under MIT.

The approval of the Spec and Plan rests on two instructions of that day. The user approved the package of A after its text said that the approval opens a Spec here and the pull request that moves the files ([Package Approval](https://github.com/buenhyden/hy-home.docker/blob/a25cc96/docs/03.specs/0005-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md#package-approval)), and then ordered this pull request. It covers the pull requests of WU1 and WU3, not WU2, WU4 or the policy, form and dependency changes that the Plan marks. The user is asked before each merge, tag, installation and removal, which is narrower than the standing delegation in [Approval Boundaries](../../../00.workspace/04.quality/0001-approval-boundaries.md).

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The write scope of each work unit | [SPEC-0079-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0079 | draft -> approved | User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0079-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md |
| SPEC-0079-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0079-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md |
| SPEC-0079-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: proceed with the first pull request, which holds the decision change and the Spec | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0079-hermes-source-move/01.tasks/tsk-0001-hermes-source-move.md |

#### Execution Log

##### Work Performed

1. **WU1:** Added ADR-0031 as a proposal, and this package. REQ-0002 now asks for one authoritative copy of each shared module and keeps the Attester apart from the plugin. The architecture description names the new owner and its disposition. ADR-0030 states that it describes the pin only until the files arrive.
2. **WU1, result:** Pull request 55 merged on 2026-12-23 as `0388b4d`.
3. **WU2, first step:** REQ-0002 moves from `draft` to `in-review`. REQ-0002 and AD-0001 no longer say that a draft authorizes no change of the source of truth; ADR-0031 alone states the handover. After the review, AC-0002, AC-0003 and the two quality requirements of REQ-0002 state what holds after the handover too. The user sees this wording before the approval.

User instruction received on 2026-12-23, after the user was shown the three points: approve REQ-0002, extend MIT to the candidate validator and the contract fixtures, and align the handover text of A. The user answered, in Korean, to record these three as approved and to make the pull request that accepts REQ-0002 and ADR-0031. It approves the status moves of REQ-0002 and ADR-0031 and the pull requests that carry them. It approves no merge of them, tag, installation or removal.

4. **WU2, second step:** Pull request 56 merged as `984aea3`. REQ-0002 moves from `in-review` to `approved` and ADR-0031 from `proposed` to `accepted`, both at version `1.0.0`. The text that called the decision a proposal is corrected.

User instruction received on 2026-12-23: the user was shown the final wording of NFR-0001, AC-0002 and AC-0003 of REQ-0002, and answered in Korean. In English: "Merge #1819 and plugin #56 into main each, and the PR that approves REQ-0002 with the wording above and accepts ADR-0031." The review had also changed NFR-0002, which the user was not shown then; the user sees that line before the merge of this pull request. It approves no merge of that pull request, tag, installation or removal.

##### Blockers and Decisions

- PROD-ADR-0026 of A kept a file canonical there until its removal. Pull request 1819 of A merged on 2026-12-23 as `8de84e1`, and both records state the same handover now.
- ADR-0030 was a proposal and was never accepted, so ADR-0031 does not supersede it. It stays until WU3, because the build still uses the pin it describes.
- REQ-0001 keeps its intake statement that the Attester is outside the project. REQ-0002 states the narrower current boundary: its source is inside, its operation is not.
- The license decision names the Attester, the Publisher and the prompt. ADR-0031 extends it to the candidate validator and the contract fixtures, and the user approved that extension on 2026-12-23.
- The first commit used SPEC-0078. `main` (`99130de`) had issued that number to another package and removed SPEC-0043, so this package became SPEC-0079 and dropped SPEC-0043 from the move scope.
- WU3 and WU4 have not started.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | review | The changed documents of WU1, compared with the package and the workload of A | Independent reviewer, read-only | review | n/a | PASS | The first verdict was request-changes, with two high findings. The reviewer then confirmed both closed and nothing that blocks the pull request, and named six smaller defects of the Plan. All six are corrected; the author alone checked those last corrections | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | The 128 contract modules that read a changed kind of document | Linux, Python 3.12 | `xargs -a modules.txt -P 4 -I{} python3 -m unittest {}` | 0 | PASS | 127 modules passed in one run. `test_docs_build` failed first and passed after the correction | true | EVD-0003 |
| EVD-0003 | AC-0001 | WU1 | automated | `test_docs_build`, first run | Linux, Python 3.12 | `python3 -m unittest tests.template_contract.workspace.test_docs_build` | 1 | FAIL | A subsection of this Task held no content | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | The staged WU1 change before this row was written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All 26 members passed | true | EVD-0003 |
| EVD-0005 | AC-0001 | WU1 | automated | WU1 merged with `main` (`99130de`), first run | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base origin/main --stage author` | 1 | FAIL | `lifecycle-transitions` refused five documents whose version was not raised | true | none |
| EVD-0006 | AC-0001 | WU1 | automated | The same merged state with the five versions raised, before these two rows were written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base origin/main --stage author` | 0 | PASS | All 26 members passed | true | EVD-0005 |
| EVD-0007 | AC-0001 | WU1 | automated | Six contract modules that read the merged documents, before the versions were raised | Linux, Python 3.12 | `python3 -m unittest <module>` | 0 | PASS | Architecture, Spec package, negative fixture, rename event, topology and docs build modules | true | none |
| EVD-0008 | AC-0001 | WU2 | automated | The first step of WU2, first text | Linux, Python 3.12 | `python3 scripts/validation/readiness.py doc-readiness` | 1 | FAIL | This Task quoted the user in Korean inside English prose | true | none |
| EVD-0009 | AC-0001 | WU2 | review | The first step of WU2, first text | Independent reviewer, read-only | review | n/a | PASS | Nothing false or beyond authority. Three criteria of REQ-0002 had to change before its approval, and five smaller points. All of those in this repository are corrected; only the author checked the corrections | true | none |
| EVD-0010 | AC-0001 | WU2 | automated | The corrected text, before these four rows were written | Linux, Python 3.12 | `python3 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Readiness validation passed | true | EVD-0008 |
| EVD-0011 | AC-0001 | WU2 | automated | The corrected text, before these four rows were written | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All six selected members passed. The architecture, Spec package and docs build contract modules also passed | true | none |
| EVD-0012 | AC-0001 | WU2 | automated | The second step of WU2, before its review | Linux, Python 3.12 | `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` | 0 | PASS | All six selected members passed. Readiness and the architecture, Spec package and docs build contract modules also passed | true | none |
| EVD-0013 | AC-0001 | WU2 | review | The second step of WU2 | Independent reviewer, read-only | review | n/a | PASS | Nothing blocks the pull request, and all earlier points are closed. Five small points are corrected; only the author checked the corrections | true | none |

##### Resolution Links

EVD-0002 and EVD-0004 resolve EVD-0003, EVD-0006 resolves EVD-0005, and EVD-0010 resolves EVD-0008. The other rows record no earlier failure.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0002; EVD-0004; EVD-0006; EVD-0007; EVD-0009; EVD-0010; EVD-0011; EVD-0012; EVD-0013 | Waits for the final approval of the user | none | System Architect | none |
| AC-0002 | undecided | pending | none | Waits for WU3 | none | Developer | none |
| AC-0003 | undecided | pending | none | Waits for WU3 and WU4 | none | Developer | none |
| AC-0004 | undecided | pending | none | Waits for WU4 | none | Platform Engineer | none |
| AC-0005 | undecided | pending | none | Waits for WU3 | none | Developer | none |

##### Remaining Conditions

WU3 and WU4, and the final approval of the user.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | This repository becomes the canonical Hermes source at the handover | `docs/02.architecture/02.decisions/0031-canonical-hermes-source.md` | Decision | pending PR merge | none | Pending | none | Merge commit |
| PROM-0002 | This repository judges the product version | `docs/00.workspace/03.process/0009-versioning.md` | Section 6 | pending WU3 | no | Pending | none | WU3 |

##### Next Owner

Developer starts WU3 after this change merges and the user approves the policy, form and dependency changes that the Plan marks.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Hermes source move plan](../plan.md) | Direct parent Plan. |
