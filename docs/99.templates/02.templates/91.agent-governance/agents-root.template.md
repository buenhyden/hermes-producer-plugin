---
title: "Agent Instructions Template Definition"
version: "1.0.0"
kind: "agent-guide"
owner: "Docs Governance"
updated: "2026-11-20"
scope: {"subject": "Project-Template template definitions", "layer": "template"}
lifecycle: "active"
---
# Agent Instructions Template Definition

<!-- 작성 규칙: `본문과 규칙` 밖의 절은 본문과 front matter에 없는 내용이 있을 때만 남깁니다. 남길 내용이 없으면 제목까지 지웁니다. -->

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Route every provider's agent from the repository root to bootstrap, approval boundaries, roles, Skills, the Registry, postflight and each provider surface. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns the agent route for its scope; every rule it names stays with its Stage 00 owner. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 공통 실행 규범의 소유자; 현재 workspace 적용 순서; 권한·상충 처리; 실행 도구와 결과의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

<!-- native-payload:start -->
```markdown
# AGENTS.md

> Common agent entrypoint for every provider.

<!-- Author prompt: State in one line what the repository is and the kind of work agents do here. -->
__PROJECT_SUMMARY__

## Scope

<!-- Author prompt: The agent's working boundary here and the sources that govern it. -->

### Allowed Scope

<!-- Author prompt: The directories, write permission and owning role agents work under here, and the work outside this scope with the boundary above it. Put that out-of-scope work under a `#### Non-goals` heading. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Instruction Precedence

<!-- Author prompt: Links, once each, to bootstrap, approval boundaries, the role catalog, the Skill catalog and the Claude and Codex surfaces, and the Registry path as a code span, in order of precedence. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Workflow

<!-- Author prompt: The actual work sequence. -->

### Intake

<!-- Author prompt: The immediate obligations and prohibitions that apply before work starts here, each a short pointer to its owner; restate no policy. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Execution

<!-- Author prompt: How to check inputs, plan and make the smallest change. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Boundaries

<!-- Author prompt: The boundary for risky actions. -->

### Authority

<!-- Author prompt: When to stop: conflict, failure, cancellation, and the recovery route. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Secrets and External Effects

<!-- Author prompt: Secrets, deletion, external writes and the approvals they need, as pointers to their owners. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Verification

<!-- Author prompt: The checks that fit the change and how results are reported. -->

### Checks

<!-- Author prompt: Link postflight for final-input verification and handoff evidence, and name the commands to run by impact. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Reporting

<!-- Author prompt: How work hands off to the owning Task, writer or interface, and how actual results, checks not run and acceptance are recorded apart. Put the handoff route under a `#### Handoff` heading. If nothing applies, state why and what would change that; never write a bare N/A. -->
```
<!-- native-payload:end -->

## 적용과 확인

### 적용 방법

<!-- 작성 규칙: 이 종류의 문서를 실제로 사용하는 방법과 해당 소비자를 적습니다. -->

### 확인 기준

<!-- 작성 규칙: 본문의 목적에 해당하는 확인만 적고 구현·검증·사용자 인수를 구분합니다. 모든 문서에 코드 시험이나 사용자 인수를 강요하지 않습니다. -->

## 관계와 출처

### 관련 문서

<!-- 작성 규칙: 목적이 있는 직접 관계만 선택적으로 기록합니다. Relation은 requires, designs, implements, verifies, operates, defines, cites 중 하나이며 Target은 기존 링크 규칙을 따릅니다. 모든 문서의 양방향 링크나 외부 HTTP 검사를 강요하지 않습니다. -->

<!--
| Relation | Target | Purpose |
| --- | --- | --- |
| requires | Related document link | Explain the dependency |
-->

<!-- 작성 규칙: 실제 정본 소유자를 향하는 목적 있는 링크와 관계 의미를 적습니다. -->

### 외부 근거

<!-- 작성 규칙: 출처와 적용·제외 이유를 적습니다. 외부 권고나 링크 존재가 실행·승인 권한을 부여하지 않습니다. -->
