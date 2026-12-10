---
title: "Operations Incidents Index"
version: "4.0.1"
type: "common/readme"
status: "active"
owner: "SRE Ops"
updated: "2026-12-09"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---
# Operations Incidents Index

## 문서 개요

### 목적과 독자

문서: Operations Incidents Index. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: SRE Ops. 대상: hermes-producer-plugin. 책임 계층: `product`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

Incident 기록은 영향, 시간 순서, 대응, 복구, 학습, 시정 조치를 보존합니다.

- incident commander와 대응자
- 서비스, 보안, 신뢰성 소유자
- 시정 후속 조치를 책임지는 리뷰어

###### Inputs and Outputs

이 package는 incident 증거와 그 사후 분석을 소유합니다.

##### Excluded Responsibilities

###### Classification

반복 가능한 대응 절차는 Runbooks에 속하고, 지속적인 의무는 Policies에 속하며, 시정 구현은 active Spec Package에 속합니다.

#### Current Contents

##### Paths

현재 등록된 연도 폴더는 아래 Documents 표가 나열합니다. 아래 Documents table은 개별 기록이 아니라 연도 폴더를 색인합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| None | 직접 하위 문서가 없습니다. |

###### Year Folders

직접 하위 항목은 연도 폴더 `YYYY/`이며, 그 해의 첫 incident가 생길 때 등록됩니다. 각 incident는 그 아래 `inc-####-slug/` 폴더를 소유합니다. 연도 segment는 이 저장소가 허용하는 유일한 날짜 기반 경로입니다. `topology_controls.date_path_exceptions`는 이 package와 그 archive 위치 `docs/98.archive/03.resolved/05.operations/04.incidents` 아래에서만 이를 허용하며, 그 외 모든 문서는 날짜가 없는 안정적인 경로를 유지합니다.

##### Owners

SRE Ops가 이 index와 incident·postmortem 기록을 소유하고, 시정 구현은 해당 Spec Package의 소유자가 맡습니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Operations](../README.md)
- [Spec Packages](../../03.specs/README.md)

###### Policy and Templates

경로와 역할은 [Stage 05 AGENTS](../AGENTS.md)가 정합니다.

##### Checks

###### Create and Review

incident가 감지되면 `incident.md`가 그 폴더를 엽니다. Incident는 `artifact_id`로 `inc-YYYY-####`를 사용하고 Postmortem은 `inc-YYYY-####-PM`을 사용하며, 각각의 `component` 값은 `incident`와 `postmortem`입니다. Incident는 미확인 원인을 단정하거나 비난하지 않고, Stage 99 incident 양식에 따라 사건 식별(Impact의 Observed Scope)과 현재 상태(Resolution의 Verified State), 영향과 severity(Impact), 시간이 기록된 사실과 결정(Response의 Timeline), 역할(Resolution의 Remaining Work)과 완화 조치(Response의 Actions)·복구 확인(Resolution의 Verified State), 증거 출처(Resolution의 Verified State)와 남은 시정 조치의 담당자(Resolution의 Remaining Work)를 기록합니다.

안정화 이후 사건의 위험, 복구의 중요도, 반복 가능성, 실제 사후 분석 소비자를 평가하여 postmortem 작성 여부와 그 근거·담당자를 incident `Resolution`의 `Remaining Work`에 기록합니다. 판단 기준은 Template Operations SLO Policy가 소유합니다. 작성하기로 한 경우 `postmortem.md`를 같은 폴더에 둡니다. postmortem은 자신의 incident 없이는 존재하지 않으며, 영향, timeline, 원인, 탐지와 대응, 학습, 시정 조치에 blameless한 언어를 사용합니다. 모든 시정 조치는 소유자, 검토·재개 조건, tracking ID, 검증 방법을 명시하고 active owner에 연결합니다. 명시적으로 선택한 날짜가 있다면 실제 일정으로 기록하되 작업 허가의 전제 조건으로 취급하지 않습니다.

###### Transition and Exit

resolved된 Incident 묶음은 postmortem 작성 결정과 필요한 경우 게시되었거나 대체된(superseded) Postmortem, 현재 시정 작업 소유자를 확인한 뒤 `docs/98.archive/03.resolved/05.operations/04.incidents/YYYY/inc-####-slug/`로 이동합니다. 이동 전에 같은 사건이 실제로 재발하면 `resolved`에서 `investigating`으로 다시 열고, 기존 종결 필드는 바꾸지 않으며 재발 이유·범위를 Response의 Timeline에 기록합니다. 이동 후의 재발은 새 Incident입니다.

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
