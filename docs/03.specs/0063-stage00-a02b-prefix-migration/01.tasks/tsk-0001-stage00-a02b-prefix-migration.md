---
title: "Execute Stage 00 A02B artifact_id and numbered filename migration"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0063-TSK-0001"
parent_ids: ["SPEC-0063-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Execute Stage 00 A02B artifact_id and numbered filename migration

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0063-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/stage00-a02b-prefix` on branch `feat/stage00-a02b-prefix-migration` from `main` (`b853579`).

###### Ownership

Governance Architect executes WU1 under the user's explicit 2026-12-14 instruction to migrate all 19 existing `docs/00.workspace/` documents to A02B `artifact_id` prefixes and numbered filenames without prefix (`0001-<slug>.md`).

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User requested full Stage 00 A02B migration with numbered filenames (prefix excluded) | [SPEC-0063-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0063 | docs/03.specs/0063-stage00-a02b-prefix-migration/spec.md | User instruction 2026-12-14 | User | Current session record |
| SPEC-0063-PLAN-0001 | docs/03.specs/0063-stage00-a02b-prefix-migration/plan.md | User instruction 2026-12-14 | User | Current session record |

#### Execution Log

##### Work Performed

1. Renamed all 19 Stage 00 documents via `git mv` to 4-digit numbered filenames without prefix (`0001-<slug>.md` etc.) and added canonical A02B `artifact_id` values (`WS-PRJ-0001..0002`, `WS-AD-0001`, `WS-PRC-0001..0009`, `WS-QUA-0001..0005`, `WS-ENV-0001`, `WS-MNT-0001`) with bumped `version` and `updated: "2026-12-14"`.
2. Retired `migration_exceptions.unprefixed_documents` (`[]`) in `docs/99.templates/01.contracts/architecture-archive-contract.json`, updated `docs/99.templates/01.contracts/governance-ownership.json`, and updated both adopted contract digests in `docs/99.templates/registry.json` and `scripts/lib/registry_role_graphs.py`.
3. Updated `scripts/lib/policy_paths.py` (`_CURRENT`, `RELOCATED`, `names_approval_authority`) so all historical closed Stage 03 links resolve transparently, updated `registry_validation.py`, `document_validation.py`, and `architecture_archive.py` to disambiguate distinct-`type` Markdown profiles in numbered folders, and updated all active repository references across 134 files.

##### Blockers and Decisions

Preserved existing `governance/rule`, `governance/control`, `governance/workflow`, and `governance/workspace-*` `type` classifiers and H4 section anchors so zero cross-document anchors break while retiring `unprefixed_documents` completely.

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** Documentation Protocol did not state the file name and the ID prefix. Section 2 and R84 state them now. The former receipt named a folder and a Stage 99 contract, which are not allowed targets.
- **Limit of the first evidence.** The command of EVD-0001 selects the five archive tests, and its result also names the eleven relocation tests. The command of EVD-0002 runs the link check, and its result names six checks. No row shows the lifecycle check of the commit range.
- **Open finding.** Advisory. No check compares the number of a Stage 00 file with its ID, refuses a duplicate ID, or refuses a file name without a number. The review reproduced this. The Spec promises the prefix check only.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | A02B contract (live + 4 counterexamples) and policy relocation (11 tests) | Local Windows Python 3.13 | `python -m unittest discover -s tests/template_contract/documents -p test_architecture_archive_contract.py` | 0 | PASS | 5/5 OK and 11/11 OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Registry, cross-links, ownership, doc-governance, harness-contract, workspace paths/portability | Local Windows Python 3.13 | `python scripts/validation/documents.py cross-links` | 0 | PASS | diagnostics=0, all internal links valid | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Formatting (`ruff`, `prettier`), `doc-readiness`, diagnostic emission tests, and `lifecycle_events.range_findings` | Local Windows Python 3.13 & Prettier | `python scripts/validation/readiness.py doc-readiness` | 0 | PASS | All checks exit 0 | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-24 after the change: the parent of `c657b2ffde885a3dd253621d5b24f9e318881600` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_policy_relocation tests.template_contract.documents.test_architecture_archive_contract` | 1 | FAIL | 2 of 16 tests failed: the former policy paths had no mapping | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-24: the same tests on `c657b2ffde885a3dd253621d5b24f9e318881600` | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_policy_relocation tests.template_contract.documents.test_architecture_archive_contract` | 0 | PASS | All 16 tests passed | true | EVD-0004 |
| EVD-0006 | AC-0001 | WU1 | review | EVD-0004 and EVD-0005, repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Both results were reproduced | true | none |
| EVD-0007 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #26 and `main` at `e385d9fc85bb20a462b88b68ddef79daf0220f9f`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: the promoted rule is not in Documentation Protocol, and the Task has no Review risk row and no review evidence | true | none |
| EVD-0008 | AC-0001; AC-0002; AC-0003 | WU1 | automated | The repaired records and policies on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `cross-links`, `workspace.py paths`, `docs_ownership.py` and Prettier passed too | true | EVD-0007 |
| EVD-0009 | AC-0001; AC-0002; AC-0003 | WU1 | review | The findings of EVD-0007 against the tree of EVD-0008, read on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve: R84 matches its sentence, the contract and the existing files, and the earlier findings are resolved or recorded | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the changed files locally. GitHub shows 7 successful checks on PR #26, and the other checks were skipped.

EVD-0005 resolves EVD-0004. The independent review in EVD-0006 covers EVD-0004 and EVD-0005. EVD-0008 resolves EVD-0007: this change adds what the review missed. The independent review in EVD-0009 covers EVD-0007 and EVD-0008.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0005; EVD-0006; EVD-0008; EVD-0009 | A02B contract and policy relocation tests passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0002 | undecided | pending | EVD-0002; EVD-0008; EVD-0009 | Registry, cross-links, ownership, governance, harness, and path checks passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0008; EVD-0009 | Formatting, doc-readiness, and lifecycle checks passed. The performing role recorded this; the final approval of the user is open | none | Governance Architect | none |

##### Remaining Conditions

The final approval of the user. The open findings in Blockers and Decisions are advisory. PR #26 merged this package.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | Stage 00 numbered file names and `artifact_id` prefixes | `docs/00.workspace/03.process/0002-documentation-protocol.md` | Section 2 and R84 | pending PR merge | yes | Pending | none | Merge commit |

##### Next Owner

Governance Architect completes this Task after the final approval, with the merge commit of the promoted rules.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Stage 00 A02B migration plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- A02B Architecture and Archive Contract (`docs/99.templates/01.contracts/architecture-archive-contract.json`)
