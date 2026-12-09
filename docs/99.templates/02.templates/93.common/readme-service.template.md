---
title: "{{TITLE}}"
version: "0.1.0"
type: "common/readme"
status: "active"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
---
# {{TITLE}}

## 문서 개요

### 목적과 독자

<!-- 작성 규칙: 이 문서의 목적과 실제 독자를 적습니다. Describe one service directory: its role and environment, interfaces and security boundary, local development and checks, and operations links. -->

### 책임과 적용 범위

<!-- 작성 규칙: Owns the description of one service's role, interfaces, development and operations links; grants no policy authority. 다른 문서의 승인·인수 책임을 복제하지 않습니다. -->

## 내용 계약

### 입력과 전제

<!-- 작성 규칙: 실제 입력, 의존 설계와 적용 전제를 적습니다. 확인하지 않은 값을 사실로 쓰지 않습니다. -->

### 본문과 규칙

<!-- 작성 규칙: 해당 경로의 목적; 현행 내용과 소유자; 읽기·사용 순서; 관련 링크의 의미를 아래 역할 payload에서만 작성합니다. 적용되지 않는 payload는 조건과 이유에 따라 제외합니다. -->

#### Service

<!-- 작성 안내: 구성·데이터·연결. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 민감한 운영 상태를 노출하거나 모든 서비스에 미존재 도구를 강제하지 않는다. -->

##### Purpose

<!-- 작성 안내: 구성·데이터·연결 중 Purpose에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Interfaces

<!-- 작성 안내: 구성·데이터·연결 중 Interfaces에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

<!-- 조건부 표: external_interface일 때만 작성합니다. -->

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |

#### Usage

<!-- 작성 안내: 선택 실행·권한·입력. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 민감한 운영 상태를 노출하거나 모든 서비스에 미존재 도구를 강제하지 않는다. -->

##### Prerequisites

<!-- 작성 안내: 선택 실행·권한·입력 중 Prerequisites에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Selected Start

<!-- 작성 안내: 선택 실행·권한·입력 중 Selected Start에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

#### Checks

<!-- 작성 안내: health·종료·실패·운영 링크. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 민감한 운영 상태를 노출하거나 모든 서비스에 미존재 도구를 강제하지 않는다. -->

##### Readiness

<!-- 작성 안내: health·종료·실패·운영 링크 중 Readiness에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

##### Failure Handling

<!-- 작성 안내: health·종료·실패·운영 링크 중 Failure Handling에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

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
