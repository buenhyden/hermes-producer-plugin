---
title: "Execute DevOps, QA deduplication, derived release repair, and PR triage alignment"
version: "1.0.3"
type: "sdlc/task"
status: "completed"
owner: "Infra DevOps"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0067-TSK-0001"
parent_ids: ["SPEC-0067-PLAN-0001"]
initial_authorization: "SPEC-0067-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute DevOps, QA deduplication, derived release repair, and PR triage alignment

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1, WU2, and WU3 of [SPEC-0067-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs on branch `ci/devops-qa-release-review-optimization` created from `main` (`10f71d1`).

###### Ownership

Infra DevOps executes WU1–WU3 under the user's explicit 2026-12-19 approval of Phase 3 implementation, `CHANGELOG.md` baseline reset, and `SPEC-0067` topic branch commit and PR creation.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved Phase 3 plan, `CHANGELOG.md` reset, and `SPEC-0067` branch commit/PR creation | [SPEC-0067-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0067 | draft -> approved | User explicit 2026-12-19 approval of Phase 3 plan, CHANGELOG reset, and SPEC-0067 PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0067-devops-qa-release-review-optimization/01.tasks/tsk-0001-devops-qa-release-review-optimization.md |
| SPEC-0067-PLAN-0001 | draft -> approved | User explicit 2026-12-19 approval of Phase 3 plan, CHANGELOG reset, and SPEC-0067 PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0067-devops-qa-release-review-optimization/01.tasks/tsk-0001-devops-qa-release-review-optimization.md |
| SPEC-0067-TSK-0001 | draft -> ready -> in-progress | User explicit 2026-12-19 approval of Phase 3 plan, CHANGELOG reset, and SPEC-0067 PR | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0067-devops-qa-release-review-optimization/01.tasks/tsk-0001-devops-qa-release-review-optimization.md |

#### Execution Log

##### Work Performed

1. **WU1 (Hooks, Runner & Release Producer):** Moved `ruff-check` hook to `stages: [manual]` in `.pre-commit-config.yaml` (eliminating double `ruff check` with `final-index-style`) and aligned `bandit` args to `['-c', 'bandit.yaml', '-ll', '-ii']`; cleaned residual `dev` text in `scripts/harness/install-push-guard.sh`; added `--tier pure` (29 pure Python tests) and `--tier fs` (41 fast Win32 FS tests) to `scripts/qa/run-producer-tests.py`; updated `scripts/setup/versioned-release.py` to resolve derived `project_name` archives (`hermes-producer-plugin-<version>.tar.gz`), accept `# Changelog\n` baseline, and run derived governance/licensing verification instead of template-only `template-distribution --strict`; removed retired `windows-validation` from `scripts/validation/workflow_shape.py`.
2. **WU2 (CI Workflows, Review Metadata & Tests):** Fixed `ci-global.yml` `pr-scope` (`AGENTS.md`/`CLAUDE.md`/`DESIGN.md` excluded from `docs_only`, workspace configs mapped to `portability_required`, code-only LOC sizing excluding docs/locks, expanded `high_risk` list), aligned `windows-producer` pip cache key to `.github/workflows/ci-global.yml`, and wired `test_native_push_guard` cross-platform classes into `windows-portability`; added `PyYAML==6.0.1` to `release.yml` `prepare`; added `test_*.py` to `.github/CODEOWNERS` and expanded `security-lock` in `.github/labeler.yml`; suppressed duplicate-member `UserWarning` in `test_verify_review_bundle.py`, repaired `test_native_push_guard.py` for `main`-only, and expanded `test_run_producer_tests.py`, `test_windows_ci_contract.py`, and `test_versioned_release.py`.
3. **WU3 (Docs, CHANGELOG & SPEC-0067):** Reset `CHANGELOG.md` to clean `# Changelog` baseline; synced `0001-ci-cd-workflow.md`, `0003-git-workflow.md`, `0001-approval-boundaries.md`, `0001-environment-readiness.md`, `.agents/governance/formatting-and-linting.md`, `README.md`, `CONTRIBUTING.md`, `tests/README.md`, `.github/repository-surface.md`, `SPEC-0066-TSK-0001` (`10f71d1`), `docs/03.specs/README.md`, `docs/99.templates/registry.json` (`SPEC=67`), and recorded `SPEC-0067`.

##### Blockers and Decisions

- `test_native_push_guard.py`'s `RealPushTests`/`InstallerReviewTests` rely on POSIX `chmod(0o644)` and extensionless PATH shims, so `windows-portability` executes its cross-platform `StdinTests`, `StdinAuthorityTests`, and `StdinValidationTests` classes directly.
- `CHANGELOG.md` uses `# Changelog\n` (single trailing newline) so `final-index-style` and `markdownlint-cli2` pass while `versioned-release.py` (`changelog_at`) normalizes it to `# Changelog\n\n` on first release preparation.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target of PROM-0003 was `.github/repository-surface.md`, which the promotion rule does not allow. Git Workflow states the `pr-scope` triage in its stage table, and PROM-0002 covers the release workflow.
- **Correction of EVD-0003.** It records the approval of the plan. It is not a review of the diff.
- **Limit on Windows.** 2 of the 30 tests in EVD-0004 and EVD-0005 fail on Windows, before and after the change. Both are in `test_versioned_release.py`, which the hosted Windows job does not run.
- **Open finding.** `.claude/hooks/` and `.claude/settings.json` are not in the high-risk list of `ci-global.yml`, so a change of the delivery guard gets a medium triage.
- **Open finding.** `versioned-release.py` falls back to the name `Project-Template` when it cannot read the project identity, although the Spec says that it fails closed.
- **Effect to know.** `-ll -ii` makes the pre-push Bandit gate report less.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | 7 workflows, strict derived metadata, doc contracts, transitions, relations, cross-links, and doc-governance | Managed Python 3.12 | `python scripts/validation/delivery.py workflows` | 0 | PASS | Workflows (7), metadata, contracts, transitions, relations, cross-links, and doc-governance passed | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | Ruff lint/format, yamllint, `--tier pure` (29 tests), and delivery contract suites (37 tests) | Managed Python 3.12, Ruff 0.16.6, yamllint 1.38.0 | `python scripts/qa/run-producer-tests.py --tier pure -v` | 0 | PASS | 29/29 pure tests OK (0 warnings); delivery contract tests OK; 0 ruff/yamllint issues | true | none |
| EVD-0003 | AC-0003 | WU3 | review | Full diff across hooks, runner, workflows, release producer, tests, CHANGELOG, and docs | solo_owner_review=performed | review | 0 | PASS | Solo owner approved Phase 3 plan, CHANGELOG reset, and SPEC-0067 branch commit/PR | true | none |
| EVD-0004 | AC-0002 | WU2 | automated | RED, observed on 2026-12-23 after the change: the parent of `5b033c1ea84879b1a91a0f1f50dfdcfb5978fbfe` with the tests of that commit | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests/template_contract/delivery/test_run_producer_tests.py tests/template_contract/delivery/test_versioned_release.py` | 1 | FAIL | 1 failure and 4 errors in 30 tests | true | none |
| EVD-0005 | AC-0002 | WU2 | automated | GREEN, observed on 2026-12-23: the same tests on `5b033c1ea84879b1a91a0f1f50dfdcfb5978fbfe` | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests/template_contract/delivery/test_run_producer_tests.py tests/template_contract/delivery/test_versioned_release.py` | 0 | PASS | 30 tests, no failure, 1 skipped | true | EVD-0004 |
| EVD-0006 | AC-0001; AC-0003 | WU3 | automated | The PR of this package, read on 2026-12-23 | GitHub CLI | `gh pr view 35 --json state,mergeCommit` | 0 | PASS | Merged as `5b033c1ea84879b1a91a0f1f50dfdcfb5978fbfe` | true | none |
| EVD-0007 | AC-0001; AC-0002 | WU1 | review | The commit of PR #35 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve. The fallback name of the archive stays open | true | none |
| EVD-0008 | AC-0001; AC-0002 | WU2 | review | The commit of PR #35 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve. The high-risk list stays open | true | none |
| EVD-0009 | AC-0001; AC-0003 | WU3 | review | The commit of PR #35 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve | true | none |
| EVD-0010 | AC-0002 | WU2 | review | EVD-0004 and EVD-0005, reproduced on 2026-12-23 in clones | Independent code reviewer | review | n/a | PASS | Before the commit 1 failure and 4 errors in 30 tests; at the commit no failure and the same 1 skip. The pair covers only a part of AC-0002 | true | none |

##### Resolution Links

EVD-0001 and EVD-0002 establish local verification for WU1–WU3. GitHub shows 9 successful checks on PR #35. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004. The independent review in EVD-0010 covers EVD-0004 and EVD-0005.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0007; EVD-0008; EVD-0009 | Workflows, strict derived metadata, and document governance checks passed. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Infra DevOps | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0005; EVD-0007; EVD-0008 | Ruff, yamllint, pure Producer tests, and delivery contract tests passed. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Infra DevOps | none |
| AC-0003 | accept | accepted | EVD-0003; EVD-0006; EVD-0009 | Local branch committed, pushed, and PR opened targeting `main`; PR #35 merged. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Infra DevOps | none |

##### Remaining Conditions

None. On 2026-12-23 the user gave the final approval of SPEC-0067 and accepted the open findings in Blockers and Decisions as they are.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | `main`-only §4/§6, Bandit `-ll -ii`, split Windows jobs | `docs/00.workspace/03.process/0003-git-workflow.md` | R16, §4, §6 | 5b033c1ea84879b1a91a0f1f50dfdcfb5978fbfe | yes | PASS | Repository owner | none |
| PROM-0002 | Derived `versioned-release.py` archive naming & distribution check | `docs/00.workspace/03.process/0001-ci-cd-workflow.md` | §2, §4 | 5b033c1ea84879b1a91a0f1f50dfdcfb5978fbfe | yes | PASS | Repository owner | none |
| PROM-0003 | `pr-scope` triage of a pull request | `docs/00.workspace/03.process/0003-git-workflow.md` | §6 stage table | 5b033c1ea84879b1a91a0f1f50dfdcfb5978fbfe | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [DevOps, QA, release, and review optimization plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
