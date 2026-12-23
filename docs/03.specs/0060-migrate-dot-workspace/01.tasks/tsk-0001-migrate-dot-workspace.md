---
title: "Execute _workspace to .workspace/** migration"
version: "1.0.4"
type: "sdlc/task"
status: "completed"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0060-TSK-0001"
parent_ids: ["SPEC-0060-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute _workspace to .workspace/** migration

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0060-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/migrate-dot-workspace` on branch `feat/migrate-dot-workspace` from `main` (`4a86768`).

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-14 request to complete the `_workspace` to `.workspace/**` migration.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User requested completing the `_workspace` to `.workspace/**` migration | [SPEC-0060-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0060 | docs/03.specs/0060-migrate-dot-workspace/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0060-PLAN-0001 | docs/03.specs/0060-migrate-dot-workspace/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Moved all 7 tracked transient workspace README indexes from `_workspace/` to `.workspace/**` via `git mv`.
2. Migrated active tracked `_workspace` path references across 84 files (`.gitignore`, `.graphifyignore`, `README.md`, `mkdocs.yml`, `.github/`, `.agents/`, `docs/00.workspace/`, `docs/99.templates/`, `scripts/`, `tests/`), updated `workspace_constants.py` regexes with `(?![A-Za-z0-9_-])` to protect `.workspace-memory` and `.workspace-env`, and bumped frontmatter versions on every modified governed Markdown document.

##### Blockers and Decisions

Closed historical Spec records (`SPEC-0045`–`SPEC-0059`) are preserved untouched.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Limit of EVD-0001.** On Linux, 2 of 34 tests of `test_workspace_paths.py` fail at the commit of this package: `test_bootstrap_dry_run_is_console_only` and `test_release_preview_registered_path_is_accepted_in_dry_run`. The release preparation refused the workspace identity of this derived repository. PR #39 (`18c2c22`) did not fix them: from that commit on, both are skipped in a derived workspace. A third check, the subcase for `release-template-pr.yml`, passed at the commit of this package and is skipped too. With the skips forced off on `99130de`, all three fail.
- **Decision of the user of 2026-12-23.** The three skipped checks are not applicable to this derived repository: the two release preparation tests and the subcase for `release-template-pr.yml`. The reviewer of EVD-0011 found a small gap: no test covers that `workflow_roles.py` rejects this workflow file. That was read, not run.
- **Correction of the Spec.** The Spec gives `WORKSPACE_PREFIX` as `.workspace/**`. The value in the code is the folder name without the wildcard.
- **Limit on Windows.** The same module ends with an import error on Windows at the commit of this package.
- **Open question.** The pattern in `workspace_constants.py` may miss a path that is written with backslashes. That was read, not tested.
- **Limit of the first evidence.** Some decisions name more checks than their rows ran, and no row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Workspace path, topology, shell token, and preview ignore contract tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest discover -s tests/template_contract/workspace -p "test_*.py"` | 0 | PASS | All workspace tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | `workspace.py paths`, `script-inventory`, `docs_ownership.py`, and `contracts` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py paths` | 0 | PASS | Workspace path validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-23 after the change: the parent of `c6551ec36a83ea69be212e8b3a8cd31172a5f012` with the tests of that commit | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests/template_contract/workspace/test_workspace_paths.py` | 1 | FAIL | 42 failures and 2 errors in 34 tests | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | Observed on 2026-12-23: the same tests on `c6551ec36a83ea69be212e8b3a8cd31172a5f012`, the commit of this package | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests/template_contract/workspace/test_workspace_paths.py` | 1 | FAIL | 1 failure and 1 error in 34 tests | true | none |
| EVD-0006 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-23: the same tests on `99130de762711f7fd024dbb2d674c2f9da30e968` | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests/template_contract/workspace/test_workspace_paths.py` | 0 | PASS | On `main` at `99130de`: 34 tests, no failure, 4 skipped | true | EVD-0004; EVD-0005 |
| EVD-0007 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0008 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #23 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve for `main`. The package alone did not meet AC-0001 at its commit | true | none |
| EVD-0009 | AC-0001 | WU1 | review | EVD-0004, EVD-0005 and EVD-0006, reproduced on 2026-12-23 in clones | Independent code reviewer | review | n/a | FAIL | The counts match, but the two tests of EVD-0005 are skipped on `99130de` and not fixed. That supports "not applicable", which nobody has accepted yet | true | none |
| EVD-0010 | AC-0001 | WU1 | automated | The same tests on `dbac5884129b069be98f17b3df6945c055677258`, read with the decision of the user that the three skipped checks are not applicable here | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests/template_contract/workspace/test_workspace_paths.py` | 0 | PASS | 34 tests, no failure, 4 skipped: the three checks and one that needs Windows file sharing | true | EVD-0009 |
| EVD-0011 | AC-0001 | WU1 | review | EVD-0004, EVD-0005, EVD-0006, EVD-0009 and EVD-0010 with the decision of the user of 2026-12-23 | Independent code reviewer | review | n/a | PASS | Resolved. The first two need release preparation, which refuses a derived workspace; the third concerns a workflow that this repository does not have. With the skips forced off all three fail. No skip hides a failure of the `.workspace/**` prefix | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the `.workspace/**` migration locally. GitHub shows 7 successful checks on PR #23. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0006 resolves EVD-0004. EVD-0006 resolves EVD-0005. The change of this package removed most of the failures, and PR #39 skips the last two, so EVD-0006 does not show a fix for EVD-0005. EVD-0009 states this. On 2026-12-23 the user decided that these checks are not applicable to this repository, which answers EVD-0009. EVD-0010 resolves EVD-0009. The independent review in EVD-0011 covers EVD-0004 and EVD-0006. The independent review in EVD-0011 covers EVD-0005 and EVD-0006. The independent review in EVD-0011 covers EVD-0009 and EVD-0010.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0006; EVD-0008; EVD-0009; EVD-0010; EVD-0011 | The tests that apply pass on `main` (EVD-0010). Two tests failed at the commit of this package (EVD-0005); they and a third check are skipped, and the user decided on 2026-12-23 that they are not applicable here. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0008 | Path, inventory, ownership, and contract checks passed. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0003; EVD-0007; EVD-0008 | Ruff, Prettier, doc-readiness, and lifecycle checks passed. The performing role recorded this. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |

##### Remaining Conditions

None. On 2026-12-23 the user gave the final approval of SPEC-0060 after the correction in EVD-0009.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | `.workspace/**` canonical transient root | `docs/00.workspace/03.process/0002-documentation-protocol.md` | Section 7 | c6551ec36a83ea69be212e8b3a8cd31172a5f012 | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Migrate dot workspace plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`Q12`, `D16`)
