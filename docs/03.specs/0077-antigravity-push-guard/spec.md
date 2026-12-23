---
title: "Register the Antigravity push guard"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Platform Engineer"
updated: "2026-12-23"
layer: "specs"
artifact_id: "SPEC-0077"
initial_authorization: "SPEC-0077-TSK-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Register the Antigravity push guard

## 내용 계약

### 본문과 규칙

#### Overview

##### Goal

Let Antigravity call the existing delivery guard before it runs a terminal command.

Platform Engineer owns the registration, the adapter and its test, and Governance Architect the policy text, under the user's instruction received on 2026-12-23.

###### Owning Requirements

Apply the governance and quality requirements in [Project Initialization Intake](../../01.requirements/0001-project-intake.md).

##### Consumers

Project Maintainers and agents that run in Antigravity.

#### Scope

##### In Scope

- `.agents/hooks.json`, with one `PreToolUse` hook on `run_command`.
- The decisions, the output encoding and the repository root of `scripts/harness/antigravity-hook-adapter.py`.
- The two checks that list the permitted entries of `.agents/`.
- The hook capability registry, Provider Support and the documents that name the adapter.

##### Out of Scope

- Session capture, folder routing or any other Antigravity event.
- A live run in Antigravity, which the user starts.
- A guard for Codex.

#### Behavior Contract

##### Inputs and Outputs

Follows SPEC-0072, which gave the adapter the two delivery limits.

- Antigravity sends each `run_command` call to the adapter. The adapter denies a push to `main` or `dev` and a forced merge, in the forms that the Claude guard reads. It asks when it cannot decide.
- The adapter no longer refuses every force push. Approval Boundaries limits the guards to the two delivery limits and leaves a force push to a conduct rule. A forced merge or a forced push to `main` inside `eval` or the string of another interpreter (`cmd /c`, `pwsh -Command`) also passes now, as Provider Support lists for the shared guard.
- The adapter takes the repository root from its own location, not from the directory in which it starts.

##### Failure Behavior

An error inside the adapter asks. Antigravity ignores a hook that fails, times out or is not trusted. The native pre-push guard stays the backstop for a push.

#### Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-001 | The changed-path validation profile passes | Worktree repository | Local repository | Before commit | V-001 |
| CHK-002 | The registered command denies a push to `main` | Worktree repository | Local repository | Before commit | V-002 |

##### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | Provider Support and the hook registry state the registration and its limits | REQ-0001-FR-0003 |
| AC-0002 | The command in `.agents/hooks.json` denies a push to `main` and allows `git status` | REQ-0001-FR-0003 |

##### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-001 | AC-0001 | Every member of the changed profile exits 0 | Automated validators and review | [Owning Task](01.tasks/tsk-0001-antigravity-push-guard.md) |
| V-002 | AC-0002 | The adapter module passes on Windows and Linux | Contract tests | [Owning Task](01.tasks/tsk-0001-antigravity-push-guard.md) |

###### Normative and Evidence

| Requirement ID | Architecture ID | Acceptance ID | Verification ID |
| --- | --- | --- | --- |
| REQ-0001-FR-0003 | AD-0001 | AC-0001 | V-001 |
| REQ-0001-FR-0003 | AD-0001 | AC-0002 | V-002 |

[Research Producer ingest boundary](../../02.architecture/01.descriptions/0001-producer-ingest-boundary.md) records the existing disposition for these requirements.

###### Historical and Navigation

Closes the registration that SPEC-0072 left to the user.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Project Initialization Intake](../../01.requirements/0001-project-intake.md) | Owning requirement for repository governance. |

### 외부 근거

- [Antigravity hooks](https://antigravity.google/docs/hooks)
- Stage 99 Document Registry (`docs/99.templates/registry.json`)
