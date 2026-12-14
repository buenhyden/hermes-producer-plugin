---
title: "Preview Outputs"
version: "1.0.3"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Preview Outputs

## 문서 개요

### 목적과 독자

문서: Preview Outputs. 내용: [본문과 규칙](#본문과-규칙).

### 책임과 적용 범위

소유자: Governance Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Surface Responsibility

##### Purpose and Readers

릴리스 템플릿 미리보기(`release-template/`)와 문서 사이트 미리보기(`docs-site/`)를 보관합니다. 이 README만 추적됩니다.

##### Inputs and Outputs

생산자: `scripts/setup/prepare-release-template.sh`(`ws release-prep`), `.github/workflows/ci-global.yml`, `scripts/docs/build-docs.sh`(`ws docs build`). 미리보기는 검토용이며 배포 산출물이나 릴리스 승인이 아닙니다.

#### Contents

##### Current Items

이 checkout의 `.workspace/repo-support/previews/` 아래 생성 디렉터리로 존재합니다. 생성 디렉터리는 명령이 다시 만들므로 README를 두지 않습니다.

###### Documents

| Path | Purpose |
| --- | --- |
| `release-template/` | `ws release-prep`이 만든 깨끗한 릴리스 템플릿 미리보기 |
| `docs-site/` | `ws docs build`가 만든 문서 사이트 미리보기 |

##### Classification

하위 구분은 위 Documents 표의 `release-template/`과 `docs-site/` 미리보기입니다. 생성 디렉터리는 명령이 다시 만들므로 README를 두지 않습니다.

#### Workflow

##### Create and Review

미리보기를 검토하기 전에 생성 명령을 현재 HEAD에서 다시 실행합니다.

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
