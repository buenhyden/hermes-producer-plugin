---
title: "Adopt core 1.1.1 and governance ownership 1.0.1 (A02A)"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Docs Governance"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0047-TSK-0001"
parent_ids: ["SPEC-0047-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Adopt core 1.1.1 and governance ownership 1.0.1 (A02A)

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0047-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a02a-ssot-contract` on branch `feat/a02a-ssot-contract` from `main` (`ae505b2`).

###### Ownership

Docs Governance executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0047-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0047 | docs/03.specs/0047-a02a-ssot-contract/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0047-PLAN-0001 | docs/03.specs/0047-a02a-ssot-contract/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Patched `docs/99.templates/01.contracts/common-document-contract.json` from `1.1.0` to `1.1.1` (exact 3-field patch: `/version`, `/authority`, `/profile_payload_owner`; canonical SHA-256 `06557d66f41bcd69ba4523c2dabfe21b897848689259a3a65602546db6b0fc48`; `state: "designed-for-local-adoption"` and all 32 payloads unchanged) and updated `common-document-bindings.json` to `1.1.1`.
2. Added `docs/99.templates/01.contracts/governance-ownership.schema.json` (`1.0.1`, canonical SHA-256 `e0fe4a75ff542b52e7f97551e8bbe9755726bb179b6cf061dc00a4dbbeb3d213`) and `docs/99.templates/01.contracts/governance-ownership.json` (`1.0.1`, 8 active entries bound to existing `hermes-producer-plugin` owners/consumers/projections + 1 planned `PROVIDER-ANTIGRAVITY` entry for `A03-NATIVE`/`A06-HOOKS`).
3. Registered `WORKSPACE-DOCUMENT-CORE` `1.1.1` and `WORKSPACE-GOVERNANCE-OWNERSHIP` `1.0.1` in `scripts/lib/registry_role_graphs.py` and `docs/99.templates/registry.json`, and regenerated `docs/99.templates/README.md` via `scripts/docs/derive-adoption-view.py --write`.
4. Implemented `scripts/validation/docs_ownership.py` (`1.0.0`/`1.0.1` reader compatibility, strict `1.0.1` `workspaceRelativePath` syntax, canonical root containment, active file & JSON Pointer resolution), wired `docs_ownership.findings()` into `scripts/validation/readiness.py`, registered it in `scripts/README.md` (`3.2.8`), and added `tests/template_contract/documents/test_governance_ownership.py`.

##### Blockers and Decisions

No blocking conflicts. `T01-MAIN-CONTRACT` (4/19) is excluded per user decision (Template-only), so the next stage after merge is `T02-PORTABLE-RUNTIME` (5/19).

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target, the template catalog, is not an allowed target.
- **Open finding.** The registered digest of the ownership contract, `b8249a49…`, matches neither the schema nor the instance on `main`. The schema still has the digest that this package recorded. SPEC-0063 changed the entry, and the registry check compares two constants, so it passes.
- **Open finding.** The adoption record still calls `PROVIDER-ANTIGRAVITY` planned. It has been active since SPEC-0053.
- **Open finding.** `docs_ownership.py` accepts the JSON Pointers `/l/-1`, `/l/01` and `/l/+1`, duplicate JSON keys, and anchors and pointers that it does not resolve.
- **Later change.** The core contract is `1.2.0` now, and all ten entries are active.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range, and some decisions name more checks than their rows ran.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | Stage 99 Registry and derived README view | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode registry` | 0 | PASS | Worktree `.worktrees/a02a-ssot-contract` (`validated=1`, `diagnostics=0`) | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | Changed governed docs (`SPEC-0047`, READMEs) | Local Windows Python 3.13 | `python -X utf8 scripts/validation/documents.py contracts --mode paths --path docs/03.specs/README.md --path docs/99.templates/README.md --path scripts/README.md --path docs/03.specs/0047-a02a-ssot-contract/spec.md --path docs/03.specs/0047-a02a-ssot-contract/plan.md --path docs/03.specs/0047-a02a-ssot-contract/01.tasks/tsk-0001-a02a-ssot-contract.md` | 0 | PASS | `validated=6`, `diagnostics=0` | true | none |
| EVD-0003 | AC-0002 | WU1 | automated | Live governance ownership contract check | Local Windows Python 3.13 | `python -X utf8 scripts/validation/docs_ownership.py` | 0 | PASS | `diagnostics=0` | true | none |
| EVD-0004 | AC-0002 | WU1 | automated | Ownership unit tests and Stage 99 registry/ledger/projection suites | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/documents/test_governance_ownership.py tests/template_contract/documents/test_stage99_registry.py tests/template_contract/documents/test_adoption_ledger.py tests/template_contract/documents/test_template_definition_projection.py` | 0 | PASS | All tests OK | true | none |
| EVD-0005 | AC-0003 | WU1 | automated | Template readiness, workspace paths, script inventory | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0006 | AC-0003 | WU1 | automated | Ruff format and pinned Prettier checks | Local `ruff` and pinned Prettier | `ruff format --check scripts/ tests/` | 0 | PASS | All files formatted | true | none |
| EVD-0007 | AC-0002 | WU1 | automated | RED, observed on 2026-12-24 after the change: the parent of `dec6ecbdd22e62260f9f9bf7e026f2a9da73b761` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/documents/test_governance_ownership.py` | 1 | FAIL | The module under test does not exist | true | none |
| EVD-0008 | AC-0002 | WU1 | automated | GREEN, observed on 2026-12-24: the same tests on `dec6ecbdd22e62260f9f9bf7e026f2a9da73b761` | Windows, Python 3.12 | `python -m unittest tests/template_contract/documents/test_governance_ownership.py` | 0 | PASS | All 6 tests passed | true | EVD-0007 |
| EVD-0009 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `documents.py cross-links`, `workspace.py paths` and Prettier passed too | true | none |
| EVD-0010 | AC-0001; AC-0002 | WU1 | review | The commit of PR #10 and `main` at `1261f06`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | PASS | Approve: the validator and the contracts meet the criteria at the merge; the findings are advisory. The review did not verify AC-0003 | true | none |

##### Resolution Links

EVD-0001 through EVD-0006 verify the changed files locally. GitHub shows 7 successful checks on PR #10. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0008 resolves EVD-0007.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0002; EVD-0010 | Core `1.1.1` and ownership `1.0.1` adopted and projected into `docs/99.templates/README.md`. The performing role recorded this; the final approval of the user is open | none | Docs Governance | none |
| AC-0002 | undecided | pending | EVD-0003; EVD-0004; EVD-0008; EVD-0010 | `docs_ownership.py` passed live check and unit counterexamples. The performing role recorded this; the final approval of the user is open | none | Docs Governance | none |
| AC-0003 | undecided | pending | EVD-0005; EVD-0006; EVD-0009 | Readiness, inventory, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Docs Governance | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. PR #10 merged this package.

#### Handoff

##### Promotion Receipt

This package promotes nothing. The ownership contract is itself the lasting source, and the former target is an index of forms, which the promotion rule does not allow.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

Docs Governance completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02A SSOT contract plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02A-SSOT-CONTRACT.md`, `D15`, `ownership-contract-patch-1.0.1.md`)
