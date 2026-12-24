---
title: "Implement A07-SKILLS discovery contract and boundary guard"
version: "1.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0054-TSK-0001"
parent_ids: ["SPEC-0054-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A07-SKILLS discovery contract and boundary guard

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0054-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a07-skills` on branch `feat/a07-skills` from `main` (`59371df`).

###### Ownership

Platform Engineer executes WU1 under the user's explicit sequential derived governance instruction.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | medium | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0054-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0054 | docs/03.specs/0054-a07-skills/spec.md | User instruction (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0054-PLAN-0001 | docs/03.specs/0054-a07-skills/plan.md | User instruction | User | Current session record |

#### Execution Log

##### Work Performed

1. Created `.agents/governance/skill-discovery-contract.json` (`1.0.0`) documenting Antigravity direct `.agents/skills` reuse (`reuse_canonical: true`, `duplicate_copy_forbidden: true`, `observed_live: false`), forbidden foreign keys (`disable-model-invocation`, `explicit-only`), uninstalled external creator skills (`anthropic-skills:skill-creator`, `ecc:skill-create`: `NOT_RUN`), and blueprint mappings to existing canonical skills.
2. Implemented `scripts/lib/skill_discovery_guard.py`, added 4 unit tests in `tests/template_contract/runtime/test_skill_discovery_guard.py`, and updated `.agents/governance/README.md` (`4.0.4`), `scripts/README.md` (`3.2.15`), `docs/03.specs/README.md` (`8.0.19`), and `docs/99.templates/registry.json` (`SPEC = 54`).
3. On 2026-12-24, changed the guard to read the frontmatter as YAML, removed `evaluate_skill_trigger` and the unchecked copy ban, and corrected the tests, the Spec, the Plan, the contract, `scripts/README.md` and `docs/03.specs/README.md`.

##### Blockers and Decisions

`anthropic-skills:skill-creator` and `ecc:skill-create` are not installed in this environment and remain recorded as `installed: false` (`NOT_RUN`); Antigravity live skill discovery remains `observed_live: false`.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target is an index and states no rule. Provider Support states the shared Skill source, but SPEC-0049 added that row.
- **Callers.** Only the test and the documented command call the guard; no hook or workflow does.
- **Correction.** The contract of this commit gave `.codex/skills` for Codex. The present contract gives `.agents/skills`.
- **Scope change, on the decision of the user of 2026-12-24.** The guard rejects a quoted foreign key. `evaluate_skill_trigger` and the ban on Skill copies leave the package. `reuse_canonical` and `discovery_root` stay in the contract as a record that the guard does not check.
- **Limit of the first evidence.** Some decisions name more checks than their rows ran, and no row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Skill discovery guard unit tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_skill_discovery_guard.py` | 0 | PASS | 4/4 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Live skill discovery guard, inventory, and contracts | Local Windows Python 3.13 | `python -X utf8 scripts/lib/skill_discovery_guard.py` | 0 | PASS | `skill_discovery_guard: OK` | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-23 after the change: the parent of `eec4cf2409f071a9a75f1ec3306f5502d1b4ea58` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_skill_discovery_guard.py` | 1 | FAIL | The module under test does not exist | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-23: the same tests on `eec4cf2409f071a9a75f1ec3306f5502d1b4ea58` | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_skill_discovery_guard.py` | 0 | PASS | All 4 tests passed | true | EVD-0004 |
| EVD-0006 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0007 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #17 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: the guard does not enforce the reuse rule of the Goal, and a quoted key passes | true | none |
| EVD-0008 | AC-0001 | WU1 | automated | RED: the guard of `fb59cb29f06851dbe5a0e7ff9cd2f19811c00eca` with the new test | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_skill_discovery_guard` | 1 | FAIL | Four spellings of a foreign key passed the guard | true | none |
| EVD-0009 | AC-0001 | WU1 | automated | GREEN: the same tests on the changed guard | Windows, Python 3.12 | `python -m unittest tests.template_contract.runtime.test_skill_discovery_guard` | 0 | PASS | All 3 tests passed | true | EVD-0008 |
| EVD-0010 | AC-0001; AC-0002; AC-0003 | WU1 | automated | The documents, runtime, workspace and profiles test modules on `fb59cb29f06851dbe5a0e7ff9cd2f19811c00eca` with the change, before the edits of this Task, without the two modules that need the shared pool | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 156 modules passed; 1918 tests, 86 skipped. On Windows, the live guard, `docs_ownership.py`, `script-inventory`, `paths`, `contracts --mode registry`, `cross-links`, `runtime.py contracts`, Ruff and Prettier passed | true | EVD-0007 |
| EVD-0011 | AC-0001 | WU1 | review | EVD-0004, EVD-0005, EVD-0008 and EVD-0009, repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | All four results were reproduced: four failures and 3 passes for the new tests, a missing module and 4 passes for the first ones | true | none |
| EVD-0012 | AC-0001; AC-0002; AC-0003 | WU1 | review | The findings of EVD-0007 against the change of EVD-0010, read on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve; the quoted key is resolved by the fix and the reuse rule by the scope change. The first pass found that some invalid values crashed the new guard; the correction was confirmed. A file that is not UTF-8 still ends in a traceback, as before | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all changed files locally. GitHub shows 7 successful checks on PR #17. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004. EVD-0009 resolves EVD-0008. The independent review in EVD-0011 covers EVD-0004 and EVD-0005. The independent review in EVD-0011 covers EVD-0008 and EVD-0009. EVD-0010 resolves EVD-0007. The independent review in EVD-0012 covers EVD-0007 and EVD-0010.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0009; EVD-0012 | The guard tests passed (3/3). The user changed this criterion on 2026-12-24; the final approval of the user is open | none | Platform Engineer | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0010; EVD-0012 | Live guard, script inventory, and contracts passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0006; EVD-0010; EVD-0012 | Readiness, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |

##### Remaining Conditions

The final approval of the user. PR #17 merged this package.

#### Handoff

##### Promotion Receipt

This package promotes nothing. The rule on foreign keys is only in `skill-discovery-contract.json`.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

Platform Engineer completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A07 skills plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A07-SKILLS.md`, `D06`)
