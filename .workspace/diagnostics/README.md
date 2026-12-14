---
title: "Diagnostics Support Branch"
version: "1.0.3"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Diagnostics Support Branch

## 문서 개요

### 목적과 독자

문서: Diagnostics Support Branch. 내용: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

이 브랜치는 검증·CI·훅 실행이 남기는 일시적 진단 출력을 담습니다. 이 README만 추적되고, 하위 산출물은 모두 무시되며 권위나 실행 증거가 아닙니다.

##### Inputs and Outputs

포함: 실패 진단, 훅 실행 출력, 로컬 검증 출력과 보정 루프 상태. 제외: 승인, 블로커, 진행 상황, 수용 판정. 이는 소유 Spec Task가 기록합니다. 등록되지 않은 리프 경로는 `python3 scripts/validation/workspace.py paths`가 거부합니다.

#### Contents

##### Current Items

물리 위치는 이 checkout의 `.workspace/diagnostics/`입니다. 각 worktree는 자신의 사본을 가지며 서로 공유하지 않습니다.

###### Documents

| Path | Purpose |
| --- | --- |
| `ci/` | CI 실패 후 수집한 진단 정보 |
| `hooks/` | 프로바이더 훅 런타임 출력 (README 없음, 상위 색인이 설명) |
| `validation/` | 로컬 검증 출력과 보정 루프 상태 |

##### Classification

하위 구분은 위 Documents 표의 `ci/`, `hooks/`, `validation/` 리프입니다. 이 브랜치의 산출물은 정본이 아니며, README가 없는 `hooks/`는 이 README가 설명합니다.

#### Workflow

##### Create and Review

출력을 읽기 전에 생성한 checkout HEAD와 명령을 확인합니다. HEAD가 바뀌었으면 출력은 오래된 관찰이므로 다시 생성합니다.

##### Change and Retirement

자격 증명, 개인 키, 인증 저장소, 셸 이력, 편집되지 않은 로그, 승인되지 않은 개인 데이터는 여기에 두지 않습니다. 이 README 외의 내용은 Git이 무시하므로 다른 checkout이나 worktree로 전달되지 않습니다. Task 증거로 남겨야 하는 결과는 편집(redaction)한 뒤 소유 Spec Task의 증거 위치로 옮기고, 원본 판본과 편집 방법을 함께 기록합니다. 이 위치의 파일만 인용해 증거가 지속된다고 주장하지 않습니다.

#### Related Documents

##### Upstream and Downstream

상위 트리는 Transient Support Tree이며, 산출물을 만드는 명령의 안내는 아래 Policy and Templates의 Scripts and Utilities가 맡습니다.

##### Policy and Templates

- [Transient Support Tree](../README.md)
- [Documentation Protocol](../../docs/00.workspace/03.process/0002-documentation-protocol.md)
- [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md)
- [Scripts and Utilities](../../scripts/README.md)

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
