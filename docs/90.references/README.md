---
title: "References Hub"
version: "5.1.2"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin reference evidence", "layer": "reference"}
---
# References Hub

## 문서 개요

### 목적과 독자

문서: References Hub. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin reference evidence. 책임 계층: `reference`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

> Research, Audit, Data 증거를 위한 비권위적(non-authoritative) 참조 계층.

#### Responsibility

##### Purpose

`docs/90.references/`는 워크스페이스 감사, 외부 연구, 구조화된 참조 데이터에 쓰이는 Audit, Research, Data 문서 계열을 소유합니다. 현재 패키지는 Research, Audit, Data 색인을 통해 선택합니다. 그 결과는 소유 프로젝트를 위한 증거로 남을 뿐입니다.

독자는 연구자와 증거 관리자, 근거 기반 증거를 소비하는 엔지니어와 리뷰어, Technical Writer 하에서 증거 패키지를 작성하는 에이전트입니다.

###### Inputs and Outputs

입력은 질문, 출처 식별, 수집 방법을 갖춘 검토된 증거 패키지입니다. 각 프로젝트는 자신의 범위가 요구하는 패키지를 만듭니다.

범위에는 검토된 증거 패키지, 그 출처, 출처 정보(provenance), 한계, 신선도 기준이 포함됩니다.

##### Excluded Responsibilities

Stage 00은 정책을, Stage 01은 요구사항을, Stage 02는 Architecture Description과 decision을, Stage 03은 변경 계약과 실행 증거를, Stage 05는 운영 절차를 소유합니다. Stage 90 문서는 결정을 승인하거나, 작업을 실행하거나, 활성 권한을 override하지 않습니다. Stage 90은 구현을 인가하거나(cannot authorize implementation) 소유 권한을 대체할 수 없습니다.

범위 밖에는 원시 생성 색인, 활성 런타임 정책, 자신의 Spec Package 바깥에 있는 구현 계획, 사용자 또는 테넌트 설정, 시크릿, 라이브 훅 실행, 호스팅 CI 시행, 배포 상태가 포함됩니다.

#### Current Contents

##### Paths

현재 하위 패키지와 색인 파일은 아래 Documents 표가 나열하며, 표의 행은 색인 생성 명령으로 갱신합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [01.research](./01.research/) | Research Index |
| [02.audits](./02.audits/) | Audits Index |
| [03.data](./03.data/) | Data Index |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |

###### Layout

```text
90.references/
├── 01.research/
│   └── README.md
├── 02.audits/
│   └── README.md
├── 03.data/
│   └── README.md
└── README.md
```

##### Owners

색인 유지는 Docs Governance가 담당합니다.

###### Classification

Audit는 기준과 관찰된 증거를 소유하고, Research는 질문과 근거 기반 주장을 소유하며, Data는 스키마와 출처를 소유합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

이 계층은 Workspace router에서 들어오고 Research 색인으로 내려갑니다.

- [Workspace router](../../AGENTS.md)
- [Research](01.research/README.md)

###### Policy and Templates

아래 항목은 이 계층이 따르는 현행 규범과 Registry 위치이며, 이 목록 자체는 권한을 부여하지 않습니다.

- [Agent Governance](../../.agents/README.md)
- [Documentation Protocol](../00.workspace/03.process/0002-documentation-protocol.md)
- [Git Workflow](../00.workspace/03.process/0003-git-workflow.md)
- [Stage 99 Registry](../99.templates/registry.json)

##### Checks

###### Create and Review

Research 갱신은 출처 식별, 조회 일자, 증거 등급, 한계, 요구사항, 패키지 인벤토리, 교차 링크를 하나의 트랜잭션으로 갱신합니다.

양식은 Registry의 reference profile(`reference:audit-pack`, `reference:audit`, `reference:research-pack`, `reference:research`, `reference:data-pack`, `reference:data`)에서 고릅니다. 작성 후 `python3 scripts/validation/documents.py contracts --mode paths --path <file>`로 파일을 검증하고, `python3 scripts/validation/readiness.py doc-readiness`를 실행합니다. Documents 표는 `bash scripts/docs/update-doc-readme-index.sh 90.references/<family>`로 갱신하며 손으로 고치지 않습니다.

###### Transition and Exit

패키지 상태는 draft, in-review, published, superseded 순서로 옮겨 가며, 각 상태의 의미는 Registry lifecycle이 정합니다.

정책 또는 구현 변경은 소유 Stage의 Spec으로 넘깁니다. P17 완료 후
`docs/90.references/`에는 `README.md`, `01.research/README.md`,
`02.audits/README.md`, `03.data/README.md`와 폴더 라우터만 남기며, 지속 운영에
필요한 최신 내용은 P17 이전에 `docs/00.workspace/` 또는 `docs/05.operations/`로
이관합니다.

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
