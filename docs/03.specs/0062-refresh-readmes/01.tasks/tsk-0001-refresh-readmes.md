---
title: "Execute root and folder README.md refresh"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0062-TSK-0001"
parent_ids: ["SPEC-0062-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute root and folder README.md refresh

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0062-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/refresh-readmes` on branch `docs/refresh-readmes` from `main` (`97e5197`).

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-14 request to review and refresh root `README.md` and every folder `README.md`.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | medium | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User requested refreshing root `README.md` and all folder `README.md` files | [SPEC-0062-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0062 | docs/03.specs/0062-refresh-readmes/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0062-PLAN-0001 | docs/03.specs/0062-refresh-readmes/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Audited all 41 tracked `README.md` files across the repository.
2. Normalized stale `Project-Template` `scope.subject` and `대상:` metadata to `hermes-producer-plugin` across 18 `README.md` files (`.agents/**/README.md`, `.claude/README.md`, `.workspace/**`, `docs/99.templates/**/README.md`, `scripts/README.md`), bumping every document `version`.
3. Updated root `README.md` (`3.0.4`) to add `docs/00.workspace/`, `.github/dependency-policy.json`, and Antigravity `.agents/skills/` direct canonical reuse (`observed_live: false`), and updated `.agents/README.md` (`5.0.1`) to reflect 3 providers (`Claude`, `Codex`, `Antigravity`).

##### Blockers and Decisions

Preserved existing folder README responsibilities and `common/readme` structure without duplicating policy prose.

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target, the root README, is not an allowed target.
- **Later change.** Two statements were still stale at the merge: the template catalog named the registry an edition of Project-Template, and the root README named decision bodies in an archive folder that held only its README. Later commits corrected both.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range, and some decisions name more checks than their rows ran.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | All modified README and Spec contracts and cross-links | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py cross-links` | 0 | PASS | All internal links are valid | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Paths, inventory, ownership, and doc-governance | Local Windows Python 3.13 | `python -X utf8 scripts/validation/runtime.py doc-governance` | 0 | PASS | Root-router contract validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Prettier, `doc-readiness`, and `lifecycle_events.range_findings` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `documents.py cross-links`, `workspace.py paths` and Prettier passed too | true | none |
| EVD-0005 | AC-0001; AC-0002 | WU1 | review | The commit of PR #25 and `main` at `1261f06`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve: 41 README files and 18 corrected subjects, and the checks of AC-0001 and AC-0002 pass at the commit and at `1261f06`. Prettier, doc-readiness and lifecycle were not checked | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the changed files locally. GitHub shows 7 successful checks on PR #25. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0005 | All document contracts and cross-links passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0005 | Paths, inventory, ownership, and doc-governance passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0004 | Prettier, doc-readiness, and lifecycle checks passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |

##### Remaining Conditions

The final approval of the user. PR #25 merged this package.

#### Handoff

##### Promotion Receipt

This package promotes nothing. It corrected existing index documents and states no rule of its own.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

Governance Architect completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Refresh READMEs plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Stage 99 `common/readme` contract (`docs/99.templates/registry.json`)
