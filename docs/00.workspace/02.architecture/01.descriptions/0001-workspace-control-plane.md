---
title: "Workspace Control Plane"
version: "1.2.0"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-12-19"
artifact_id: "WS-AD-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Workspace Control Plane

## 문서 개요

### 목적과 독자

Document: Workspace Control Plane. Content: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

Owner: System Architect. Subject: hermes-producer-plugin. Responsibility layer: `workspace`.

## 내용 계약

### 입력과 전제

Inputs and assumptions: [Context](#context).

### 본문과 규칙

#### Context

##### Subject

This view models the source and owner relationships of the current governance
workspace: where policy, validation, provider bindings and private working state
meet. In Template maintenance mode, those relationships include the maintained
dev toolchain and its main projection flow. A derived workspace establishes its
own branch, installed environment and runtime evidence; this source model does
not assert their current values.

The harness is also a distributed product. Its reusable behavior, public
interfaces and product decisions are reached through the retained
[product architecture hub](../../../02.architecture/README.md). Their original
descriptions remain product-owned rather than becoming runtime policy here.

##### Audience and Boundary

Maintainers, architects, QA and agents use this model to find the owner of a
development or operating concern. [Common vocabulary](../../../../.agents/knowledge/glossary.md)
defines reusable terms; the [workspace glossary](../../01.project/0002-glossary.md)
owns local dev/main/derived meanings. This document adds neither policy authority nor
a second Requirement Disposition table. It contains no private state values,
machine-specific paths, live-host measurements or Task progress.

#### Structure

##### Ownership and State

| Binding | Actual source or location | Owning concern |
| --- | --- | --- |
| Human and agent workspace policy | Project, process, quality and environment owners under Stage 00 | Governance Architect for its named policies; Security Engineer owns Data Handling; the SDLC map names each owner and layer |
| Current workspace architecture | This binding model under workspace architecture | System Architect; product contracts stay in Stage 02 |
| Current workspace maintenance | Workspace maintenance guidance and operating bindings | Ops Manager; the linked policy owner retains each rule |
| Common agent execution and enforcement policies | `.agents/governance/`, roles, Skills and reusable prompt contracts | Canonical A/I owners; providers route here rather than copying meaning |
| Native provider metadata | Independent Claude, Codex, and Antigravity source manifests, settings, hook capability registry (`.agents/governance/hook-capability-registry.json`), skill discovery contract (`.agents/governance/skill-discovery-contract.json`), and generated adapters | Provider Support and native source owners; configured output is not runtime observation (`observed_live: false` for Antigravity host) |
| Current product and execution records | Requirement, product architecture, Spec Tasks and operations documents | Their assigned stage roles; the owning Task alone records execution evidence |
| Validation toolset | Hash lock in `scripts/setup/validation-env.lock`; workspace-owned `.workspace-env/venv` | Environment Readiness and the existing explicit environment manager |
| Shared memory, capture, and analysis stores | Canonical 3-DB main-worktree `.workspace-memory/` (`identity.json`, `memory.sqlite3`, `capture.sqlite3`, `analysis.sqlite3`) governed by `.agents/governance/shared-memory-contract.json` (`2.0.0`); legacy `.workspace-capture/` is migration source only | Memory and Context, `scripts/lib/memory_layout.py`, and the maintenance owner; no raw content is reproduced here and state remains outside product distribution |
| Temporary candidate and diagnostic state | Invocation-owned temporary directories and ignored `.workspace/**` support | The creating operation; these paths are not durable authority |

##### Components and Flows

The root router leads to Stage 00 policy and one canonical role. The selected
procedure resolves a Registry profile and the current owning document before
calling the shared tool. Common role/class intent and independent native
metadata feed the projection renderer in Template maintenance mode; generated
adapters lead back to common owners and never become another policy source.

For the adopted cooperative tools, the main worktree is the state anchor reached
through the Git common directory.
Linked worktrees therefore share the cooperative memory/capture services while
retaining their own source/index inputs. An independent clone has a different
binding to establish. The presence or activation of state in a particular
workspace requires its own observation. A shared path or lease is not an OS sandbox, authentication
boundary or proof of native provider access.

#### Runtime

##### Development and Validation

The following routes describe this derived repository's active `main`-only
GitHub Flow toolchain (no separate `dev` branch or template-only skeleton
workflow is maintained).

| Event | Current input and consumer | Meaning boundary |
| --- | --- | --- |
| Authoring | Worktree changes enter the changed selector (`--stage author`) and affected unit tests | Author feedback does not certify staged or hosted bytes |
| Commit | Native hook (`bash scripts/ws.sh validate --profile changed --base HEAD --stage commit`) runs isolated `final-index-style` (whitespace, `ruff format --check`, `ruff check`, Prettier) without duplicating `.pre-commit-config.yaml` markdown/yaml/shell hooks | Mixed edits stay distinct; candidate drift rejects the observation |
| Push | The installed `pre-push` chain (`pre-push.legacy` + `protected-branch-push`) refuses direct pushes to `main` and runs `bandit` on Python changes | Ref protection and SAST are separate from PR corpus checks |
| Pull request to `main` | `ci-global.yml` runs `pr-scope` (docs-only vs code classification) followed in parallel by `pre-commit` (canonical `changed --stage pr`, narrowed for Producer-only diffs) and conditional `windows-validation` (Producer/SACL/REUSE tests + single-pass coverage >= `COVERAGE_THRESHOLD` + Native Producer regression); `ci-security.yml` runs independent Gitleaks; `pr-lint.yml` validates the PR title against base `.cz.toml` | The always-run `ci-result` aggregate accounts for selected outcomes; valid docs-only Windows N/A and stack-absent N/A stay distinct from failed or missing execution |
| Publication on `main` | `release.yml` (`prepare` → reviewed PR → `publish`) consumes the exact merged `main` commit, runs `lint-format` and `test_reuse_licensing`, and publishes an immutable `v<SemVer>` tag and GitHub Release | Local or PR evidence neither proves main publication nor grants its authority |

Ordinary document input shares one invocation index across five content leaves.
Global identity and relationship context remains available while expensive body
checks use changed/inbound dependencies. Global contract changes broaden their
actual consumer corpus. A missing base or unmapped new surface remains an error;
it is not an empty successful plan. The product description owns these public
validation contracts, while [Git Workflow](../../03.process/0003-git-workflow.md)
and [CI/CD Workflow](../../03.process/0001-ci-cd-workflow.md) own their operating rules.

##### Memory and Session Binding

The memory CLI reaches shared state through the Git common directory and checks
source eligibility on retrieval. Capture hooks append selected visible input
to the local spool; a separate collector publishes archive events idempotently.
The analyzer reads the archive and maintains its own cursors, lease and candidate
state. A proposal reaches memory or Task scope only through its existing review
path. None of those stores owns approval or acceptance.

[Workspace Maintenance](../../06.maintenance/0001-workspace-maintenance.md) owns the
current schedule, bounded provider-call binding and cleanup procedure. The
policy owner retains the operating semantics. Status or inspection commands
can initialize metadata; their names alone do not establish a non-mutating
observation. P03 changes ownership and description, not the implemented capture
scope, retention behavior, account or model path.

##### Provider and CI Binding

Claude's native settings, Codex's native hooks, and Antigravity's native hook adapter (`scripts/harness/antigravity-hook-adapter.py`) with direct `.agents/skills/` discovery carry their own event routes.
All three resolve common owners, but they have independent trust, discovery and
permission behavior. [Provider Support](../../../../.agents/governance/provider-support.md)
distinguishes configured adoption from actual observation; this view claims no
new native round trip or permission enforcement (`observed_live: false` for live Antigravity host execution).

In Template maintenance mode, the maintained dev PR workflow targets the
disposable PR runner class, and its metadata consumers have their own trusted
event boundaries. Release publication uses the separate trusted producer.
[Runner operations](../../../05.operations/README.md) owns provisioning and actual
host/network/credential isolation evidence. A derived workspace must observe its
own installed runner and workflow bindings. A label,
workflow file or successful local check does not prove that live boundary.

#### Verification

##### Evidence and Limits

Architecture checks establish owner/link/profile consistency. Actual hook
delivery, scheduled analysis, isolation, CI execution and user acceptance remain
separate observations in the owning Tasks. Missing evidence is not supplied by
this diagram or by a configured source file. Environment Readiness owns the
capability and prerequisite checks; the selected validation route is chosen
for the changed input rather than by replaying completed work.

New retention, capture and native-observation goals have their assigned later
implementation owners. This view does not turn those goals into current runtime
facts. It also supplies no authorization for deleting active state, copying
private archives or changing a provider's credentials.

#### References

##### Canonical Owners

- [SDLC responsibility map](../../03.process/0006-sdlc.md)
- [Environment Readiness](../../05.environment/0001-environment-readiness.md)
- [Memory and Context](../../../../.agents/governance/memory-and-context.md)
- [Provider Support](../../../../.agents/governance/provider-support.md)
- [Workspace Maintenance](../../06.maintenance/0001-workspace-maintenance.md)
- [Product architecture and decision navigation](../../../02.architecture/README.md)
- [Document forms navigation](../../../99.templates/README.md)

## 적용과 확인

### 적용 방법

Content: [본문과 규칙](#본문과-규칙).

### 확인 기준

Content: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

Related documents: [References](#references).

### 외부 근거

Content: [본문과 규칙](#본문과-규칙).
