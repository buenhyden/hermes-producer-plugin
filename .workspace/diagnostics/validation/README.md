---
title: "Validation Diagnostics"
version: "1.0.3"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Validation Diagnostics

## 문서 개요

### 목적과 독자

문서: Validation Diagnostics. 내용: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

로컬 검증 프로파일의 출력과 일시적 보정 루프(correction-loop) 상태를 보관합니다. 이 README만 추적됩니다.

##### Inputs and Outputs

생산자: `scripts/ws.sh validate`의 검증 프로파일, `scripts/harness/correction-loop.py`. 소비자: 같은 checkout에서 결과를 읽는 작업자와 보정 루프의 재개. 보정 루프 상태는 재개용 힌트일 뿐 Task 상태의 두 번째 작성자가 아닙니다.

#### Contents

##### Current Items

이 checkout의 `.workspace/diagnostics/validation/` 아래 파일로만 존재합니다. 하위 디렉터리를 두지 않습니다.

###### Documents

| Path | Purpose |
| --- | --- |
| (없음) | 이 위치는 하위 디렉터리를 두지 않고 산출물 파일만 보관합니다 |

##### Classification

이 리프에는 하위 디렉터리가 없으므로 하위 구분을 두지 않습니다. 보정 루프 상태는 재개용 힌트이며 Task 상태의 두 번째 작성자가 아닙니다.

#### Workflow

##### Create and Review

보정 루프를 재개하기 전에 소유 Task와 현재 HEAD를 확인합니다. 실패 증거는 잘라내지 않고 원래 출력 그대로 둡니다.

##### Change and Retirement

자격 증명, 개인 키, 인증 저장소, 셸 이력, 편집되지 않은 로그, 승인되지 않은 개인 데이터는 여기에 두지 않습니다. 이 README 외의 내용은 Git이 무시하므로 다른 checkout이나 worktree로 전달되지 않습니다. Task 증거로 남겨야 하는 결과는 편집(redaction)한 뒤 소유 Spec Task의 증거 위치로 옮기고, 원본 판본과 편집 방법을 함께 기록합니다. 이 위치의 파일만 인용해 증거가 지속된다고 주장하지 않습니다.

#### Related Documents

##### Upstream and Downstream

상위 트리는 Transient Support Tree이며, 생산자와 소비자는 위 Inputs and Outputs가 정합니다.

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
