---
title: "Central Archive Index"
version: "10.2.0"
type: "archive/catalog"
status: "active"
owner: "Docs Governance"
updated: "2026-12-22"
layer: "archive"
scope: {"subject": "hermes-producer-plugin reference evidence", "layer": "reference"}
---
# Central Archive Index

## 문서 개요

### 목적과 독자

문서: Central Archive Index. 목적과 독자: [Audience](#audience).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin reference evidence. 책임 계층: `reference`.

## 내용 계약

### 입력과 전제

입력과 전제: [Scope](#scope).

### 본문과 규칙

#### Overview

Stage 98은 활성 stage가 더 이상 다루지 않는 문서를 보관합니다. 더 이상 현재가
아닌 Stage 01, 02, 05 문서 중 감사·보안 근거로 필요한 것만 일어난 일에 맞는
디렉터리로 옮기고, 나머지는 트리에서 제거해 Git 이력이 보관합니다. Stage
03 Spec Package와 Stage 90 reference는 Stage 98로 옮기지 않고 트리에서 제거하며
Git 이력이 보관합니다. 각 디렉터리는 그것을 처음 사용하는 변경이 만듭니다.

보관 본문은 당시의 증거이며 현재 실행을 승인하지 않습니다. 현재 규칙은 현재
소유자 문서에서 확인합니다. `docs/98.archive/`는 감사·보안 근거가 필요한
대체(superseded)·철회(retired)·폐기(deprecated) 지속 문서만 보관하며, 보관 문서(`README.md` 제외)는
`deprecated` 수명주기와 `archived_at`, `archive_reason`, 대체 문서가 있는 경우
`superseded_by` 메타데이터를 갖추어야 합니다. 구현 완료 후 승격된
`docs/02.architecture/`와 완료된 `docs/03.specs/`, 일회성 `.workspace/**` 산출물은
아카이브하지 않고 P17에서 폐기하며, P17 완료 시 `docs/98.archive/`는 이
`README.md`만 남은 초기 상태로 전환합니다. 보관 문서는 읽기 전용이며 활성 지속
문서에서 현재 규범으로 참조할 수 없습니다.

| 디렉터리 | 담는 것 |
| --- | --- |
| `01.superseded/` | 더 새로운 현재 권한이 대체한 내용 |
| `02.retired/` | 후속 없이 철회된 규칙이나 범위 |
| `03.resolved/` | 종료된 Incident 묶음과 게시된 Postmortem |
| `04.tombstones/` | 본문 없이 철회된 외부 경로와 그 후속 경로나 사유 |

검증은 Stage 98의 보관 본문, 이동의 바이트 동일성, 카탈로그 항목을 점검하지
않습니다. 현재 문서에서 이 카탈로그 README로 향하는 링크는 일반 링크처럼
검증합니다. 이전 보관 본문으로 향하는 링크는 Git 이력 참조로 취급하며, 검증에서
대상을 해석하거나 분류하지 않습니다.

##### Audience
- 보관 문서를 찾는 관리자와 리뷰어

#### Scope

Archive root는 이 카탈로그와 위 디렉터리만 담습니다. 보관을 위한 redirect,
경로 원장, 호환 사본을 만들지 않습니다.

##### Members

###### Structure
현재 보관된 본문은 없습니다. 이전에 보관한 본문은 Git 이력에서 확인합니다. 디렉터리는
위 표의 disposition을 처음 사용하는 변경이 만들고, 아래 Documents에 나열합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| None | 직접 하위 문서가 없습니다. |

#### Access and Recovery

##### Recovery

###### Usage
보관 본문은 모든 디렉터리에서 비권위적입니다. 현재 문서는 이 색인에 링크하거나,
역사적 맥락과 현재 소유자를 함께 밝혀 보관 본문을 인용할 수 있습니다. 보관
본문의 원래 위치, 이동 시점, 이전 내용은 Git 이력으로 확인하고 복구합니다.

실제 이동·제거 전에는 소유 Task에서 보존 보류, 현재·역사 소비자와 승인 범위를
확인합니다. Git 이력에 의존하는 처분은 정확한 `commit:path`가 보존 대상 전달 브랜치에서 도달 가능함과
임시 위치에 복구한 바이트의 동일성을 먼저 입증합니다. 객체가 없거나 보류·소비자가
해결되지 않았다면 원본을 유지합니다. 절차는
[Governance Audit](../../.agents/skills/governance-audit/SKILL.md)을 따릅니다.
이 확인은 개별 처분 시점에 수행하며 반복적인 보관 본문 검사를 추가하지 않습니다.

계약의 정본은 [Documentation Protocol](../00.workspace/03.process/0002-documentation-protocol.md)과
[Registry](../99.templates/registry.json)입니다.

#### Related Documents

- [Document registry](../99.templates/registry.json)
- [Tombstone template](../99.templates/02.templates/98.archive/tombstone.template.md)

## 적용과 확인

### 적용 방법

적용 방법: [Usage](#usage).

### 확인 기준

내용: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

관련 문서: [Related Documents](#related-documents).

### 외부 근거

내용: [본문과 규칙](#본문과-규칙).
