---
title: "Documentation Hub Index"
version: "3.0.2"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2026-12-14"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Documentation Hub Index

## 문서 개요

### 목적과 독자

문서: Documentation Hub Index. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

`docs/`는 이 workspace의 정책, SDLC evidence, 비권위 참고 자료, archive catalog,
문서 양식을 연결하는 canonical documentation hub입니다. 각 stage README는 해당 폴더의
목적과 direct member를 안내하고, 세부 규칙은 Stage 00 또는 Stage 99 catalog가
소유합니다.

###### Audience
- 요구사항부터 운영까지 문서 chain을 만드는 product·engineering·operations 담당자
- document contract와 cross-link를 유지하는 documentation maintainer
- 현재 stage와 필요한 upstream evidence를 판단하는 AI agents

###### Inputs and Outputs

이 hub는 stage topology와 package navigation을 제공합니다. 사람과 agent가
공유하는 workspace 정책·현재 구조·유지는 `00.workspace`, 공통 agent 실행
규약은 저장소 루트의 `.agents/`, 제품 요구·구조·실행·운영은 `01`, `02`, `03`, `05`, 참고 자료는 `90`,
비현재 증거와 disposition catalog는 `98.archive`,
reusable form과 registry catalog는 `99.templates`에 둡니다.

##### Excluded Responsibilities

세부 규칙의 정본은 Stage 00 또는 Stage 99 catalog입니다.

#### Current Contents

##### Paths

아래 Documents 표는 이 hub 아래의 직접 stage 디렉터리를 나열합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [00.workspace](./00.workspace/) | Workspace Governance |
| [01.requirements](./01.requirements/) | Requirements Hub |
| [02.architecture](./02.architecture/) | Architecture Hub |
| [03.specs](./03.specs/) | Spec Packages |
| [05.operations](./05.operations/) | Operations Hub |
| [90.references](./90.references/) | References Hub |
| [98.archive](./98.archive/) | Central Archive Index |
| [99.templates](./99.templates/) | Template Catalog |

###### Classification

stage 디렉터리의 하위 구분은 아래 Roles 트리가 보여 줍니다.

###### Roles

```text
docs/
├── 00.workspace/         # shared workspace policy, current binding views and maintenance
├── 01.requirements/      # product requirements
├── 02.architecture/      # Architecture Descriptions and decisions
├── 03.specs/             # Spec Packages with Plans, Tasks, and optional native contracts
├── 05.operations/        # guides, incident packages, policies, runbooks
├── 90.references/        # research, audits, and data evidence
├── 98.archive/           # non-current evidence and disposition catalog
└── 99.templates/         # registry, catalog, reusable forms
```

##### Owners

각 문서의 세부 승인 상태와 책임자는 해당 문서 frontmatter가 나타냅니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

상위 연결은 저장소 개요이고, 실행 가능한 검사 명령은 Workspace commands가 안내합니다.

- [Repository overview](../README.md)
- [Workspace commands](../scripts/README.md)

###### Policy and Templates

현행 규범은 Common Agent Governance와 Documentation Protocol이, 공통 양식의 목록과 해석은 Template Catalog가 소유합니다.

- [Common Agent Governance](../.agents/README.md)
- [Documentation Protocol](00.workspace/03.process/0002-documentation-protocol.md)
- [Template Catalog](./99.templates/README.md)

##### Checks

###### Create and Review

작업자는 현재 stage README와 upstream 문서를 먼저 확인하고, 새 문서는
[Document Contract Registry](./99.templates/registry.json)가 지정한
profile과 template으로 생성합니다. `01.requirements → 02.architecture → 03.specs →
05.operations` 순서를 따르며, reference나 archive는 active authority를
대체하지 않습니다.

README index 갱신 범위와 문서 언어는
[Documentation Protocol](00.workspace/03.process/0002-documentation-protocol.md)이 정합니다.
변경 뒤에는 `bash scripts/ws.sh validate`로 metadata, section, cross-link,
lifecycle 검사를 확인합니다.

###### Transition and Exit

완료된 Spec Package는 별도 제거 승인 전까지 Stage 03에 두며, 제거 후에는 Git
이력이 보관합니다. [Archive catalog](./98.archive/README.md)는 disposition
디렉터리를 안내하고, 보존 방식은 Registry의 `retention_mode`가 소유합니다.
이전 원문은 새 문서 양식에 맞추어 다시 쓰지 않습니다.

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
