---
title: "Execute Code Review strategy, CODEOWNERS, PR triage, and contributor guidance alignment"
version: "1.1.4"
type: "sdlc/task"
status: "completed"
owner: "Infra DevOps"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0066-TSK-0001"
parent_ids: ["SPEC-0066-PLAN-0001"]
initial_authorization: "SPEC-0066-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute Code Review strategy, CODEOWNERS, PR triage, and contributor guidance alignment

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 and WU2 of [SPEC-0066-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs on branch `ci/code-review-strategy-optimization` created from `main` (`f01cb79`).

###### Ownership

Infra DevOps executes WU1–WU2 under the user's explicit 2026-12-19 approval of Phase 2/3 Code Review optimization and GitHub label registration.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved Phase 2/3 Code Review optimization, metadata/CI triage updates, CONTRIBUTING review guide, and GitHub label creation | [SPEC-0066-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0066 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 Code Review optimization | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0066-code-review-strategy-optimization/01.tasks/tsk-0001-code-review-strategy-optimization.md |
| SPEC-0066-PLAN-0001 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 Code Review optimization | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0066-code-review-strategy-optimization/01.tasks/tsk-0001-code-review-strategy-optimization.md |
| SPEC-0066-TSK-0001 | draft -> ready -> in-progress | User explicit 2026-12-19 approval of Phase 2/3 Code Review optimization | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0066-code-review-strategy-optimization/01.tasks/tsk-0001-code-review-strategy-optimization.md |

#### Execution Log

##### Work Performed

1. **WU1 (GitHub Labels, Review Metadata, CI Triage & Validator):** Created GitHub labels `producer`, `tests`, `runbook`, and `security-lock` via `gh label create`; added Product & Lock ownership section to `.github/CODEOWNERS` and enforced derived Producer ownership in `scripts/validation/repo_metadata.py`; upgraded `.github/PULL_REQUEST_TEMPLATE.md` with human Code Review Focus while preserving all required markers; expanded `.github/labeler.yml` without forbidden generic globs; added zero-extra-job PR Review Triage Summary (size tier, inferred Review Risk, Locked-File Alert) to `ci-global.yml` `pr-scope` and covered it in `test_windows_ci_contract.py`; added local Developer Mode skip hint to `tests/application/producer/run_windows_bundle_tests.py`.
2. **WU2 (Contributor Guide, Docs & SPEC-0066):** Added `## Code Review Guidelines` to `CONTRIBUTING.md` and removed stale `For New Projects` boilerplate; updated `.github/repository-surface.md`, `SPEC-0065-TSK-0001` (`f01cb79`), `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC=66`), and created `SPEC-0066`.
3. **Correction of 2026-12-24 (WU1):** `pr-scope` lists the old and the new name of a renamed file. `repo_metadata.py` requires an owner line for each Product & Lock path of the Spec. Two tests cover this, and one of them runs the script of the workflow.
4. **Second correction of 2026-12-24 (WU1):** The triage summary keeps a file name inside its code span, rates permission, owner, guard and release files as high, and counts a non-ASCII Markdown name as a document. `repo_metadata.py` reports an unreadable workspace identity and a later catch-all owner line.

##### Blockers and Decisions

- `repo_metadata.py` prohibits the generic `tests/**` glob in `.github/labeler.yml` (`FORBIDDEN_ACTIVE_GLOBS`), so the `tests` label matches explicit paths (`test_*.py`, `tests/application/producer/**`, `tests/template_contract/**`, `scripts/qa/run-producer-tests.py`).

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former targets, the repository surface and the contributor guide, are not allowed targets.
- **Resolved on 2026-12-24.** The PR triage listed changed files without the old name of a renamed file, so moving `source-lock.json` or a file out of `producer/` raised no locked-file alert.
- **Resolved on 2026-12-24.** `repo_metadata.py` checked three paths of the Product & Lock list. It checks the whole list now. `CODEOWNERS` has `tests/application/**`, which includes the narrower path of the Spec.
- **Resolved on 2026-12-24.** The triage summary showed file names without escaping them, so a name could add a heading or a link to it.
- **Resolved on 2026-12-24.** The triage gave a medium risk to permission, owner and release files that Quality Standards puts in the high class, and it counted a non-ASCII Markdown name as code.
- **Resolved on 2026-12-24.** `repo_metadata.py` skipped the Producer owner check when it could not read the workspace identity, and it accepted a later catch-all rule that overrides the owners.
- **Review of EVD-0003.** The performing role recorded it. It lists no finding, and PR #34 shows no review.
- **Later change.** SPEC-0067 changed the size and risk rules of the triage.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range, and some decisions name more checks than their rows ran.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Workflows, strict derived metadata (`CODEOWNERS`, `labeler.yml`, PR template), doc contracts, transitions, relations, and links | Managed Python 3.12 | `python scripts/validation/delivery.py metadata --strict-derived` | 0 | PASS | Workflows (7), metadata, contracts, transitions, relations, and cross-links passed | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Ruff lint/format, yamllint, and delivery contract unit tests (16/16) | Managed Ruff 0.16.6, yamllint 1.38.0, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_windows_ci_contract` | 0 | PASS | 0 ruff/yamllint issues; delivery contract tests passed | true | none |
| EVD-0003 | AC-0003 | WU2 | review | Full diff across CODEOWNERS, PR template, labeler, pr-scope triage, repo_metadata, bundle runner hint, and CONTRIBUTING | solo_owner_review=performed | review | 0 | PASS | Solo owner approved Code Review strategy, label setup, and documentation sync | true | none |
| EVD-0004 | AC-0002 | WU1 | automated | RED, observed on 2026-12-24 after the change: the parent of `10f71d1a7793734e545df9ef0d12141bbd84d695` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/delivery/test_windows_ci_contract.py` | 1 | FAIL | The triage summary is not in the workflow | true | none |
| EVD-0005 | AC-0002 | WU1 | automated | GREEN, observed on 2026-12-24: the same tests on `10f71d1a7793734e545df9ef0d12141bbd84d695` | Windows, Python 3.12 | `python -m unittest tests/template_contract/delivery/test_windows_ci_contract.py` | 0 | PASS | The test passed | true | EVD-0004 |
| EVD-0006 | AC-0003 | WU2 | automated | The repaired records on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `documents.py cross-links`, `workspace.py paths` and Prettier passed too | true | none |
| EVD-0007 | AC-0001 | WU1 | review | The commit of PR #34 and `main` at `1261f06`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: a renamed locked file raises no alert, and the validator enforces three of the listed owner paths | true | none |
| EVD-0008 | AC-0003 | WU2 | review | The commit of PR #34 and `main` at `1261f06`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | PASS | The labels exist, and the hosted checks of PR #34 passed. Ruff, yamllint and the delivery unit tests were not checked | true | none |
| EVD-0009 | AC-0001 | WU1 | automated | RED: `359671c0d34b960016667439001f7cc4f285fc2f` with the new tests | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_windows_ci_contract` | 1 | FAIL | Two moved locked files raised no alert, and ten missing owner lines passed | true | none |
| EVD-0010 | AC-0001 | WU1 | automated | GREEN: the same tests on the corrected workflow and validator | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_windows_ci_contract` | 0 | PASS | All 3 tests passed | true | EVD-0009 |
| EVD-0011 | AC-0001 | WU1 | automated | The delivery test modules, and each module that reads the workflow, the validator or `CODEOWNERS`, on `359671c0d34b960016667439001f7cc4f285fc2f` with the change, before the edits of this Task | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 25 modules passed; 326 tests, 28 skipped. The corrected test module passed again after the advice of EVD-0012 | true | EVD-0007 |
| EVD-0012 | AC-0001 | WU1 | review | The two blocking findings of EVD-0007 against the change of EVD-0011, with EVD-0009 and EVD-0010 repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve: both findings are resolved, and no simulated change lowered a risk or a flag. One advice, to isolate the new test from inherited `GIT_*` variables, was applied after the review and not reviewed again. The reviewer did not run the Linux modules or a hosted check | true | none |
| EVD-0013 | AC-0001 | WU1 | automated | RED: `902402c03fce36ad84ce0d4d2679a9534e3abe5a` with the new tests | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_windows_ci_contract` | 1 | FAIL | 16 failures in 5 of 8 tests: the risk of seven files, a file name, a document count, the identity and six catch-all lines | true | none |
| EVD-0014 | AC-0001 | WU1 | automated | GREEN: the same tests on the corrected workflow and validator | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_windows_ci_contract` | 0 | PASS | All 8 tests passed | true | EVD-0013 |
| EVD-0015 | AC-0001 | WU1 | automated | The delivery test modules, and each module that reads the workflow, the validator or `CODEOWNERS`, on `902402c03fce36ad84ce0d4d2679a9534e3abe5a` with the change, before the edits of this Task | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 25 modules passed; 331 tests, 28 skipped | true | none |
| EVD-0016 | AC-0001 | WU1 | review | The three advisory findings against the change of EVD-0015, read and simulated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve: the three findings are resolved, and no simulated change lowered a risk or a flag. The reviewer repeated the RED and the GREEN of the first version, then confirmed the catch-all rule of the final version and its 8 tests. Informational: a Markdown name with a quotation mark or a control character still counts as code in the size. Not checked by the reviewer: Linux, a hosted run and the full profile | true | none |
| EVD-0017 | AC-0002 | WU1 | automated | The change that EVD-0015 and EVD-0016 describe, committed as `3a320fde3d15c2914fc1805bae1eaf39371b287c` | Windows pre-commit hook | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every hook passed | true | none |
| EVD-0018 | AC-0002 | WU1 | review | EVD-0004 and EVD-0005 repeated in a clone, and ruff, yamllint and the 8 tests on the present change, on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve AC-0002 on the condition that the hooks pass at the commit, which EVD-0017 shows. The reviewer saw the FAIL and the later PASS | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the changed files locally. GitHub shows 9 successful checks on PR #34. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004. EVD-0010 resolves EVD-0009. EVD-0011 resolves EVD-0007. The independent review in EVD-0012 covers EVD-0009 and EVD-0010. The independent review in EVD-0012 covers EVD-0007 and EVD-0011. EVD-0014 resolves EVD-0013. The independent review in EVD-0016 covers EVD-0013 and EVD-0014. The independent review in EVD-0018 covers EVD-0004 and EVD-0005.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0010; EVD-0011; EVD-0012; EVD-0014; EVD-0015; EVD-0016 | Workflows, strict derived metadata, and document checks passed. The corrections of 2026-12-24 resolved every finding of the review. The user accepted it on 2026-12-24 | Repository owner | Infra DevOps | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0005; EVD-0017; EVD-0018 | Ruff, yamllint, delivery tests, and local hooks passed. The user accepted it on 2026-12-24 | Repository owner | Infra DevOps | none |
| AC-0003 | accept | accepted | EVD-0003; EVD-0006; EVD-0008 | Labels registered; PR #34 merged later. The user accepted it on 2026-12-24 | Repository owner | Infra DevOps | none |

##### Remaining Conditions

None. On 2026-12-24 the user gave the final approval of SPEC-0066 for the state after the corrections.

#### Handoff

##### Promotion Receipt

This package promotes nothing. The former targets are a workflow index and the contributor guide, which the promotion rule does not allow. Quality Standards holds the rules on review risk, and the `change-review` Skill holds those on severity.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Code Review strategy optimization plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
