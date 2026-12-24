---
title: "Implement A09-RUNNERS-BOTS dependency cooldown policy and guard"
version: "1.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0056-TSK-0001"
parent_ids: ["SPEC-0056-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A09-RUNNERS-BOTS dependency cooldown policy and guard

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0056-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a09-runners-bots` on branch `feat/a09-runners-bots` from `main` (`5afca02`).

###### Ownership

Platform Engineer executes WU1 under the user's explicit sequential derived governance instruction.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0056-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0056 | docs/03.specs/0056-a09-runners-bots/spec.md | User instruction (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0056-PLAN-0001 | docs/03.specs/0056-a09-runners-bots/plan.md | User instruction | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `.github/dependency-policy.json` (`1.0.0`, `7/7/14/0/2`, `self_hosted_registered: false`, Dependabot SemVer cooldown support table).
2. Implemented `scripts/lib/dependency_cooldown.py` and 5 unit/CLI tests in `tests/template_contract/runtime/test_dependency_cooldown.py`, and updated `scripts/README.md` (`3.2.17`), `docs/03.specs/README.md` (`8.0.21`), and `docs/99.templates/registry.json` (`SPEC = 56`).
3. On 2026-12-24, deleted `scripts/lib/dependency_cooldown.py` and `tests/template_contract/runtime/test_dependency_cooldown.py`, and took the module out of the Spec, the Plan, `scripts/README.md` and GitHub Repository Governance.

##### Blockers and Decisions

No self-hosted runners are registered or claimed (`self_hosted_registered: false`). Next derived stage skips Template-only `T03-PROJECT-INTAKE` (14/19) and proceeds to `A10-FORECAST-OBSERVABILITY` (15/19).

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target, the script index, is not an allowed target.
- **Module deleted, on the decision of the user of 2026-12-24.** Only its test called it. The three defects that the review found are gone with it. `.github/dependency-policy.json` stays, and a reviewer applies it. No script checks a cooldown. Restore the module with a revert of this change.
- **Effect on completed packages.** Documentation Protocol R22 and R25 keep a completed package as the record of its time, so their text does not change. SPEC-0059 ran nine test modules and `dependency_cooldown.py`. SPEC-0049 deleted one of these test modules and this change deletes another, so seven remain, and AC-0001 and AC-0002 of SPEC-0059 cannot be repeated as written. V-003 of SPEC-0078 names the same nine modules.
- **RED.** The deletion adds no behavior, so it has no failing test of its own. EVD-0004 and EVD-0005 describe the deleted test.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range, and some decisions name more checks than their rows ran.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Dependency cooldown and bot trust unit/CLI tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_dependency_cooldown.py` | 0 | PASS | 5/5 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Script inventory and document contracts | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-24 after the change: the parent of `16e1e2f004e12c8cb82df17dedd7667507ee3c4a` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_dependency_cooldown.py` | 1 | FAIL | The module under test does not exist | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-24: the same tests on `16e1e2f004e12c8cb82df17dedd7667507ee3c4a` | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_dependency_cooldown.py` | 0 | PASS | All 5 tests passed | true | EVD-0004 |
| EVD-0006 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `documents.py cross-links`, `workspace.py paths` and Prettier passed too | true | none |
| EVD-0007 | AC-0001 | WU1 | review | The commit of PR #19 and `main` at `1261f06`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve: the policy file and the evaluator meet AC-0001; the findings are advisory. The review did not verify AC-0002 or AC-0003 | true | none |
| EVD-0008 | AC-0001 | WU1 | automated | `.github/dependency-policy.json` on `3aac4c21db6336c22bad6f61a0ba6bff11d49339` with the module deleted | Windows, Python 3.12 | `python -m json.tool .github/dependency-policy.json` | 0 | PASS | The file holds each value that AC-0001 names | true | none |
| EVD-0009 | AC-0002; AC-0003 | WU1 | automated | The tree of EVD-0008, before the edits of this Task | Windows, Python 3.12 | `python scripts/validation/workspace.py script-inventory` | 0 | PASS | `contracts --mode registry`, `workspace.py paths`, `cross-links`, `transitions.py`, `docs_ownership.py`, Ruff and Prettier also passed | true | none |
| EVD-0010 | AC-0003 | WU1 | automated | The documents, runtime, workspace and profiles test modules on the tree of EVD-0008 | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | All 155 modules passed; 1917 tests, 86 skipped. `test_parallel_dispatch` and `test_parallel_codex_standin` were not run, because two reservations of other work occupy the shared pool | true | none |
| EVD-0011 | AC-0001 | WU1 | review | EVD-0004, EVD-0005 and the tree of EVD-0008, read on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve, after one blocking finding on the completed SPEC-0059 was answered with Documentation Protocol R22 and R25. The first evidence failed and passed as recorded, no caller outside the test was found, and the policy file holds each value. The review did not check AC-0003 beyond Ruff and paths | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the changed files locally. GitHub shows 7 successful checks on PR #19. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004. The independent review in EVD-0011 covers EVD-0004, EVD-0005 and EVD-0008.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0008; EVD-0011 | The policy file declares the values. The user narrowed this criterion on 2026-12-24; the final approval of the user is open | none | Platform Engineer | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0009 | Script inventory and contracts passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0006; EVD-0009; EVD-0010 | Readiness, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |

##### Remaining Conditions

The final approval of the user. PR #19 merged this package, and a second PR deletes the module.

#### Handoff

##### Promotion Receipt

This package promotes nothing. The former target is an index of scripts, which the promotion rule does not allow. GitHub Repository Governance states the cooldown as a manual review.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

Platform Engineer completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A09 runners bots plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A09-RUNNERS-BOTS.md`, `D08`)
