---
title: "Analysis Outputs"
version: "1.0.3"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Analysis Outputs

## 문서 개요

### 목적과 독자

문서: Analysis Outputs. 내용: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

작업 중 수행한 임시 분석 결과를 보관합니다. 이 README만 추적됩니다.

##### Inputs and Outputs

생산자: 등록된 리프에 쓰는 ad hoc 분석 명령. 분석 결과는 조사 입력이며 소스 검사를 대체하거나 결정 근거로 그대로 승격되지 않습니다.

#### Contents

##### Current Items

이 checkout의 `.workspace/repo-support/analysis/` 아래 파일이나 입력 묶음의 하위 디렉터리로 존재합니다. 묶음은 같은 등록 리프 안에 있으며 새로운 지원 리프나 정본을 만들지 않습니다.

###### Documents

| Path | Purpose |
| --- | --- |
| (고정 멤버 없음) | 분석 파일과 보존된 입력 묶음의 이름·판본·담당자는 소유 Task에서 확인합니다 |

##### Classification

이 리프에는 고정 멤버가 없으며, 분석 파일과 입력 묶음은 같은 등록 리프 안에 둡니다. 묶음은 새 지원 리프나 정본을 만들지 않습니다.

#### Workflow

##### Create and Review

분석을 다시 사용할 때 입력 판본(SHA)과 명령을 확인하고, 바뀌었으면 다시 실행합니다.

소유 Task의 검토·인계와 필요한 정제 증거의 승격이 끝날 때까지 해당 입력과 결과를 보존합니다. 이후 재사용 필요와 보존 조건을 소유자가 판단하며, 사용자 제공 원본의 삭제·덮어쓰기는 해당 자료에 대한 별도 실행 권한 없이 수행하지 않습니다. 기간 경과나 Task 완료만으로 자동 삭제하지 않습니다.

##### Change and Retirement

자격 증명, 개인 키, 인증 저장소, 셸 이력, 편집되지 않은 로그, 승인되지 않은 개인 데이터는 여기에 두지 않습니다. 이 README 외의 내용은 Git이 무시하므로 다른 checkout이나 worktree로 전달되지 않습니다. Task 증거로 남겨야 하는 결과는 편집(redaction)한 뒤 소유 Spec Task의 증거 위치로 옮기고, 원본 판본과 편집 방법을 함께 기록합니다. 이 위치의 파일만 인용해 증거가 지속된다고 주장하지 않습니다.

#### Related Documents

##### Upstream and Downstream

상위 트리는 Transient Support Tree이며, 산출물을 만드는 명령의 안내는 아래 Policy and Templates의 Scripts and Utilities가 맡습니다.

##### Policy and Templates

- [Transient Support Tree](../../README.md)
- [Documentation Protocol](../../../docs/00.workspace/03.process/0002-documentation-protocol.md)
- [Data Handling](../../../docs/00.workspace/04.quality/0002-data-handling.md)
- [Scripts and Utilities](../../../scripts/README.md)

## 적용과 확인

### 적용 방법

적용 방법: [Workflow](#workflow).

### 확인 기준

내용: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

관련 문서: [Related Documents](#related-documents).

### 외부 근거

내용: [본문과 규칙](#본문과-규칙).
