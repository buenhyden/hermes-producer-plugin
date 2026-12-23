---
title: "Implement A02B architecture and archive contract"
version: "1.0.3"
type: "sdlc/task"
status: "completed"
owner: "Docs Governance"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0044-TSK-0001"
parent_ids: ["SPEC-0044-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A02B architecture and archive contract

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0044-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a02b-architecture-archive-contract` on branch `feat/a02b-architecture-archive-contract` based on `main` (`bce9661`).

###### Ownership

Docs Governance executes WU1 under the user's explicit 2026-12-13 approval.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved A02B implementation, existing flat Frontmatter syntax, existing template paths, and dedicated worktree + Spec Package on 2026-12-13 | [SPEC-0044-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0044 | docs/03.specs/0044-architecture-archive-contract/spec.md | User reply 2026-12-13 (`1. 구현`, `2. 기존 평면 문법 준수 및 업데이트`, `3. 기존 경로 준수`, `4. 승인`) | User | Current session record |
| SPEC-0044-PLAN-0001 | docs/03.specs/0044-architecture-archive-contract/plan.md | User reply 2026-12-13 (`4. 승인`) | User | Current session record |

#### Execution Log

##### Work Performed

Created worktree `.worktrees/a02b-architecture-archive-contract` on branch `feat/a02b-architecture-archive-contract`, authored `architecture-archive-contract.json`, updated Registry/schemas/bindings/templates/policies, implemented `scripts/lib/architecture_archive.py`, wired it into `documents.py` and `readiness.py`, and added 4 negative counterexample tests.

##### Blockers and Decisions

User confirmed on 2026-12-13: (1) implement A02B in `hermes-producer-plugin`, (2) preserve and extend the existing flat single-line Frontmatter grammar, (3) keep existing `docs/99.templates/02.templates/` paths and pre-P17 migration exceptions, and (4) approve dedicated worktree and Spec Package.

**Record repair of 2026-12-23**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** PROM-0001 is withdrawn. Its target was a Stage 99 index, which the promotion rule does not allow. Documentation Protocol already states the rule for the adoption view, and the identifier grammar stays in Stage 99.
- **Correction of 2026-12-24, on the decision of the user of that day.** Row R15 of the target policy named `scripts/lib/architecture_archive.py` as the enforcement of the Stage 90 reset, and the Spec said that the script verifies every rule. The script runs four checks, and none of them reads `reference_reset`. The row, its rule text and the Spec now say that a reviewer confirms the reset by hand. No check was added.
- **Limit of the evidence.** EVD-0009 failed, because the offline clone could not fetch history. On PR #7, 7 hosted checks succeeded; none is shown to have run this command.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range. The row for the full profile ran on the tree of 2026-12-23, which is a later input.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Worktree Stage 99 Registry | Local Windows Python 3.12 | `python scripts/validation/documents.py contracts --mode registry` | 0 | PASS | Worktree `.worktrees/a02b-architecture-archive-contract` (`validated=1`, `diagnostics=0`) | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | All 60 Stage 99 templates | Local Windows Python 3.12 | `python scripts/validation/documents.py contracts --mode templates` | 0 | PASS | Worktree `.worktrees/a02b-architecture-archive-contract` (`validated=60`, `diagnostics=0`) | true | none |
| EVD-0003 | AC-0001 | WU1 | automated | TemplateDefinition projection and digests | Local Windows Python 3.12 | `python -X utf8 scripts/docs/project-template-definitions.py` | 0 | PASS | Worktree `.worktrees/a02b-architecture-archive-contract` | true | none |
| EVD-0004 | AC-0002 | WU1 | automated | Live worktree A02B contract check | Local Windows Python 3.12 | `python scripts/validation/documents.py architecture-archive` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0005 | AC-0002 | WU1 | automated | 4 negative counterexample fixtures and Stage 99 unit suites | Local Windows Python 3.12 `unittest` | `python -m unittest -v tests/template_contract/documents/test_architecture_archive_contract.py tests/template_contract/documents/test_stage99_registry.py tests/template_contract/documents/test_adoption_ledger.py tests/template_contract/documents/test_responsibility_layers.py tests/template_contract/lifecycle/test_generation_seven_initial_status.py` | 0 | PASS | 62/62 tests OK; all 4 counterexamples rejected nonzero | true | none |
| EVD-0006 | AC-0003 | WU1 | automated | Cross-links across repository | Local Windows Python 3.12 | `python scripts/validation/documents.py cross-links` | 0 | PASS | All internal links valid | true | none |
| EVD-0007 | AC-0003 | WU1 | automated | Template readiness checks including `architecture_archive.findings()` | Local Windows Python 3.12 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0008 | AC-0003 | WU1 | automated | Script inventory and 800-line limits | Local Windows Python 3.12 | `python scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0009 | AC-0001 | WU1 | automated | Full-history identity check in offline sandbox | Local Windows Python 3.12 (partial clone without network) | `python -X utf8 scripts/validation/documents.py contracts --mode all` | 1 | FAIL | Offline sandbox blocked promisor fetch (`DOC_IDENTITY_HISTORY_UNAVAILABLE`); 0 document-content findings | false | none |
| EVD-0010 | AC-0002 | WU1 | automated | RED, observed on 2026-12-23 after the change: the parent of `886fef89df3a7c201eeef5e0d4ea71de070dae82` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/documents/test_architecture_archive_contract.py` | 1 | FAIL | The module under test does not exist | true | none |
| EVD-0011 | AC-0002 | WU1 | automated | GREEN, observed on 2026-12-23: the same tests on `886fef89df3a7c201eeef5e0d4ea71de070dae82` | Windows, Python 3.12 | `python -m unittest tests/template_contract/documents/test_architecture_archive_contract.py` | 0 | PASS | All 5 tests passed | true | EVD-0010 |
| EVD-0012 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-23 | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | none |
| EVD-0013 | AC-0001; AC-0002; AC-0003 | WU1 | review | The commit of PR #7 and `main` at `99130de`, read on 2026-12-23 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: row R15 of the policy names an enforcement that the script lacks | true | none |
| EVD-0014 | AC-0001; AC-0002; AC-0003 | WU1 | automated | `f9975fa45c96a50a914081d5684a6996afe18740` with the corrected policy rows and Spec, before the edits of this Task | Windows, Python 3.12 | `python scripts/validation/cli.py --profile full` | 0 | PASS | Every member that applies passed. `template-distribution` does not apply to a derived workspace | true | EVD-0013 |
| EVD-0015 | AC-0002 | WU1 | review | EVD-0010 and EVD-0011, repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | The failure and the pass were both reproduced. The failure is an import error, because the module did not exist | true | none |
| EVD-0016 | AC-0001; AC-0002; AC-0003 | WU1 | review | The finding of EVD-0013 against the tree of EVD-0014, read on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve; the finding is resolved. Advisory, left open: row R14 names the same script for the P17 reset of Stage 98, which the script does not check | true | none |

##### Resolution Links

EVD-0001 through EVD-0008 verify all changed Stage 99 contracts, templates, policies, links, readiness, script inventory, and all 4 A02B negative counterexamples. EVD-0009 records the offline sandbox promisor-clone limit on full Git history queries without treating it as a pass. GitHub shows 7 successful checks on PR #7. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0011 resolves EVD-0010. The independent review in EVD-0015 covers EVD-0010 and EVD-0011. EVD-0014 resolves EVD-0013: the policy no longer names an enforcement that does not exist. The independent review in EVD-0016 covers EVD-0013 and EVD-0014.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0002; EVD-0003; EVD-0014; EVD-0016 | Registry, 60 templates, and TemplateDefinition projection passed; full Git history check requires online promisor fetch. The user accepted it on 2026-12-24 | Repository owner | Docs Governance | none |
| AC-0002 | accept | accepted | EVD-0004; EVD-0005; EVD-0011; EVD-0014; EVD-0016 | Live architecture-archive check exited 0 and all 4 negative counterexample tests failed closed nonzero. The user accepted it on 2026-12-24 | Repository owner | Docs Governance | none |
| AC-0003 | accept | accepted | EVD-0006; EVD-0007; EVD-0008; EVD-0012; EVD-0014; EVD-0016 | Cross-links, doc-readiness, and script-inventory all exited 0. The user accepted it on 2026-12-24 | Repository owner | Docs Governance | none |

##### Remaining Conditions

None. On 2026-12-24 the user gave the final approval of SPEC-0044.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0002 | A02B archive and Stage 90 reference reset rules | `docs/00.workspace/03.process/0008-template-document-lifecycle.md` | Rules and Stage 98/90 READMEs | 886fef89df3a7c201eeef5e0d4ea71de070dae82 | yes | PASS | Repository owner | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Architecture and archive document contract plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- ISO/IEC/IEEE 42010, arc42, MADR, Diataxis, ISO/IEC 25010, ISO 15489-1
