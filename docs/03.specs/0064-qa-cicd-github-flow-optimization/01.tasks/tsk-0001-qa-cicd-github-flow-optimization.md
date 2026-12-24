---
title: "Execute QA, CI/CD, and governance documentation alignment to main-only GitHub Flow"
version: "1.1.2"
type: "sdlc/task"
status: "in-progress"
owner: "Infra DevOps"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0064-TSK-0001"
parent_ids: ["SPEC-0064-PLAN-0001"]
initial_authorization: "SPEC-0064-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute QA, CI/CD, and governance documentation alignment to main-only GitHub Flow

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1, WU2, and WU3 of [SPEC-0064-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs on branch `ci/qa-cicd-github-flow-optimization` created from `main` (`3a92fd4`). Local Git hooks are installed via `bash scripts/harness/install-push-guard.sh`.

###### Ownership

Infra DevOps executes WU1–WU3 under the user's explicit 2026-12-19 approval of Phase 2 and documentation/PR/merge instructions.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved `main`-only GitHub Flow, deleting `release-template-pr.yml`, activating `ruff check` and product coverage, syncing Stage 00 docs/validators, and completing commit/PR/merge/cleanup | [SPEC-0064-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0064 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 plan and documentation sync | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0064-qa-cicd-github-flow-optimization/01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md |
| SPEC-0064-PLAN-0001 | draft -> approved | User explicit 2026-12-19 approval of Phase 2/3 plan and documentation sync | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0064-qa-cicd-github-flow-optimization/01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md |
| SPEC-0064-TSK-0001 | draft -> ready -> in-progress | User explicit 2026-12-19 approval of Phase 2/3 plan and documentation sync | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0064-qa-cicd-github-flow-optimization/01.tasks/tsk-0001-qa-cicd-github-flow-optimization.md |

#### Execution Log

##### Work Performed

1. **WU1 (`.github/**` workflows & metadata):** Deleted `.github/workflows/release-template-pr.yml`; aligned `.github/dependabot.yml`, `.github/SECURITY.md`, `.github/repository-surface.md`, `.github/labeler.yml`, and PR workflows (`ci-global.yml`, `ci-security.yml`, `pr-lint.yml`, `labeler.yml`) to `main`-only GitHub Flow; added `pr-scope` docs-only classifier, pip caching, `test_reuse_licensing`, single-pass Producer unit/SACL tests with Cobertura XML coverage (`>= 75%` via `check-coverage.sh`), and Python CodeQL (`languages: actions, python`); updated `release.yml` to run `test_reuse_licensing` and pip caching.
2. **WU2 (Hooks, Ruff lint, Security, Impact & Validators):** Activated `[lint]` (`E4, E7, E9, F`) in `.ruff.toml`, enabled `ruff-check` in `.pre-commit-config.yaml`, added `python-lint-check` leaf to `profiles.py` and `final_index_style.py`, fixed Windows `python3` Store stub resolution in `.pre-commit-config.yaml` and `scripts/harness/git-hooks/pre-push`, removed commit-stage duplicate markdown/yaml/shell lint and narrowed derived Producer-only impact in `validation_impact.py`, expanded `scripts/qa/validate-security.sh` and `install-stack-toolchain.sh` to cover `producer/` and 7 root Producer `.py` modules, aligned `protected-branch-push.py` and workflow/metadata validators & contract tests to `main`-only flow, and installed local Git hooks (`pre-commit`, `commit-msg`, `pre-push`, `pre-push.legacy`).
3. **WU3 (Governance & Repository Docs):** Updated `0001-ci-cd-workflow.md`, `0003-git-workflow.md`, `0001-approval-boundaries.md`, `0005-quality-standards.md`, `0001-environment-readiness.md`, `0001-workspace-control-plane.md`, `.agents/governance/formatting-and-linting.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `scripts/README.md`, `tests/README.md`, `docs/99.templates/registry.json` (`SPEC=64`), `docs/03.specs/README.md`, and created `SPEC-0064`.

##### Blockers and Decisions

- `dev` and `origin/dev` do not exist in this derived repository; under the user's explicit `main`-only GitHub Flow approval, branch synchronization applies to `main` and `origin/main` only.
- `producer/patches/winfs_local_admin.py` is a locked text patch fragment appended onto `publisher/winfs.py` during assembly, so it carries a targeted `F821` per-file ignore in `.ruff.toml` to keep `source-lock.json` hashes intact.
- Coverage in `windows-validation` installs `coverage==7.13.4` into `$env:RUNNER_TEMP\cov-lib` (`PYTHONPATH`) so the hash-locked `.workspace-env/windows-managed/venv` remains unmodified.

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** CI/CD Workflow section 3 and R48 now state CodeQL and the security scan of `producer/`. Quality Standards section 2 and R50 now state `ruff check`.
- **Limit of the first evidence.** EVD-0002 covers nine delivery tests. `test_ci_boundaries` was not among them, and it failed on the merge commit, mostly because of the deleted `release-template-pr.yml`. It passes on the current `main`.
- **Review of EVD-0004.** The performing role recorded it, and PR #30 shows no review.
- **Open finding.** Advisory. A change of `producer/` or its tests only selects path, code style, Python, YAML and Prettier checks, so no Shell, Markdown lint or link check runs on that PR (`scripts/validation/validation_impact.py`).
- **Open finding.** Advisory. `scripts/harness/git-hooks/pre-push` takes any `python3` on the path. Without the managed environment, the Windows Store stub stops every push. No push passes unchecked, but item 2 of Work Performed claims more.
- **Receipt.** The performing role recorded the acceptance of PROM-0001 at the merge. The final approval of the user covers it at completion.
- **Later change.** SPEC-0065 split `windows-validation` into two jobs.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | 7 active `main`-only workflows and strict derived GitHub metadata | Managed Windows Python 3.12 venv | `python scripts/validation/delivery.py workflows` | 0 | PASS | 7 workflows passed; metadata, inventory, runtime, router, relations, and cross-links passed | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | Full Python/YAML corpus, security scanner, commit deduplication, and delivery unit tests | Managed Ruff 0.16.6, yamllint 1.38.0, Git Bash, Python 3.12 | `ruff check .` | 0 | PASS | 0 ruff errors, 768 formatted, 0 yamllint issues, security OK, 9/9 delivery tests OK, commit deduplication verified | true | none |
| EVD-0003 | AC-0003 | WU3 | automated | 8 root Producer test modules (85 tests), Cobertura XML coverage, local Git hooks, and `doc-readiness` | Local Windows Python 3.13 + coverage 7.13.4 + Git Bash + managed venv | `bash .github/checks/check-coverage.sh coverage/producer-coverage.xml` | 0 | PASS | 85 tests OK (1 non-elevated SACL skip); coverage 78.96% >= 75%; 4 local hooks [OK]; doc-readiness passed | true | none |
| EVD-0004 | AC-0001; AC-0002; AC-0003 | WU3 | review | Full diff across workflows, hooks, validators, and Stage 00 docs | solo_owner_review=performed | review | 0 | PASS | Solo owner approved scope, `main`-only GitHub Flow, ruff lint, coverage, and Stage 00 policy updates | true | none |
| EVD-0005 | AC-0002 | WU2 | automated | RED, observed on 2026-12-24 after the change: the parent of `704257f0945acbf078a71bd73b50a5ba75f7b6f8` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_protected_branch_push tests.template_contract.delivery.test_windows_ci_contract` | 1 | FAIL | 2 of 6 tests failed: no pre-push hook entry and no Windows job in the result check | true | none |
| EVD-0006 | AC-0002 | WU2 | automated | GREEN, observed on 2026-12-24: the same tests on `704257f0945acbf078a71bd73b50a5ba75f7b6f8` | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_protected_branch_push tests.template_contract.delivery.test_windows_ci_contract` | 0 | PASS | All 6 tests passed | true | EVD-0005 |
| EVD-0007 | AC-0002 | WU2 | review | EVD-0005 and EVD-0006, repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Both results were reproduced | true | none |
| EVD-0008 | AC-0001; AC-0002; AC-0003 | WU3 | review | The commit of PR #30 and `main` at `e385d9fc85bb20a462b88b68ddef79daf0220f9f`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: CodeQL and the `producer/` security scan are not in CI/CD Workflow, and `ruff check` is not in Quality Standards | true | none |
| EVD-0009 | AC-0001; AC-0002; AC-0003 | WU3 | automated | The repaired records and policies on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `cross-links`, `workspace.py paths`, `docs_ownership.py` and Prettier passed too | true | EVD-0008 |
| EVD-0010 | AC-0001; AC-0002; AC-0003 | WU3 | review | The findings of EVD-0008 against the tree of EVD-0009, read on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve: R48 and R50 match the workflows and the Ruff configuration, and the earlier findings are resolved or recorded | true | none |

##### Resolution Links

EVD-0001 through EVD-0004 verify the changed files locally. GitHub shows 8 successful checks on PR #30, and the other checks were skipped.

EVD-0006 resolves EVD-0005. The independent review in EVD-0007 covers EVD-0005 and EVD-0006. EVD-0009 resolves EVD-0008: this change adds what the review missed. The independent review in EVD-0010 covers EVD-0008 and EVD-0009.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0004; EVD-0009; EVD-0010 | Delivery, metadata, inventory, runtime, router, relations, and links passed. The performing role recorded this; the final approval of the user is open | none | Infra DevOps | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0004; EVD-0006; EVD-0007; EVD-0009; EVD-0010 | Ruff lint/format, yamllint, security scan, deduplication, and delivery contract tests passed. The performing role recorded this; the final approval of the user is open | none | Infra DevOps | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0004; EVD-0009; EVD-0010 | Single-pass Producer tests + 78.96% coverage (>= 75%), local Git hooks, and doc-readiness passed. The performing role recorded this; the final approval of the user is open | none | Infra DevOps | none |

##### Remaining Conditions

The final approval of the user. The open findings in Blockers and Decisions are advisory. PR #30 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | `main`-only GitHub Flow and deduplicated stage checks | `docs/00.workspace/03.process/0003-git-workflow.md` | Sections 1, 3, 4, 6 & `.pre-commit-config.yaml` | `704257f` | yes | PASS | Infra DevOps | Server branch-protection tracked in SPEC-0065 |
| PROM-0002 | The PR scope and conditional Windows jobs, CodeQL for Python, and the security scan of `producer/` | `docs/00.workspace/03.process/0001-ci-cd-workflow.md` | Sections 2 and 3, R8 and R48 | pending PR merge | yes | Pending | none | Merge commit |
| PROM-0003 | Single-pass Producer coverage (`>= 75%`) and `ruff check` | `docs/00.workspace/04.quality/0005-quality-standards.md` | Section 2 and R50 | pending PR merge | yes | Pending | none | Merge commit |

##### Next Owner

Infra DevOps completes this Task after the final approval, with the merge commit of the promoted rules.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [QA, CI/CD, and governance documentation optimization plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
