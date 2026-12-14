---
title: "Workspace Maintenance"
version: "2.0.2"
type: "common/readme"
status: "active"
owner: "Ops Manager"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Workspace Maintenance

## 문서 개요

### 목적과 독자

문서: Workspace Maintenance. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Ops Manager. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

운영자가 워크스페이스 거버넌스 도구의 유지 절차를 찾도록 안내합니다.
Template 유지보수 워크스페이스에서는 템플릿 개발에 적용하며, 파생
워크스페이스에서는 각자 채택한 런타임 연결 설정을 사용합니다. 절차는 로컬
준비·진단·승인된 정리를 설명하고, 공통 운영 규칙은 기존 정책 소유자가 맡습니다.

###### Audience

이 워크스페이스를 운영하는 유지 관리자와 승인된 로컬 유지 작업을 수행하는
에이전트가 읽습니다.

###### Inputs and Outputs

입력은 현재 구현된 명령의 동작, 해당 Task와 승인 범위입니다. 출력은 확인할 수
있는 결과와 실패 담당자를 명시한 절차이며, 별도 완료 장부를 만들지 않습니다.

##### Excluded Responsibilities

제품 운영 가이드는 Stage 05에 둡니다. 공통 메모리·승인 규칙, 네이티브 설정,
제품 인터페이스와 Task 실행 상태는 기존 소유자가 계속 맡습니다.

#### Current Contents

##### Paths

이 디렉터리는 아래에 나열한 현재 소유 문서를 담습니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [workspace-maintenance.md](./0001-workspace-maintenance.md) | Workspace Maintenance |

##### Owners

Ops Manager가 이 절차와 색인을 소유합니다. 유지 명령의 구현은 Platform
Engineer가, 런타임 준비는 Infra DevOps가 소유합니다.

###### Authority Boundary

이 색인은 권한 근거를 안내하며 실행 권한을 부여하지 않습니다. 승인된 작업은
[Approval Boundaries](../04.quality/0001-approval-boundaries.md)와 소유 Task를 따릅니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Workspace Policies](../README.md)
- [Workspace control-plane view](../02.architecture/01.descriptions/0001-workspace-control-plane.md)
- [Product operations](../../05.operations/README.md)

###### Policy and Templates

- [Environment Readiness](../05.environment/0001-environment-readiness.md)
- [Memory and Context](../../../.agents/governance/memory-and-context.md)
- [Registry](../../99.templates/README.md)

##### Checks

###### Create and Review

등록된 workspace-maintenance 양식과 영향을 받는 문서 검사를 사용합니다.
각 운영 단계는 실제 명령 소유자와 대조합니다. 문서 검사만으로 실제 작업이
실행됐다고 판단하지 않습니다.

###### Transition and Exit

현재 구성원이 바뀌면 이 Documents 표를 갱신합니다. 실행·복구·인수 근거는
소유 Task에 남깁니다.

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
