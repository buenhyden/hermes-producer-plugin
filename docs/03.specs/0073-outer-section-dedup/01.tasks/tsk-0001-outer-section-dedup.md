---
title: "Execute outer section deduplication"
version: "1.0.4"
type: "sdlc/task"
status: "completed"
owner: "Docs Governance"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0073-TSK-0001"
parent_ids: ["SPEC-0073-PLAN-0001"]
initial_authorization: "SPEC-0073-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute outer section deduplication

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 and WU2 of [SPEC-0073-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `docs/template-outer-dedup` from `main` (`3cc92c5`).

###### Ownership

User instruction received on 2026-12-23: clean up duplicated sections, titles and cells in the templates, Korean and English titles that say the same, and the documents that use the templates.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | medium | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | Forms, current documents, the Documentation Protocol rule R83, four GitHub files and one test | [SPEC-0073-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0073 | draft -> approved | User instruction received on 2026-12-23: clean up duplicated sections, titles and cells in the templates, Korean and English titles that say the same, and the documents that use the templates | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0073-outer-section-dedup/01.tasks/tsk-0001-outer-section-dedup.md |
| SPEC-0073-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: clean up duplicated sections, titles and cells in the templates, Korean and English titles that say the same, and the documents that use the templates | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0073-outer-section-dedup/01.tasks/tsk-0001-outer-section-dedup.md |
| SPEC-0073-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: clean up duplicated sections, titles and cells in the templates, Korean and English titles that say the same, and the documents that use the templates | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0073-outer-section-dedup/01.tasks/tsk-0001-outer-section-dedup.md |

#### Execution Log

##### Work Performed

1. **WU1, forms:** 39 forms lost the outer sections that their body repeats or that no current document of the type uses. The policy forms and the README forms now name the subheadings that the current documents use.
2. **WU1, Spec Packages:** The 87 documents of 29 packages lost purpose, scope, use and check sections that repeated the title, the owner or the plan. In 90 documents the text of `입력과 전제` moved into the body section for inputs. Sections that held facts of their own moved into Goal or Outcome: ten at first, and after the review also the user approval or the shared ownership that 16 Specs state.
3. **WU1, product documents:** The requirement, the architecture description, the decision and the runbook keep their limits on authority in the body. Two links to vulnerability reporting are gone from them, because they are not a source for these documents; the runbook keeps the link where it tells the reader to report.
4. **WU1, headings:** The PR template, the security policy and the two issue forms use the English title alone. Guidance in both languages stays in the text.
5. **WU2:** A test compares each outer section with the body titles that hold the same content. It reads no Spec Package. The same function was called by hand on the 93 documents of the Spec Packages, and it found no repeat.
6. **WU1, lasting rule:** On the user instruction of 2026-12-23, Documentation Protocol states the rule in one sentence (section 4, R83), and the promotion of this package now names that policy.

##### Blockers and Decisions

- Every removed sentence that its document no longer held was listed and read. The first pass wrongly left out the approval statement in six Specs, because their Plan and Task also hold it; the review found this and the statements are back.
- The first pass also removed the typed relations of the architecture description and the decision. They are back, because the relation reader reads only `관련 문서`.
- The table columns of the forms stay. `Accepted By`, `Current Owner` and `Reassigned To` hold equal values in many Tasks, but they record different facts and the validators read them.
- The common outer headings stay Korean and the body headings stay English, because the shared contract and the Registry bind them.
- `test_parallel_dispatch` and `test_parallel_codex_standin` share a reservation pool with other sessions on this WSL account. The first was not run for this change, and the second fails on `main` too. The user asked that no reservation be removed.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU2 | automated | RED: the new test on the former forms and documents | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_outer_section_twins` | 1 | FAIL | 17 forms and product documents repeated an outer section in the body | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | The new test on the corrected forms and documents | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_outer_section_twins` | 0 | PASS | All 3 tests passed | true | EVD-0001 |
| EVD-0003 | AC-0002 | WU2 | automated | The 117 document, delivery, setup and profile modules on the corrected change, each in its own process | WSL Ubuntu, Python 3.12 | `python3 -m unittest <module>` | 0 | PASS | All 117 modules exited 0 | true | none |
| EVD-0004 | AC-0002 | WU2 | automated | 230 modules before the review corrections, `test_parallel_dispatch` left out; the three failures of the busy host run again alone | WSL Ubuntu, Python 3.12 | `python3 -m unittest <module>` | 0 | PASS | 226 modules passed at once and three passed alone; EVD-0005 holds the last one | true | none |
| EVD-0005 | AC-0002 | WU2 | automated | The Codex stand-in module on this change and on `main` (`3cc92c5`) | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_parallel_codex_standin` | 1 | FAIL | Both failed with `aggregate execution capacity is reserved`, while the shared pool held two reservations | false | none |
| EVD-0006 | AC-0001 | WU1 | review | The change after two corrections | Independent code reviewer, read-only | review | n/a | PASS | No semantic finding is open. The reviewer asked for the evidence rows of this table | true | none |
| EVD-0007 | AC-0001 | WU1 | automated | The staged change of commit `d882855`, run by the pre-commit hook | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every member of the changed profile passed | true | none |
| EVD-0008 | AC-0002 | WU2 | review | The test, EVD-0001, EVD-0002 and the new promotion target | Independent code reviewer, read-only | review | n/a | PASS | Approve. The test supports the criterion for its fixed title map, both rows observe the same guarantee, and Documentation Protocol is the right target | true | none |
| EVD-0009 | AC-0002 | WU2 | automated | The 46 document contract modules that read the policy, the Registry or the Spec Packages, with rule R83 in place | WSL Ubuntu, Python 3.12 | `python3 -m unittest <module>` | 0 | PASS | All 46 modules exited 0 | true | none |
| EVD-0010 | AC-0001 | WU1 | automated | The staged change of commit `69518f7`, which adds R83, run by the pre-commit hook | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every selected member passed | true | none |

##### Resolution Links

EVD-0002 resolves EVD-0001. The independent review in EVD-0008 covers both.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0006; EVD-0007; EVD-0010 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Docs Governance | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0003; EVD-0004; EVD-0008; EVD-0009 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Docs Governance | none |

##### Remaining Conditions

None. The PR checks passed, and PR #44 merged as `b4895ec5f63941ccbb55341f57b4f04702657759`. On 2026-12-23 the user approved SPEC-0071 to SPEC-0074. On the user instruction of 2026-12-23, PR #50 added R83 and merged as `858e267801eb7c09a57cc206dc98d53d4e7fface`.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | An outer section never repeats a body section | `docs/00.workspace/03.process/0002-documentation-protocol.md` | Section 4, R83 | `858e267801eb7c09a57cc206dc98d53d4e7fface` | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Outer section deduplication plan](../plan.md) | Direct parent Plan. |
