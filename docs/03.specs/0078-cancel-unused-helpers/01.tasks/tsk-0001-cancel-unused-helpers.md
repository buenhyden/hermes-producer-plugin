---
title: "Execute unused helper removal"
version: "1.0.1"
type: "sdlc/task"
status: "completed"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0078-TSK-0001"
parent_ids: ["SPEC-0078-PLAN-0001"]
initial_authorization: "SPEC-0078-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute unused helper removal

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1, WU2 and WU3 of [SPEC-0078-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `chore/cancel-unused-specs` from `main` (`7b86687`).

###### Ownership

User instruction received on 2026-12-23: cancel SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058, delete the four unused modules of the last four Specs with their tests, correct the related documents, and merge to main with a separate PR.

User instruction received on 2026-12-23: SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058 have no legal, audit or recovery reason to be kept, so delete their five document folders; take the four deleted modules and their tests out of the criteria of SPEC-0059; exempt the module deletion from the RED record; and merge this with the module deletion to main in a separate PR.

Platform Engineer writes these files of other default writers for this change only, until the PR merges: `0001-workspace-maintenance.md` and `0001-producer-release-and-rollback.md` (Ops Manager), `0002-producer-local-adoption.md` (Product Manager), `0030-pinned-shared-inputs.md` (System Architect), the removed folder `docs/03.specs/0043-producer-local-adoption` (Delivery Lead and Developer), `docs/03.specs/README.md` (Governance Architect), `registry.json` (Docs Governance), and the four deleted test modules (QA Inspector). The first review found this assignment missing, so it was recorded after the first edits of `0001-workspace-maintenance.md`, `docs/03.specs/README.md` and `registry.json`.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | Four modules and their tests, five Spec Packages, the criteria of SPEC-0059, and the documents that name or link them | [SPEC-0078-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0078 | draft -> approved | User instruction received on 2026-12-23: cancel SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058, delete the four unused modules of the last four Specs with their tests, correct the related documents, and merge to main with a separate PR; and the instruction of the same day that confirms no hold and approves the folder deletion, the criteria change of SPEC-0059 and the RED exemption | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0078-cancel-unused-helpers/01.tasks/tsk-0001-cancel-unused-helpers.md |
| SPEC-0078-PLAN-0001 | draft -> approved | User instruction received on 2026-12-23: cancel SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058, delete the four unused modules of the last four Specs with their tests, correct the related documents, and merge to main with a separate PR; and the instruction of the same day that confirms no hold and approves the folder deletion, the criteria change of SPEC-0059 and the RED exemption | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0078-cancel-unused-helpers/01.tasks/tsk-0001-cancel-unused-helpers.md |
| SPEC-0078-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-23: cancel SPEC-0043, SPEC-0052, SPEC-0055, SPEC-0057 and SPEC-0058, delete the four unused modules of the last four Specs with their tests, correct the related documents, and merge to main with a separate PR; and the instruction of the same day that confirms no hold and approves the folder deletion, the criteria change of SPEC-0059 and the RED exemption | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0078-cancel-unused-helpers/01.tasks/tsk-0001-cancel-unused-helpers.md |

#### Execution Log

##### Work Performed

1. **WU1:** Deleted the four modules and their four test modules, their eight rows in `scripts/README.md`, and the two passages of Workspace Maintenance that called two of them operational. The rule against wildcard cleanup stays.
2. **WU2:** Restored the 15 files of the five packages from `origin/main` (`7b86687ed736d2b8acd9d94c806feea9e1229b78`) into a temporary folder, compared them, and removed the folders. Pointed the link of REQ-0002 and one link of the release runbook to current documents, dropped the second link of the runbook, and replaced the pointer of ADR-0030 with the Git history path.
3. **WU3:** Took the four modules and their tests out of SPEC-0059 and its Plan, and removed its link to SPEC-0058. Its Task has new evidence, and AC-0001 and AC-0002 there wait for acceptance again.

##### Blockers and Decisions

- **Disposition of the five packages.** The user cancelled them and withdrew every criterion. No criterion moves to another Task.

| Package | Criteria withdrawn | Status at the source revision | Reason |
| --- | --- | --- | --- |
| `docs/03.specs/0043-producer-local-adoption` | AC-0001, AC-0002, AC-0003 | Spec, Plan and Task `draft` | The draft asks for 19 bundle members and the source lock has 20. REQ-0002 and the release runbook hold the current requirements and operating steps |
| `docs/03.specs/0052-a05-parallel-roles` | AC-0001, AC-0002, AC-0003 | Task `in-progress` | Its module is deleted. `scripts/harness/parallel-dispatch.py` covers leases and fencing |
| `docs/03.specs/0055-a08-quality-git` | AC-0001, AC-0002, AC-0003 | Task `in-progress` | Its module is deleted. The validation CLI selects the checks |
| `docs/03.specs/0057-a10-forecast-observability` | AC-0001, AC-0002, AC-0003 | Task `in-progress` | Its module is deleted |
| `docs/03.specs/0058-a12-prepare-cutover` | AC-0001, AC-0002, AC-0003 | Task `in-progress` | Its module is deleted |

- **Hold and authorization.** Asked the user on 2026-12-23. The user confirmed that there is no legal, audit or recovery hold, and authorized the removal of the five folders. Rollback restores the folders from the source revision in a new PR.
- **Unfinished duties of SPEC-0043.** Its Task still listed a complete validation, a new hosted result and the operational handover. They end with the cancellation. The release runbook keeps the approvals that an operation needs, and ADR-0030 keeps the duty to hold the local `winfs.py` patch until a verified pin replaces it.
- **Consumers.** REQ-0002, the release runbook and SPEC-0059 linked to a removed package, and ADR-0030 named the Task of SPEC-0043 without a link. All four are corrected in this change.
- **Promotion.** The five packages leave nothing to promote. The four module Specs mapped only their rows in `scripts/README.md`, which go with the modules, and SPEC-0043 was never approved.
- **Historical mentions.** SPEC-0045, SPEC-0053, SPEC-0056, SPEC-0059 and SPEC-0061 name the removed packages or modules in text as past facts. SPEC-0045 says that the evidence of SPEC-0043 is preserved as is. From this change on, Git history preserves it.
- **RED exemption, approved by the user on 2026-12-23.** Reason: the change deletes code that nothing calls, so no test can fail before it. Owner: Platform Engineer. Alternate evidence: EVD-0001 is the search on the commit before the change, run after the change, and it finds the names. EVD-0002 finds none, and EVD-0008 shows that the contract modules pass without the files.
- `scripts/lib/question_budget.py` had one caller outside its test, the deleted coordinator. SPEC-0049 owns its future.
- The first run of the nine modules failed, because the runbook linked an architecture description, which the Archive contract does not allow. The link was corrected before EVD-0007.
- A first attempt kept the four packages with a cancelled Task. Document readiness rejects a Plan whose only Task is cancelled, so the packages leave the tree.
- SPEC-0059-TSK-0001 records the other checks of AC-0003 as its EVD-0005 to EVD-0010.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | RED, observed after the change: tracked files of `7b86687`, the commit before it | Git on Windows | `test -z "$(git grep -l -e native_parallel_coordinator -e selective_quality_gate -e provider_observability -e cutover_readiness 7b86687 -- ':!docs/03.specs')"` | 1 | FAIL | The modules, their tests and two documents name them | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | Tracked files of the working tree | Git on Windows | `test -z "$(git grep -l -e native_parallel_coordinator -e selective_quality_gate -e provider_observability -e cutover_readiness -- ':!docs/03.specs')"` | 0 | PASS | No file outside `docs/03.specs` names a deleted module | true | EVD-0001 |
| EVD-0003 | AC-0001 | WU1 | automated | Script list after the deletion | Local Windows Python 3.13 | `python scripts/validation/workspace.py script-inventory` | 0 | PASS | Validation passed | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | 225 contract modules in a Linux clone with this change, without the two that need an empty reservation pool | WSL Linux, Python 3 | `xargs -a ../mods -P 6 -I{} python3 -m unittest {}` | 123 | FAIL | 224 of 225 modules passed; 2,569 tests, 229 skipped. `test_readme_navigation_contract` failed, because the Stage 03 index named the removed SPEC-0043 | true | none |
| EVD-0005 | AC-0002 | WU2 | automated | The 15 files of the five packages, extracted with `git archive origin/main` after `git fetch` | Git on Windows, Git Bash | `cmp -s <file in the tree> <restored file>` | 0 | PASS | A shell loop ran the command once per file, and 15 of 15 files are equal; source `7b86687ed736d2b8acd9d94c806feea9e1229b78:docs/03.specs/` and the five folder names above | true | none |
| EVD-0006 | AC-0002 | WU2 | automated | Every tracked document after the removal | Local Windows Python 3.13 | `python scripts/validation/documents.py cross-links` | 0 | PASS | All internal links are valid | true | none |
| EVD-0007 | AC-0003 | WU3 | automated | The nine modules that SPEC-0059 keeps | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest tests/template_contract/documents/test_architecture_archive_contract.py tests/template_contract/documents/test_governance_ownership.py tests/template_contract/runtime/test_portable_runtime.py tests/template_contract/runtime/test_question_budget.py tests/template_contract/runtime/test_memory_state_guard.py tests/template_contract/runtime/test_memory_layout.py tests/template_contract/runtime/test_antigravity_hook_adapter.py tests/template_contract/runtime/test_skill_discovery_guard.py tests/template_contract/runtime/test_dependency_cooldown.py` | 0 | PASS | 48 tests OK | true | none |
| EVD-0008 | AC-0001 | WU1 | automated | The same 225 modules on the final tree, after the index correction | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | Ran once per module in several batches; 225 of 225 passed, 2,569 tests, 229 skipped | true | EVD-0004 |
| EVD-0009 | AC-0002 | WU2 | automated | Document readiness on the final tree | Local Windows Python 3.13 | `python scripts/validation/readiness.py doc-readiness` | 0 | PASS | Validation passed | true | none |
| EVD-0010 | AC-0001 | WU1 | review | The whole change, by reading only | Independent code reviewer, read-only | review | n/a | PASS | Three passes. Approve on three conditions: a full rerun, a readiness pass, and a correction of two sentences. EVD-0008, EVD-0009 and this edit meet them; the reviewer did not see them | true | none |
| EVD-0011 | AC-0002 | WU2 | review | The whole change, by reading only | Independent code reviewer, read-only | review | n/a | PASS | Same review and conditions as EVD-0010, for WU2 | true | none |
| EVD-0012 | AC-0003 | WU3 | review | The whole change, by reading only | Independent code reviewer, read-only | review | n/a | PASS | Same review and conditions as EVD-0010, for WU3 | true | none |
| EVD-0013 | AC-0001 | WU1 | review | EVD-0001, EVD-0002, EVD-0004 and EVD-0008, checked on 2026-12-23 in a clone of `99130de` | Independent code reviewer | review | n/a | PASS | Both searches gave the recorded exit codes. The one module that failed in EVD-0004 fails with SPEC-0043 in the index and passes without it, on Windows. The reviewer did not repeat the 225 modules | true | none |

##### Resolution Links

EVD-0002 resolves EVD-0001. The independent review in EVD-0013 covers EVD-0001 and EVD-0002. The independent review in EVD-0013 covers EVD-0004 and EVD-0008. EVD-0008 resolves EVD-0004: it repeats every module after the Stage 03 index stopped naming SPEC-0043. Document readiness had failed on the same text, and EVD-0009 records the pass.

Not run: `test_parallel_dispatch` and `test_parallel_codex_standin`. They need an empty reservation pool, and two leftover reservations hold it.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0002; EVD-0003; EVD-0008; EVD-0010; EVD-0013 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0005; EVD-0006; EVD-0009; EVD-0011 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0007; EVD-0012 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Platform Engineer | none |

##### Remaining Conditions

None. The PR checks that ran passed, and PR #54 merged as `99130de762711f7fd024dbb2d674c2f9da30e968`. On 2026-12-23 the user gave the final approval of SPEC-0078. `test_parallel_dispatch` and `test_parallel_codex_standin` were not run.

#### Handoff

##### Promotion Receipt

This package promotes nothing.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Unused helper removal plan](../plan.md) | Direct parent Plan. |
