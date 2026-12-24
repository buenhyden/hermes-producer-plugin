---
title: "Implement A04-MEMORY-SESSIONS state guard, TTL, and Antigravity envelope"
version: "1.0.2"
type: "sdlc/task"
status: "in-progress"
owner: "Platform Engineer"
updated: "2026-12-24"
layer: "specs"
artifact_id: "SPEC-0050-TSK-0001"
parent_ids: ["SPEC-0050-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A04-MEMORY-SESSIONS state guard, TTL, and Antigravity envelope

## 내용 계약

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0050-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

Work runs in `.worktrees/a04-memory-sessions` on branch `feat/a04-memory-sessions` from `main` (`9085a91`).

###### Ownership

Platform Engineer executes WU1 under the user's explicit 2026-12-13 instruction to proceed sequentially through the derived-applicable governance stages.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Review risk | high | [Quality Standards](../../../00.workspace/04.quality/0005-quality-standards.md) |
| Plan authority and execution scope | User approved sequential execution of common governance stages on `hermes-producer-plugin` (`main`) | [SPEC-0050-PLAN-0001](../plan.md) |

###### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0050 | docs/03.specs/0050-a04-memory-sessions/spec.md | User instruction 2026-12-13 (derived governance sequence 1/19 to 19/19) | User | Current session record |
| SPEC-0050-PLAN-0001 | docs/03.specs/0050-a04-memory-sessions/plan.md | User instruction 2026-12-13 | User | Current session record |

#### Execution Log

##### Work Performed

1. Implemented `scripts/lib/memory_state_guard.py` covering lowercase store states (`uninitialized`, `maintenance`, `fenced`, `verify_only`, `active`), generation fencing + `VerifyToken` validation, read-only foreign DB/hot-journal rejection with byte invariance, strict `min(created+90d, decided+30d, source_expires_at)` candidate TTL without pending-outbox extension, and Antigravity event normalization (rejecting legacy Gemini CLI events and refusing `workspacePaths[0]` fallback).
2. Added `tests/template_contract/runtime/test_memory_state_guard.py` and registered `lib/memory_state_guard.py` in `scripts/README.md` (`3.2.11`).

##### Blockers and Decisions

3-DB `.workspace-memory` layout contract and consumer migration are handed off cleanly to `A04A-MEMORY-LAYOUT` (8/19).

**Record repair of 2026-12-24**, on the instruction of the user of that day. The review came after the merge.

- **Promotion.** The former target, the script index, is not an allowed target.
- **Open finding.** `inspect_sqlite_purpose` opens an unregistered database in WAL mode. SQLite then creates `-wal` and `-shm` files beside it, and a second inspection stops with `FOREIGN_HOT_JOURNAL`. The bytes of the database do not change.
- **Open finding.** The same function does not escape the path in the SQLite URI. For `q#x.db`, SQLite drops the read-only mode and creates a file `q`. For `q%41.db`, it inspects `qA.db`.
- **Reach.** Only `check_target_collision` calls this function, and only tests call that one. No production path reaches either defect.
- **Open finding.** The Spec says that a pending promotion never extends the TTL. The memory policy and the live `expire_candidates` keep such a candidate.
- **Open finding.** `admit_write` and the TTL functions have no caller outside the tests. SPEC-0053 removed the fencing from the hook adapter, which still uses the event check of this module.
- **Open finding.** The test uses an imitation journal and no WAL database, so it does not show the byte invariance that the evidence names.
- **Limit of the first evidence.** No row shows the lifecycle check of the commit range, and some decisions name more checks than their rows ran.

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | State guard, foreign DB byte invariance, TTL, and Antigravity envelope tests | Local Windows Python 3.13 `unittest` | `python -X utf8 -m unittest -v tests/template_contract/runtime/test_memory_state_guard.py` | 0 | PASS | 4/4 tests OK | true | none |
| EVD-0002 | AC-0002 | WU1 | automated | Script inventory and changed docs | Local Windows Python 3.13 | `python -X utf8 scripts/validation/workspace.py script-inventory` | 0 | PASS | Script inventory validation passed | true | none |
| EVD-0003 | AC-0003 | WU1 | automated | Contracts, paths, ruff, Prettier, and doc-readiness | Local Windows Python 3.13 | `python -X utf8 scripts/validation/readiness.py doc-readiness` | 0 | PASS | Template readiness validation passed | true | none |
| EVD-0004 | AC-0001 | WU1 | automated | RED, observed on 2026-12-24 after the change: the parent of `6632feaee9c484e0507e7a480cd1c98349c005f3` with the tests of that commit | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_memory_state_guard.py` | 1 | FAIL | The module under test does not exist | true | none |
| EVD-0005 | AC-0001 | WU1 | automated | GREEN, observed on 2026-12-24: the same tests on `6632feaee9c484e0507e7a480cd1c98349c005f3` | Windows, Python 3.12 | `python -m unittest tests/template_contract/runtime/test_memory_state_guard.py` | 0 | PASS | All 4 tests passed | true | EVD-0004 |
| EVD-0006 | AC-0003 | WU1 | automated | The repaired records on the tree of 2026-12-24 | Windows, Python 3.12 | `python scripts/validation/documents.py contracts --mode all` | 0 | PASS | No diagnostics. `transitions.py`, `documents.py cross-links`, `workspace.py paths` and Prettier passed too | true | none |
| EVD-0007 | AC-0001 | WU1 | review | The commit of PR #13 and `main` at `1261f06`, read on 2026-12-24 after the merge | Independent code reviewer, read-only | review | n/a | FAIL | Request-changes: the read-only inspection creates files beside a foreign database and can open another one | true | none |

##### Resolution Links

EVD-0001 through EVD-0003 verify the changed files locally. GitHub shows 7 successful checks on PR #13. The CodeQL analysis, the scheduled security review and the coverage threshold were skipped.

EVD-0005 resolves EVD-0004.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0001; EVD-0005; EVD-0007 | The unit tests passed; the review found that the read-only guarantee fails for a WAL database. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0002 | undecided | pending | EVD-0002 | Script inventory and Registry contracts passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |
| AC-0003 | undecided | pending | EVD-0003; EVD-0006 | Readiness, ruff, and Prettier passed. The performing role recorded this; the final approval of the user is open | none | Platform Engineer | none |

##### Remaining Conditions

The final approval of the user, and a decision on each open finding in Blockers and Decisions. The review does not approve the implementation, so the package cannot be completed before the defects are resolved or the user decides otherwise. PR #13 merged this package.

#### Handoff

##### Promotion Receipt

This package promotes nothing. The former target is an index of scripts, which the promotion rule does not allow. Whether a policy must state the rules of the guard is open with the findings.

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | none | none | none | none | none | none | none | none |

##### Next Owner

Platform Engineer completes this Task after the final approval.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [A04 memory sessions plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- Reference package `workspace-governance-precutover-6.1.0-20261211` (`A04-MEMORY-SESSIONS.md`, `D04`, `D16`)
