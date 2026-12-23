---
title: "Execute product version policy and open record settlement"
version: "1.0.3"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0071-TSK-0001"
parent_ids: ["SPEC-0071-PLAN-0001"]
initial_authorization: "SPEC-0071-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute product version policy and open record settlement

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU3 of [SPEC-0071-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `docs/product-version-policy` from `main` (`5646994`).

###### Ownership

User instruction of 2026-12-22: define the product version policy, review and settle the citation of the missing policy, and review and approve SPEC-0068, 0069 and 0070.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The policy, the citation and the three acceptance records | [SPEC-0071-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0071 | draft -> approved | User instruction of 2026-12-22: define the product version policy, review and settle the citation of the missing policy, and review and approve SPEC-0068, 0069 and 0070 | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0071-product-version-policy/01.tasks/tsk-0001-product-version-policy.md |
| SPEC-0071-PLAN-0001 | draft -> approved | User instruction of 2026-12-22: define the product version policy, review and settle the citation of the missing policy, and review and approve SPEC-0068, 0069 and 0070 | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0071-product-version-policy/01.tasks/tsk-0001-product-version-policy.md |
| SPEC-0071-TSK-0001 | draft -> ready -> in-progress | User instruction of 2026-12-22: define the product version policy, review and settle the citation of the missing policy, and review and approve SPEC-0068, 0069 and 0070 | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0071-product-version-policy/01.tasks/tsk-0001-product-version-policy.md |

#### Execution Log

##### Work Performed

1. **WU1:** Replaced the template product row of Versioning with the Producer product and its release tag, added R15 to R17 and section 6, and raised the policy to 6.0.0, because the rules add obligations.
2. **WU2:** The incident index now names SRE Ops as the decider until an operations policy sets the criteria, and the Documentation Protocol as the owner of the record. Stage 05 holds no policy file. Section 6 of the Documentation Protocol deferred to the same absent policy, so it now names the same decider and factors. Earlier records stay valid, so that policy takes a MINOR increment.
3. **WU3:** Read the criteria, evidence and PR checks of the three packages. An independent reviewer read each of the merged changes of SPEC-0068 and SPEC-0069. Recorded acceptance of AC-0002 and AC-0004 of SPEC-0068, AC-0001 and AC-0003 of SPEC-0069, and AC-0001 and AC-0003 of SPEC-0070.

##### Blockers and Decisions

- Named-file assignment to Governance Architect for the text corrections of WU3, for this change only and with no concurrent writer: `scripts/README.md`, `docs/99.templates/README.md` and `docs/05.operations/04.incidents/README.md`.
- SPEC-0070 AC-0002 stays pending: `test_parallel_dispatch` has an open required failure, and the Task form keeps such a criterion pending.
- SPEC-0068 AC-0001 and AC-0003 stay pending: the review found three texts that kept former rules, which WU3 corrects, and no clean Linux run of the contract modules.
- SPEC-0069 AC-0002 stays pending: the independent review found that skipped tests hide a defect in the release workflow, and a direct run confirmed it.
- The Tasks of SPEC-0068 and SPEC-0069 stay `in-progress`: completion of a behavior Task requires a recorded RED row, and neither has one.
- The four existing tags have no CHANGELOG entry, and `v0.4.8-843` and `v0.4.9` point at commits whose manifest says `0.4.8`. They stay unchanged, and the policy says that they are not a pattern for a new tag.
- No automated check compares a new tag with the manifest. Trigger for one: the first release that the producer publishes.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Manifest version at `HEAD` and at the four tags | Windows, Git | `git grep "^version:" v0.4.8-843 v0.4.9 v0.4.10 v0.4.11 HEAD -- producer/hermes-plugin/plugin.yaml` | 0 | PASS | `HEAD` and `v0.4.11` carry 0.4.11, `v0.4.10` carries 0.4.10, and `v0.4.9` and `v0.4.8-843` carry 0.4.8 | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | Links of the changed tree | Windows, Python 3.12 | `python scripts/validation/documents.py cross-links` | 0 | PASS | No broken link | true | none |
| EVD-0003 | AC-0001 | WU1 | review | Working tree of this change | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported | true | none |
| EVD-0004 | AC-0002 | WU2 | review | Working tree of this change | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported | true | none |
| EVD-0005 | AC-0003 | WU3 | automated | The Tasks of the four packages | Windows, Python 3.12 | `python scripts/validation/readiness.py doc-readiness` | 0 | PASS | No finding | true | none |
| EVD-0006 | AC-0003 | WU3 | review | Working tree of this change | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported after two promotion receipts of SPEC-0068 returned to pending. The reviewer asked for the version and the scope record of the section 6 edit, and both are added | true | none |
| EVD-0007 | AC-0002 | WU2 | automated | The staged change of PR #41, run by the pre-commit hook | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every selected member passed; recorded here on 2026-12-23 from the PR body | true | none |

##### Resolution Links

Not applicable: no recorded failure is resolved by a later row.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0003 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0004; EVD-0007 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0005; EVD-0006 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |

##### Remaining Conditions

The criteria have none. The PR checks passed, and PR #41 merged as `8ab70762914fec99995025e18f3e0a38683e757f`. On 2026-12-23 the user approved SPEC-0071 to SPEC-0074. The Task stays `in-progress`, because the completion check reads the promotion record in an older form than the one this package uses.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Producer product version, release tag and local-change rule | `docs/00.workspace/03.process/0009-versioning.md` | Section 6 | `8ab70762914fec99995025e18f3e0a38683e757f` | not-needed | PASS | Repository owner | none |

##### Next Owner

Governance Architect decides whether the completion check or the packages change.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Product version policy plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
