---
title: "Apply A02-DOCUMENTS boundaries and Antigravity separation"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0046-TSK-0001"
parent_ids: ["SPEC-0046-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Apply A02-DOCUMENTS boundaries and Antigravity separation

## 문서 개요

### 목적과 독자

This Task records the A02-DOCUMENTS (2/19) implementation delta, preserved boundaries, selective verification evidence, and handoff to `A02A-SSOT-CONTRACT` for [SPEC-0046](../spec.md).

### 책임과 적용 범위

The Governance Architect owns this Stage 00 update and handoff record for `hermes-producer-plugin` (`main`).

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a02-documents` on branch `docs/a02-documents` from `main` (`9ac8967`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0046-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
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

##### Resolution Links

EVD-0001 through EVD-0007 verify all changed files locally; hosted CI checks on the PR will confirm full-history `contracts --mode all`, `lifecycle-transitions`, and Windows portability.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0002 | `documentation-protocol.md` `20.2.0` (`R82`) and `SPEC-0046` validated cleanly | Governance Architect | Governance Architect | none |
| AC-0002 | accept | accepted | EVD-0003; EVD-0004 | A02B link-direction, versioning, and glossary boundaries preserved | Governance Architect | Governance Architect | none |
| AC-0003 | accept | accepted | EVD-0005; EVD-0006; EVD-0007 | Workspace paths, Prettier, and doc-readiness passed locally | Governance Architect | Governance Architect | none |

##### Remaining Conditions

Hosted CI on the PR must pass before squash-merge and worktree cleanup.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Antigravity `.agents/` file-level separation (`R82`) and `/.workspace/**` transient note | docs/00.workspace/03.process/documentation-protocol.md | Rules table (`R82`), section 4, and section 7 | pending PR commit | yes | PASS | Governance Architect | Pending PR merge |

##### Next Owner

Governance Architect merges A02-DOCUMENTS after hosted CI passes and hands off `common-document-contract.json` `1.1.1` and `governance-ownership.json` `1.0.1` to `A02A-SSOT-CONTRACT` (3/19).

## 적용과 확인

### 적용 방법

Track all A02-DOCUMENTS verification evidence and handoff conditions in this Task.

### 확인 기준

Every required local check and hosted PR check must exit 0 before merge.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02 document boundaries plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02-DOCUMENTS.md`, `D01`, `D02`, `D14`)
