---
title: "{{TITLE}}"
version: "0.1.0"
type: "governance/prompt"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "agent"}
---
# {{TITLE}}

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. State the fields a delegated request or handoff must carry and the output it must return. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns one request or handoff shape; authority stays with roles and approvals. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 실행 목표와 범위; 확인된 입력·의존 설계; 무엇을 어떻게 구현할지; 검증·완료·정리·다음 단계의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

<!-- 작성 규칙: Select one exact target, replace the title placeholder, and remove every authoring comment. -->

#### Purpose

<!-- 작성 규칙: State the delegation this contract shapes and the failure it prevents. -->

#### Scope

<!-- 작성 규칙: Name when this contract applies, when it does not, and state that it never widens what the receiver may do. -->

#### Inputs

<!-- 작성 규칙: Table the fields the requester supplies, including how an unfillable field is stated. -->

#### Output Contract

<!-- 작성 규칙: State exactly what the receiver returns. Name a Stage 99 profile for any governed output instead of restating its sections. -->

#### References

<!-- 작성 규칙: Name the current authority the receiver must read. Do not copy a policy, role, or procedure body. -->

#### Failure Behavior

<!-- 작성 규칙: State the stop conditions, the protected-action refusal, and what is never carried through this contract. -->

#### Related Documents

<!-- 작성 규칙: Link the owning index, the governing rules, and the surfaces that read this contract, relative to the generated target. -->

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
