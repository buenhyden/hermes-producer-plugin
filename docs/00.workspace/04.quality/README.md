---
title: "Workspace Quality Policies"
version: "2.0.2"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Workspace Quality Policies

## 문서 개요

### 목적과 독자

문서: Workspace Quality Policies. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

품질·완료 정의, 보호 행위 승인, 데이터 처리, 디자인 적용 기준을 담습니다.
사람과 에이전트가 함께 지키는 워크스페이스(W) 계층 정책입니다.

###### Audience
워크스페이스 정책을 찾거나 바꾸는 사람과 에이전트.

###### Inputs and Outputs

규칙(rule)은 지속되는 의미를 서술합니다. 통제(control)는 그 의미를 시행
(enforcement), 증거, 예외, 검증에 결부시킵니다.

##### Excluded Responsibilities

에이전트 실행(A)과 실행 강제(I) 규칙은 `.agents/governance/`에, 제품 요구와
구조는 Stage 01·02에, 운영 절차는 Stage 05에, 문서 형식은 Stage 99에, 실행
상태는 현재의 Spec Package에 속합니다.

#### Current Contents

##### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [approval-boundaries.md](./0001-approval-boundaries.md) | Approval Boundaries |
| [data-handling.md](./0002-data-handling.md) | Data Handling |
| [design-system.md](./0003-design-system.md) | Design System Governance |
| [postflight.md](./0004-postflight.md) | Postflight |
| [quality-standards.md](./0005-quality-standards.md) | Agent Quality and Safety Standards |

##### Owners

이 색인의 소유자는 front matter `owner`에 기록된 Governance Architect입니다.

###### Authority Boundary

소유 파일을 다시 서술하는 대신 그 파일을 수정합니다. 각 정책의 책임 계층은
SDLC의 Responsibility Layers가 정합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Workspace Policies](../README.md)
- [Agent Governance](../../../.agents/governance/README.md)

###### Policy and Templates

- Document Registry (`docs/99.templates/registry.json`)

##### Checks

###### Create and Review

정책을 추가하기 전에, 어떤 현재의 소유자도 그 규칙을 흡수할 수 없음을
증명합니다. 공통 점검에는 `bash scripts/ws.sh validate`를 사용합니다.

###### Transition and Exit

이 색인 자체에는 상태 전이가 없습니다. 정책이 추가되거나 제거되면 Documents 표를 갱신합니다.

## 적용과 확인

### 적용 방법

적용 방법: [Usage](#usage).

### 확인 기준

확인 기준: [Checks](#checks).

## 관계와 출처

### 관련 문서

내용: [본문과 규칙](#본문과-규칙).

### 외부 근거

내용: [본문과 규칙](#본문과-규칙).
