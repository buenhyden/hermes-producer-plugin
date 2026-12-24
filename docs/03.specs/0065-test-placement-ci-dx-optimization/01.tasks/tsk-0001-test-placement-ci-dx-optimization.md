---
title: "Execute test placement, Windows CI split, DX, legacy cleanup, and GitHub protection alignment"
version: "1.1.2"
type: "sdlc/task"
status: "in-progress"
owner: "Infra DevOps"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0065-TSK-0001"
parent_ids: ["SPEC-0065-PLAN-0001"]
initial_authorization: "SPEC-0065-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute test placement, Windows CI split, DX, legacy cleanup, and GitHub protection alignment

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1, WU2, and WU3 of [SPEC-0065-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs on branch `ci/test-placement-ci-dx-optimization` created from `main` (`5736c1a`).

###### Ownership

Infra DevOps executes WU1–WU3 under the user's explicit 2026-12-19 approval of Phase 2 plan, `pre-push` unit hook, `gh api` server settings, stale branch cleanup, and legacy root config removal.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved Phase 2 plan, conditional `pre-push` Producer unit test hook, `gh api` GitHub server protection/merge settings, stale branch cleanup, and unused legacy root config cleanup | [SPEC-0065-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0065 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 plan and server/branch/config scope | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0065-test-placement-ci-dx-optimization/01.tasks/tsk-0001-test-placement-ci-dx-optimization.md |
| SPEC-0065-PLAN-0001 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 plan and server/branch/config scope | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0065-test-placement-ci-dx-optimization/01.tasks/tsk-0001-test-placement-ci-dx-optimization.md |
| SPEC-0065-TSK-0001 | draft -> ready -> in-progress | User explicit 2026-12-19 approval of Phase 2/3 plan and server/branch/config scope | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0065-test-placement-ci-dx-optimization/01.tasks/tsk-0001-test-placement-ci-dx-optimization.md |

#### Execution Log

##### Work Performed

1. **WU1 (Runner, DX & Derived Tests):** Created `scripts/qa/run-producer-tests.py` and `tests/template_contract/delivery/test_run_producer_tests.py`; cached Stage 99 registry loading in `scripts/validation/docs_inventory.py` (`validate_readme_indexes` 33.4s → 4.65s); auto-prepended `.workspace-env/node/node_modules/.bin` in `scripts/setup/windows_validation_env.py`; fixed `validation_impact.py` mapped-policy matching for dual-profile Stage 00 docs; added derived-mode skip guards to template-only tests (`test_checkout_materialization`, `test_delivery_workflows`, `test_ci_boundaries`, `test_versioned_release`, `test_docs_build`) and aligned `test_changed_profile_selection`.
2. **WU2 (CI Split, Pre-push Guard & Legacy Cleanup):** Split `ci-global.yml` into 3-tier `pr-scope` (`producer_required`, `portability_required`) with parallel `windows-producer` (no 63s managed toolset install; calls `run-producer-tests.py --tier all --sacl --coverage`) and `windows-portability` (7 portability + 5 derived delivery contract checks); added conditional `producer-unit-tests` pre-push hook and removed unused `check-readthedocs` and `hadolint-docker` hooks in `.pre-commit-config.yaml`; deleted `.hadolint.yaml` and `.readthedocs.yaml`; updated `workflow_phase.py`, `workflow_shape.py`, `test_windows_ci_contract.py`, and `test_ci_boundaries.py`.
3. **WU3 (Docs, Runbook, Registry & SPEC-0065):** Corrected `RUN-0001` (`0001-producer-release-and-rollback.md`) member counts from `19` to `20`, removed residual `dev` reference in `0009-versioning.md`, updated `0001-ci-cd-workflow.md`, `0003-git-workflow.md`, `0005-quality-standards.md`, `tests/application/README.md`, `tests/README.md`, `scripts/README.md`, `README.md`, `CONTRIBUTING.md`, `.github/repository-surface.md`, `SPEC-0064-TSK-0001`, `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC=65`), and created `SPEC-0065`.

##### Blockers and Decisions

- Legacy root config consumer audit confirmed `.hadolint.yaml` and `.readthedocs.yaml` have zero active consumers in this derived workspace, while `.env.example`, `mkdocs.yml`, `DESIGN.md`, `.graphifyignore`, `.prettierrc.json`, and `.prettierignore` are consumed by active validators and retained.
- `test_install_producer_windows.py` already separates `SaclFixtureTests`, `WindowsStagingTests`, and `PrivilegedSaclCopyTests`, so `run-producer-tests.py` targets those classes directly without breaking existing test IDs.

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The three targets state the promoted rules. The performing role recorded the acceptance in the receipt at the merge. The final approval of the user covers it at completion.
- **Deletion receipt.** The GitHub activity log shows that two stale branches were deleted on 2026-12-19 at 03:55 UTC, after the merge of PR #33. The comparison with `main` shows that both tips are contained in it. `sync/live-0.4.8-843` was at `84e687df0cab57b1c0bd0254611177a5d53207b1`, and `release/0.4.9-w1` was at `9e32feeb27f20c49836df641bd242dc56f489539`. Restore either with `gh api -X POST repos/<owner>/<repo>/git/refs -f ref=refs/heads/<branch> -f sha=<tip>`. The receipt was written on 2026-12-24, not at the deletion.
- **Limit of the first evidence.** `test_ci_boundaries`, which this package edited, had two failures and one error on the merge commit in the environment of the review. It passes on the current `main`.
- **Review of EVD-0003.** The performing role recorded it, and PR #33 shows no review.
- **Open finding.** Advisory. `run-producer-tests.py` ignores `--threshold` without `--coverage` and exits 0. The hosted job passes both options.
- **Open finding.** Advisory. The roles Docs Governance and Platform Engineer still name the deleted `.readthedocs.yaml` and `.hadolint.yaml`.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Unified Producer unit tier (70 tests), delivery/profile contract tests (16 + 1), and cached `validate_readme_indexes` | Python 3.13 / Managed Python 3.12 | `python scripts/qa/run-producer-tests.py --tier unit` | 0 | PASS | 70 unit tests in 1.04s; 16/16 delivery tests OK; mapped-policy test OK; `validate_readme_indexes` 4.65s (0 errors) | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | 7 active workflows, strict derived metadata, script inventory, Ruff, yamllint, and doc contracts | Managed Python 3.12, Ruff 0.16.6, yamllint 1.38.0 | `python scripts/validation/delivery.py workflows` | 0 | PASS | 7 workflows passed; metadata, inventory, ruff, yamllint, and doc contracts passed | true | none |
| EVD-0003 | AC-0003 | WU3 | review | Full diff across runner, hooks, CI split, validators, legacy cleanup, and docs/runbook | solo_owner_review=performed | review | 0 | PASS | Solo owner approved Phase 2/3 plan, pre-push unit guard, legacy config cleanup, GitHub API settings, and stale branch pruning | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-24 after the change: the parent of `f01cb79c65b3ad47b791c84ff8e10ac733033baa` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_run_producer_tests tests.template_contract.delivery.test_windows_ci_contract` | 1 | FAIL | All 5 tests failed: no Producer runner and no split Windows jobs | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-24: the same tests on `f01cb79c65b3ad47b791c84ff8e10ac733033baa` | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_run_producer_tests tests.template_contract.delivery.test_windows_ci_contract` | 0 | PASS | All 5 tests passed | true | EVD-0004 |
| EVD-0006 | AC-0001 | WU1 | review | EVD-0004 and EVD-0005, repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Both results were reproduced | true | none |
| EVD-0007 | AC-0003 | WU3 | review | The commit of PR #33 and `main` at `e385d9fc85bb20a462b88b68ddef79daf0220f9f`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes, records only: AC-0003 was accepted while its decision called it pending, without a settings readback and a deletion receipt | true | none |
| EVD-0008 | AC-0003 | WU3 | automated | The settings of `main` and of the repository on GitHub, read on 2026-12-24 | GitHub CLI, read-only | `gh api repos/<owner>/<repo>/branches/main/protection` | 0 | PASS | Three strict required checks, linear history, rules enforced for administrators, no force push and no deletion. `gh api repos/<owner>/<repo>` shows squash merges only and the deletion of a merged branch | true | none |
| EVD-0009 | AC-0003 | WU3 | automated | The repaired records and policies on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `cross-links`, `workspace.py paths`, `docs_ownership.py` and Prettier passed too | true | EVD-0007 |
| EVD-0010 | AC-0003 | WU3 | review | The findings of EVD-0007 against the tree of EVD-0009, read on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve: the settings, both deletions and both branch tips match GitHub, and the earlier findings are resolved or recorded | true | none |
| EVD-0011 | AC-0002 | WU2 | review | The split Windows jobs, the retired configuration files and the synchronized documents on `main` at `e385d9fc85bb20a462b88b68ddef79daf0220f9f` | Independent code reviewer, read-only | review | n/a | PASS | The criterion is met; later packages added a Linux Attester job | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the changed files locally. GitHub shows 9 successful checks on PR #33, and the other checks were skipped.

EVD-0005 resolves EVD-0004. The independent review in EVD-0006 covers EVD-0004 and EVD-0005. EVD-0009 resolves EVD-0007: this change adds what the review missed. The independent review in EVD-0010 covers EVD-0007 and EVD-0009.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0003; EVD-0005; EVD-0006 | Tiered runner, DX caching/PATH, and delivery/profile contract tests passed. The performing role recorded this; the final approval of the user is open | none | Infra DevOps | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0003; EVD-0011 | Split Windows CI, retired legacy configs, validators, and synced docs/runbook passed. The performing role recorded this; the final approval of the user is open | none | Infra DevOps | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0008; EVD-0009; EVD-0010 | GitHub settings read back, PR #33 merged with passing checks, and the deletion receipt is in Blockers and Decisions. The performing role recorded this; the final approval of the user is open | none | Infra DevOps | none |

##### Remaining Conditions

The final approval of the user. The open findings in Blockers and Decisions are advisory. PR #33 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Unified tiered Producer runner and `windows-producer` coverage | `docs/00.workspace/04.quality/0005-quality-standards.md` | Section 2 & `scripts/qa/run-producer-tests.py` | `f01cb79` | yes | PASS | Infra DevOps | Hosted PR #33 `windows-producer` 51s PASS |
| PROM-0002 | 3-tier `pr-scope`, parallel `windows-producer`/`windows-portability`, retired `.readthedocs.yaml` | `docs/00.workspace/03.process/0001-ci-cd-workflow.md` | R8, R45, Sections 2 & 6 | `f01cb79` | yes | PASS | Infra DevOps | GitHub server `main` protection & Squash-only applied |
| PROM-0003 | 20-member lock alignment in Producer release runbook | `docs/05.operations/03.runbooks/0001-producer-release-and-rollback.md` | Procedure & Verification | `f01cb79` | yes | PASS | Ops Manager | Verified in PR #33 |

##### Next Owner

Infra DevOps completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Test placement, Windows CI split, and DX optimization plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
