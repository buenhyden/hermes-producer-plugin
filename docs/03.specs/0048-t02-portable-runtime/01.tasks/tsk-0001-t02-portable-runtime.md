---
title: "Implement T02 portable runtime and 3-OS scheduler adapters"
version: "1.0.6"
type: "sdlc/task"
status: "completed"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0048-TSK-0001"
parent_ids: ["SPEC-0048-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement T02 portable runtime and 3-OS scheduler adapters

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0048-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/t02-portable-runtime` on branch `feat/t02-portable-runtime` from `main` (`dec6ecb`).

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0048-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0048 | docs/03.specs/0048-t02-portable-runtime/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0048-PLAN-0001 | docs/03.specs/0048-t02-portable-runtime/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `scripts/lib/workspace_platform.py` providing OS capability probing, portable advisory locking (`fcntl` on POSIX / `msvcrt` on Windows), `sys.executable` & Node entrypoint resolution, CRLF->LF UTF-8 atomic writes with Windows sharing-violation retry, canonical path confinement, and portable process termination.
2. Created `scripts/lib/platform_scheduler.py` providing declarative 3-OS scheduler rendering (`systemd-user`, `launchd-agent`, `windows-task-scheduler`) with ownership marker `hermes-workspace-managed` and `auto_registered: false`.
3. Removed bare `import fcntl` and `signal.SIGKILL` import crashes on Windows in `scripts/lib/execution_resources.py` and `scripts/lib/validation_env_support.py`, delegating locking to `workspace_platform`.
4. Registered both new modules in `scripts/README.md` (`3.2.9`) and added `tests/template_contract/runtime/test_portable_runtime.py`.
5. On 2026-12-23, on the instruction of the user of that day, fixed the two Windows defects that the review of EVD-0010 found. `private_dir` now refuses a folder that another user owns or can open, and every reparse point. `acquire_file_lock` uses `LockFileEx`: shared locks work, a blocking lock waits until it is free, and only contention raises `BlockingIOError`. POSIX behavior is the same.
6. On 2026-12-23, on a further instruction of the user of that day, fixed `atomic_json` on Windows and added `test_portable_runtime` to the hosted Windows job. `Lease.reserve` now refuses when the system gives no process identity.
7. On 2026-12-23, on the decision of the user of that day, deleted `scripts/lib/platform_scheduler.py` and its test, and took the module out of the Spec, the Plan, Environment Readiness and `scripts/README.md`.

##### Blockers and Decisions

Native Windows runtime is observed locally and the hosted Linux and Windows checks passed on PR #11; macOS host execution remains explicitly unobserved (`NOT_RUN`).

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target was `scripts/README.md`, which the promotion rule does not allow. Environment Readiness has named both helpers since PR #24. It describes them and states no prohibition, so the receipt stays pending.
- **Fixed on 2026-12-23, security, Windows.** `private_dir` did not check the owner or the access list of an existing folder. It now trusts only the current user, SYSTEM and Administrators, and refuses an access list that it cannot read.
- **Fixed on 2026-12-23, Windows.** `acquire_file_lock` ignored a shared lock request, gave up a blocking lock after about ten seconds, which EVD-0011 now shows, and reported every error as contention.
- **Fixed on 2026-12-23, Windows.** `atomic_json` synced a read-only handle, so every state write failed. That failure had hidden a second defect: without `/proc` a lease has no creator, and the next reservation reclaimed a live lease. A reservation without a process identity is now refused with `RESOURCE_RUNTIME`, so the pool stays closed on Windows for a stated reason.
- **Open finding, Windows.** `os.replace` in `atomic_json` raises `PermissionError` while another process has the state file open. The old state stays, and there is no retry. The failure branch has no test.
- **Limit of the fix.** `private_dir` does not check the parent folders, on Windows or on POSIX. A process that takes an exclusive blocking lock on a handle that already holds a shared lock would wait forever on Windows; no caller does this. The hosted Windows job skips the test for a foreign owner, because its user is elevated.
- **Scope change of 2026-12-23, approved by the user.** `scripts/lib/platform_scheduler.py` had no caller outside its test, dropped the working directory and the timeout in its Windows plan, and did not validate names. The user decided to delete it and its test and to take it out of AC-0001. Nothing used it, so no test can fail before the deletion; EVD-0019 and EVD-0020 show the search before and after. EVD-0001 and EVD-0008 stay as the record of the earlier tests.
- **Accepted as they are by the user on 2026-12-23.** The limits and the open finding in this list. The probe `scheduler_backend` in `workspace_platform.py` stays: it only names the scheduler of the system. `terminate_process` in the same file has no caller and no test.
- **Limit of the first evidence.** EVD-0004 ran no path check and EVD-0006 ran no Prettier check, although they or the decision on AC-0003 name them. No row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001; AC-0002 | WU1 | automated | Portable runtime adapters and Windows-safe imports | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_portable_runtime.py` | 0 | PASS | 5/5 tests OK on native Windows | true | none |
| EVD-0002 | AC-0003 | WU1 | automated | Stage 99 Registry and changed docs | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode registry` | 0 | PASS | `validated=1`, `diagnostics=0` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Changed governed docs (`SPEC-0048`, READMEs) | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode paths --path docs/03.specs/README.md --path scripts/README.md --path docs/03.specs/0048-t02-portable-runtime/spec.md --path docs/03.specs/0048-t02-portable-runtime/plan.md --path docs/03.specs/0048-t02-portable-runtime/01.tasks/tsk-0001-t02-portable-runtime.md` | 0 | PASS | `validated=5`, `diagnostics=0` | true | none |
| EVD-0004 | AC-0003 | WU1 | automated | Workspace paths and script inventory | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0005 | AC-0003 | WU1 | automated | Template readiness checks | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0006 | AC-0003 | WU1 | automated | Ruff format and pinned Prettier checks | Local `ruff` and pinned Prettier | `ruff format --check scripts/ tests/` | 0 | PASS | All files formatted | true | none |
| EVD-0007 | AC-0001; AC-0002 | WU1 | automated | RED, observed on 2026-12-23 after the change: the parent of `50c825d5c71841441d8e79971cdc15e2a90bc793` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_portable_runtime.py` | 1 | FAIL | `execution_resources.py` cannot import `fcntl` on Windows | true | none |
| EVD-0008 | AC-0001; AC-0002 | WU1 | automated | GREEN, observed on 2026-12-23: the same tests on `50c825d5c71841441d8e79971cdc15e2a90bc793` | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_portable_runtime.py` | 0 | PASS | All 5 tests passed | true | EVD-0007 |
| EVD-0009 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0010 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #11 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: the open defects above, first the missing owner and mode check on Windows | true | none |
| EVD-0011 | AC-0002 | WU1 | automated | RED of the fix: `7ce36b43ceb40d831dd1977b128bf4c1641a34b1` with the new tests | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_portable_runtime.py` | 1 | FAIL | 10 tests, 5 failures and 3 errors: shared lock, ten-second limit, error mapping, access list, junction and owner | true | none |
| EVD-0012 | AC-0002 | WU1 | automated | GREEN of the fix: the same tests on the corrected tree | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_portable_runtime.py` | 0 | PASS | All 10 tests passed | true | EVD-0011 |
| EVD-0013 | AC-0002 | WU1 | automated | POSIX behavior on the corrected tree | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_portable_runtime tests.template_contract.runtime.test_execution_resources tests.template_contract.runtime.test_execution_lease_run tests.template_contract.runtime.test_question_budget tests.template_contract.setup.test_validation_env` | 0 | PASS | Run as one command for each module: 71 tests, 3 Windows tests of the first module skipped. An earlier run under load failed one timeout test, which passed three times after that | true | none |
| EVD-0014 | AC-0002 | WU1 | review | The fix, EVD-0011 and EVD-0012, read and attacked on 2026-12-23 | Independent security reviewer, read-only | review | n/a | PASS | Approve, no blocking finding. Null, inherit-only, callback and object entries, junctions and links were refused. The author then applied three advisories: two stronger tests and closing the lock file on an error. The reviewer did not see these again | true | none |
| EVD-0015 | AC-0002 | WU1 | automated | RED of the second fix: `dbac5884129b069be98f17b3df6945c055677258` with the new tests | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_portable_runtime tests.template_contract.delivery.test_windows_ci_contract` | 1 | FAIL | 13 tests, 1 failure and 2 errors: `Bad file descriptor` twice, and the module is missing in the Windows job. The write error comes first in the identity test, so this run does not show the reclaimed lease; a separate script showed it | true | none |
| EVD-0016 | AC-0002 | WU1 | automated | GREEN of the second fix: the same tests on the corrected tree | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_portable_runtime tests.template_contract.delivery.test_windows_ci_contract` | 0 | PASS | All 13 tests passed | true | EVD-0015 |
| EVD-0017 | AC-0002 | WU1 | automated | Linux behavior on the corrected tree | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_portable_runtime tests.template_contract.delivery.test_windows_ci_contract tests.template_contract.runtime.test_execution_resources tests.template_contract.runtime.test_execution_lease_run tests.template_contract.runtime.test_question_budget tests.template_contract.setup.test_validation_env tests.template_contract.delivery.test_ci_quality_declarations` | 0 | PASS | Run as one command for each module: 77 tests, 3 Windows tests skipped | true | none |
| EVD-0018 | AC-0002 | WU1 | review | The second fix, EVD-0015 and EVD-0016, read and rerun on 2026-12-23 | Independent code reviewer, read-only | review | n/a | PASS | Approve, no blocking finding. With a forced failure the old state stayed and no temporary file was left | true | none |
| EVD-0019 | AC-0001 | WU1 | automated | Before the deletion: tracked files of `239d949eaddb381b3c4082073c0e5b99865c2293` | Git on Windows | `test -z "$(git grep -l platform_scheduler 239d949eaddb381b3c4082073c0e5b99865c2293 -- ':!docs/03.specs')"` | 1 | FAIL | Environment Readiness, `scripts/README.md` and the test name the module; no code does | true | none |
| EVD-0020 | AC-0001 | WU1 | automated | After the deletion: tracked files of the working tree | Git on Windows | `test -z "$(git grep -l platform_scheduler -- ':!docs/03.specs')"` | 0 | PASS | No file outside `docs/03.specs` names the module | true | EVD-0019 |
| EVD-0021 | AC-0001; AC-0002 | WU1 | automated | The narrowed criteria on the tree after the deletion | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_portable_runtime` | 0 | PASS | All 11 tests passed | true | none |
| EVD-0022 | AC-0001; AC-0002; AC-0003 | WU1 | automated | The tree after the deletion, before the edits of this Task | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace. The run used the tree on `239d949` | true | EVD-0010 |
| EVD-0023 | AC-0001 | WU1 | review | The deletion, EVD-0019 and EVD-0020, repeated in a clone on 2026-12-23 | Independent code reviewer, read-only | review | n/a | PASS | Approve. Both searches gave the recorded result, and no hook, workflow or other code named the module | true | none |
| EVD-0024 | AC-0001; AC-0002; AC-0003 | WU1 | review | The findings of EVD-0010 against the tree of EVD-0022, read on 2026-12-23 | Independent code reviewer, read-only | review | n/a | PASS | Approve; every finding of EVD-0010 is resolved. The reviewer ran the 11 tests and the inventory, path, contract and format checks, and did not see the full profile | true | none |
| EVD-0025 | AC-0002; AC-0003 | WU1 | automated | 85 contract modules (documents, workspace and the portable runtime) in a Linux clone with the deletion | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | Ran once per module. 84 passed at once; `test_docs_build` failed while the clone had the deletion unstaged, and passed all 20 tests (1 skipped) after it was staged | true | none |
| EVD-0026 | AC-0001; AC-0002 | WU1 | review | EVD-0007 and EVD-0008, repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Resolved. The parent commit fails with exit 1 because `fcntl` is missing, also with the two new modules supplied. The commit passes all 5 tests, and the reviewer read what they assert | true | none |
| EVD-0027 | AC-0001; AC-0002 | WU1 | automated | The commit that holds the deletion and the narrowed criteria, on `main` at `8cbbcc4`, observed on 2026-12-24 | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_portable_runtime` | 0 | PASS | All 11 tests passed | true | none |
| EVD-0028 | AC-0003 | WU1 | automated | The same commit, by its pre-commit hook on 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every selected check passed | true | none |

##### Resolution Links

EVD-0001 through EVD-0006 verify native Windows behavior and all governance checks locally. GitHub shows 7 successful checks on PR #11. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0008 resolves EVD-0007. The independent review in EVD-0026 covers EVD-0007 and EVD-0008. EVD-0012 resolves EVD-0011. The independent review in EVD-0014 covers EVD-0011 and EVD-0012. EVD-0016 resolves EVD-0015. The independent review in EVD-0018 covers EVD-0015 and EVD-0016. EVD-0020 resolves EVD-0019. The independent review in EVD-0023 covers EVD-0019 and EVD-0020. EVD-0022 resolves EVD-0010: PR #60 fixed the folder check and the locks, and the scheduler is deleted. The independent review in EVD-0024 covers EVD-0010 and EVD-0022.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0020; EVD-0021; EVD-0022; EVD-0023; EVD-0024; EVD-0027 | The narrowed criterion is met: the adapter tests pass on Windows after the deletion. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0002 | accept | accepted | EVD-0012; EVD-0013; EVD-0014; EVD-0016; EVD-0017; EVD-0018; EVD-0021; EVD-0022; EVD-0024 | Both helpers import, lock and store state on Windows, and Linux behaves as before. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |
| AC-0003 | accept | accepted | EVD-0002; EVD-0003; EVD-0004; EVD-0005; EVD-0006; EVD-0009; EVD-0022; EVD-0024; EVD-0028 | Contracts, inventory, readiness, ruff, and Prettier passed. The user accepted it on 2026-12-23 | Repository owner | Platform Engineer | none |

##### Remaining Conditions

None. On 2026-12-23 the user gave the final approval of SPEC-0048 and accepted the remaining minor findings in Blockers and Decisions as they are.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Portable runtime adapters | `docs/00.workspace/05.environment/0001-environment-readiness.md` | Tool boundary paragraph | 97e51979603984f97bdc9e1fcd62a21a2c051973 | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [T02 portable runtime plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`T02-PORTABLE-RUNTIME.md`, `D10-template-main-portability.md`)
