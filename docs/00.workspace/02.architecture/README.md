---
title: "Workspace Architecture"
version: "1.0.1"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2026-12-09"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Workspace Architecture

## 문서 개요

### 목적과 독자

문서: Workspace Architecture. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: System Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

현재 governance workspace의 개발·검증·에이전트·메모리 구성과 소유 관계를 설명합니다.
Template 유지보수 모드에서는 dev 작업환경의 실제 도구와 projection 흐름을 함께 다룹니다.
배포되는 Template의 제공 기능과 인터페이스는 [제품 아키텍처](../../02.architecture/README.md)가 소유합니다.

###### Audience

현재 작업환경의 구조와 운영 담당자를 찾는 유지 관리자, 아키텍트, QA와 에이전트.

###### Inputs and Outputs

현행 정책과 도구 소비자를 근거로 작업환경 binding view를 제공합니다. 실제 실행
결과와 인수는 해당 Task에 남기며 이 색인이 대신 기록하지 않습니다.

##### Excluded Responsibilities

공통 용어 정의, 정책 본문, 제품 Requirement Disposition과 실행 일지는 각 정본이
소유합니다. 새 결정이 실제로 필요한 경우에만 별도 decisions 문서를 둡니다.

#### Current Contents

##### Paths

현재 실제 설명 문서 컬렉션은 아래와 같습니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [01.descriptions](./01.descriptions/) | 현재 작업환경의 구조와 소유 관계 설명 |

##### Owners

System Architect가 현재 구조 설명을 소유합니다. 유지 절차는
[Workspace Maintenance](../06.maintenance/README.md)가 소유합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Workspace Policies](../README.md)
- [Product Architecture](../../02.architecture/README.md)
- [Workspace Maintenance](../06.maintenance/README.md)

###### Policy and Templates

제품의 소유권 결정은 [제품 아키텍처 허브](../../02.architecture/README.md)에서,
문서 양식은 [문서 양식 허브](../../99.templates/README.md)에서 찾습니다. 이 링크는
정본을 찾기 위한 탐색 경로이며 제품 결정을 runtime 정책으로 승격하지 않습니다.

##### Checks

###### Create and Review

등록된 경로 기반 workspace architecture 양식으로 실제 구조만 작성합니다. 제품
인터페이스나 정책 정의를 복제하지 않고 해당 소유자를 연결합니다.

###### Transition and Exit

구성원이 바뀌면 이 Documents 표와 실제 경로 소비자를 함께 갱신합니다. 현재
구조 설명을 실행 성공이나 승인 근거로 사용하지 않습니다.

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
