---
title: "Execute Stage 00 docs/00.workspace refresh and alignment"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-23"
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

- **Change kind.** Corrected from `documentation` to `behavior`: the change retired a Stage 99 exception and changed a digest that a validator reads. No failure before the change is recorded.
- **Open finding.** Row R23 of GitHub Repository Governance names `scripts/lib/dependency_cooldown.py` as its enforcement, but no workflow or hook calls it.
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

##### Resolution Links

EVD-0001 through EVD-0003 verify all Stage 00 updates locally. GitHub shows 7 successful checks on PR #24. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001 | Archive contract tests and document contracts passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0002 | undecided | pending | EVD-0002 | Paths, ownership, doc-governance, and cross-links passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0004 | Ruff, Prettier, doc-readiness, and lifecycle checks passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. No row shows a failure before the change; the user can approve an exemption. The review does not approve the implementation, so the package cannot be completed before the defects are resolved or the user decides otherwise. PR #24 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Complete SRE/A02B maintenance sections | `docs/00.workspace/06.maintenance/0001-workspace-maintenance.md` | Procedure subsections (`2.4.0`) | 97e51979603984f97bdc9e1fcd62a21a2c051973 | yes | PASS | none | Final approval of the user |

##### Next Owner

Governance Architect completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh Stage 00 docs plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- A02B `ARCHITECTURE-ARCHIVE-CONTRACT` (`1.0.0`)
