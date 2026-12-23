---
title: "Execute Stage 00 docs/00.workspace refresh and alignment"
version: "1.0.3"
type: "sdlc/task"
status: "completed"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0061-TSK-0001"
parent_ids: ["SPEC-0061-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute Stage 00 docs/00.workspace refresh and alignment

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0061-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/refresh-stage00-docs` on branch `docs/refresh-stage00-docs` from `main` (`c6551ec`).

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-14 request to review, update, and clean up `docs/00.workspace/` and its subfolders.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User requested reviewing and refreshing all `docs/00.workspace/` documents | [SPEC-0061-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0061 | docs/03.specs/0061-refresh-stage00-docs/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0061-PLAN-0001 | docs/03.specs/0061-refresh-stage00-docs/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Updated `docs/00.workspace/01.project/README.md` (`2.0.2`, fixed stale `Project-Template Workspace Glossary` label) and `docs/00.workspace/01.project/glossary.md` (`2.0.2`, added `LOCAL-TRANSIENT-ROOT` and `LOCAL-SHARED-MEMORY-ROOT` local bindings).
2. Updated `docs/00.workspace/02.architecture/01.descriptions/workspace-control-plane.md` (`1.1.0`, added Antigravity 3rd-provider boundary with `observed_live: false` and updated to canonical 3-DB `.workspace-memory/` layout under `shared-memory-contract.json` `2.0.0`).
3. Updated `docs/00.workspace/03.process/github-repository-governance.md` (`5.1.0`, removed time-bound `2026-11-14` API snapshot conflicting with R20, added public/private derived runner boundary with `self_hosted_registered: false`, added Antigravity `.agents/` native boundary, and added R23 binding `.github/dependency-policy.json` and `scripts/lib/dependency_cooldown.py`).
4. Updated `docs/00.workspace/05.environment/environment-readiness.md` (`4.4.0`, added Antigravity runtime surface and OS-neutral `workspace_platform.py` / `platform_scheduler.py` adapters).
5. Updated `docs/00.workspace/06.maintenance/workspace-maintenance.md` (`2.4.0`, added the 4 required SRE/A02B subsections `Assets and Retention`, `Inspection and Analysis Procedure`, `Recovery and Rollback`, and `Stop Conditions`, linked `provider_observability.py` and `cutover_readiness.py`) and retired `migration_exceptions.missing_sections` in `architecture-archive-contract.json`, `registry.json`, and `registry_role_graphs.py`.

##### Blockers and Decisions

Preserved single-responsibility boundaries across `01.project/` through `06.maintenance/` without duplicating `.agents/**` execution rules or creating unnecessary extra files.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Change kind.** Corrected from `documentation` to `behavior`: the change retired a Stage 99 exception and changed a digest that a validator reads. No failure before the change was recorded at the time.
- **RED exemption, approved by the user on 2026-12-24.** Reason: no failure before the change was recorded when the work was done. Owner: Governance Architect. Alternate evidence: EVD-0006 shows that the new contract rejects the maintenance document of the parent commit, and EVD-0007 shows that it accepts the document of the change. Limit: this covers the retired exception, not the other document updates, which change no check.
- **Correction of 2026-12-24, on the decision of the user of that day.** Row R23 of GitHub Repository Governance named `scripts/lib/dependency_cooldown.py` as its enforcement, but no workflow or hook calls it. The row and its rule text now say that a reviewer confirms the cooldown by hand. No check was added.
- **Later change.** PR #54 removed the links to `provider_observability.py` and `cutover_readiness.py` that item 5 names.
- **Limit of the first evidence.** Some decisions name more checks than their rows ran, and no row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Archive contract tests and `documents.py contracts` | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest tests/template_contract/documents/test_architecture_archive_contract.py` | 0 | PASS | All archive contract tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Paths, ownership, doc-governance, and cross-links | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py cross-links` | 0 | PASS | Cross-links validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Ruff, Prettier, `doc-readiness`, and `lifecycle_events.range_findings` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0005 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #24 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: row R23 names an enforcement that nothing calls | true | none |
| EVD-0006 | AC-0001 | WU1 | automated | Alternate evidence, observed on 2026-12-24: `97e51979603984f97bdc9e1fcd62a21a2c051973` with `workspace-maintenance.md` of its parent | Windows, Python 3.12 | `python scripts/validation/documents.py architecture-archive` | 1 | FAIL | The document lacks the four sections that the retired exception had excused | true | none |
| EVD-0007 | AC-0001 | WU1 | automated | The same check on `97e51979603984f97bdc9e1fcd62a21a2c051973`, observed on 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py architecture-archive` | 0 | PASS | No diagnostic | true | EVD-0006 |
| EVD-0008 | AC-0001; AC-0002; AC-0003 | WU1 | automated | `f9975fa45c96a50a914081d5684a6996afe18740` with the corrected policy rows, before the edits of this Task | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | EVD-0005 |
| EVD-0009 | AC-0001 | WU1 | review | EVD-0006 and EVD-0007, repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Both results were reproduced. This is a check made after the change, so it needs the exemption of the user | true | none |
| EVD-0010 | AC-0001; AC-0002; AC-0003 | WU1 | review | The finding of EVD-0005 against the tree of EVD-0008, read on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve; the finding is resolved. No workflow or hook calls the script, and the row now says manual review | true | none |
| EVD-0011 | AC-0001 | WU1 | automated | The modules that read either policy or its contract, in a Linux clone with the corrected rows | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | Five modules passed; 85 tests, 25 skipped | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify all Stage 00 updates locally. GitHub shows 7 successful checks on PR #24. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0007 resolves EVD-0006. The independent review in EVD-0009 covers EVD-0006 and EVD-0007. EVD-0008 resolves EVD-0005: the policy no longer names an enforcement that nothing calls. The independent review in EVD-0010 covers EVD-0005 and EVD-0008.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0007; EVD-0008; EVD-0010 | Archive contract tests and document contracts passed. The user accepted it on 2026-12-24 | Repository owner | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0002; EVD-0008; EVD-0010 | Paths, ownership, doc-governance, and cross-links passed. The user accepted it on 2026-12-24 | Repository owner | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0003; EVD-0004; EVD-0008; EVD-0010 | Ruff, Prettier, doc-readiness, and lifecycle checks passed. The user accepted it on 2026-12-24 | Repository owner | Governance Architect | none |

##### Remaining Conditions

None. On 2026-12-24 the user gave the final approval of SPEC-0061.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Complete SRE/A02B maintenance sections | `docs/00.workspace/06.maintenance/0001-workspace-maintenance.md` | Procedure subsections (`2.4.0`) | 97e51979603984f97bdc9e1fcd62a21a2c051973 | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh Stage 00 docs plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- A02B `ARCHITECTURE-ARCHIVE-CONTRACT` (`1.0.0`)
