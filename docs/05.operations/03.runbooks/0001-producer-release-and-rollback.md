---
title: "Research Producer release and rollback"
version: "0.1.3"
type: "operation/runbook"
status: "draft"
owner: "Ops Manager"
updated: "2026-12-09"
layer: "operations"
artifact_id: "RUN-0001"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Research Producer release and rollback

## 문서 개요

### 목적과 독자

Research Producer release and rollback 문서입니다. 유지관리자와 검토자가 로컬 후보의 사실과 운영 승인 조건을 구분할 수 있도록 합니다.

### 책임과 적용 범위

검토 소유 역할: Ops Manager. 범위: hermes-producer-plugin 로컬 이관 후보. 운영 상태나 권한을 부여하지 않습니다.

## 내용 계약

### 입력과 전제

고정 Rev 16과 기존 증거를 사용합니다. 하단의 관련 문서와 실제 작업 기록을 함께 확인합니다.

### 본문과 규칙

#### Trigger and Scope

##### Trigger

정확한 후보 릴리스, A/B 소유자 인수, 독립 QA, 승인된 시간·복귀 핀이 모두 확인된 경우만 실행합니다.

##### Targets

정확한 Windows Producer 설치 대상과 A의 배포/소스 소비자만입니다. A Attester/공유, B Receiver/Vault, Cron, n8n 및 운영자 Telegram은 이 작업에서 변경하지 않습니다.

#### Preflight

##### Authority

A의 `SPEC-0276-TSK-0053` C가 전환 계약입니다. A `RUN-0053`은 n8n 참조이며 Producer 설치 명령을 소유하지 않습니다.

##### Environment

실행 전 Windows Native 계정·유휴 상태, 읽을 수 있는 이전 릴리스 및 D: 외 검증 백업을 확인합니다. 시스템의 현재 실측값을 이 문서에서 가정하지 않습니다.

#### Procedure

##### Steps

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 정확 ZIP·manifest·19개 해시, 소유자와 복귀 핀 확인 | 승인된 변경 기준 고정 | 중단 |
| 2 | 단일 작성자와 유휴 확인 후 검증 백업 | 원본·권한·복원 증거 마련 | 중단 |
| 3 | 승인된 대상에만 설치하고 파일 대조 | 디스크 상태만 검증 | 조건부 복귀 판정 |
| 4 | 다음 승인된 로드와 자연 실행 관측 | 설치와 실로드 별개 검증 | NO-GO 유지 |
| 5 | A/B와 증거 인수 및 정본 전환 기록 | 정본 한 곳과 승인 기록 | A 유지 |

##### Stop Conditions

권리·릴리스/복귀 SHA·역할·운영 승인·유휴 상태·결과가 하나라도 불명확하거나 다른 쓰기 또는 실패가 있으면 중단합니다.

#### Verification

##### Expected Results

정확한 19개 해시, 다음 승인된 실행의 버전과 ingest 전용 범위, 동일 보고서의 A/B 인수와 복귀 기준을 분리해 확인합니다.

##### Unverified Conditions

공식 0.4.8과 로컬 ZIP은 멤버 바이트만 동일합니다. 비교 기준 공식 ZIP SHA-256 `671a59205baa5ca6ff6ae2e9dd5b0281c1dc18b0207d7f004ad0e97dbad06037`, manifest SHA-256 `1621c16cb1405a22f5c039a48bdf62ed17e6480b111d3de6ff069ed517cb308d`. 복귀 비교용 0.4.7 커밋 `560b612402043b9213e710c86ee666d114603fbd`와 실제 사용 가능한 아티팩트는 별개입니다. 소유자는 `source-lock.json`의 공유 파일 8개에 대한 수정·재배포 허락과 MIT 라이선스, 운영 인수 완료를 확인했습니다. 이 확인은 원본의 저작권 고지 내용이나 실제 설치·로드·RTO·A/B ACK의 관측을 대신하지 않습니다.

#### Escalation

##### Next Owner

실행 책임은 지정 운영 소유자에게 있습니다. 취약점은 GitHub Security Advisories의 비공개 신고 양식으로 접수하며 이메일·공개 Issue를 쓰지 않습니다.

##### Recovery or Forward Repair

현재 관리자의 복귀 승인과 대상·스냅샷 일치를 재확인하고 검증된 이전 버전으로 복원합니다. 다른 사용자의 변경은 덮어쓰지 않고 실제 보고서를 재전송하지 않습니다.

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer local adoption contract](../../03.specs/0043-producer-local-adoption/spec.md) | 복귀·검증 범위를 정의한 변경 계약 |

## 적용과 확인

### 적용 방법

이 초안은 내부 검토용입니다. 실제 파일 반입, 게시, 정본 변경 또는 운영 실행 전에는 독립 확인과 각 소유자의 승인이 필요합니다.

### 확인 기준

정확한 대상과 권리, 가용한 현재 증거를 대조합니다. 미실행 및 부분시험은 전체 통과가 아닙니다.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Producer 로컬 반입 검증 Task](../../03.specs/0043-producer-local-adoption/01.tasks/tsk-0001-qualify-local-import.md) | 제품 경계와 근거를 함께 검토 |

### 외부 근거

- [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)
- [GitHub 비공개 신고 안내](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately)
