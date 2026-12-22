---
title: "Operations Hub"
version: "4.0.3"
type: "common/readme"
status: "active"
owner: "Ops Manager"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---
# Operations Hub

## 문서 개요

### 목적과 독자

문서: Operations Hub. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: Ops Manager. 대상: hermes-producer-plugin. 책임 계층: `product`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

Stage 05는 템플릿 워크스페이스 또는 파생 프로젝트의 실제 운영 조건에 적용하는 가이드, 정책, 절차와 사건 기록의 현재 위치입니다. 기본 템플릿에는 배포된 애플리케이션이 없으므로 이곳의 실행 절차는 저장소·CI·러너·릴리스 템플릿 운영에 한정됩니다. 독자는 운영자와 서비스 소유자, 목표 지향 guidance를 따르는 사용자, incident 대응자, 보안 소유자와 배포 maintainer입니다.

###### Inputs and Outputs

트리거된 운영 사실이나 소유 Spec Package의 운영 변경이 이 단계의 입력입니다. 각 문서의 경로·형식·상태·필수 섹션은 [Stage 99 Registry](../99.templates/registry.json)의 `operation:*` 프로필이 정합니다. 정책 의미와 실행 승인 경계는 해당 소유 문서가 정합니다.

##### Excluded Responsibilities

각 문서 계열이 소유하지 않는 내용은 Owners의 Classification 표 `Does not own` 열이 기록합니다.

#### Current Contents

##### Paths

현재 하위 디렉터리와 안내 문서는 아래 Documents 표가 나열합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [03.runbooks](./03.runbooks/) | Producer 릴리스 및 복귀 절차 검토 초안 |
| [04.incidents](./04.incidents/) | Operations Incidents Index |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |

##### Owners

Guide·Runbook과 이 README는 Ops Manager가, Policy와 Incident는 SRE Ops가 작성합니다. 각 문서의 `owner`는 그 내용에 책임지는 역할을 적으며, 자체 호스팅 러너처럼 실행을 Infra DevOps가 맡는 문서에서는 작성 역할과 다를 수 있습니다.

###### Classification

| Family | Owns | Does not own |
| --- | --- | --- |
| Guide (`01.guides/`) | 독자와 주 독자 의도(tutorial 또는 how-to), 사전 요구사항, 개념, 기대 결과가 있는 수행 경로, 한계와 문제 해결 | binding policy 또는 canonical emergency command sequence |
| Policy (`02.policies/`) | 의무와 금지사항, 결정·승인 주체, 예외, 시행 검사 | 순서가 정해진 실행 명령이나 Stage 00 agent governance |
| Runbook (`03.runbooks/`) | 트리거, 대상과 접근 권한, 명령과 기대 결과, 검증, 중단 조건, 복구와 escalation | 제품 근거나 상시 policy 산문 |
| Incident (`04.incidents/`) | 사건 진행 중의 확인된 사실, 영향, 시각 기록, 대응 역할과 완화, 해소 증거, 후속 조치 | 미확인 근본 원인이나 사후 판단 |
| Postmortem (`04.incidents/` 사건 폴더) | 안정화 이후의 blameless 원인 분석, 증거 한계, 추적되는 시정 조치, 학습 | 실시간 incident command나 미소유 checklist 항목 |

#### Usage

##### Entry Points

###### Upstream and Downstream

운영상의 학습은 영향을 받은 가장 이른 active Requirement, Architecture Description 또는 ADR, 혹은 [Spec Package](../03.specs/README.md)로 되돌아가며, 변경과 증거는 그 Spec Package가 소유합니다. Requirements, 현재 architecture, change-local 작업은 각자의 stage에 남습니다.

- [Requirements](../01.requirements/README.md)
- [Architecture](../02.architecture/README.md)
- [Spec Packages](../03.specs/README.md)

###### Policy and Templates

아래 항목은 운영 문서의 현행 규범, 양식과 승인 경계입니다.

- [Agent governance](../../.agents/README.md)
- [Stage 99 Registry](../99.templates/registry.json)
- [Git Workflow](../00.workspace/03.process/0003-git-workflow.md)
- [Approval Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md)

##### Checks

###### Create and Review

새 작업에서는 먼저 트리거와 현재 승인 범위, 영향받은 입력, 담당자를 확인합니다. 학습과 초기 설정은 Guide, 사건 대응과 release·rollback은 해당 Runbook, 상시 의무는 Policy에서 읽습니다. 절차 실행의 기대 결과·실패 상태·다음 담당자를 소유 Task 또는 Incident 기록에 남깁니다. 문서 자체가 원격 변경, 게시, 시크릿 접근을 승인하지 않습니다.

문서를 수정할 때는 해당 프로필의 등록 양식을 따르고 그 문서에 `python3 scripts/validation/documents.py contracts --mode paths --path <document-path>`를 적용합니다. 실제 변경 영향과 단계별 검사는 [Git Workflow](../00.workspace/03.process/0003-git-workflow.md)가 정합니다. 로컬 검사, hosted 실행, 서버 설정, 사람의 승인은 각각 별도 증거입니다.

Documents 표는 index generator(`scripts/docs/update-doc-readme-index.sh`)가 이 디렉터리의 직접 구성원으로 작성하며, 직접 구성원이 없으면 빈 상태를 나타내는 한 행만 남습니다. 각 Guide, Policy, Runbook은 각자의 status와 날짜를 가지며, 사건 기록은 [incidents](04.incidents/README.md)의 연도별 색인이 나열합니다.

###### Transition and Exit

release template과 bootstrap 초기화는 하위 폴더의 프로젝트 문서를 비우고 이 README, incidents README, 폴더 라우터 `AGENTS.md`와 Claude import `CLAUDE.md`를 남깁니다.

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
