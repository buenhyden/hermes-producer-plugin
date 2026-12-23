---
title: "Reconcile derived governance baseline (A01-RECONCILE)"
version: "1.0.5"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0045-TSK-0001"
parent_ids: ["SPEC-0045-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Reconcile derived governance baseline (A01-RECONCILE)

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0045-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a01-reconcile` on branch `docs/a01-reconcile` from `main` (`886fef8`).

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-13 instruction to apply common governance items to `hermes-producer-plugin` (`main`), complete `A01-RECONCILE` (1/19), and proceed sequentially through the derived-applicable stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | documentation | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | medium | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved derived-only common governance application (excluding `T01`, `T03`, `A11`, and `P17` Git history reset) and sequential execution from `A01-RECONCILE` | [SPEC-0045-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0045 | docs/03.specs/0045-a01-reconcile/spec.md | User instruction 2026-12-13 (`hermes-producer-plugin(main) 파생 기준으로 A01-RECONCILE(1/19)을 완료·병합·정리하고, 19/19를 진행한다`) | User | Current session record |
| SPEC-0045-PLAN-0001 | docs/03.specs/0045-a01-reconcile/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. **Workspace State Verified (`2026-12-13`):**
   - Repository: `buenhyden/hermes-producer-plugin`, `workspace_mode: "derived"` (`.project-template.json`), default branch `main`, base HEAD `886fef8` (after PR #7 `SPEC-0044` squash-merge and worktree cleanup).
   - Active worktrees before A01: root checkout only; clean working tree.
   - Local `.workspace-memory/` directory: not present on disk (unobserved/not yet initialized; deferred to `A04`/`A04A`).
   - `P17_READY`: `false`. No P17 action, runtime/DB reset, or Git history rewrite executed.

2. **Preserved Completions (Not Re-Executed):**
   - `SPEC-0043` (`0043-producer-local-adoption`): Producer local import evidence, 109 Windows bundle tests, and owner review `EVD-0010` preserved as-is.
   - `SPEC-0044` (`0044-architecture-archive-contract`, PR #7 `886fef8`): A02B architecture dual-track templates (10 kinds under existing `docs/99.templates/02.templates/` paths), flat Frontmatter extensions, `architecture-archive-contract.json` (`1.0.0`), Stage 00/90/98 policies, deterministic `scripts/lib/architecture_archive.py` enforcement, and 4 negative counterexample tests — merged; 7 hosted checks passed and 3 were skipped.

3. **Derived-Scope Exclusions (Per User Decision 2026-12-13):**
   - Excluded Template-only stages: `T01-MAIN-CONTRACT` (4/19), `T03-PROJECT-INTAKE` (14/19), `A11-PRODUCT` (16/19).
   - Excluded from `P17-FINAL-CUTOVER` (19/19): Git commit/tag history reset (`Q01`). Only non-destructive derived state cleanup/verification applies when `P17_READY` becomes true after `A13-ACCEPT`.

4. **`_workspace/**` Consumer Handoff Inventory for `A04A`:**
   - Observed tracked files referencing the legacy transient support tree on `886fef8`: **121 tracked files** across `.agents/` (9), `.github/` (3), `.gitignore`, `.graphifyignore`, `README.md`, `_workspace/**` READMEs (6), `docs/00.workspace/**` (9), `docs/99.templates/**` (2), `mkdocs.yml`, `scripts/**` (34), and `tests/template_contract/**` (55).
   - Prepared `/.workspace/**` ignore entry in `.gitignore` without deleting `_workspace/**` so the reference package `workspace-governance-precutover-6.1.0-20261211` remains readable until final stage consumption.

5. **Ordered Next-Stage Queue (Derived-Applicable Sequence):**
   - `A02-DOCUMENTS` (2/19) -> `A02A-SSOT-CONTRACT` (3/19) -> `T02-PORTABLE-RUNTIME` (5/19) -> `A03-NATIVE` (6/19) -> `A04-MEMORY-SESSIONS` (7/19) -> `A04A-MEMORY-LAYOUT` (8/19) -> `A05-PARALLEL-ROLES` (9/19) -> `A06-HOOKS` (10/19) -> `A07-SKILLS` (11/19) -> `A08-QUALITY-GIT` (12/19) -> `A09-RUNNERS-BOTS` (13/19) -> `A10-FORECAST-OBSERVABILITY` (15/19) -> `A12-PREPARE-CUTOVER` (17/19, derived-adapted) -> `A13-ACCEPT` (18/19) -> `P17-FINAL-CUTOVER` (19/19, derived cleanup without Git history reset).

6. **Reference Package Relocated (`2026-12-22`):**
   - Reason: `workspace.py paths` reported 18 findings inside the package (15 `SECRET_CONTENT`, 3 `UNINSPECTABLE_CONTENT`), and its evidence files are kept unedited.
   - Authorization: user instruction 2026-12-22 to move the package under `D:/projects/_archive/`, verify its checksums, record the location here and rerun the standard validation.
   - Before: the package directory sat directly under the ignored `.workspace/**` tree (untracked, 392 files). Earlier the same day `manifest.json` gained a `package` key and its `FILE-CHECKSUMS.sha256` line was refreshed; both originals are in `D:/projects/_archive/workspace-governance-precutover-6.1.0-20261211-manifest-backup-20261222/`.
   - Current location: `D:/projects/_archive/workspace-governance-precutover-6.1.0-20261211/`. Documents that cite the package by name resolve to this location, which replaces the in-repository path in item 4.
   - Result: all 392 files are byte-identical before and after the move, and `sha256sum -c FILE-CHECKSUMS.sha256` passes at the new location.
   - Rollback: move the directory back under the ignored `.workspace/**` tree with its name unchanged.

##### Blockers and Decisions

No blocking conflicts. Unobserved local DB, Antigravity/Codex/Claude live provider registrations, macOS/Linux host runtimes, and self-hosted runner states remain explicitly unverified until their owning stages observe them.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target was the Stage 03 index, which the promotion rule does not allow. The package states no lasting rule of its own.
- **Correction.** Item 4 and AC-0001 say 121 tracked files. A count at `886fef8` gives 122: `scripts/**` holds 32 and `tests/template_contract/**` holds 57.
- **Notation.** The ignore entry in the commit is the folder with a trailing slash. Documents show the wildcard form, because the path check rejects the bare folder name.
- **Machine paths.** The archive locations under `D:/projects/` stay, because the user asked on 2026-12-22 to record them here.
- **Later change.** SPEC-0060 replaced `_workspace/**` with `.workspace/**`.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Stage 99 Registry (`SPEC = 45`) | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode registry` | 0 | PASS | Worktree `.worktrees/a01-reconcile` (`validated=1`, `diagnostics=0`) | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | SPEC-0045 documents and `docs/03.specs/README.md` | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode paths --path docs/03.specs/README.md --path docs/03.specs/0045-a01-reconcile/spec.md --path docs/03.specs/0045-a01-reconcile/plan.md --path docs/03.specs/0045-a01-reconcile/01.tasks/tsk-0001-reconcile-governance-baseline.md` | 0 | PASS | Worktree `.worktrees/a01-reconcile` (`validated=4`, `diagnostics=0`) | true | none |
| EVD-0003 | AC-0001 | WU1 | automated | Architecture-archive contract and cross-links | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py architecture-archive` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | Repository cross-links | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py cross-links` | 0 | PASS | All internal links valid | true | none |
| EVD-0005 | AC-0002 | WU1 | automated | Workspace paths and `.gitignore` boundary | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py paths` | 0 | PASS | Workspace path validation passed | true | none |
| EVD-0006 | AC-0003 | WU1 | automated | Template readiness checks | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0007 | AC-0002 | WU1 | automated | Pinned Prettier check on `registry.json` | Local pinned Prettier | `prettier --check docs/99.templates/registry.json` | 0 | PASS | All matched files use Prettier code style | true | none |
| EVD-0008 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0009 | AC-0001; AC-0002 | WU1 | review | The commit of PR #8 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve: a ledger with an ignore entry | true | none |

##### Resolution Links

EVD-0001 through EVD-0007 verify all changed files in `.worktrees/a01-reconcile` locally. GitHub shows 7 successful checks on PR #8. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0002; EVD-0003; EVD-0004; EVD-0009 | Reconciliation baseline, preserved exclusions, 121-file `_workspace/**` inventory, next order, and `P17_READY = false` recorded. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0002 | undecided | pending | EVD-0005; EVD-0007; EVD-0009 | `/.workspace/**` added to `.gitignore` without disturbing `_workspace/**`; path and Prettier checks passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0003 | undecided | pending | EVD-0006; EVD-0008 | Selective readiness checks passed; PR #8 merged later. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. PR #8 merged this package.

#### Handoff

##### Promotion Receipt

This package is a ledger and promotes nothing. The `.workspace/**` rule belongs to SPEC-0046 and SPEC-0060.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

Governance Architect completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A01 derived workspace governance reconciliation plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211`, stored at `D:/projects/_archive/workspace-governance-precutover-6.1.0-20261211/` (`A01-RECONCILE.md`, `D01`, `D13`, `D15`, `D16`)
