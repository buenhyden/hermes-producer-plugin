---
title: "Architecture Hub"
version: "4.1.0"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2026-12-22"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Architecture Hub

## 문서 개요

### 목적과 독자

문서: Architecture Hub. 목적과 독자: [Purpose](#purpose).

### 책임과 적용 범위

소유자: System Architect. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

#### Responsibility

##### Purpose

Stage 02는 배포되는 hermes-producer-plugin의 제공 기능·공개 인터페이스·구조와 지속적인 제품 결정을 소유합니다. 구조적 경계와 그 결과를 평가하는 아키텍트, Spec 작성자, runtime maintainer, 리뷰어와 agent가 대상입니다.

###### Inputs and Outputs

현재 승인된 [Requirements](../01.requirements/README.md)를 근거로 삼습니다. 구조적이거나 지속적인 선택일 때 Stage 02를 변경하며, [Spec Package](../03.specs/README.md)를 통해 경계가 정해진 작업을 실행합니다.

##### Excluded Responsibilities

현재 dev의 설치·운영 binding은 [Workspace Architecture](../00.workspace/02.architecture/README.md)가, 유지 절차는 [Workspace Maintenance](../00.workspace/06.maintenance/README.md)가 소유합니다. 같은 하네스가 제품과 작업 도구로 사용돼도 각 설명은 자기 대상을 유지합니다.

superseded된 ADR 본문은 active decision log에 남지 않으며, 그 이동은 Usage의 Checks에 있는 Transition and Exit가 기록합니다.

#### Current Contents

##### Paths

현재 하위 컬렉션은 아래 Documents 표가 나열합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [01.descriptions](./01.descriptions/) | Producer ingest 경계 검토 초안 |
| [02.decisions](./02.decisions/) | A 공유 코드 핀 고정 제안 |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |

##### Owners

`02.decisions/`와 `01.descriptions/`의 소유 역할은 [System Architect](../../.agents/roles/system-architect.md)입니다.

###### Classification

`01.descriptions/`는 현재 view와 requirement disposition을 소유하고, `02.decisions/`는 지속적인 선택을 소유합니다. `AGENTS.md`는 이 폴더에서 작업하는 agent에게 소유 role, 절차, 양식과 검증을 안내합니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Requirements](../01.requirements/README.md)
- [Spec Packages](../03.specs/README.md)
- [Operations](../05.operations/README.md)
- [Workspace Architecture](../00.workspace/02.architecture/README.md)
- [Archive catalog](../98.archive/README.md)

###### Policy and Templates

개별 구조 설명과 결정은 위 Documents 표의 해당 컬렉션에서 찾습니다. 작성 절차와 양식은 다음 정본을 따릅니다.

공용 메모리 같은 현재 결정과 대체된 결정의 관계는 위 Documents 표의 결정 컬렉션에서 찾고, Architecture Description의 Requirement Disposition이 현재 요구사항별 owner를 연결합니다.

- [문서 작성 절차](../00.workspace/03.process/0002-documentation-protocol.md)
- [문서 양식 안내](../99.templates/README.md)

##### Checks

###### Create and Review

`AD-####` 또는 `ADR-####`와 짝을 이루는 `####-slug.md`를 사용하고, 양식은 [Stage 99 Registry](../99.templates/registry.json)의 `sdlc:architecture-description`과 `sdlc:architecture-decision` profile로 결정합니다. 하나의 architectural concern에는 하나의 current decision만 유지합니다. 작성 후 `python3 scripts/validation/documents.py contracts --mode paths --path <file>`로 문서 계약을, `python3 scripts/validation/documents.py lifecycle`로 생애주기를 확인하고, 전체 검증은 `bash scripts/ws.sh validate`로 실행합니다.

Architecture Description에서 소유 Requirement를 인용할 때는 현재 문서가 있는 디렉터리를 기준으로 내부 링크를 작성합니다. 예를 들어 `01.descriptions/`에서 Stage 01 문서를 인용하면 경로는 `../../01.requirements/`로 시작합니다. `/`로 시작하는 경로는 두 검사 모두 저장소 루트를 기준으로 해석합니다. `documents.py cross-links`는 대상 파일과 앵커를, `documents.py lifecycle`은 해당 문서가 어느 Requirement에 속하는지를 검사합니다. 두 검사 모두 실행합니다.

###### Transition and Exit

superseded된 ADR 본문은 `superseded_by`로 후속 decision을 가리키고 active decision log에 남지 않습니다. 감사·보안 근거로 필요한 본문만 [Stage 98](../98.archive/README.md)의 `01.superseded/` 디렉터리로 옮기고, 나머지는 Git 이력이 보관합니다.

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
