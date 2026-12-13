---
title: "Implement A02B architecture and archive contract"
version: "1.0.0"
type: "sdlc/task"
status: "in-progress"
owner: "Docs Governance"
updated: "2026-12-13"
layer: "specs"
artifact_id: "SPEC-0044-TSK-0001"
parent_ids: ["SPEC-0044-PLAN-0001"]
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
lifecycle: "active"
---

# Implement A02B architecture and archive contract

## 문서 개요

### 목적과 독자

This Task records authorization, implementation changes, selective verification evidence, and promotion receipts for [SPEC-0044](../spec.md).

### 책임과 적용 범위

Docs Governance owns the Stage 99 contract, templates, and validator evidence under [SPEC-0044-PLAN-0001](../plan.md).

## 내용 계약

### 입력과 전제

Work runs in `.worktrees/a02b-architecture-archive-contract` on branch `feat/a02b-architecture-archive-contract` based on `main` (`bce9661`).

### 본문과 규칙

#### Scope

##### Objective and Parent

Deliver WU1 of [SPEC-0044-PLAN-0001](../plan.md) covering AC-0001, AC-0002, and AC-0003.

##### Inputs and Authority

###### Ownership

Docs Governance executes WU1 under the user's explicit 2026-12-13 approval.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/quality-standards.md) |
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

##### Resolution Links

EVD-0001 through EVD-0008 verify all changed Stage 99 contracts, templates, policies, links, readiness, script inventory, and all 4 A02B negative counterexamples. EVD-0009 records the offline sandbox promisor-clone limit on full Git history queries without treating it as a pass.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0001; EVD-0002; EVD-0003 | Registry, 60 templates, and TemplateDefinition projection passed; full Git history check requires online promisor fetch | Docs Governance | Docs Governance | none |
| AC-0002 | accept | accepted | EVD-0004; EVD-0005 | Live architecture-archive check exited 0 and all 4 negative counterexample tests failed closed nonzero | Docs Governance | Docs Governance | none |
| AC-0003 | accept | accepted | EVD-0006; EVD-0007; EVD-0008 | Cross-links, doc-readiness, and script-inventory all exited 0 | Docs Governance | Docs Governance | none |

##### Remaining Conditions

Full-history `contracts --mode all` and `lifecycle` checks need a non-offline Git fetch for promisor objects before merge; user review and commit/PR decision remain open.

#### Handoff

##### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | A02B Registry adoption view and identifier grammar | docs/99.templates/README.md | Adopted Contracts and Artifact Identifier Grammar | pending commit | yes | PASS | Docs Governance | Pending user review and commit |
| PROM-0002 | A02B archive and Stage 90 reference reset rules | docs/00.workspace/03.process/template-document-lifecycle.md | Rules and Stage 98/90 READMEs | pending commit | yes | PASS | Governance Architect | Pending user review and commit |

##### Next Owner

Docs Governance completes selective verification and hands off to the user for review and commit/PR decision.

## 적용과 확인

### 적용 방법

Track all A02B implementation evidence and acceptance decisions in this Task.

### 확인 기준

Every required check must pass with observed exit 0, and all 4 negative counterexample tests must fail closed with nonzero exit.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Architecture and archive document contract plan](../plan.md) | Direct parent Plan. |

### 외부 근거

- ISO/IEC/IEEE 42010, arc42, MADR, Diataxis, ISO/IEC 25010, ISO 15489-1
