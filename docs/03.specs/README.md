---
title: "Spec Packages"
version: "8.0.44"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-23"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Spec Packages

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

Stage 03은 현재 governed된 구현 단위인 Spec Package를 담습니다. 각 package는
관찰 가능한 contract, 구현 계획, 실행 가능한 Task, 집중된 검증 증거, 그리고
선택적인 native interface contract를 함께 유지합니다.

###### Audience
소유자, 아키텍트, 구현자, 리뷰어, 운영자가 이 stage를 사용해 하나의 경계가 정해진
변경을 승인하고 검증합니다.

###### Inputs and Outputs

Stage 03은 현재 Spec Package를 담습니다. 각 package는 `spec.md`, `plan.md`, `01.tasks/`와 선택적 native contract를 포함합니다. Plan은 직접 Spec을, Task는 직접 Plan을 `parent_ids`로 명명합니다. 현재 상태와 완료 증거는 [SDLC](../00.workspace/03.process/0006-sdlc.md)가 정의합니다.

##### Excluded Responsibilities

현재 상태와 완료 증거의 정의는 이 README가 아니라 [SDLC](../00.workspace/03.process/0006-sdlc.md)가 소유합니다.

#### Current Contents

##### Paths

이 단계는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents

| Path | Purpose |
| --- | --- |
| [0043-producer-local-adoption](./0043-producer-local-adoption/) | Producer 반입 Spec 패키지 초안 |
| [0044-architecture-archive-contract](./0044-architecture-archive-contract/) | A02B 아키텍처·템플릿·아카이브 계약 구현 패키지 |
| [0045-a01-reconcile](./0045-a01-reconcile/) | A01 파생 워크스페이스 거버넌스 정합화 기준선 Spec 패키지 |
| [0046-a02-documents](./0046-a02-documents/) | A02 문서 책임·Antigravity native 경계 정합화 Spec 패키지 |
| [0047-a02a-ssot-contract](./0047-a02a-ssot-contract/) | A02A 공통 core 1.1.1 및 소유권 계약 1.0.1 채택 Spec 패키지 |
| [0048-t02-portable-runtime](./0048-t02-portable-runtime/) | T02 운영체제 중립 런타임 및 3OS 스케줄러 어댑터 Spec 패키지 |
| [0049-a03-native](./0049-a03-native/) | A03 Antigravity 공급자 매트릭스 및 Task 질문 예산(2.0.0) Spec 패키지 |
| [0050-a04-memory-sessions](./0050-a04-memory-sessions/) | A04 공유 메모리 상태 펜싱·목적 검사·TTL·Antigravity 이벤트 Spec 패키지 |
| [0051-a04a-memory-layout](./0051-a04a-memory-layout/) | A04A 공유 메모리 3DB 배치 계약(2.0.0) 및 충돌 방지 Spec 패키지 |
| [0052-a05-parallel-roles](./0052-a05-parallel-roles/) | A05 네이티브 병렬 WBS·쓰기 lease·세대 경계 Spec 패키지 |
| [0053-a06-hooks](./0053-a06-hooks/) | A06 Antigravity hook 어댑터 및 3개 공급자 후크 역량 등록부 Spec 패키지 |
| [0054-a07-skills](./0054-a07-skills/) | A07 3개 공급자 스킬 발견 계약·외부 키 차단·트리거 경계 Spec 패키지 |
| [0055-a08-quality-git](./0055-a08-quality-git/) | A08 선택 품질 게이트·초기 루트·항상 종료 집계 Spec 패키지 |
| [0056-a09-runners-bots](./0056-a09-runners-bots/) | A09 실행기 격리·의존성 대기 기간·봇 신뢰 경계 Spec 패키지 |
| [0057-a10-forecast-observability](./0057-a10-forecast-observability/) | A10 3개 공급자 분위수 예측·안전 운영 로그 Spec 패키지 |
| [0058-a12-prepare-cutover](./0058-a12-prepare-cutover/) | A12 파생 워크스페이스 전환 준비·리허설 경계 Spec 패키지 |
| [0059-a13-accept](./0059-a13-accept/) | A13 파생 워크스페이스 거버넌스 통합 인수 및 P17 준비 판정 Spec 패키지 |
| [0060-migrate-dot-workspace](./0060-migrate-dot-workspace/) | Q12 `_workspace`→`.workspace/**` 전면 전환 Spec 패키지 |
| [0061-refresh-stage00-docs](./0061-refresh-stage00-docs/) | Stage 00(`docs/00.workspace`) 문서 최신화·충돌 해소·유지보수 템플릿 완결 Spec 패키지 |
| [0062-refresh-readmes](./0062-refresh-readmes/) | 루트 `README.md` 및 전체 폴더 `README.md` 파생 정체성·3개 공급자 정합화 Spec 패키지 |
| [0063-stage00-a02b-prefix-migration](./0063-stage00-a02b-prefix-migration/) | Stage 00(`docs/00.workspace`) 19개 실문서 A02B `artifact_id` 접두사·번호 파일명 일괄 전환 Spec 패키지 |
| [0064-qa-cicd-github-flow-optimization](./0064-qa-cicd-github-flow-optimization/) | `main`-only GitHub Flow 정렬·중복 Job 제거·`ruff check`·제품 커버리지·보안 스캔 및 문서 최신화 Spec 패키지 |
| [0065-test-placement-ci-dx-optimization](./0065-test-placement-ci-dx-optimization/) | 테스트 계층 분리·통합 러너·3단계 `pr-scope`·`windows-producer`/`windows-portability` 병렬 분리·로컬 DX·유산 설정 정리 및 서버 보호 규칙 적용 Spec 패키지 |
| [0066-code-review-strategy-optimization](./0066-code-review-strategy-optimization/) | 코드 리뷰 전략 통합(`CODEOWNERS` 제품·잠금 계층, PR 템플릿·라벨, `pr-scope` 리뷰 트리아지 요약, `CONTRIBUTING.md` 리뷰 가이드) Spec 패키지 |
| [0067-devops-qa-release-review-optimization](./0067-devops-qa-release-review-optimization/) | DevOps·QA·릴리스·리뷰 통합 최적화(`ruff-check` 중복 제거, Bandit 정책 정렬, `pure`/`fs` 테스트 계층, `pr-scope` 경로·코드 LOC·고위험 수정, 파생 `release.yml`/`versioned-release.py`/`CHANGELOG.md` 정상화, 잔존 `dev`/`windows-validation` 문서 정리) Spec 패키지 |
| [0068-policy-conflicts-and-derived-tests](./0068-policy-conflicts-and-derived-tests/) | 정책 충돌 4건(아카이브 보관, 세션 기록 위치, 릴리스 예외, 태그·릴리스 위임) 정리와 파생 저장소 계약 테스트 복구 Spec 패키지 |
| [0069-derived-contract-suite-and-agent-template](./0069-derived-contract-suite-and-agent-template/) | 파생 저장소 계약 테스트 복구와 Claude 에이전트 템플릿의 역할 지시 추가 |
| [0070-agent-parity-and-template-dedup](./0070-agent-parity-and-template-dedup/) | 세 provider의 모델 등급·effort 통일, 문서 공통 외곽의 중복 절 제거(WORKSPACE-DOCUMENT-CORE 1.2.0), 에이전트 표면의 오래된 서술 정정 |
| [0071-product-version-policy](./0071-product-version-policy/) | Producer 제품 버전 정책 정의, 없는 SLO 정책 인용 정리, SPEC-0068~0070 승인 기록 |
| [0072-agent-surface-hooks-and-release-body](./0072-agent-surface-hooks-and-release-body/) | Git 보호 훅 적용 범위 확대, Antigravity 어댑터와 판정 공유, 릴리스 PR 본문 복구 |
| [0073-outer-section-dedup](./0073-outer-section-dedup/) | 본문을 되풀이하는 바깥 섹션과 한글·영어 중복 제목 정리 |
| [0074-prompt-contract-economy](./0074-prompt-contract-economy/) | 프롬프트 계약 축약과 위임 초안 필드 일치 |
| [0075-policy-rule-index](./0075-policy-rule-index/) | 승인 정책과 bootstrap의 규칙 표를 색인으로 축약 |
| [0076-promotion-check-form](./0076-promotion-check-form/) | 완료 검사가 현재 Plan의 반영 기록 형식을 읽도록 수정 |
| [0077-antigravity-push-guard](./0077-antigravity-push-guard/) | Antigravity에 Git 보호 훅 등록 |
| [0078-hermes-source-move](./0078-hermes-source-move/) | Hermes 플러그인·공유 모듈·Attester의 정본을 이 저장소로 이전 |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |

###### Classification

각 package는 Spec, Plan, Task로 구성되며 실행과 완료는 Task의 증거로 판단합니다.

##### Owners

이 색인의 소유자는 front matter `owner`에 기록된 Governance Architect입니다.

#### Usage

##### Entry Points

###### Upstream and Downstream

- [Requirements](../01.requirements/README.md)
- [Architecture](../02.architecture/README.md)
- [Operations](../05.operations/README.md)

###### Policy and Templates

- [SDLC](../00.workspace/03.process/0006-sdlc.md)
- [Documentation Protocol](../00.workspace/03.process/0002-documentation-protocol.md)
- [Stage 99 Registry](../99.templates/registry.json)

##### Checks

###### Create and Review

AI 에이전트의 작성 절차는 [AGENTS.md](./AGENTS.md)가, 규칙은 [Documentation Protocol](../00.workspace/03.process/0002-documentation-protocol.md)이 안내합니다.

###### Transition and Exit

승인된 Requirements와 적용 가능한 Architecture에서 시작합니다. 하나의 Spec Package를
`sdlc:spec` profile이 선언한 lifecycle을 따라 이동시킵니다. Completion에는 승인된
Task, 지속 문서로의 promotion, current-link 복구, 검증 통과가 필요합니다.

완료된 package는 promotion 뒤에도 Task가 기록한 유지 사유(현행 소비자, 보존 보류, 제거 승인 대기)가 있는 동안만 트리에 둡니다. 별도 제거 승인을 받고 처분 시점 검증을 마친 경우에만 제거하며, Git 이력이 복구를 맡습니다(`git-history-only`).
