---
title: "Workspace Architecture Descriptions"
version: "1.0.2"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Workspace Architecture Descriptions

## 문서 개요

### 목적과 독자

문서: Workspace Architecture Descriptions. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: System Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

현재 governance workspace의 구조·흐름·상태 소유자를 설명하는 binding view를 담습니다.
Template 유지보수 모드에 해당하는 흐름은 그 조건을 함께 표시합니다.

###### Audience

작업환경 모델과 현재 정책·도구의 연결을 확인하는 사람과 에이전트.

###### Inputs and Outputs

현재 소유 문서와 실제 소비자를 참조하며, 실행 관측은 해당 Task로 연결합니다.

##### Excluded Responsibilities

제품의 배포 인터페이스, 공통 용어 정의와 운영 규칙은 각 정본을 따릅니다.

#### Current Contents

##### Paths

실제 설명 문서는 다음과 같습니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [workspace-control-plane.md](./0001-workspace-control-plane.md) | 개발·검증·provider·공유 상태의 현재 구조 |

##### Owners

System Architect가 이 컬렉션의 설명을 소유합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Workspace Architecture](../README.md)
- [Product Architecture](../../../02.architecture/README.md)

###### Policy and Templates

문서 양식은 [문서 양식 허브](../../../99.templates/README.md)에서,
제품의 구조와 소유권 결정은 [제품 아키텍처 허브](../../../02.architecture/README.md)에서
찾습니다. 제품 문서를 이 workspace의 runtime 정책으로 사용하지 않습니다.

##### Checks

###### Create and Review

경로 기반 workspace architecture profile을 사용하며 제품 Requirement
Disposition 표나 별도 AD 번호를 만들지 않습니다.

###### Transition and Exit

문서를 이동하면 이 색인과 링크 소비자를 함께 갱신하고 기존 실행 근거는 보존합니다.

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
