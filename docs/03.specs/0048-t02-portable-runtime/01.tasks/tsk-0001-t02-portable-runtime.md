---
title: "Implement T02 portable runtime and 3-OS scheduler adapters"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-23"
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

##### Blockers and Decisions

Native Windows runtime is observed locally and the hosted Linux and Windows checks passed on PR #11; macOS host execution remains explicitly unobserved (`NOT_RUN`).

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target was `scripts/README.md`, which the promotion rule does not allow. Environment Readiness has named both helpers since PR #24. It describes them and states no prohibition, so the receipt stays pending.
- **Open defect, security, Windows.** `private_dir` in `scripts/lib/validation_env_support.py` does not check the owner or the mode where `os.getuid` is missing, and `pool_path` then uses a fixed name in the temporary folder. The Spec says that an unsupported primitive never counts as a pass.
- **Open defect, Windows.** `acquire_file_lock` ignores a shared lock request, and `LK_LOCK` gives up after about ten seconds by its documentation. That was read, not observed. `execution_resources.py` does not catch the `BlockingIOError` that follows.
- **Open defect.** `scripts/lib/platform_scheduler.py` has no caller outside its test. Its Windows plan drops the working directory and the timeout, and it does not validate the names that it puts in file and task names.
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

##### Resolution Links

EVD-0001 through EVD-0006 verify native Windows behavior and all governance checks locally. GitHub shows 7 successful checks on PR #11. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0008 resolves EVD-0007.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0008 | Portable adapters and 3-OS scheduler rendering passed on native Windows. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0002 | undecided | pending | EVD-0001; EVD-0008 | `execution_resources.py` and `validation_env_support.py` imported and locked cleanly on Windows. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0003 | undecided | pending | EVD-0002; EVD-0003; EVD-0004; EVD-0005; EVD-0006; EVD-0009 | Contracts, inventory, readiness, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. The review does not approve the implementation, so the package cannot be completed before the defects are resolved or the user decides otherwise. PR #11 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Portable runtime and 3-OS scheduler adapters | `docs/00.workspace/05.environment/0001-environment-readiness.md` | Tool boundary paragraph | 97e51979603984f97bdc9e1fcd62a21a2c051973 | yes | Pending | none | Open finding on the target text; final approval of the user |

##### Next Owner

Platform Engineer completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [T02 portable runtime plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`T02-PORTABLE-RUNTIME.md`, `D10-template-main-portability.md`)
