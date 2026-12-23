---
title: "Apply A02-DOCUMENTS boundaries and Antigravity separation"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0046-TSK-0001"
parent_ids: ["SPEC-0046-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Apply A02-DOCUMENTS boundaries and Antigravity separation

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0046-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a02-documents` on branch `docs/a02-documents` from `main` (`9ac8967`).

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | medium | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0046-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0046 | docs/03.specs/0046-a02-documents/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0046-PLAN-0001 | docs/03.specs/0046-a02-documents/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. **Stage 00 Amendment (`docs/00.workspace/03.process/documentation-protocol.md`, `20.1.2 -> 20.2.0`):**
   - Added `R82` and matching section 4 prose separating Antigravity provider-native files under `.agents/` (native `hooks.json`, `.agents/rules/*.md`, and `.agents/agents/*.md`) from common `.agents/` governance assets, preserving native-asset syntax without forcing the shared Markdown envelope, stating that file presence does not prove live loading or hook enforcement, and deferring root vs nested `AGENTS.md` loading differences to Provider Support (`D03`).
   - Updated section 7 transient-root prose to recognize `/.workspace/**` alongside `_workspace/**` without disturbing existing `_workspace/**` READMEs before `A04A`.
2. **Preserved Completions (Not Re-Implemented):**
   - `SPEC-0044` A02B link-direction enforcement (`scripts/lib/architecture_archive.py`), 10 template kinds, Stage 90/98 reset policies (`template-document-lifecycle.md` `R14`/`R15`), strict `version` `X.X.X` (`versioning.md`), and dual-glossary separation (`docs/00.workspace/01.project/glossary.md` vs `.agents/knowledge/glossary.md`) verified intact.
3. **Handoff to `A02A-SSOT-CONTRACT` (3/19):**
   - Observed `docs/99.templates/01.contracts/common-document-contract.json` is still `1.1.0` (with D04 references) and `governance-ownership.json` does not yet exist in `hermes-producer-plugin`; handed both cleanly to `A02A-SSOT-CONTRACT`.

##### Blockers and Decisions

No blocking conflicts. Live Antigravity loading and hook execution remain unobserved until `A03-NATIVE` / `A06-HOOKS`.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Limit of EVD-0003 and EVD-0004.** They do not test the version or the glossary rule. AC-0002 rests on the diff, which changes no validator.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Stage 99 Registry (`SPEC = 46`) | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode registry` | 0 | PASS | Worktree `.worktrees/a02-documents` (`validated=1`, `diagnostics=0`) | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | 5 changed governed docs | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode paths --path docs/00.workspace/03.process/documentation-protocol.md --path docs/03.specs/README.md --path docs/03.specs/0046-a02-documents/spec.md --path docs/03.specs/0046-a02-documents/plan.md --path docs/03.specs/0046-a02-documents/01.tasks/tsk-0001-a02-documents-boundaries.md` | 0 | PASS | Worktree `.worktrees/a02-documents` (`validated=5`, `diagnostics=0`) | true | none |
| EVD-0003 | AC-0002 | WU1 | automated | Architecture-archive contract check | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py architecture-archive` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0004 | AC-0002 | WU1 | automated | Cross-links across repository | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py cross-links` | 0 | PASS | All internal links valid | true | none |
| EVD-0005 | AC-0003 | WU1 | automated | Workspace paths check (after staging tracked files) | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py paths` | 0 | PASS | Workspace path validation passed | true | none |
| EVD-0006 | AC-0003 | WU1 | automated | Pinned Prettier check on `registry.json` | Local pinned Prettier | `prettier --check docs/99.templates/registry.json` | 0 | PASS | All matched files use Prettier code style | true | none |
| EVD-0007 | AC-0003 | WU1 | automated | Template readiness checks | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0008 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0009 | AC-0001; AC-0002 | WU1 | review | The commit of PR #9 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve: the policy text is sound | true | none |

##### Resolution Links

EVD-0001 through EVD-0007 verify all changed files locally. GitHub shows 7 successful checks on PR #9. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0002; EVD-0009 | `documentation-protocol.md` `20.2.0` (`R82`) and `SPEC-0046` validated cleanly. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0002 | undecided | pending | EVD-0003; EVD-0004; EVD-0009 | A02B link-direction, versioning, and glossary boundaries preserved. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0003 | undecided | pending | EVD-0005; EVD-0006; EVD-0007; EVD-0008 | Workspace paths, Prettier, and doc-readiness passed locally. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. PR #9 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Antigravity `.agents/` file-level separation (`R82`) and `/.workspace/**` transient note | `docs/00.workspace/03.process/0002-documentation-protocol.md` | Rules table (`R82`), section 4, and section 7 | ae505b260adf39dd62b31143768056791f1d7bda | yes | PASS | none | Final approval of the user |

##### Next Owner

Governance Architect completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02 document boundaries plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02-DOCUMENTS.md`, `D01`, `D02`, `D14`)
