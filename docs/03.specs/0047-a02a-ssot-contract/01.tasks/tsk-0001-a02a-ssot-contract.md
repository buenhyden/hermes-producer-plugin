---
title: "Adopt core 1.1.1 and governance ownership 1.0.1 (A02A)"
version: "1.0.4"
type: "sdlc/task"
status: "completed"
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
5. **Correction of 2026-12-24:** The Registry record and `registry_role_graphs.py` have the digest of the current schema file. `docs_ownership.py` compares the schema file with it. A test covers both the comparison and its use by the command.
6. **Second correction of 2026-12-24:** `docs_ownership.py` follows RFC 6901 for array indexes and escapes, resolves a Markdown anchor, refuses a reference that its target format cannot resolve, and refuses a duplicate JSON key. The adoption record no longer calls `PROVIDER-ANTIGRAVITY` planned.

##### Blockers and Decisions

No blocking conflicts. `T01-MAIN-CONTRACT` (4/19) is excluded per user decision (Template-only), so the next stage after merge is `T02-PORTABLE-RUNTIME` (5/19).

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target, the template catalog, is not an allowed target.
- **Resolved on 2026-12-24.** The registered digest of the ownership contract, `b8249a49…`, matched neither the schema nor the instance. SPEC-0063 had changed the entry, and the registry check compared two constants.
- **Resolved on 2026-12-24.** The adoption record called `PROVIDER-ANTIGRAVITY` planned. It has been active since SPEC-0053.
- **Resolved on 2026-12-24.** `docs_ownership.py` accepted the JSON Pointers `/l/-1`, `/l/01` and `/l/+1`, duplicate JSON keys, and anchors and pointers that it did not resolve.
- **Later change.** The core contract is `1.2.0` now, and all ten entries are active. The criteria name the editions and the entry count at the merge of PR #10.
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
| EVD-0011 | AC-0002 | WU1 | automated | RED: `902402c03fce36ad84ce0d4d2679a9534e3abe5a` with the new test and the new check, before the digest was corrected | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_governance_ownership` | 1 | FAIL | 2 of 7 tests failed: the schema file differs from the digest of its adopted edition | true | none |
| EVD-0012 | AC-0002 | WU1 | automated | GREEN: the same tests with the corrected digest | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_governance_ownership` | 0 | PASS | All 7 tests passed, and `docs_ownership.py` gave no diagnostics | true | EVD-0011 |
| EVD-0013 | AC-0001; AC-0002 | WU1 | automated | Each test module that reads the Registry, its adoption records, the ownership contract or the readiness check, on `902402c03fce36ad84ce0d4d2679a9534e3abe5a` with the change, before the edits of this Task | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 86 modules passed; 1171 tests, 146 skipped. The ownership module passed again after the advice of EVD-0014 | true | none |
| EVD-0014 | AC-0002 | WU1 | review | The change of EVD-0013, with EVD-0011 and EVD-0012 repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve: the digest is that of the schema file, and a changed, missing or malformed schema, a changed constant and a changed record each fail a command. The advice to test the use of the check by the command was applied after the review and not reviewed again. Not checked by the reviewer: `readiness.py doc-readiness` to its end, Linux and the full suite | true | none |
| EVD-0015 | AC-0002 | WU1 | automated | RED: `e385d9fc85bb20a462b88b68ddef79daf0220f9f` with the new tests | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_governance_ownership` | 1 | FAIL | 11 failures in 3 of 10 tests: five array indexes, five references and a duplicate key | true | none |
| EVD-0016 | AC-0002 | WU1 | automated | GREEN: the same tests on the corrected validator | Windows, Python 3.12 | `python -m unittest tests.template_contract.documents.test_governance_ownership` | 0 | PASS | All 10 tests passed, and `docs_ownership.py` gave no diagnostics | true | EVD-0015 |
| EVD-0017 | AC-0001; AC-0002 | WU1 | automated | The modules of EVD-0013 on `3c650875181f8b5e8f25f3b129e9d1babfa7fe2d` with the change, before the edits of this Task | WSL Linux, Python 3 | `python3 -m unittest <module>` | 0 | PASS | 86 modules passed; 1174 tests, 146 skipped. The ownership module passed again after the advice of EVD-0019 | true | none |
| EVD-0018 | AC-0003 | WU1 | automated | The final change on `e385d9fc85bb20a462b88b68ddef79daf0220f9f`, staged for its commit | Windows pre-commit hook | `python scripts/validation/cli.py --profile changed --base HEAD --stage commit` | 0 | PASS | Every selected check passed, with doc-readiness, paths, inventory, transitions, Ruff and Prettier among them | true | none |
| EVD-0019 | AC-0002 | WU1 | review | The change of EVD-0017, with EVD-0007, EVD-0008, EVD-0015 and EVD-0016 repeated in a clone on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve AC-0001 and AC-0002: both open findings are resolved, and about 40 counterexamples each end the command with an error. The first evidence and the present tests failed and passed as recorded. The reviewer then confirmed the two pieces of advice that were applied: a diagnostic for an unreadable Markdown target, and an assertion on each message. Not checked by the reviewer: Linux and the full suite | true | none |
| EVD-0020 | AC-0003 | WU1 | review | The change of EVD-0017 on 2026-12-24 | Independent code reviewer, read-only | review | n/a | PASS | Approve AC-0003: Ruff, paths, script inventory, transitions, Registry contracts and Prettier on the Registry passed, and the lifecycle range of the first merge has no finding. The reviewer did not run `readiness.py doc-readiness`, which EVD-0018 shows | true | none |

##### Resolution Links

EVD-0001 through EVD-0006 verify the changed files locally. GitHub shows 7 successful checks on PR #10. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0008 resolves EVD-0007. EVD-0012 resolves EVD-0011. The independent review in EVD-0014 covers EVD-0011 and EVD-0012. EVD-0016 resolves EVD-0015. The independent review in EVD-0019 covers EVD-0007 and EVD-0008. The independent review in EVD-0019 covers EVD-0015 and EVD-0016.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0002; EVD-0010; EVD-0013; EVD-0017 | Core `1.1.1` and ownership `1.0.1` adopted and projected into `docs/99.templates/README.md`. The user accepted it on 2026-12-24 | Repository owner | Docs Governance | none |
| AC-0002 | accept | accepted | EVD-0003; EVD-0004; EVD-0008; EVD-0010; EVD-0012; EVD-0013; EVD-0014; EVD-0016; EVD-0017; EVD-0019 | `docs_ownership.py` passed live check and unit counterexamples. The user accepted it on 2026-12-24 | Repository owner | Docs Governance | none |
| AC-0003 | accept | accepted | EVD-0005; EVD-0006; EVD-0009; EVD-0018; EVD-0020 | Readiness, inventory, ruff, and Prettier passed. The user accepted it on 2026-12-24 | Repository owner | Docs Governance | none |

##### Remaining Conditions

None. On 2026-12-24 the user gave the final approval of SPEC-0047 for the state after the corrections.

#### Handoff

##### Promotion Receipt

This package promotes nothing. The ownership contract is itself the lasting source, and the former target is an index of forms, which the promotion rule does not allow.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

None. New work gets a new Task.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A02A SSOT contract plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A02A-SSOT-CONTRACT.md`, `D15`, `ownership-contract-patch-1.0.1.md`)
