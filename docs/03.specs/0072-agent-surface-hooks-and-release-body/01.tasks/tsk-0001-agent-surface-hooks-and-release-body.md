---
title: "Execute agent surface hooks and release body repair"
version: "1.0.3"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0072-TSK-0001"
parent_ids: ["SPEC-0072-PLAN-0001"]
initial_authorization: "SPEC-0072-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute agent surface hooks and release body repair

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 to WU3 of [SPEC-0072-PLAN-0001](../plan.md).

##### Inputs and Authority

Work runs on branch `fix/agent-surface-hooks` from `main` (`8ab7076`).

###### Ownership

User instruction received on 2026-12-22: check, improve and update the hooks, Skills, rules, roles, governance, agents, prompts and knowledge.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | The guard, the adapter, the release body and the policy texts | [SPEC-0072-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0072 | draft -> approved | User instruction received on 2026-12-22: check, improve and update the hooks, Skills, rules, roles, governance, agents, prompts and knowledge | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0072-agent-surface-hooks-and-release-body/01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md |
| SPEC-0072-PLAN-0001 | draft -> approved | User instruction received on 2026-12-22: check, improve and update the hooks, Skills, rules, roles, governance, agents, prompts and knowledge | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0072-agent-surface-hooks-and-release-body/01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md |
| SPEC-0072-TSK-0001 | draft -> ready -> in-progress | User instruction received on 2026-12-22: check, improve and update the hooks, Skills, rules, roles, governance, agents, prompts and knowledge | docs/00.workspace/04.quality/0001-approval-boundaries.md | docs/03.specs/0072-agent-surface-hooks-and-release-body/01.tasks/tsk-0001-agent-surface-hooks-and-release-body.md |

#### Execution Log

##### Work Performed

1. **Check:** The paths, links, `ws.sh` commands and model names in the agent documents exist and agree with their sources. The projection, runtime contract, harness contract and Skill quality checks passed before the change. The roles, Skills, prompts and knowledge files needed no correction.
2. **WU2:** The Claude guard now also runs for the PowerShell tool and reads `git.exe` and `gh.exe`. The first review found that it read POSIX syntax only, so it now rewrites a PowerShell line before it reads it. The Antigravity adapter asks the same guard, so it denies a push to `main` or `dev`, which it allowed before. It reads a line as POSIX and as PowerShell, waits at most 4 seconds for each, and it asks when the guard file is missing.
3. **WU3:** The renderer looks for the text of the current PR template. One checklist line of the template lost the word `approved`, because the renderer refuses outcome words. The four skipped tests run again.
4. **WU1:** Provider Support states what the guard covers and why no PowerShell permission rule exists. The CI/CD Workflow follows Approval Boundaries on a hand-made tag, and Versioning says the same. The note on `fcntl` names only the scripts that need it.
5. **WU2:** An automated security review of commit `48ab1ec` found three gaps, all corrected: quoted `<#` could hide a push from the guard, the adapter did not read PowerShell spelling, and the adapter ignored the directory that the command names.
6. **WU2:** `test_bootstrap_transition` passes a POSIX path to Bash, so it also passes on native Windows.

##### Blockers and Decisions

- Two owners split the write scope as the Plan states. One agent carried out the work units in turn.
- In a session that has the PowerShell tool, the secret-read and destructive-command denies do not apply to it. Whether to add PowerShell rules is left to the user, because such a rule also turns the tool on.
- `test_parallel_dispatch` shares a reservation pool with other sessions on this WSL account, and it fails there on `main` too. This change touches no code of that module, so its result does not decide a criterion here. The user asked that no reservation be removed.
- The Antigravity adapter is not registered in a native `hooks.json`. Registering it is left to the user.
- `ClaudeSessionHookTests` has five results that fail on native Windows, before and after this change. The Linux run decides them.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU2 | automated | RED: the adapter module with the new cases, on the former code | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 1 | FAIL | The adapter allowed a push to `main` | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | RED: the guard module with the new cases, on the former code | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_git_delivery_guard` | 1 | FAIL | `gh.exe` and `Git.exe` got no decision | true | none |
| EVD-0003 | AC-0002 | WU2 | automated | RED: the runtime contract module with the new matcher, on the former code | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_runtime_contracts` | 1 | FAIL | The matcher was `Bash`. Five session hook results failed too, for a reason that this change does not touch | true | none |
| EVD-0004 | AC-0003 | WU3 | automated | RED: the delivery workflow module without the four skips, on the former code | Windows, Python 3.12 | `python -m unittest tests.template_contract.delivery.test_delivery_workflows` | 1 | FAIL | The renderer did not find the text of the PR template | true | none |
| EVD-0005 | AC-0002 | WU2 | automated | RED: the PowerShell cases that the review asked for, before the correction | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_git_delivery_guard.PowerShellTests` | 1 | FAIL | Six forms, among them backtick continuation and a backslash path, got no decision. The recheck added a `$r =` prefix and a `<# #>` comment, which also failed first | true | none |
| EVD-0006 | AC-0002 | WU2 | automated | The adapter module after the correction | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 0 | PASS | All 6 tests passed | true | EVD-0001 |
| EVD-0007 | AC-0002 | WU2 | automated | The guard module after the correction | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_git_delivery_guard` | 0 | PASS | All 28 tests passed | true | EVD-0002; EVD-0005 |
| EVD-0008 | AC-0002 | WU2 | automated | The runtime contract module | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_runtime_contracts` | 0 | PASS | All 42 tests passed, the session hook tests included | true | EVD-0003 |
| EVD-0009 | AC-0003 | WU3 | automated | The delivery workflow module | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.delivery.test_delivery_workflows` | 0 | PASS | 16 tests ran, and the one skip is for a retired workflow | true | EVD-0004 |
| EVD-0010 | AC-0002 | WU2 | automated | The guard module after the correction | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_git_delivery_guard` | 0 | PASS | All 28 tests passed | true | EVD-0002; EVD-0005 |
| EVD-0011 | AC-0002 | WU2 | automated | The bootstrap transition module with the POSIX path | Windows, Python 3.12 | `python -m unittest tests.template_contract.setup.test_bootstrap_transition` | 0 | PASS | All 27 tests passed; four subtests failed on Windows before | true | none |
| EVD-0012 | AC-0001 | WU1 | automated | The policy texts and routers | Windows, Python 3.12 | `python scripts/validation/runtime.py doc-governance` | 0 | PASS | Root and folder routers passed | true | none |
| EVD-0013 | AC-0001 | WU1 | review | Working tree of this change | Independent code reviewer, read-only | review | n/a | PASS | The texts support the criterion. The reviewer asked for the changed profile result as a row of its own | true | none |
| EVD-0014 | AC-0002 | WU2 | review | Working tree of this change | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported after two findings were corrected | true | none |
| EVD-0015 | AC-0003 | WU3 | review | Working tree of this change | Independent code reviewer, read-only | review | n/a | PASS | The criterion is supported | true | none |
| EVD-0016 | AC-0002 | WU2 | automated | The dispatch module, run alone on this change and then on `main` (`8ab7076`) | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_parallel_dispatch` | 1 | FAIL | The same 23 results failed on both, while the shared reservation pool held two reservations. In the full contract run before the correction, the other 229 modules passed | false | none |
| EVD-0017 | AC-0001 | WU1 | automated | The staged change, run by the pre-commit hook for commit `48ab1ec` | Windows, Python 3.12 | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every selected member passed | true | none |
| EVD-0018 | AC-0002 | WU2 | automated | RED: the cases of the security review, on commit `48ab1ec` | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 1 | FAIL | The adapter allowed a push to `main` in PowerShell spelling | true | none |
| EVD-0019 | AC-0002 | WU2 | automated | RED: the quoted comment and quote cases, on commit `48ab1ec` | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_git_delivery_guard.PowerShellTests` | 1 | FAIL | Three lines that hide a push got no decision | true | none |
| EVD-0020 | AC-0002 | WU2 | automated | The adapter module after the security corrections | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_antigravity_hook_adapter` | 0 | PASS | All 7 tests passed | true | EVD-0018 |
| EVD-0021 | AC-0002 | WU2 | automated | The guard module after the security corrections | WSL Ubuntu, Python 3.12 | `python3 -m unittest tests.template_contract.runtime.test_git_delivery_guard` | 0 | PASS | All 28 tests passed | true | EVD-0019 |
| EVD-0022 | AC-0002 | WU2 | review | The security corrections after commit `48ab1ec` | Independent code reviewer, read-only | review | n/a | PASS | Approve with no blocking finding, recorded here on 2026-12-23. The reviewer noted that a rare form such as `git push origin feat *> $null` is denied | true | none |

##### Resolution Links

EVD-0006 resolves EVD-0001. EVD-0007 and EVD-0010 resolve EVD-0002 and EVD-0005. EVD-0008 resolves EVD-0003, and EVD-0009 resolves EVD-0004. EVD-0020 resolves EVD-0018, and EVD-0021 resolves EVD-0019. The independent review in EVD-0022 covers the last two.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0012; EVD-0013; EVD-0017 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0006; EVD-0007; EVD-0008; EVD-0010; EVD-0011; EVD-0014; EVD-0020; EVD-0021; EVD-0022 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0009; EVD-0015 | Every required check passed, and the user accepted this package on 2026-12-23 | Repository owner | Governance Architect | none |

##### Remaining Conditions

The criteria have none. The PR checks passed, and PR #42 merged as `816d44d915e4876ed7e912b0eb64639a81a54658`. On 2026-12-23 the user approved SPEC-0071 to SPEC-0074. The Task stays `in-progress`, because the completion check reads the promotion record in an older form than the one this package uses.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Reach and limits of the delivery guard | `.agents/governance/provider-support.md` | Gaps and Fallbacks | `816d44d915e4876ed7e912b0eb64639a81a54658` | not-needed | PASS | Repository owner | none |

##### Next Owner

Governance Architect decides whether the completion check or the packages change.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Agent surface hooks and release body plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 Document Registry (`docs/99.templates/registry.json`)
