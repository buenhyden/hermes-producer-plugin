---
title: "Prompt contract economy plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0074-PLAN-0001"
parent_ids: ["SPEC-0074"]
initial_authorization: "SPEC-0074-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Prompt contract economy plan

## 내용 계약

### 본문과 규칙

#### Overview

##### Outcome

A reader gets the same rules from fewer tokens, and the dispatch draft asks for every field.

##### Constraints

Change no approval, role or checker behavior.

###### Risks and Mitigations

Shorter text can drop a rule. An independent reviewer compares each original with its replacement, rule by rule.

###### Escalation

Stop and report a change that would alter an approval, a result or a policy meaning.

#### Dependencies

##### Prerequisites

Work runs on branch `docs/prompt-contracts`, after PR #44, on the user's instruction of 2026-12-23.

##### Shared Resources

`.agents/prompts/**`, `scripts/harness/dispatch-subagent.sh` and `tests/template_contract/runtime/test_knowledge_prompt_consumption.py`.

#### Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | Shorter and corrected prompt contracts | none | Governance Architect | `.agents/prompts/**`, `docs/03.specs/**`, `docs/99.templates/registry.json` | AC-0001 | V-001 |
| WU2 | A dispatch draft that lists every field, and its test | WU1 | Platform Engineer | `scripts/harness/dispatch-subagent.sh`, `tests/template_contract/runtime/**` | AC-0002 | V-002; V-003 |

##### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | [SPEC-0074-TSK-0001](01.tasks/tsk-0001-prompt-contract-economy.md) |
| WU2 | [SPEC-0074-TSK-0001](01.tasks/tsk-0001-prompt-contract-economy.md) |

##### Dependency Edges

WU2 depends on WU1.

###### Change and Rollback

Revert through a new PR.

#### Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The dispatch draft lists every scoped task field | Worktree repository | Local repository | Before commit | V-002 |
| CHK-003 | The runtime contract modules run on Linux without a new failure | Worktree repository | Local repository | Before merge | V-003 |

##### Selected Checks

Every member of the changed validation profile, the new test, and the contract modules on Linux.

##### Evidence Plan

Record commands and results in [SPEC-0074-TSK-0001](01.tasks/tsk-0001-prompt-contract-economy.md).

#### Promotion Map

##### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PROM-0001 | AC-0002 | Governance Architect | [Scoped Task Contract](../../../.agents/prompts/scoped-task.md) | `scripts/harness/dispatch-subagent.sh` | V-002 | [SPEC-0074-TSK-0001](01.tasks/tsk-0001-prompt-contract-economy.md) |

###### Durable Meaning

The prompt contracts hold the lasting rules; this package holds only the change record.

##### Consumer Updates

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Shorten and correct the prompt contracts](spec.md) | Bind the plan to its approved Spec. |

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Shorten and correct the prompt contracts](spec.md) | Direct parent Spec. |
