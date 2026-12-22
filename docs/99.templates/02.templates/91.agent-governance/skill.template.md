---
title: "Skill Template Definition"
version: "1.0.0"
kind: "skill"
owner: "Docs Governance"
updated: "2026-11-20"
scope: {"subject": "Project-Template template definitions", "layer": "template"}
lifecycle: "active"
---
# Skill Template Definition

<!-- 작성 규칙: `본문과 규칙` 밖의 절은 본문과 front matter에 없는 내용이 있을 때만 남깁니다. 남길 내용이 없으면 제목까지 지웁니다. -->

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. State one invocable, reusable procedure: when it applies, its steps and failure handling, its inputs and outputs, and how a run is verified. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns the procedure; roles, policies and approvals stay with their Stage 00 owners. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 사용 목적과 진입 조건; 필요 입력·도구·권한; 절차와 선택 조건; 결과·실패·정리의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

<!-- native-payload:start -->
```markdown
---
name: "{{SKILL_NAME}}"
description: "{{SKILL_DESCRIPTION}}"
metadata:
  title: "{{TITLE}}"
  version: "0.1.0"
  type: "governance/skill"
  status: "draft"
  owner: "{{OWNER}}"
  updated: "{{UPDATED}}"
---

# {{TITLE}}

<!-- Author prompt: Select one skill target, replace the title placeholder, and remove every authoring comment. -->

## Trigger

<!-- Author prompt: When this Skill applies and when it does not. -->

### When to Use

<!-- Author prompt: The purpose and triggers that make this Skill the smallest suitable workflow. If nothing applies, state why and what would change that; never write a bare N/A. -->

### When Not to Use

<!-- Author prompt: Where it does not apply, and the standing rules or other owners that apply instead. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Procedure

<!-- Author prompt: The reusable execution order. -->

### Steps

<!-- Author prompt: Deterministic steps, each with its input check, action and expected result, and explicit user-action and external-action boundaries. After the steps, put the required inputs, their versions and the approvals, tools and repository state needed under an `#### Inputs` heading, then the governing rules, controls, roles and runtime adapters as links under a `#### Related Documents` heading. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Failure Handling

<!-- Author prompt: Stop conditions, rollback, recovery, escalation and resumable evidence. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Outputs

<!-- Author prompt: What a run produces and where it goes. -->

### Artifacts

<!-- Author prompt: The artifacts produced, their consumers and how long they are kept. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Handoff

<!-- Author prompt: When a run is complete and how its result, residual work and evidence hand off to the owning Task or the next owner. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Verification

<!-- Author prompt: How the result of a run is verified. -->

### Checks

<!-- Author prompt: Focused and final checks with their normal, violation and regression pass conditions. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Limits

<!-- Author prompt: What the checks do not establish, what stays for the reader to judge and what remains unverified. If nothing applies, state why and what would change that; never write a bare N/A. -->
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
