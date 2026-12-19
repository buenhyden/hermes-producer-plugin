---
title: "Scripts & Utilities"
version: "3.4.0"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2026-12-19"
scope: {"subject": "hermes-producer-plugin", "layer": "workspace"}
---
# Scripts & Utilities

## 문서 개요

### 목적과 독자

문서: Scripts & Utilities. 목적과 독자: [Audience](#audience).

### 책임과 적용 범위

소유자: Docs Governance. 대상: hermes-producer-plugin. 책임 계층: `workspace`.

## 내용 계약

### 입력과 전제

입력과 전제: [Inputs and Outputs](#inputs-and-outputs).

### 본문과 규칙

> 활성 최소 거버넌스 자동화, 검증 검사, 저장소 유틸리티.

#### Surface Responsibility

##### Purpose and Readers

`scripts/`는 이 언어 무관(language-agnostic) 프로젝트 템플릿의 활성 자동화 서페이스입니다. 거버넌스, 문서, CI 검증, 보안 검사, 선택적 저장소 인텔리전스를 위해 스크립트를 재사용 가능하게 유지합니다. 스택별 스타터와 클라우드/배포 실험은 Stage 00 예제 수용(example-admission) 계약을 통해서만 `examples/`에 들어갈 수 있으며, 결코 활성 프로젝트 디스커버리 입력이 되지 않습니다.

부트스트랩과 릴리스 준비는 변경 전에 폐기된(retired) 런타임 네임스페이스를 거부합니다.
릴리스 준비는 자신의 생략 목록을 도출하는 동안 예제 수용을 한 번 검증하며,
배포(distribution) 검증은 결과 파일시스템을 별도로 검사합니다. 이 라이프사이클
검사들은 선택된 `ws validate` 프로파일을 대체하지도, 네이티브 프로바이더 실행을
증명하지도 않습니다.

###### Audience
이 색인은 어떤 스크립트가 활성 상태인지 추측하지 않고도 저장소 자동화를 실행, 검증,
갱신해야 하는 인간과 에이전트를 위한 것입니다.

##### Inputs and Outputs

###### In Scope

- 활성 `ws` 명령과 그것이 호출하는 스크립트.
- 명시적 문서와 검증 커버리지를 갖춘 직접 헬퍼 명령.
- 활성 GitHub 워크플로가 사용하는 CI 전용 스크립트.
- `python3 scripts/validation/workspace.py script-inventory`가 강제하는 스크립트
  인벤토리 규칙.

###### Out of Scope

- 파생 프로젝트를 위한 애플리케이션 스택 스캐폴딩(scaffolding).
- 소유자가 없는 호환성 래퍼(wrapper)나 투기적(speculative) 자동화.
- 설정 명령이 도구를 설치하거나 환경을 변경하는 것.

#### Contents

##### Current Items

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

###### Documents
각 디렉터리는 그것을 호출하는 주체와 그것이 변경할 수 있는 대상에 따라 이름이
붙습니다. 스크립트는 자신이 다루는 주제가 아니라 자신을 받아들이는 계약을 가진
디렉터리에 속합니다.

| Path              | Purpose                                                                                      |
| :---------------- | :-------------------------------------------------------------------------------------------- |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |
| [ws.sh](./ws.sh)           | 유일한 워크스페이스 진입점(entry point).                                                          |
| [lib/](./lib/)            | 공유 모듈. 진입점이 아니며, 직접 호출되지 않습니다.                                                  |
| [validation/](./validation/)     | `ws validate`에서 도달 가능한 읽기 전용 프로덕션 구성원; 테스트를 임포트하지 않습니다.               |
| [qa/](./qa/)             | 읽기 전용 검증 바깥에서의 증거 수집과 변경: 포매팅, 범위가 정해진 보안 검사, SBOM.                 |
| [setup/](./setup/)          | 워크스페이스 라이프사이클: 환경 설정, 부트스트랩, 릴리스 준비.                                    |
| [docs/](./docs/)           | 문서 색인 유지 보수와 격리된 MkDocs 소스 준비.                                                    |
| [harness/](./harness/)        | 에이전트 런타임 디스패치와 그것이 소비하는 아티팩트.                                              |

##### Classification

`validation/`과 `qa/`는 거버넌스 정책이 이미 명시한 규칙 하나로 나뉩니다:
`ws validate`는 읽기 전용이며, 읽기 전용으로 실패하는 대신 저장소 파일을 변경하는
실행은 목록화된 실패 조건입니다. 그 실행 범위 밖에서 포매팅하거나, 수정하거나, 증거를
산출하는 스크립트는 `qa/`에 속합니다.

`tests/template_contract/`는 프로덕션 스크립트 트리 밖에서 저장소 계약 테스트를
소유합니다. `ws validate --profile regression`은 단일 `contract-tests` 구성원을 통해 전체
스위트에 도달하며, 이 구성원은 각 의미(semantic) 계열 디렉터리 아래의 모든
`test_*.py`를 발견합니다. `contract-tests`와 그에 초점을 맞춘
`document-lifecycle-tests` 구성원은 템플릿 유지 보수에만 적용됩니다. 유효한 파생
아이덴티티는 이들을 적용 불가로 보고합니다. 유효하지 않거나 누락된 아이덴티티는
실패합니다. 실제 문서, 라이프사이클, 런타임, 하니스(harness), 보안 등 공유
검증기들은 파생 검증에서도 계속 활성 상태입니다. 배포(distribution) 검증기는
릴리스 준비와 부트스트랩이 소비하는 허용된 스켈레톤 README 목록도 소유합니다.
그것의 명시적 `--reset-history` 인덱스 작업은 먼저 프로젝트 콘텐츠가 제거되어
있어야 합니다. 일반적인 인덱스 갱신은 수작업으로 유지되는 카탈로그를 보호된 상태로
유지합니다. 부트스트랩은 자신의 Stage 01 인테이크를 생성하기 전에 항상 유지 보수
이력을 지웁니다. `tests/template_contract/support/`는 공유 픽스처와 기반 클래스를
보관하지만 테스트 클래스는 결코 보관하지 않습니다. 예약된 형제 디렉터리인
`tests/application/`은 파생 프로젝트가 선언한 스택에 속합니다.

`scripts/**` 아래의 파이썬 파일은 800줄 미만을 유지합니다.
`python3 scripts/validation/workspace.py script-inventory`가 이 한도를
강제하며 예외 목록을 소유합니다. 각 예외는 왜 그 파일이 여전히 하나의 파일이어야
하는지 이름을 붙이며, 이 검사는 그 목록을 양방향으로 읽습니다: 목록에 없는 파일이
한도를 넘으면 실패하고, 목록에 있는 파일이 더는 한도를 넘지 않으면 그 항목이
제거될 때까지 실패합니다. 어떤 항목은 구조적 이유가 아니라 기록된 부채(debt)이며
그렇게 명시하고, 소유자와 그것을 해소하는 조건을 함께 적습니다. 파일은 줄 수를
맞추기 위해서가 아니라 그 자체의 구조가 요구할 때 분리됩니다.

#### Workflow

##### Create and Review

- 대상 스크립트가 존재하고 여기에 활성 상태로 등록되어 있지 않으면 `ws` 명령을 추가하지 않습니다.
- `ws validate`는 읽기 전용을 유지하고, `PATH`에서 selected-profile prerequisite를 사용할 수 없으면 빠르게 실패합니다. 우발적인 구성 읽기가 아니라 정규 리프 레지스트리가 그 전제 조건 집합을 소유합니다. 저장소를 변경하는 포매팅은 명시적 `ws format`에서 실행하고 diff를 검토한 뒤 수정된 파일을 다시 staging합니다. 최종 index의 pre-commit 스타일 검사는 읽기 전용입니다.
- 최종 인계(handoff)는 현재 변경에 적용되는 워크스페이스 계약과 고유한 보안 검사, 실행한 로컬 훅의 실제 결과를 보고합니다. 구현 수용에서 완료한 `regression`을 같은 입력으로 다시 실행하지 않으며, 미실행 또는 `N/A`를 통과로 기록하지 않습니다.
- `ws dispatch`는 브랜치를 만들거나, Task 파일을 스캐폴딩하거나, 머신 특정 링크를 내보내서는 안 됩니다.
- 생성된 인텔리전스와 SBOM 부재-보고(absence-report) 아티팩트는 초기화된 메타데이터나 저장소 컨텍스트에서 프로젝트 아이덴티티를 도출해야 합니다. 개인 경로나 재사용 가능한 체크아웃 이름을 생성된 증거에 하드코딩하지 않습니다.
- `ws setup`으로 도구를 설치하거나 런타임 환경을 만들지 않습니다. 대신 `docs/00.workspace/05.environment/0001-environment-readiness.md`에서 핵심, 선택된 프로파일 검증, 명시적 워크플로, 선택적, 조건부 전제 조건 클래스를 보고합니다.
- Node.js/Express.js, Python/Django/FastAPI, React/Next.js, React Native, Flutter, 데이터 분석 파이썬, 테스트/QA, GitHub Actions 도구는 인테이크가 활성화할 때까지 조건부 스택 프로파일로 취급합니다.
- 스택별 스크립트는 조건부로 유지하거나 examples로 옮깁니다.
- 현재 소유자, 직접 명령, 검증기 커버리지가 없는 한 호환성 래퍼를 활성 `scripts/`에 유지하지 않습니다.

###### 명령 오류와 모드

알 수 없는 명령이나 지원되지 않는 인자는 어떤 대상도 실행하기 전에 종료 코드
2로 종료합니다. `ws docs`는 기본으로 `build`를 실행합니다. `serve`는 유일한 다른
모드입니다. `ws format`은 검사 옵션을 받지 않고 파일을 수정합니다. 읽기 전용 검사는
`ws validate`를 사용합니다.

```bash
bash scripts/ws.sh help
bash scripts/ws.sh validate --profile full
bash scripts/ws.sh validate
bash scripts/ws.sh format
```

`ws format`은 선택된 모든 포매터 훅을 실행하며, 파일을 변경하는 훅을 포함해
어느 훅이든 실패를 보고하면 실패를 반환합니다. 변경 사항(diff)을 검토하고 더 이상
변경이 발생하지 않을 때까지 다시 실행하고 수정된 파일을 다시 staging합니다. 선택적 포매터 도구가 없으면 훅이
실행되지 않았다고 보고되며, 이는 포매팅 증거가 아닙니다. 전체 훅 구성은
`pre-commit run --all-files --show-diff-on-failure`로 별도로 확인합니다. `full`
검증의 성공이 그 결과를 대체하지는 않습니다.

###### Active Workspace Commands

`scripts/ws.sh`는 다음 활성 명령만 노출합니다:

| Command            | Purpose                                                                        |
| :----------------- | :----------------------------------------------------------------------------- |
| `setup`            | 도구를 설치하거나 파일을 쓰지 않고, 핵심·선택된 프로파일 검증·명시적 워크플로·선택적·스택 프로파일 조건부 로컬 전제 조건과 `.env`에서 누락된 `.env.example` 키를 보고합니다. |
| `validate`         | 선택된 프로파일에 등록된 전제 조건만 확인한 뒤, 기본으로 `full`을 실행하거나 요청된 `--profile`을 실행합니다. |
| `format`           | 선택적 포매터 도구가 있을 때 저장소를 변경하는 포맷/수정 훅을 실행합니다. |
| `validate-derived` | 부트스트랩 이후의 엄격한 파생 프로젝트 활성화 검사를 실행합니다. |
| `validate-distribution` | `main` 릴리스 템플릿 스켈레톤이 허용된 README 가이드만 포함하는지 검증합니다. |
| `release-prep`     | `dev` 이력을 변경하지 않고 `.workspace/repo-support/previews/` 아래에 깨끗한 릴리스 템플릿 미리보기를 만들며, 복사된 provider 모델 선택을 파생 프로젝트 intake 상태로 전환합니다. |
| `docs`             | 문서를 빌드하거나 서빙(serve)합니다.                                              |
| `sbom`             | 최소 SBOM을 생성합니다.                                                          |
| `intelligence`     | 저장소 인텔리전스 아티팩트를 생성합니다.                                          |
| `dispatch`         | 무시되는 일시적 서브에이전트 디스패치 패킷을 만듭니다.                            |
| `bootstrap`        | 새 프로젝트를 위해 템플릿을 개인화(personalize)합니다.                            |
| `help`             | 명령 목록을 표시합니다.                                                          |

###### Script Inventory

`Status` 열과 보유 근거(retention basis) 마커는
`validation/workspace.py script-inventory`가 검증합니다. 인벤토리에 있다는 것은
스크립트가 소유되고 연결되어 있음을 의미하며, 그 자체로 그 스크립트가 베이스
템플릿에서 항상 활성 상태임을 증명하지는 않습니다.

- `active-ws`: `scripts/ws.sh`를 통해 연결되어 있으므로 **Basis: ws consumer**로 보유됩니다.
- `active-ci`: `ws validate` 밖에서 활성 GitHub 워크플로가 호출하므로 **Basis: CI consumer**로 보유됩니다.
- `active-direct`: 인간이나 에이전트가 문서화된 직접 명령을 의도적으로 호출하므로 **Basis: documented direct governance use**로 보유됩니다.
- `reserved-direct`: 로컬 훅이나 향후 직접 사용 조건에 명시적 소유자와 검증 경로가 있을 때만 **Basis: reserved direct use**로 보유됩니다.
- `optional-example`: 활성 `scripts/` 밖에 보유되며, 활성 워크플로나 `ws.sh`가 이를 요구해서는 안 됩니다.
- **Basis: derived-project conditional value**는 이 베이스 템플릿에서는 깔끔하게 건너뛸 수 있지만, 파생 프로젝트가 문서, 의존성, 컨테이너, 스택 매니페스트를 추가한 뒤 활성화되는 스크립트를 표시합니다.

현재 감사 결과: `scripts/` 안에 소유자가 없거나 연결되지 않은 추적 `.sh`/`.py`
파일은 없습니다. 조건부 무동작(no-op) 동작은 삭제 신호가 아니라 받아들여진 템플릿
준비도 오버헤드입니다.
`scripts/**/__pycache__/**`, `*.pyc`, `*.pyo`와 같이 추적되는 생성된 캐시
아티팩트는 로컬에 무시되는 캐시 파일이 존재하더라도 무효입니다.

| Status        | Script                              | Purpose                                                                                                                                                                                                                   |
| :------------ | :---------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| active-ws | `lib/request_brief.py` | Basis: ws consumer. 현재 요청 판본, Task 범위와 입력 해시를 대조하는 인계 공용 모듈입니다. |
| active-ws | `lib/document_index_validation.py` | Basis: ws consumer. 등록된 역할별 H3 탐색 표의 경계와 열을 검증합니다. |
| active-ws | `lib/document_scalar_validation.py` | Basis: ws consumer. 기존 frontmatter scalar 형식 검증을 공유합니다. |
| active-ws | `lib/registry_role_graphs.py` | Basis: ws consumer. 선택한 세대의 역할별 상태와 직접 전이를 검증합니다. |
| active-ws | `lib/role_core.py` | Basis: ws consumer. 채택한 공통 문서 역할 core 스냅숏을 고정 digest로 읽고, core에 바인딩된 프로파일의 절·표가 core 역할과 같은지 검사합니다. |
| active-ws | `lib/registry_initial_status.py` | Basis: ws consumer. 명시한 초기 상태가 실제 등록 양식의 시작값과 같은지 확인합니다. |
| active-ws | `lib/task_cancellation.py` | Basis: ws consumer. 기존 취소 사유·승인·기준 인계의 닫힌 증거를 검증합니다. |
| active-ws | `lib/task_generation7.py` | Basis: ws consumer. generation 7 Task의 실제 증거·수용·완료를 해석합니다. |
| active-ws | `lib/task_generation7_applicability.py` | Basis: ws consumer. 정확한 기준에 결속된 적용성·범위 처분을 확인합니다. |
| active-ws | `lib/task_generation7_contributions.py` | Basis: ws consumer. 단일 수용 owner가 인용한 다른 Task의 실제 RED·GREEN과 보존 이력을 확인합니다. |
| active-ws | `lib/task_generation7_items.py` | Basis: ws consumer. 완료 item의 수용과 보존 증거를 검증합니다. |
| active-ws | `lib/task_generation7_rows.py` | Basis: ws consumer. 새 Task 표의 닫힌 열과 escaped pipe를 파싱합니다. |
| active-ws | `lib/task_generation7_locations.py` | Basis: ws consumer. 현행·선택 리비전의 증거 링크와 실제 anchor를 확인합니다. |
| active-ws | `lib/task_promotion.py` | Basis: ws consumer. 선택한 세대의 단일 통합 Task 승격 기록을 현재·역사 입력에서 확인합니다. |
| active-ws | `lib/policy_paths.py` | Basis: ws consumer. 워크스페이스 정책 평면으로 옮긴 정책의 이전 경로를 현재 경로로 대응시켜, 역사 기록을 읽는 수명주기 승인·승격·경로 검사가 그대로 해석하게 합니다. |
| active-ws | `lib/task_forecast.py` | Basis: ws consumer. Task의 완료시간 P30·P50·P80 예측과 실측 결과 기록을 검증하고(Stage 03 준비 검사), 작업 유형·시간 기준별 coverage·pinball 손실을 기술 통계로 보고합니다. |
| active-ws | `lib/task_rebase_v7.py` | Basis: ws consumer. 소유자가 검토한 Generation 7 재기준 행으로 완료 Task의 증명 commit을 옮깁니다. |
| active-ws | `validation/skill_markdown_tables.py` | Basis: ws consumer. Skill catalog의 선택된 역할별 멤버 표를 읽습니다. |
| active-ws | `validation/spec_evidence_rows.py` | Basis: ws consumer. 세대별 Spec 추적과 Plan 작업 단위 표를 읽습니다. |
| active-ws     | `validation/security.py`                       | Basis: ws consumer and documented direct governance use; derived-project conditional value. `secret-scan`과 `dependency-audit`를 통해 거버넌스된 detect-secrets 검증과 활성 의존성 감사를 소유합니다. |
| active-ws     | `setup/bootstrap-project.sh`              | Basis: ws consumer. `ws bootstrap`으로 템플릿 워크스페이스를 트랜잭션 방식으로 개인화하고, 명시적 아이덴티티를 원자적으로 `derived`로 전환하며, 활성화가 실패하면 부트스트랩 이전 트리를 복원합니다. |
| active-ws     | `setup/lib/bootstrap-common.sh`           | Basis: ws consumer. source 전용 부트스트랩 파일시스템 안전성, 원자적 게시, 공유 변환 헬퍼를 제공합니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/bootstrap-documents.sh`        | Basis: ws consumer. source 전용 부트스트랩 문서 선택, 플레이스홀더 변환, 스테이지 초기화, 등록된 Requirement Package 생성을 담당합니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/bootstrap-identity.sh`         | Basis: ws consumer. setup이 소유하는 아이덴티티 CLI를 위한 source 전용 부트스트랩 아이덴티티 검증 및 전환 어댑터입니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/bootstrap-rollback.sh`         | Basis: ws consumer. source 전용 부트스트랩 잠금, 트랜잭션 스냅숏, 롤백, 정리 라이프사이클을 담당합니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/project-template-identity.py`      | Basis: ws consumer. 워크스페이스 아이덴티티 조회, 이름 검증, 원자적 전환을 위해 setup이 소유하는 공개 인자 파서입니다. |
| active-ws     | `setup/prepare-release-template.sh`       | Basis: ws consumer. 분류된 `dev` 유지 보수 이력을 삭제하지 않고 Stage 98 Archive 콘텐츠를 릴리스 서페이스에서 제외하면서, `ws release-prep`으로 `.workspace/repo-support/previews/` 아래에 유효한 템플릿 아이덴티티를 갖춘 엄격한 릴리스 템플릿 미리보기를 빌드합니다. 복사된 provider 매니페스트와 네이티브 어댑터를 intake 상태로 투영하고, dev 평가 기록은 빼고 그 README만 남깁니다. 남는 경로 식별 문서는 소스 Task의 최초 발행 승인을 검증한 뒤, preview에서 실제 제외한 그 Task의 `initial_authorization`만 초기화합니다. |
| active-ci     | `setup/render-release-pr-body.py`         | Basis: CI consumer. 저장소 템플릿과 명시적 릴리스 컨텍스트로부터 현재 릴리스 풀 리퀘스트 본문을 호출자가 선택한 임시 저장소 아래에 씁니다. |
| active-ci     | `setup/versioned-release.py`              | Basis: ci consumer. 명시적 `release.yml` dispatch에서 고정된 main 커밋으로 버전별 `CHANGELOG.md`를 준비하고, 검토 후 병합된 동일 커밋의 릴리스 태그·아카이브·노트를 불변으로 발행합니다. |
| active-ws     | `docs/build-docs.sh`                     | Basis: ws consumer; derived-project conditional value. `ws docs`로 저장소 서페이스 전반의 Registry 선택 Markdown과 범위가 한정된 추적 네이티브 문서, GitHub 구성을 빌드하거나 서빙합니다. 숨김 소스 포함 여부는 선택된 경로에서 도출하고, 명시적인 파생 `docs_dir`은 보존합니다. 보유된 Archive 본문은 사이트 소스가 아니며, Archive 루트는 카탈로그를 선언하는 Registry 프로파일에서 읽고, 카탈로그와 경로 처분은 선택된 상태로 유지됩니다. 구성이 없으면 N/A이고, 구성된 사이트에 MkDocs가 없으면 NOT_RUN(종료 코드 2, 차단)입니다. 기본 출력은 `.workspace/repo-support/previews/docs-site/`이며, 임시 소스는 종료 후 제거됩니다. 보유된 출력은 워크스페이스 QA와 공존합니다. 빌드된 사이트가 있어도 `ws validate`와 `pre-commit run --all-files`는 모두 0으로 종료합니다. |
| active-direct | `harness/collect-context.sh`                | Basis: documented direct governance use. 운영자가 명시적으로 요청할 때 편집(redact)된 로컬 진단 번들을 수집하는 direct command(직접 명령)입니다. Incident Response Runbook이 로컬 조사용으로 이 명령을 지정하며, 호스팅된 실패 진단은 저장소 코드를 실행하지 않습니다. |
| active-direct | `qa/redact-diagnostics.py`             | Basis: documented direct governance use. 명시적으로 전달된 진단 스트림을 폐쇄 실패(fail-closed) 방식으로 편집하는 direct helper(직접 헬퍼)입니다. 로컬 호출자는 편집된 출력만 게시합니다. |
| active-direct | `qa/contract-shards.py`                | Basis: documented direct governance use. [Environment Readiness](../docs/00.workspace/05.environment/0001-environment-readiness.md) Readiness Checks의 병렬 계약 사전 점검 direct command(직접 명령)입니다. `regression` 프로필 `contract-tests`와 같은 테스트 집합(`test_*.py`)을 서로 겹치지 않는 모듈 묶음으로 병렬 실행하고, `MUTATES_LIVE_TREE = True`를 선언한 모듈은 마지막에 단독으로 실행합니다. 묶음 실패·강제 종료, 가져오기 실패, 빈 발견, 발견 수와 실행 수의 불일치는 실패로 처리하며 아무것도 바꾸지 않습니다. 묶음은 한 인터프리터를 공유하지 않으므로 권위 있는 판정은 프로필의 leaf입니다. |
| active-ws     | `lib/diagnostic_secrets.py`             | Basis: ws consumer. 워크스페이스 검증과 로컬 진단 편집이 공유하는 정규 자격 증명 패턴 레지스트리입니다. |
| active-ci     | `lib/release_pr_body.py`                | Basis: CI consumer. 파일을 쓰거나 호스팅 결과를 주장하지 않고, 현재 템플릿과 불변의 명시적 컨텍스트로부터 현재 릴리스 풀 리퀘스트 내용을 순수하게 렌더링합니다. |
| active-ws     | `lib/detect_secrets_policy.py`          | Basis: ws consumer. 워크스페이스 계약 검증과 보안 소유자가 공유하는 단일 detect-secrets 버전, 플러그인, 필터, 베이스라인 인자, 제외 규칙 권위입니다. |
| active-direct | `harness/validate-handoff.py` | Basis: documented direct governance use. direct command(직접 명령)로 현재 Spec Task의 명시적 assignment 및 승인 영수증과 Git·파일 해시를 비교하여 일시적 handoff 생성·수락을 검사합니다. 수신자의 현재 인간 승인 비교는 별도 확인입니다. |
| active-direct | `harness/native-request-brief.py` | Basis: documented direct governance use and provider hook consumer. UserPromptSubmit이 호출하는 direct command(직접 명령)로 두 공급자 입력을 기존 4필드 현재 요청에 매핑하고 private 파일과 공용 브리핑 절차를 context로 전달합니다. 원문 저장·표시 완료·승인 판정은 하지 않습니다. |
| active-ws     | `harness/dispatch-subagent.sh`              | Basis: ws consumer. `ws dispatch`로 무시되는 일시적 서브에이전트 디스패치 패킷을 만듭니다. |
| active-direct | `harness/parallel-dispatch.py`              | Basis: documented direct governance use. 병렬 작업용 direct command: Task 작업 단위의 Git 변경을 worktree로 분리하고, 검증 환경과 공유하는 합산 자원 예약·강제 CPU/메모리 한도, 경로 lease·fencing, 취소·소유 자원 복구와 통합 검사를 수행합니다. worktree 자체는 접근 sandbox가 아닙니다. |
| active-ws     | `harness/generate-repo-intelligence.py`     | Basis: ws consumer. 하드코딩된 템플릿 체크아웃 이름이 아니라 초기화된 `DESIGN.md` 아이덴티티나 저장소 루트 이름을 사용해 `ws intelligence`로 저장소 인텔리전스 아티팩트를 생성합니다. |
| active-direct | `harness/render-provider-projections.py`     | Basis: documented direct governance use and release-prep consumer. 공통 역할 의도, 양쪽 provider 매니페스트와 등록된 Stage 99 폼으로부터 결정적인 역할·Skill 어댑터를 확인하거나 명시적으로 쓰는 direct command(직접 명령)입니다. 복사된 릴리스 미리보기 안에서만 `--derive-intake`가 provider 모델 선택을 비우고 어댑터를 다시 생성합니다. |
| active-direct | `harness/correction-loop.py`                 | Basis: documented direct governance use. 자신이 실행하는 반복에 명시된 보정 루프(correction-loop) 중단 조건을 적용하는 direct command(직접 명령)를 제공합니다. 이름이 지정된 검사에 대해 계속 또는 중단을 결정하며, 스케줄링하거나 추적 파일을 변경하지 않고, 자신이 실행하지 않는 루프는 제한하지 않습니다. |
| active-direct | `harness/memory-store.py` | Basis: documented direct governance use. [Memory and Context](../.agents/governance/memory-and-context.md) Requirements item 10이 지정한 두 provider 공용 기억 저장소의 direct command(직접 명령)입니다. 의도한 linked worktree는 메인 worktree의 무시되는 `.workspace-memory/memory.sqlite3` 하나를 공유하고 독립 clone은 분리합니다. 원자적 개정·멱등성·할당량, 실제 Task 범위의 현재 조회와 명시적 삭제를 제공하며 Task 상태·승인을 만들지 않습니다. native 자동 기억은 비활성 상태를 유지합니다. |
| active-direct | `lib/memory_store_support.py` | Basis: documented direct governance use. memory-store.py가 import하는 direct helper. 같은 SQLite DB의 재생성 가능한 검색 투영, cursor와 응답 제한, 명시적 schema 이관·재색인, 협력 잠금과 전체 저장 공간 예약을 지원합니다. 기억 본문이나 Task 상태의 별도 정본을 만들지 않습니다. |
| active-direct | `lib/memory_lifecycle.py` | Basis: documented direct governance use. memory-store.py와 memory_store_support.py가 소비하는 import용 direct helper. canonical 요청·원자 결과, schema 3 이관, 내용 없는 tombstone과 명시 삭제 후 pending 승격/고정 백업 정리를 담당합니다. 별도 DB나 복원 명령을 만들지 않습니다. |
| active-direct | `harness/session-capture.py` | Basis: documented direct governance use and provider hook consumer. [Memory and Context](../.agents/governance/memory-and-context.md) Requirements item 11의 수집 direct command(직접 명령)입니다. 두 provider 수집 hook은 보이는 요청·최종 응답을 정제해 무시되는 `.workspace-capture/` spool에 추가하고 stdout 없이 항상 0으로 끝납니다. 기존 collect/withdraw 동작과 별개로 import용 읽기 전용 `source_snapshot(cwd, event_id)`이 본문 없이 사건 출처·digest와 명시적 `content_expired` 표식을 반환합니다. 이 API가 새 TTL·cursor·scheduler 동작을 구현하지는 않습니다. 원문 복제·외부 전송·자동 기억 승격은 없습니다. |
| active-direct | `harness/session-analysis.py` | Basis: documented direct governance use and provider hook consumer. [Memory and Context](../.agents/governance/memory-and-context.md) Requirements item 12가 지정한 예약 세션 분석의 direct command(직접 명령)입니다. systemd user timer(매일 03:00 Asia/Seoul, 놓친 실행 따라잡기)가 `run --trigger scheduled`로 호출하면 수집본을 결정론적으로 집계하고, 승인된 단일 모델 경로(도구 없는 headless Claude Code, 시도당 0.50 USD, 입력 호출당 64 KiB)로 개선 후보를 만들어 `.workspace-capture/analysis.sqlite3`에 `capture:<event_id>` 근거와 함께 저장합니다. 한 번에 한 실행만 lease를 잡고, 재시도는 3회까지이며, 취소·중단된 실행을 기록합니다. Claude `session-start.sh`와 Codex SessionStart hook이 `notice`로 실패·정체·지연을 한 줄 알립니다. 기존 schema 1의 일반 접근은 `ANALYSIS_MIGRATION_REQUIRED`로 중단하며 명시적 `migrate`만 schema 2로 이관합니다. timer 이름·작업/데이터 root는 Git common root에 묶고, `ExecStart`는 설치를 수행한 현재 실행 파일을 가리킵니다. 규칙·Skill·검사를 자동 수정하지 않으며 후보·기억은 정책·승인·사용자 인수가 아닙니다. |
| active-direct | `lib/session_analysis_support.py` | Basis: documented direct governance use. session-analysis.py가 import하는 direct helper. 수집본의 반복 프롬프트·수집 누락·실패 turn·깨진 줄을 집계하고, 모델 입력을 제한하며, 승인된 모델 명령을 만들고, 입력 사건을 인용하지 않은 모델 제안을 버립니다. |
| active-direct | `lib/session_analysis_promotion.py` | Basis: documented direct governance use. session-analysis.py가 import하는 direct helper. 검토한 candidate revision·불변 출처·고정 멱등 요청을 pending outbox와 연결하고 기억 결과 revision을 기록하며, 명시 삭제 시 해당 pending payload를 정리합니다. memory→analysis 협력 잠금 순서를 유지하고 DB 쓰기 잠금 중 외부 호출을 하지 않습니다. 기존 analysis DB의 명시적 이관·검증된 고정 복구 사본과 삭제 시 그 사본의 안전한 정리도 지원하며, 별도 CLI·논리 저장소나 복원 명령을 만들지 않습니다. |
| active-direct | `lib/session_analysis_effects.py` | Basis: documented direct governance use. session-analysis.py `status --effects`가 import하는 읽기 전용 direct helper. 기존 run·candidate 기록과 Task 상태만으로 run 상태별 수, 모델 호출이 있었던 성공 run의 소요 시간 분포, CLI 보고 비용과 상태별 비용 미상 수, 후보의 source→가설→검토→Task→Task 상태→효과 체인을 보고합니다. 효과는 미검토·Task 아님·Task 미완료나 확인 불가·기존 기록으로 측정 불가 등 사유가 붙은 미관측이며 성공이나 실패 0으로 세지 않습니다. 새 저장소를 만들지 않습니다. |
| active-direct | `lib/validation_env_support.py` | Basis: documented direct governance use. Shared direct helper. 도구 환경과 실행 자원의 소유권, 잠금 및 안전한 정리를 지원합니다. |
| active-ws | `lib/execution_resources.py` | Basis: ws consumer. validation-env.py와 parallel-dispatch.py가 공유하는 내부 모듈. 호스트 사용자 단위의 원자적 자원 예약, 시작 전 소유 의도와 gate, 필수 systemd CPU/메모리 한도, 유한 시간·소유 디스크 감시, 검증된 소유 자원 복구를 담당합니다. 별도 공개 실행기는 만들지 않습니다. |
| active-ws | `lib/provider_workers.py` | Basis: ws consumer. parallel-dispatch.py의 provider 작업 단위가 쓰는 내부 모듈. 설치된 Claude Code `-p`와 Codex `exec`의 문서화된 옵션만으로 argv·stdin prompt·제한 도구/sandbox·session을 구성하고, 허용 목록 환경만 넘기며, 실행 직전 request_ref가 가리키는 canonical 현재 요청 record·branch·고정한 base commit과 HEAD의 freshness를 확인하고, event stream에서 결과·사용량·비용을 읽습니다. |
| active-direct | `lib/memory_retrieval.py` | Basis: documented direct governance use. memory_store_support.py가 import하는 direct helper. 실제 Task 범위, 기준선·유효 기간·자격·출처 상태와 미해결 충돌에 따른 기본 조회·검색 제외, 재생성 가능한 검색 투영, 한글·혼합 문자 검색어, cursor와 응답 제한을 담당합니다. 출처 current/changed/unavailable/content_expired를 구분하며 기억 본문의 별도 정본을 만들지 않습니다. |
| active-direct | `harness/folder-router-context.py`            | Basis: documented direct governance use and provider hook consumer. Codex `.codex/hooks.json`의 `PreToolUse`·`PostCompact` hook이 호출하는 direct command(직접 명령)로, 도구가 건드리는 경로의 가장 가까운 폴더 `AGENTS.md`를 같은 내용은 세션에서 중복을 억제하고 변경된 내용은 `additionalContext`로 다시 전달합니다. `PostCompact`에서는 그 세션의 전달 기록을 지웁니다. 도구를 막거나 추적 파일을 바꾸지 않고 전달 기록만 무시되는 `.workspace/diagnostics/hooks/folder-routers/`에 둡니다. |
| active-ws     | `qa/generate-sbom.sh`                  | Basis: ws consumer; derived-project conditional value. 매니페스트가 없으면 파생 프로젝트 아이덴티티를 담은 스택 중립적 부재 보고서를 생성하고, 의존성 매니페스트가 선언된 뒤에는 실제 SBOM 생성기를 요구합니다. |
| active-ws     | `lib/document_contracts.py`                  | Basis: ws consumer. type, binding, registry, frontmatter, repository, flow, validation 모듈을 재노출하는 공개 문서 계약 서페이스입니다. |
| active-ws     | `lib/document_contract_types.py`             | Basis: ws consumer. 공유되는 불변 문서, Registry, 라이프사이클, 진단 타입과 폐쇄된 계약 값입니다. |
| active-ws     | `lib/spec_plan_authority.py`                | Basis: ws consumer. 현재 Registry 계약을 확인하고 Task 소유 실행 상태를 읽기 전용으로 투영합니다. |
| active-ws     | `lib/execution_cli.py`                      | Basis: ws consumer. Task 소유 실행 뷰의 읽기 전용 text/JSON 명령을 제공합니다. |
| active-ws     | `lib/task_proof.py`                         | Basis: ws consumer. Task AC 의미와 Plan 작업 단위의 완료 증명 입력을 비교합니다. |
| active-ws     | `lib/task_history.py`                       | Basis: ws consumer. 보존된 Git Task 이력에서 실행 시작의 실제 관측을 읽습니다. |
| active-ws     | `lib/document_path_binding.py`               | Basis: ws consumer. 저장소 경로를 정규화하고 Registry 대상 패턴을 안정적인 패키지 번호에 바인딩합니다. |
| active-ws     | `lib/registry_parsing.py`                    | Basis: ws consumer. 폐쇄된 Registry JSON 형태를 타입이 지정된 프로파일 및 라이프사이클 계약으로 파싱합니다. |
| active-ws     | `lib/registry_form_parsing.py`               | Basis: ws consumer. 프로파일의 공통 문서 양식(H2·H3 절)과 TemplateDefinition을 바인딩하고 절 digest를 계산하거나, 실패한 필드를 지목하는 거부 결과로 반환합니다. |
| active-ws     | `lib/registry_profile_parsing.py`            | Basis: ws consumer. Registry 프로파일 객체 하나를 타입이 지정된 프로파일로 파싱하거나, 실패한 필드를 지목하는 거부 결과로 반환합니다. |
| active-ws     | `lib/registry_validation.py`                 | Basis: ws consumer. Registry 아이덴티티, 라이프사이클, 대상, 폼, 저장소 참조 불변량을 검증합니다. |
| active-ws     | `lib/registry_loading.py`                    | Basis: ws consumer. Registry 파싱과 검증을 조합하고, 경로와 메타데이터로부터 프로파일 아이덴티티를 해석합니다. |
| active-ws     | `lib/frontmatter_parsing.py`                 | Basis: ws consumer. 결정적 진단과 함께 엄격한 평면 스칼라 Frontmatter를 파싱합니다. |
| active-ws     | `lib/git_lineage.py`                         | Basis: ws consumer. 번호 세대가 선언되면 변환 이전 Git 이력을 현재 ID·경로로 읽고, 증거와 승인 기록은 원문대로 둡니다. |
| active-ws     | `lib/document_diagnostics.py`                | Basis: ws consumer. 문서, 아이덴티티, 저장소 진단을 만들고 공유 아이덴티티 리졸버를 해석합니다. |
| active-ws     | `lib/identity_history.py`                    | Basis: ws consumer. Git 이력에서 발급된 아티팩트 아이덴티티를 읽고 최고 수위(high-water mark)를 검증합니다. |
| active-ws     | `lib/archive_history.py`                     | Basis: ws consumer. 정확한 Git revision에서 일반 파일과 하위 경로를 읽고 과거 Plan의 Promotion 유효성을 판정합니다. |
| active-ws     | `lib/archive_invocation.py`                  | Basis: ws consumer. 정확한 Git revision의 일반 blob을 읽고 프로세스 안에서 재사용합니다. |
| active-ws     | `lib/document_projection.py`                 | Basis: ws consumer. 작성된 Markdown을 보이는 본문으로 투영하고 정책 잔여물을 읽습니다. |
| active-ws | `lib/architecture_archive.py` | Basis: ws consumer. A02B 아키텍처·템플릿·아카이브 계약의 폴더 접두사, kind별 필수 H4, Stage 98 메타데이터, 지속 문서 참조 방향을 결정론적으로 검증합니다. |
| active-direct | `lib/platform_scheduler.py` | Basis: documented direct governance use. 3OS 스케줄러 어댑터 direct helper. Linux systemd/macOS LaunchAgent/Windows Task Scheduler의 선언형 계획을 렌더링합니다. |
| active-direct | `lib/question_budget.py` | Basis: documented direct governance use. Task 단위 질문 예산 원장(schema 2.0.0, 최대 5개) direct helper. 부모·자식·재개·공급자·워크트리 전환에서 질문 예산을 일관되게 강제합니다. |
| active-direct | `lib/memory_state_guard.py` | Basis: documented direct governance use. 공유 메모리 상태 펜싱·목적 검사·TTL·Antigravity 이벤트 direct helper. 상태 펜싱과 외부 DB/hot-journal 거절 규칙을 제공합니다. |
| active-direct | `lib/memory_layout.py` | Basis: documented direct governance use. 공유 메모리 3DB 배치·상태 전이·충돌 방지 direct helper. `.workspace-memory` 경로와 세대 회전 계획을 해석합니다. |
| active-direct | `lib/native_parallel_coordinator.py` | Basis: documented direct governance use. 네이티브 병렬 WBS·쓰기 lease·세대 경계 direct helper. 독립 노드 위임과 Antigravity handoff 패킷을 강제합니다. |
| active-direct | `harness/antigravity-hook-adapter.py` | Basis: documented direct governance use. Antigravity native hook JSON 어댑터 direct command(직접 명령)입니다. PreToolUse 차단, PostToolUse 빈 응답, Stop 종료 계약을 처리합니다. |
| active-direct | `lib/skill_discovery_guard.py` | Basis: documented direct governance use. 3개 공급자 스킬 발견·외부 공급자 키 차단·트리거 경계 direct helper. 정본 `.agents/skills` 재사용과 blueprint 매핑을 검증합니다. |
| active-direct | `lib/selective_quality_gate.py` | Basis: documented direct governance use. 초기 루트 범위·항상 종료 CI 집계·내용 기반 재사용·위험 등급 direct helper. runner 미할당(`runner_id=0, steps=0`)과 필수 실패를 구분합니다. |
| active-direct | `lib/dependency_cooldown.py` | Basis: documented direct governance use. 의존성 대기 기간(7/7/14/0/2)·타임스탬프/다이제스트 무결성·봇 신뢰 경계 direct helper. `.github/dependency-policy.json`을 평가합니다. |
| active-direct | `lib/provider_observability.py` | Basis: documented direct governance use. 3개 공급자(Codex·Claude·Antigravity) P30/P50/P80 분위수·cold-start·안전 운영 로그 direct helper. 원문 payload 복제를 차단합니다. |
| active-direct | `lib/cutover_readiness.py` | Basis: documented direct governance use. 파생 워크스페이스 전환 준비·비실행 A12 플래그·OID 드리프트·보호 경로 direct helper. Git 이력 초기화 제외 경계를 검증합니다. |
| active-ws | `lib/workspace_platform.py` | Basis: ws consumer. OS capability 탐지, 이식 가능한 파일 잠금, 경로 경계, UTF-8/LF 원자 쓰기 어댑터입니다. |
| active-ws | `lib/common_document.py` | Basis: ws consumer. 채택된 공통 계약과 실제 profile/target 바인딩에서 문서 외피·메타데이터·논리 payload를 읽고 검증하며, native 정의에서는 별도 출력 payload만 추출합니다. 원문 줄 위치와 기존 역할 의미를 보존하고 잘못된 변환·알 수 없는 kind/state를 거부합니다. |
| active-ws | `lib/common_relations.py` | Basis: ws consumer. 기존 문서 관계 검사와 읽기 전용 export에서 공통 외피의 명시적 Relation/Target/Purpose 표를 읽어 일곱 의미 관계를 구분하고, 실제 내부 대상·렌더러 anchor·외부 인용 경계를 확인합니다. 외부 HTTP 요청이나 보편 양방향 링크 의무는 만들지 않습니다. |
| active-ws     | `lib/repository_contracts.py`                | Basis: ws consumer. 아티팩트 식별자를 그것을 소유하는 저장소 경로에 바인딩합니다. |
| active-ws     | `lib/document_validation.py`                 | Basis: ws consumer. 프로파일로 선택된 문서 하나를 검증합니다. |
| active-ws     | `lib/document_invocation.py`                 | Basis: ws consumer. 같은 현재 문서 경로와 텍스트에 대한 파싱·검증 결과를 계약 및 역사 검사 사이에 전달합니다. |
| active-ws | `lib/document_scope.py` | Basis: ws consumer. 한 changed 검증 실행의 문서·파싱 색인과 변경/역참조/소유 package 범위를 공유하며, 검증 결과를 저장하거나 재사용하지 않습니다. |
| active-ws     | `lib/document_content.py`                    | Basis: ws consumer. 두 검증기가 함께 쓰는 섹션, 날짜, 네이티브 헤더 기본 요소를 공유합니다. |
| active-ws     | `lib/semver_rules.py`                        | Basis: ws consumer. Frontmatter schema에서 문서·계약의 숫자 판본 문법을 읽습니다. 제품과 과거 판본의 SemVer 우선순위 비교에서는 빌드 메타데이터를 제외합니다. |
| active-ws     | `lib/template_assets.py`                     | Basis: ws consumer. 등록된 템플릿 애셋 하나를 그 프로파일 계약에 대해 검증합니다. |
| active-ws     | `lib/document_lifecycle.py`                    | Basis: ws consumer. 라이프사이클 타입과 스냅숏 모듈을 재노출하는 공개 라이프사이클 서페이스입니다. |
| active-ws     | `lib/lifecycle_types.py`                       | Basis: ws consumer. 공유 라이프사이클 문서 및 진단 값 타입입니다. |
| active-ws     | `lib/lifecycle_snapshot.py`                    | Basis: ws consumer. 현재 ADR, Incident Package, WIP 스냅숏 불변량입니다. |
| active-ws | `lib/task_effective.py` | Basis: ws consumer. 공통 Task 상태와 수용 증거를 폐쇄 실패로 읽고, 유효한 Task에서 Spec/Plan 부모 상태 요약을 계산합니다. |
| active-ws | `lib/prospective_authority.py` | Basis: ws consumer. `lib/task_effective.py`가 소비하는 비교기로, Task 증명 이후 Spec 또는 Plan 권한이 바뀌었는지 판정합니다. |
| active-ws | `lib/release_secret_baseline.py` | Basis: ws consumer. `release-prep`의 `setup/prepare-release-template.sh`가 실제 제외한 tracked regular 유지보수 파일의 검토된 비기밀 finding만 preview baseline에서 제거합니다. 남는 파일·미확인 경로·기밀 finding은 거절하며 소스 baseline과 scanner 설정은 보존합니다. 생성 baseline의 정합성은 소스 standalone 검사의 성공을 뜻하지 않습니다. |
| active-ws | `lib/task_evidence.py` | Basis: ws consumer. Task 검증·수용 증거 표, 실패 해결 귀속, 다른 Task의 Check 참조, 보존된 시작 상태를 읽는 공유 증거 파서입니다. |
| active-ws | `lib/task_resolution.py` | Basis: ws consumer. 6세대 Task의 구조화된 동일 Task 해소 영수증에서 원래 관측과 이후 PASS·검토 증거의 범위, 순서, Git 보존 여부를 검증합니다. |
| active-ws | `lib/pending_merge_parent.py` | Basis: ws consumer. 실제 단일 `MERGE_HEAD`를 보존하고, `HEAD`에 없으면서 들어오는 부모와 바이트·모드가 같은 일반 문서에만 기존 이력과 상태를 연결합니다. |
| active-ws | `lib/windows_regular_file.py` | Basis: ws consumer. Windows NTFS의 reparse point 및 다중 링크를 거절하고 부모와 파일 핸들을 고정하여 워크스페이스 아이덴티티와 병합 근거를 읽습니다. |
| active-ws | `lib/windows_process_job.py` | Basis: ws consumer. Windows 검증 자식이 Job Object에 들어간 후에만 실행되도록 하고 종료 시 하위 프로세스를 정리합니다. |
| active-ws | `lib/task_status_sync.py` | Basis: ws consumer. Task에서 도출한 Spec/Plan 상태를 기본 미리보기로 표시하고, 명시적 `--write`에서 두 부모 문서의 status 필드만 갱신하는 범위 제한 CLI 구현입니다. |
| active-ws     | `lib/approval_text.py`                         | Basis: ws consumer. 승인 지시 칸에 들어간 검사 결과나 역할 문자열을 사용자 지시가 아닌 것으로 거부합니다. 동의를 인증하지는 않습니다. |
| active-ws     | `lib/form_generations.py`                      | Basis: ws consumer. Spec·Plan·Task 양식 세대의 단일 제목 대응표와 세대 상수를 소유하며, generation-8 문서를 generation-7 판독기 시야로 투영합니다. |
| active-ws     | `lib/form_generation_nine.py`                  | Basis: ws consumer. generation 9에서 열이 바뀌는 Task·Plan 표와 동결된 generation-8 패키지를 소유하며, generation-9 문서를 generation-8 표 시야로 투영합니다. |
| active-ws     | `lib/form_generation_eleven.py`                | Basis: ws consumer. generation 11의 공통 역할 core Spec·Plan·Task 양식, 동결된 generation-10 양식 사본과 그 digest를 소유하며, generation-11 문서를 generation-10 제목·표 시야로 투영합니다. |
| active-ws     | `lib/task_generation9.py`                      | Basis: ws consumer. generation-9 Task의 Results를 실제 실행 후보 커밋·명령·exit에 묶고, 수용 판정자와 열린 FAIL 옆의 수용, 취소·not-required 기준의 재배정 소유자를 검사합니다. |
| active-ws     | `lib/plan_promotion.py`                        | Basis: ws consumer. generation-9 Plan의 승격 행(출처·대상 문서·검증)을 승격 계획의 작성 원본으로 읽고, 통합 Task 영수증 행이 같은 승격 ID·대상·존재하는 대상 커밋·검증 결과·판정자를 갖는지 대조합니다. |
| active-ws     | `lib/lifecycle_transitions.py`                 | Basis: ws consumer. 변경된 거버넌스 문서의 상태를 `HEAD`에서 선언한 상태와 비교하고, 어떤 프로파일 전환도 선언하지 않은 이동을 거부합니다. |
| active-ws     | `lib/lifecycle_task_transitions.py`            | Basis: ws consumer. 변경된 Task가 `HEAD` 대비 발급한 Execution Item, 종료 상태, 완료 수용 기준을 바꾸지 않았는지 판정합니다. |
| active-ws     | `lib/lifecycle_events.py`                      | Basis: ws consumer. 상태 이동이 Registry 전이 사건이 선언한 front matter 키만 바꾸고 그 증거를 남겼는지, 내용이 바뀐 거버넌스 문서가 `version`을 올렸는지 판정합니다. |
| active-ws     | `lib/registry_transition_events.py`            | Basis: ws consumer. 프로필 `transition_events`의 간선이 `transitions`와 같고 각 사건이 행위자·선행 조건·변경 키·증거를 갖는지 읽으며, 행위자가 `.agents/roles/`의 역할인지 확인합니다. |
| active-ws     | `lib/release_projection.py`                  | Basis: ws consumer. `PROJECT_TEMPLATE_RELEASE_SOURCE`가 명시된 릴리스 브랜치에서 정확한 `origin/dev` 커밋의 엄격한 릴리스 미리보기를 임시 로컬 복제본에 재생성하고, 전체 결과를 `origin/main` 기반 후보 인덱스의 경로·바이트·모드·심볼릭 링크와 비교합니다. 원본 저장소의 문서·인덱스·참조를 변경하지 않으며 승인이나 소스 QA를 증명하지 않습니다. |
| active-ws     | `lib/document_identity.py`                     | Basis: ws consumer. 문서 계약 검증과 라이프사이클 검증이 소비하는, 레지스트리 기반의 공유 문서 아이덴티티 리졸버와 결정적 아이덴티티 진단입니다. |
| active-ws     | `lib/project-template-identity.sh`             | Basis: ws consumer. `DESIGN.md` 플레이스홀더나 체크아웃 디렉터리 이름에 의존하지 않고 재사용 가능한 베이스 템플릿과 파생 프로젝트를 구분하는 매니페스트 기반 셸 어댑터입니다. |
| active-ws     | `lib/project_template_identity.py`             | Basis: ws consumer. setup, 릴리스, 검증 호출자가 사용하는 import 전용의 엄격한 schema-v1 워크스페이스 아이덴티티 로더이자 원자적 비교 후 교체(compare-and-swap) 전환 API입니다. |
| active-ws     | `lib/markdown_links.py`                        | Basis: ws consumer. cross-link와 라이프사이클 검사가 공유하는, 괄호 짝을 인식하는 인라인 및 참조 스타일 Markdown 링크 추출용 공유 파이썬 헬퍼입니다. |
| active-ws     | `lib/stack-discovery.sh`                       | Basis: ws consumer; CI consumer; derived-project conditional value. 활성 스택 매니페스트, 의존성 매니페스트, Dockerfile, JavaScript 패키지 매니저를 탐색하는 공유 셸 헬퍼입니다. |
| active-ws     | `lib/stack_discovery.py`                       | Basis: ws consumer; derived-project conditional value. 하드코딩된 앱 디렉터리 없이 활성 스택 매니페스트와 루트를 탐색하는 공유 파이썬 헬퍼입니다. |
| active-ws     | `lib/test_impact.py`                           | Basis: ws consumer through validation_impact.py. 변경된 `scripts/`·`tests/` Python·shell 파일에서 import·경로·`-m` 호출 closure를 따라 영향받는 contract test 모듈을 고릅니다. 삭제·비 Python 경로·selector와 runner 변경·도달 테스트 없음은 None으로 전체 회귀를 유지합니다. |
| active-ci     | `lib/commit_contract.py`                       | Basis: ci consumer. Commitizen 설정의 단일 문법, 생성된 Git 예외, breaking footer를 릴리스 소비자에 전달합니다. |
| active-ws     | `qa/format-code-style.sh`              | Basis: ws consumer. 읽기 전용 `ws validate` 밖에서, `ws format`을 통해 저장소를 변경하는 포맷/수정 훅을 실행합니다. |
| active-ws     | `setup/setup-environment.sh`              | Basis: ws consumer; derived-project conditional value. `ws setup`으로 도구를 설치하거나 파일을 쓰지 않고, 핵심 거버넌스 런타임, 선택된 프로파일 검증 런타임, 명시적 워크플로, 리뷰/게시, docs/lint, 보안, 스택 조건부 전제 조건 상태와 `.env` 키 커버리지를 보고합니다. |
| active-ws     | `setup/validation-env.py`                 | Basis: ws consumer. `ws env`가 호출하는 [Environment Readiness](../docs/00.workspace/05.environment/0001-environment-readiness.md)의 검증 환경 명령입니다. Linux와 Windows에서 해시 고정 Python 도구의 설치·갱신·삭제를 지원합니다. |
| active-ws | `setup/windows_toolset_lifecycle.py` | Basis: ws consumer through Windows toolset dispatch. 소유권·ACL·잠금을 확인하고 Windows 도구 갱신과 삭제를 복구 가능한 트랜잭션으로 처리합니다. |
| active-ws     | `setup/windows_validation_env.py` | Basis: ws consumer. Windows에서 보호된 ACL과 잠금을 확인한 뒤 해시 잠금된 Python 도구를 최초 설치하며, 검증 실행 중 경로와 잠금을 유지합니다. |
| active-ws     | `validation/readiness.py`              | Basis: ws consumer and documented direct governance use. 모듈들이 제공하는 준비도 검사를 세 개의 명시적 명령 뒤에 조합하고, DESIGN.md 초기화를 소유합니다. |
| active-ws     | `validation/docs_scan.py`              | Basis: ws consumer. 준비도 검사가 기반으로 삼는 저장소 스캔 기본 요소를 공유합니다. |
| active-ws     | `validation/docs_inventory.py`         | Basis: ws consumer. README 색인, Documents 표, 템플릿 인벤토리를 검증합니다. |
| active-ws     | `validation/docs_topology.py`          | Basis: ws consumer. docs 디렉터리, 스테이지, 패키지 토폴로지를 검증합니다. |
| active-ws     | `validation/docs_links.py`             | Basis: ws consumer. 문서 링크 대상, 경로 레이블, import 경로를 검증합니다. |
| active-ws     | `validation/docs_ownership.py`         | Basis: ws consumer. `WORKSPACE-GOVERNANCE-OWNERSHIP` 계약과 1.0.1 워크스페이스 상대경로 경계를 검증합니다. |
| active-ws     | `validation/docs_relations.py`         | Basis: ws consumer. `fast`와 일반 문서 `changed`의 `document-relations` 리프는 Requirement와 Architecture의 담당 관계를 대조하고, 규범 관계에 쓰인 보관 문서나 대체된 권위를 거부합니다. 넓은 범위의 `doc-readiness`도 같은 관계 검사를 실행합니다. `--consumers <요구사항 ID>`는 Spec Criteria에서 파생한 Spec 소비자를, `--propagation <artifact ID>`는 변경이 닿는 현재 문서를 출력합니다. 선언되지 않은 ID나 필수 인자 누락은 오류로 종료합니다. |
| active-ws     | `validation/docs_vocabulary.py`        | Basis: ws consumer. Repository Vocabulary의 Term ID·용어가 공통·로컬 표 전체에서 한 번만 정의되고, 공통 행의 계약 판본과 Not to Confuse의 Term ID가 맞는지 읽기 전용으로 검사합니다. |
| active-ws     | `validation/docs_ledger.py`            | Basis: ws consumer. Registry의 채택 원장(`contract_adoptions`, `retention_mode`)과 Stage 99 README의 생성 표, 본문의 판본 사본, Documentation Protocol 5절의 stage별 보존 방식이 같은지 읽기 전용으로 검사합니다. |
| active-ws     | `validation/evaluation_records.py`     | Basis: ws consumer. `.agents/evaluations` 기록의 `record_type`, SemVer `version`, `sha256:` 형식과 형제 기록을 가리키는 digest가 실제 바이트와 맞는지 읽기만 하며 검사합니다. |
| active-ws     | `validation/docs_prose.py`             | Basis: ws consumer. 문서 언어, 표 형태, 문구 위생을 검증합니다. |
| active-ws     | `validation/readme_index.py`           | Basis: ws consumer. README Documents 표의 직접 구성원 선택, 행 렌더링, 빈 상태 행을 생성기·기록 초기화·색인 검사가 함께 쓰도록 제공합니다. |
| active-ws     | `validation/spec_evidence.py`          | Basis: ws consumer. Stage 03 패키지 완전성, 추적성, 현재 Task 분류와 완료 증거를 검증합니다. |
| active-ws     | `validation/transitions.py`            | Basis: ws consumer. 변경된 거버넌스 문서에서 선언되지 않은 상태 이동을 보고하는 `lifecycle-transitions` 구성원을 소유합니다. 명시된 릴리스 소스 입력은 정확한 생성 결과가 증명된 경우에만 릴리스 변환을 허용하며, 입력이 없으면 일반 비교를 유지합니다. |
| active-direct | `docs/update-doc-readme-index.sh`        | Basis: documented direct governance use. 문서 인벤토리가 바뀐 뒤 docs 상대 경로 README 색인을 갱신하는 direct command(직접 명령)입니다. |
| active-direct | `docs/derive-requirement-owners.py`      | Basis: documented direct governance use. Architecture Description의 Requirement Disposition에서 Requirement의 Verification Links 담당 열을 다시 생성하는 direct command(직접 명령)입니다. |
| active-direct | `docs/project-template-definitions.py`   | Basis: documented direct governance use. 모든 Registry 프로파일을 TemplateDefinition 스키마로 투영해 검사하고 계약 판본별 비교 digest를 출력하는 direct command(직접 명령)입니다. |
| active-direct | `docs/derive-adoption-view.py`           | Basis: documented direct governance use. Registry 채택 원장에서 Stage 99 README의 채택 표를 다시 생성하는 direct command(직접 명령)입니다. |
| active-ws     | `validation/documents.py`                      | Basis: ws consumer; documented direct governance use. `contracts`와 `cross-links` 명령을 통해 등록된 문서 구조, 아이덴티티, 링크 해석을 소유합니다. `contracts`는 레지스트리, 등록된 템플릿 애셋, 또는 선택된 거버넌스 경로를 검증합니다. `cross-links`는 엄격한 UTF-8 퍼센트 디코딩과 저장소 경계 확인으로 활성 문서와 네이티브 루트/프로바이더 서페이스의 저장소 내부 Markdown 링크를 검증합니다. 격리된 Actions checkout에서도 같은 저장소 경계로 실행하며 네트워크 대상이나 저장소 외부 파일은 읽지 않습니다. |
| active-direct | `validation/final_index_style.py`              | Basis: documented direct governance use. Final-index pre-commit 훅이 호출하는 direct command. Staged index와 설정을 기준으로 읽기 전용 스타일 검사를 실행합니다. |
| active-direct | `harness/protected-branch-push.py`            | Basis: documented direct governance use. pre-push 훅이 호출하는 direct command(직접 명령)입니다. 원격 ref가 `refs/heads/main` 또는 `refs/heads/dev`인 push와 그 두 브랜치의 삭제를 거부합니다. `main`과 `dev`는 병합된 PR로만 바뀝니다. |
| active-direct | `harness/install-push-guard.sh`               | Basis: documented direct governance use. 운영자가 한 번 실행하는 direct command(직접 명령)로, `pre-commit install`을 실행한 뒤 추적되는 `harness/git-hooks/pre-push`를 pre-commit의 `pre-push.legacy`로 연결합니다. pre-commit이 첫 ref만 넘기는 한계를 넘어 모든 push ref를 검사합니다. |
| active-direct | `validation/commit_message_exceptions.py`      | Basis: documented direct governance use. commit-msg 훅이 호출하는 direct command. Commitizen의 생성 메시지 접두사 예외를 정확한 Git 형태로 제한합니다. |
| active-direct | `validation/project_view.py`                   | Basis: documented direct governance use. 선택된 Spec Package와 Task를 읽기 전용으로 Project 제안 JSON에 투영하는 direct command; 저장소 파일은 변경하지 않습니다. |
| active-ws     | `validation/validate-code-style.sh`            | Basis: ws consumer; documented direct governance use. 기본 애플리케이션 스택을 도입하지 않고, 읽기 전용 `ws validate`를 통해 공백과 줄 끝을 검증합니다. |
| active-ws     | `validation/workspace_shell_tokens.py` | Basis: ws consumer. 셸과 텍스트 줄을 경로 검증기가 확인하는 워크스페이스 경로 토큰으로 파싱합니다. |
| active-ws     | `validation/workspace_python_values.py` | Basis: ws consumer. 모듈을 실행하지 않고 파이썬 경로 표현식과 선언된 범위 쓰기를 평가합니다. |
| active-ws     | `validation/workspace_python_calls.py` | Basis: ws consumer. 파이썬 싱크 호출과 표현식 호출을 등록된 출력 경로에 대해 검증합니다. |
| active-ws     | `validation/workspace_python_statements.py` | Basis: ws consumer. 파이썬 문장을 순회하며 등록된 출력 트리를 벗어나는 경로 쓰기를 보고합니다. |
| active-ws     | `validation/workspace_paths.py` | Basis: ws consumer. 추적되는 참조, 선택된 워크스페이스 트리, Stage 00 거버넌스 토폴로지를 검증합니다. |
| active-ws     | `validation/workspace_constants.py` | Basis: ws consumer. 워크스페이스 하위 명령들이 공유하는 워크스페이스 경로 요구 사항, 허용 접두사, 등록된 `.workspace/**` 리프, 시크릿 패턴을 보관합니다. |
| active-ws     | `validation/workspace_portability.py` | Basis: ws consumer. 파일시스템 간 체크아웃에 안전하지 않거나 까다로운 저장소 경로를 보고합니다. |
| active-ws     | `validation/workspace_inventory.py` | Basis: ws consumer. 추적되는 모든 스크립트가 하나의 인벤토리 행, 하나의 보유 근거, 하나의 활성 소비자를 갖도록 강제합니다. |
| active-ws     | `validation/workspace_version_drift.py` | Basis: ws consumer. 워크플로, 매니페스트, 컨테이너 파일 전반에 선언된 Node, Python, Docker 버전을 비교합니다. |
| active-ws     | `validation/workspace_examples.py` | Basis: ws consumer. 예제 서페이스를 수용 원장(admissions ledger)에 맞추고, 수용되지 않은 예제 경로를 거부합니다. |
| active-ws     | `validation/workspace_containers.py` | Basis: ws consumer. 파생 스택이 선언한 경우 활성 Dockerfile과 compose 파일을 검증합니다. |
| active-ws     | `validation/workspace_distribution.py` | Basis: ws consumer. 릴리스 템플릿 서페이스를 허용된 배포 파일과 스켈레톤 가이드로 제한하고, dev 평가 기록과 인코딩된 홈 경로를 거부합니다. |
| active-ws     | `validation/workspace.py`                      | Basis: ws consumer and documented direct governance use; release-prep and strict-distribution consumer; derived-project conditional value. 명시적 명령을 통해 워크스페이스 계약 디스패치, 경로 안전성과 시크릿 안전 진단, 예제 수용, 이식성 경고, 스크립트 인벤토리, 버전 드리프트, 컨테이너 검사, 릴리스 배포를 소유합니다. |
| active-ws     | `validation/validate-derived-activation.sh`    | Basis: ws consumer. `ws validate-derived`로 부트스트랩 이후의 엄격한 파생 프로젝트 활성화 검사를 실행합니다. 명시적 파생 아이덴티티, 전체 검증, GitHub 메타데이터 플레이스홀더를 포함합니다. |
| active-ws     | `validation/delivery.py`                       | Basis: ws consumer. 모듈들이 제공하는 워크플로 및 메타데이터 검사를 두 개의 명시적 명령 뒤에 조합합니다. |
| active-ws     | `validation/delivery_scan.py`                  | Basis: ws consumer. 배포(delivery) 검사가 기반으로 삼는 워크플로 파일과 경로 기본 요소를 공유합니다. |
| active-ws     | `validation/workflow_shape.py`                 | Basis: ws consumer. 워크플로 파일 하나의 이벤트, 브랜치, 권한, 단계를 검증합니다. |
| active-ws     | `validation/workflow_roles.py`                 | Basis: ws consumer. 고정된 워크플로 인벤토리 없이 워크플로 아이덴티티를 도출하고, 안정적인 필수 증거 레인 이름을 보존하며, 중복된 의미적 목적을 거부합니다. |
| active-ws     | `validation/workflow_phase.py`                 | Basis: ws consumer. PR 품질, 수동 애플리케이션 검증, Gitleaks 및 예약/수동 보안 실행의 도달 가능성과 실패 전파를 검증합니다. |
| active-ws     | `validation/repo_metadata.py`                  | Basis: ws consumer. PR 템플릿 커버리지 문구, 인간 승인 문구, 보호된 브랜치 안전성, 파생 플레이스홀더를 포함해 워크플로가 아닌 GitHub 메타데이터 서페이스를 검증합니다. |
| active-ws     | `validation/cli.py`                            | Basis: ws consumer. validate 인자 파싱, 안정적인 프로파일 헤더와 진단, 프로세스 종료 상태의 유일한 소유자입니다. |
| active-ws     | `validation/profiles.py`                       | Basis: ws consumer. 불변 검증 리프, `fast`, `task`, `full`, `release`, `regression`, `lint-format` 멤버십, 선택된 프로파일 도구 확인, 정규화된 리프 아이덴티티, 루트 고정 실행, `/dev/null` 표준 입력, 조기 실패/집계 의미론을 소유합니다. |
| active-ci     | `validation/plan_contract.py`                  | Basis: ci consumer. 하나의 PR plan에 base, stage, candidate HEAD와 선택된 리프·도구·애플리케이션 적용 여부를 묶어 소비자 입력을 검증합니다. `gate-timing` 로그는 계획, 설치, 검증 시간과 반환된 리프 종료 코드를 관측합니다. |
| active-ws     | `validation/index_snapshot.py`                 | Basis: ws consumer through validation_impact.py. 최종 index의 regular blob·mode·refs와 공개 GitHub 저장소 identity를 격리된 snapshot에 보존하고 검증 중 원본 index의 staged tree 변경(`git status`의 stat cache 갱신만은 허용) 및 snapshot 외부 읽기를 거부합니다. 원격 설정이나 자격증명은 복사하지 않습니다. |
| active-ws     | `validation/validation_impact.py`              | Basis: ws consumer and documented direct validation use. Author의 worktree, commit의 staged index tree, PR의 checkout 후보를 각 단계의 입력으로 삼아 변경 경로·부모 관계·삭제·이름 변경의 영향을 정규 리프에 매핑합니다. 알 수 없는 영향은 적용 가능한 범위로 확대하거나 명시적으로 실패합니다. |
| active-ws     | `validation/affected_tests.py`                 | Basis: ws consumer through profiles.py. Author 단계 변경 계획을 같은 `--base`로 다시 계산해 `affected-contract-tests` 구성원으로 그 계획의 테스트 모듈만 실행합니다. 모듈이 없는 계획은 빈 통과가 아니라 오류입니다. |
| active-ws     | `validation/validation_prettier.py`            | Basis: ws consumer. 로컬 훅의 고정 버전과 추적된 JSON·JavaScript·TypeScript 파일의 읽기 전용 Prettier 검사만 소유합니다. |
| active-ws     | `validation/runtime.py`                        | Basis: ws consumer; documented direct governance use. 모듈들이 제공하는 런타임 검사를 네 개의 명시적 명령 뒤에 조합합니다. |
| active-ws     | `validation/runtime_scan.py`                   | Basis: ws consumer. 검사들이 기반으로 삼는 런타임 경로, 설정, 프로바이더 기본 요소를 공유합니다. |
| active-ws     | `validation/runtime_contracts.py`              | Basis: ws consumer. 네이티브 프로바이더 설정, 모델 정책, 매니페스트 인벤토리, 결정적 어댑터 프로젝션을 검증합니다. |
| active-ws     | `validation/runtime_boundaries.py`             | Basis: ws consumer. 폐기되었거나 금지된 프로바이더 또는 하니스 서페이스를 검증합니다. |
| active-ws     | `validation/skill_quality.py`                  | Basis: ws consumer. 거버넌스된 Skill 메타데이터, 권위 경로, 크기를 검증합니다. |
| active-ws     | `lib/commonmark_state.py` | Basis: ws consumer. 블록, 참조, 인라인, 프로젝션 단계가 공유하는 CommonMark 문법 상수와 파서 상태 레코드를 보관합니다. |
| active-ws     | `lib/commonmark_containers.py` | Basis: ws consumer. CommonMark 블록 단계를 위해 컨테이너 블록(목록 항목, 인용 블록, 펜스, HTML 블록)을 스캔합니다. |
| active-ws     | `lib/commonmark_references.py` | Basis: ws consumer. 여러 줄 레이블, 대상, 제목을 포함해 CommonMark 블록 단계 전반의 링크 참조 정의를 스캔합니다. |
| active-ws     | `lib/commonmark_blocks.py` | Basis: ws consumer. CommonMark 블록 단계를 실행하고, 이후 단계가 소비하는 블록 프로젝션과 인라인 세그먼트 레코드를 만듭니다. |
| active-ws     | `lib/commonmark_inline.py` | Basis: ws consumer. CommonMark 인라인 단계(코드 스팬, 링크, 자동 링크, 엔티티, 보호 스팬 색인)를 실행합니다. |
| active-ws     | `lib/commonmark_projection.py` | Basis: ws consumer. 블록 및 인라인 단계로부터 조합되어 거버넌스 검증이 읽는 문서 수준 Markdown 프로젝션을 만듭니다. |
| active-ws     | `validation/root_router_contracts.py`          | Basis: ws consumer. `runtime.py doc-governance`가 노출하는 정확한 루트 라우터, 폴더 `AGENTS.md` 라우터, 프로바이더 오버레이, 활성 권위 링크, 중복 거버넌스 진단을 소유합니다. |
| active-ws     | `validation/root_router_specs.py`      | Basis: ws consumer. `root_router_contracts.py`가 검사하는 루트·provider router의 H1, 역할 줄, 필수 링크, 절별 링크와 경로, 금지 토큰, 줄 예산 데이터를 담습니다. |
| active-ws     | `validation/claude_permissions.py`     | Basis: ws consumer. `runtime_contracts.py`가 정확히 일치를 검사하는 Claude 프로젝트 권한 기준선(allow·ask·deny)입니다. 사용자의 Git 전달 상시 위임과 그 밖의 거부 규칙을 담습니다. |
| active-ci     | `qa/run-producer-tests.py`             | Basis: CI consumer; pre-push & derived-project Producer runner. 루트 Producer 8개 모듈의 계층별 테스트(`unit`/`ntfs`/`sacl`/`all`)와 단일 패스 Cobertura 커버리지(`--coverage --threshold`) 및 네이티브 Windows 번들 회귀(`--tier bundle`)를 단일 정의로 실행합니다. |
| active-ci     | `qa/validate-security.sh`              | Basis: CI consumer; derived-project conditional value. 명시적인 로컬/Security CI 시크릿 스캐너 구성 가드레일, 출력이 정제된 집중 시크릿 스캔, 변경된 거버넌스/런타임 파일 스캔, CI에서 폐쇄 실패하는 활성 스택 SAST 검사를 실행합니다. |
| active-ws     | `ws.sh`                             | Basis: ws consumer. 통합 워크스페이스 명령 진입점입니다. |

###### Direct Commands

이 직접 명령들은 문서화된 범위의 작업에만 사용합니다. `bash scripts/ws.sh validate`는
표준적인 읽기 전용 전체 검사이며, 매 호출은 오래 걸리는 검증기들 앞에서
selected-profile prerequisite 검사를 수행합니다. `task` 프로파일은 schema engine을 요구하지 않으며, `task`, `full`, `release`는 `detect-secrets-hook`을
요구합니다. 템플릿 유지 보수의 `regression` 계약 테스트는 Python `jsonschema==4.10.3`과
`PyYAML==6.0.1`을 추가로 요구합니다. `full`과 릴리스 스켈레톤의 `release`는 유지 보수
계약 테스트를 실행하지 않으므로 이 모듈이 필요하지 않습니다. `ws setup`은 이
전제 조건을 보고만 하며 설치하지 않습니다. `pre-commit`은 그 명시적 워크플로가 호출될 때만 필요합니다. full
프로파일은 거버넌스된 `security.py` 시크릿 스캔과 의존성 감사를 소유합니다.
Producer 반입에서 검토한 출처·무결성 해시와 작업 식별자는 전체 파일 SHA-256,
저장소 상대 경로, 줄 번호, 탐지 유형 및 스캐너 지문이 모두 일치할 때만
이 검사에서 오탐으로 분류합니다. 두 파일도 전체 스캔하며, 승인되지 않은
탐지와 기대 탐지 누락은 실패합니다. 기준선과 독립 pre-commit 훅은 변경하지 않습니다.
release 프로파일은 준비된 스켈레톤 위에서 현행 표면 리프들을 유지합니다. 엄격한 배포(distribution) 검증은
별도의 검사로 남습니다. `bash scripts/ws.sh format`과 포매터/수정 pre-commit
훅은 명시적 의도와 결과 diff 검토가 있을 때만 변경할 수 있습니다.
`bash scripts/qa/validate-security.sh`는 범위가 정해진 별도의 CI 래퍼 증거로
실행합니다. 그 래퍼는 `ws validate`에 조용히 삽입되지 않습니다.

| Command                                                       | Use                                                                                                                                                                                |
| :------------------------------------------------------------ | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bash scripts/ws.sh validate --profile changed --base <sha> --stage author\|commit\|pr [--plan] [--format text\|json]` | 실제 Git 기준 커밋과 단계별 후보에서 정규 리프를 선택합니다. `author`는 worktree, `commit`은 설정까지 포함한 정확한 staged index tree(pre-commit 개별 markdown/yaml/shell 훅 중복 제거), `pr`은 checkout된 후보와 HEAD commit(파생 Producer 전용 변경 경량화 포함)을 입력으로 삼습니다. `--plan --format json`은 선택 이유·도구와 `candidate`, `application_required`를 출력합니다. 기본 `bash scripts/ws.sh validate`는 `full`입니다. |
| `bash scripts/ws.sh env doctor` / `install\|update\|remove [--apply]` / `cleanup [--apply]` | 작업 공간 도구를 진단·설치·갱신·제거합니다. Linux의 `cleanup`은 이전 격리 실행의 소유 잔여물을 정리합니다. 변경은 `--apply`에서만 실행됩니다. |
| `bash scripts/ws.sh validate --profile regression` | 템플릿 유지 보수의 전체 계약 회귀 테스트를 구현 authoring 수용에서 한 번 실행합니다. `full`은 현행 저장소 표면 검증을 담당합니다. |
| `bash scripts/ws.sh validate --profile lint-format --base <40-hex-commit>` | 배포 직전의 고정된 기준 커밋부터 현재 HEAD까지 공백 diff를 검사하고, 추적 Markdown lint·YAML lint·ShellCheck·Python 형식(`ruff format --check`)·Python 정적 린트(`ruff check`)·고정 버전 Prettier를 읽기 전용으로 실행합니다. 선택된 도구나 정확한 포매터 버전이 없으면 실패합니다. |
| `python3 scripts/validation/final_index_style.py` | staged candidate와 설정을 읽기 전용으로 검사(공백, `ruff format --check`, `ruff check`, Prettier)하는 pre-commit hook의 direct command입니다. 실패하면 명시적 `bash scripts/ws.sh format`으로 수정하고 변경을 검토한 뒤 다시 staging합니다. |
| `python3 scripts/harness/protected-branch-push.py` | pre-push 훅이 호출하는 direct command로, `main`-only GitHub Flow의 보호 브랜치 `main`으로 향하는 직접 push와 삭제를 거부합니다. 실패하면 작업 브랜치로 push하고 PR을 통해 병합합니다. |
| `bash scripts/harness/install-push-guard.sh` | 추적되는 `scripts/harness/git-hooks/pre-push`를 pre-commit의 `pre-push.legacy`로 연결한 뒤 `pre-commit install`을 실행하는 direct command입니다. 모든 push ref를 검사합니다. |
| `python3 scripts/validation/commit_message_exceptions.py <commit-msg-file>` | Commitizen의 commit-only 생성 메시지 예외를 동일한 `.cz.toml` 형태로 제한하는 commit-msg hook direct command입니다. |
| `python3 scripts/validation/project_view.py --spec docs/03.specs/<package>/spec.md [--issue-metadata <file>]` | 현재 로컬 Spec·Task의 유효 상태와 선택적 Issue priority를 읽기 전용 Project 제안 JSON으로 출력합니다. |
| `python3 scripts/harness/validate-handoff.py` | `prepare-brief`는 검토용 브리핑 초안을 만들고, `create`·`accept`·`check-brief`는 현재 요청·브리핑과 Task 상태를 확인합니다. 수신자의 현재 사람 승인 비교는 별도입니다. 세부 입력은 [인계 계약](../.agents/prompts/agent-handoff.md)을 따릅니다. |
| `python3 scripts/harness/native-request-brief.py hook --provider codex` / `--provider claude` | 실제 UserPromptSubmit JSON을 stdin으로 받아 private 현재 요청과 공용 절차의 context를 반환합니다. 명시적 수동 intake는 기존 validate-handoff를 사용하며 context 반환을 사용자 표시로 간주하지 않습니다. |
| `bash scripts/harness/collect-context.sh` | 운영자가 명시적으로 저장소 코드를 실행하기로 선택한 뒤에만 편집(redact)된 로컬 진단 번들을 수집합니다. 호스팅된 실패 실행 진단은 대신 허용목록(allowlist)에 있는 이벤트 메타데이터를 게시합니다. |
| `python3 scripts/harness/parallel-dispatch.py run <run.json>` | Task의 작업 단위(명령 또는 Claude Code·Codex native worker)를 각자의 worktree에서 병렬 실행하고 lease·fencing·취소를 적용한 뒤, 수락된 결과를 통합 worktree에서 한 번 검사합니다. 호출자 트리는 바꾸지 않고 통합 patch만 남깁니다. |
| `python3 scripts/qa/redact-diagnostics.py < INPUT` | 표준 입력으로 명시적으로 선택된 로컬 진단 스트림을 편집(redact)하고, 안전한 출력을 만들 수 없으면 폐쇄 실패(fail closed)합니다. |
| `python scripts/qa/run-producer-tests.py --tier unit\|ntfs\|sacl\|all\|bundle [--sacl] [--coverage --threshold 75]` | 로컬 개발(`--tier unit` ~1초, `--tier ntfs` ~4초), `pre-push` 훅, 그리고 `ci-global.yml`의 `windows-producer` 잡이 공유하는 단일 Producer 테스트·커버리지 러너입니다. |
| `python3 scripts/qa/contract-shards.py [--jobs <n>]` | `regression` 프로필과 같은 계약 테스트 집합을 병렬로 빠르게 사전 점검합니다. 묶음별 결과·최종 상태·가져오기 실패·합계를 보고하며, 권위 있는 판정은 프로필의 leaf입니다. |
| `python3 scripts/validation/readiness.py tdd-coverage [--fail-on-missing] [--tasks-dir PATH]` | Stage 03의 현재 Task를 변경 종류와 상태별로 요약합니다. `--fail-on-missing`은 잘못된 분류, 현재 승인된 Spec·Plan이 없는 완료, 필수 증거 누락을 거부합니다. 유효한 초안은 대기로 표시합니다. 완료된 동작(behavior) Task에는 RED·GREEN·REFACTOR, 문서·기계적 변경 Task에는 자동 검사 PASS를 요구합니다. |
| `bash scripts/docs/update-doc-readme-index.sh <docs-relative-dir>` | 선택된 docs-상대 경로 README의 기존 `## Documents` 절만 결정적으로 교체합니다. 다른 모든 바이트, 등록된 소유권/상태 행, 두 번째 실행이 무동작(no-op)이 되는 성질을 보존합니다. 숨김 및 복구 아티팩트는 제외됩니다. |
| `python3 scripts/docs/derive-requirement-owners.py` | Architecture Description의 Requirement Disposition 표에서 Requirement의 Verification Links 담당 열만 다시 쓰고, 남은 어긋남을 보고합니다. 다른 열과 행은 바꾸지 않습니다. |
| `python3 scripts/docs/project-template-definitions.py` | 모든 Registry 프로파일을 TemplateDefinition 스키마로 투영해 검사하고, 다른 저장소와 비교할 계약 판본별 의미 투영 digest와 채택된 공통 문서 계약의 정규화 digest를 출력합니다. Python `jsonschema==4.10.3`이 필요합니다. |
| `python3 scripts/docs/derive-adoption-view.py` | Registry의 `contract_adoptions`에서 Stage 99 README의 채택 표만 다시 쓰고, 남은 어긋남을 보고합니다. |
| `python3 scripts/harness/render-provider-projections.py --check` | 쓰기 없이 공통 역할 의도와 양쪽 provider 매니페스트로 렌더링된 모든 Claude와 Codex 역할·Skill 어댑터 바이트를 비교합니다. `--write`는 승인된 유지 보수 변경에서만 사용하고, 생성된 전체 diff를 검토합니다. `--derive-intake`는 `release-prep`이 복사한 미리보기 안에서만 사용합니다. |
| `python3 scripts/harness/correction-loop.py observe --check '<command>' --task <TSK-ID> [--guard PATH] [--max-corrections N]` | 이름이 지정된 검사에 대해 보정 루프(correction-loop) 반복을 한 번 실행하고 continue(종료 코드 1), stop(종료 코드 2), 또는 resolved(종료 코드 0)를 반환합니다. 자신이 실행하는 반복들에 명시된 반복 한도, 반복 실패 식별자, 정체(stagnation), 취소 중단을 적용합니다. `--guard`는 선언된 검사-정의 경로가 변경되면 루프를 종료시킵니다. 자신이 실행하지 않는 루프는 어떤 것도 제한하지 않으며, 그 상태는 기록이 아니라 일시적 지원(transient support)입니다. |
| `python3 scripts/harness/memory-store.py init --workspace-id <id>` / `put --memory-id <id> --tier <tier> --owner <role> --body-json <JSON> [--source <path>] --expected-revision <n> [--source-refs-json <JSON>]` / `read --task-ref <current-Task-ID> [--domain <id>] [--memory-id <id>]` / `read --history [--memory-id <id>]` / `backup` / `usage` | `init`만 공용 저장소를 생성합니다. 쓰기는 기대 개정·canonical 요청 digest·멱등성 결과·할당량을 원자적으로 검사하며 같은 key의 다른 의미는 거절합니다. 출처는 하나 이상 필요합니다. 일반 `--source`는 현재 파일을 해시하고, 선택적 `--source-refs-json` 전체 배열은 검토한 불변 출처 snapshot을 고정해 재시도하며 repo-file 경로와 `--source` 목록은 일치해야 합니다. 기본 조회는 실제 현재 Task ID를 요구하고 domain 기억은 명시적 domain도 요구하며, 이력 조회만 Task 인자를 면제합니다. 현재 출처 상태와 제외 이유를 보고하고 충돌·할당량 초과는 기존 본문을 보존합니다. `backup`은 검증한 고정 SQLite 백업 하나만 교체하며 restore CLI는 없습니다. journal·백업·임시 파일·인덱스를 포함한 4 GiB 예약은 동일 UID의 직접 쓰기나 OS quota가 아닙니다. |
| `python3 scripts/lib/memory_store_support.py` | 기억 CLI가 import하는 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. 검색·이관·용량 관리 작업은 위의 `memory-store.py` 명령을 사용합니다. |
| `python3 scripts/lib/memory_lifecycle.py` | 기존 기억 CLI가 import하는 수명 helper의 로딩만 확인합니다. 데이터 작업은 `memory-store.py`의 명시적 명령을 사용합니다. |
| `python3 scripts/lib/memory_retrieval.py` | 기억 CLI가 import하는 조회·검색 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. 조회와 검색은 `memory-store.py` 명령을 사용합니다. |
| `python3 scripts/lib/validation_env_support.py` | 실행 자원 관리 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. 도구 관리는 `bash scripts/ws.sh env` 명령을 사용합니다. |
| `python3 scripts/harness/session-capture.py collect` / `status` / `show --provider <p> --session <id>` / `withdraw --provider <p> --session <id> [--apply]` | 세션 수집 spool을 저장소에 한 번씩 반영하고, 세션별 완전성(`complete`·`partial`·`unavailable`)과 누락 구간을 보고하며, 한 세션의 정제된 기록을 `capture:<event_id>` 참조와 함께 보여 줍니다. `withdraw`는 기본이 미리보기이고 `--apply`에서만 그 세션 본문을 지우고 이후 수집을 거부합니다. 종료 hook 하나로 완전성을 판단하지 않습니다. |
| `python3 scripts/harness/session-analysis.py run` / `status [--effects]` / `candidates [--all]` / `cancel` / `decide --candidate <id> --to memory\|task\|rejected [--ref <r>] [--source <file>] [--expected-revision <n>] [--apply]` / `install-timer [--remove] [--apply]` | 기존 분석·상태·취소·timer 경로를 유지합니다. `decide` 미리보기는 현재 candidate revision을 보고하며, 모든 결정의 `--apply`는 검토한 `--expected-revision`을 요구합니다. memory 결정의 `--source`는 검토 기록이며 검토 revision·고정 요청/key·구조화한 출처 snapshot을 pending outbox에 기록한 뒤 DB 쓰기 잠금 밖에서 기억을 갱신하고 결과 revision을 기록합니다. 중단 후 같은 요청의 재시도는 기존 결과를 이어가고 수정된 후보의 옛 검토는 거절합니다. 후보·기억은 정책·승인·사용자 인수가 아닙니다. `install-timer` 미리보기는 capture 디렉터리를 생성하지 않고 현재 실행 파일의 `ExecStart`를 보여 줍니다. common root의 unit 이름·작업/데이터 경로, 기존 OnCalendar와 예산을 유지하며 `--apply`만 사용자 unit을 변경합니다. 설치 후 현재 실행 파일을 담은 worktree는 런타임 소비자이므로 후속 실행 경로 인계 없이 보관·삭제하지 않습니다. 별도 옛 checkout은 수정하지 않으며 P09가 새 일정·TTL을 추가하지 않습니다. |
| `python3 scripts/harness/session-analysis.py migrate [--apply]` | 기존 analysis DB의 schema 1→2 명시적 이관입니다. 기본 미리보기는 DB를 읽기 전용으로 열고 바이트·schema를 바꾸지 않습니다. `--apply`는 memory→analysis 잠금 순서와 pending 삭제 gate를 확인하고, 기존 candidate를 검증한 고정 `analysis.schema1.backup.sqlite3` 복구 사본을 만든 뒤 revision/outbox/schema를 한 트랜잭션으로 바꿉니다. 실패하면 트랜잭션을 rollback하며 일반 접근은 자동 이관하지 않습니다. 복구 사본은 명시 기억 삭제의 fence·정리 대상이며 새 논리 DB나 restore CLI가 아닙니다. |
| `python3 scripts/lib/session_analysis_support.py` | 분석 CLI가 import하는 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/platform_scheduler.py` | 3OS 스케줄러 어댑터 helper의 로딩 가능성만 확인하며 호스트 스케줄러를 변경하지 않습니다. |
| `python3 scripts/lib/question_budget.py` | Task 단위 질문 예산 원장 helper의 로딩 가능성만 확인하며 상태를 변경하지 않습니다. |
| `python3 scripts/lib/memory_state_guard.py` | 공유 메모리 상태 펜싱·목적 검사·TTL helper의 로딩 가능성만 확인하며 저장소를 변경하지 않습니다. |
| `python3 scripts/lib/memory_layout.py` | 공유 메모리 3DB 배치·충돌 방지 helper의 로딩 가능성만 확인하며 저장소를 변경하지 않습니다. |
| `python3 scripts/lib/native_parallel_coordinator.py` | 네이티브 병렬 WBS·쓰기 lease helper의 로딩 가능성만 확인하며 상태를 변경하지 않습니다. |
| `python3 scripts/harness/antigravity-hook-adapter.py` | 표준 입력으로 전달된 Antigravity hook JSON을 평가하고 native JSON 응답을 출력합니다. |
| `python3 scripts/lib/skill_discovery_guard.py` | 3개 공급자 스킬 발견 계약과 `.agents/skills` 정본 경계를 읽기 전용으로 검증합니다. |
| `python3 scripts/lib/selective_quality_gate.py` | 선택 품질 게이트·집계 판정 helper의 로딩 가능성만 확인하며 상태를 변경하지 않습니다. |
| `python3 scripts/lib/dependency_cooldown.py` | `.github/dependency-policy.json` 스키마와 의존성 대기 기간 판정 helper의 로딩 가능성만 확인합니다. |
| `python3 scripts/lib/provider_observability.py` | 3개 공급자 분위수·안전 운영 로그 helper의 로딩 가능성만 확인하며 상태를 변경하지 않습니다. |
| `python3 scripts/lib/cutover_readiness.py` | 파생 워크스페이스 전환 준비 검증 helper의 로딩 가능성만 확인하며 상태를 변경하지 않습니다. |
| `python3 scripts/lib/session_analysis_promotion.py` | 기존 분석 CLI가 import하는 승격 helper의 로딩만 확인합니다. 검토 결정과 재시도는 `session-analysis.py decide`를 사용합니다. |
| `python3 scripts/lib/session_analysis_effects.py` | 분석 CLI가 import하는 효과 보고 helper의 로딩만 확인하며 데이터는 읽거나 쓰지 않습니다. 보고는 `session-analysis.py status --effects`로 봅니다. |
| `python3 scripts/harness/memory-store.py query --query <text> --task-ref <current-Task-ID> [--tier <tier>] [--domain <id>] [--limit <n>] [--cursor <token>]` | 실제 Task 범위에 맞는 현재 기억만 요약 검색하며 domain 기억은 명시적 domain을 요구합니다. 기본 10건·최대 50건이며 본문 확장도 `read --task-ref <current-Task-ID> --memory-id <id>`를 사용합니다. 질의·필터·인덱스 세대가 달라진 cursor는 재검색합니다. 한글은 공백을 뺀 정규화 본문의 부분 문자열과 뒤쪽 조사 하나를 처리하며 두 음절보다 짧으면 거절합니다. candidate·withdrawn/superseded·expired·미해결 충돌·삭제·다른 범위·current가 아닌 출처는 기본 결과에서 제외하고 이유를 구분합니다. |
| `python3 scripts/harness/memory-store.py migrate --to-schema 3 [--apply]` / `reindex [--apply]` | 기본은 쓰기 없는 미리보기입니다. schema 3은 canonical 요청 결과와 내용 없는 삭제 tombstone을 기존 DB에 이관합니다. 필요한 대상에서 검증한 기존 백업과 복구 경로를 확인한 후 `--apply`를 명시합니다. 일반 조회는 자동 이관하지 않으며 기존 유효 개정·충돌 본문은 이관 자체로 삭제하지 않습니다. |
| `python3 scripts/harness/memory-store.py erase --memory-id <id> --expected-revision <n> [--apply]` | 기본은 명시한 기억의 삭제 미리보기입니다. `--apply`에서 기대 개정을 확인하고 본문·모든 개정·충돌·검색 투영과 본문을 담은 관련 retry payload를 지운 뒤 내용 없는 tombstone을 남깁니다. 삭제 commit 전에 memory와 analysis의 소유한 고정 복구 사본을 모두 안전하게 fence합니다. 같은 기억의 pending 승격 payload를 scrub한 뒤 analysis 이관 사본은 제거하고, memory 고정 백업은 다른 기록과 tombstone을 담아 검증 후 재생성합니다. 정리가 끝나지 않으면 `MEMORY_ERASE_PENDING`을 명시하며 같은 삭제 요청으로 재개합니다. pending 삭제 중 analysis 이관은 거절해 과거 사본 재발행과 늦은 재시도·재기준선·허용된 복구를 통한 부활을 막습니다. 다른 기억이나 타 workspace 자료는 대상이 아닙니다. |
| `python3 scripts/harness/memory-store.py rebaseline --baseline-id <id> [--apply]` / `put ... [--valid-until <ISO time>]` | 기본은 기본 조회에서 빠질 기록 수만 보고합니다. `--apply`로 현재 기준선을 바꾸면 이전 기준선 기록은 기본 조회·검색에서 빠지고 이전 cursor는 무효가 되며, 삭제되는 기록은 없습니다. `--valid-until`은 오프셋이 있는 ISO 시각을 UTC로 저장하고, 그 시각이 지나면 기본 조회·검색에서 빠집니다. |
| `python3 scripts/harness/correction-loop.py claim --loop <name> --task <id> --candidate <token> --owner <owner>` | 완료된 관측의 현재 세대에 단일 인수 소유자를 원자적으로 배정합니다. 같은 소유자의 재요청은 멱등이며 다른 소유자·후보·Task 또는 진행 중 검사는 거부합니다. 취소·reset 이전의 늦은 결과는 현재 상태를 덮어쓰지 못하며, 취소가 실행 중인 외부 명령의 종료를 보장하지는 않습니다. |
| `python3 scripts/harness/folder-router-context.py < <hook-event.json>` | provider `PreToolUse` hook 이벤트 JSON을 stdin으로 받아, 건드린 경로의 가장 가까운 폴더 `AGENTS.md`를 `hookSpecificOutput.additionalContext`로 출력합니다. 이해하지 못한 입력은 출력 없이 0으로 종료합니다. |
| `bash scripts/validation/validate-code-style.sh [--base <40-hex-commit>]` | 파일을 변경하지 않고 작업 트리·인덱스의 공백을 검사하며, 기준 커밋이 주어지면 커밋된 변경부터 HEAD까지의 공백 diff도 검사합니다. |
| `python3 tests/template_contract/profiles/test_validation_profiles.py`               | 파이썬이 소유하는 프로파일 멤버십과 디스패치, 집계/조기 실패(fail-fast) 실행, CLI 진단, `/dev/null` 표준 입력, 루트 고정(anchoring), 정규 테스트 배치, 직접 셸 위임을 검증합니다.                 |
| `python3 scripts/validation/readiness.py design-initialization`           | UI 작업 전에 루트 `DESIGN.md` 초기화 하드 스톱을 강제합니다.                                                                                                              |
| `python3 scripts/validation/readiness.py doc-readiness`                  | 아카이브 인용 경계, docs 토폴로지/패키지 이름 규칙, README/템플릿 색인 커버리지, Stage 03 완전성, 현재 Task 증거, 현재 문서 언어·형식 규칙을 확인합니다. |
| `python3 tests/template_contract/lifecycle/test_document_lifecycle_contracts.py`         | 레지스트리 라이프사이클, 선언된 상태 계정(accounting), Spec Package 완료/폐기(retirement) 처분, ADR 대체(supersession), 폐기된 라이프사이클 서페이스 거부에 초점을 맞춘 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/documents/test_document_contracts.py [StrictFrontmatterParserTests\|RegistryContractTests\|DocumentValidationTests]` | 모든 문서 계약 회귀 테스트를 실행하거나, 파서·레지스트리·문서 검증 클래스 중 하나에 초점을 맞춰 실행합니다. |
| `python3 tests/template_contract/documents/test_document_identity.py` | 레지스트리 문서 아이덴티티 해석과 공유 소비자 진단에 초점을 맞춘 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/runtime/test_fixture_authority.py` | 문서 픽스처가 오직 한정된 변경과 예외만 유지하며, 현재의 긍정적(positive) 커버리지는 Stage 99 레지스트리에서 도출됨을 증명합니다. |
| `python3 tests/template_contract/documents/test_requirements_contracts.py` | Stage 01 평면 패키지(flat-package), 전체 내부 요구사항 ID, 레지스트리/템플릿 계약 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/documents/test_architecture_contracts.py` | Stage 02 라우터, AD/ADR 아이덴티티, 양방향 대체(supersession) 계약 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/documents/test_spec_package_contracts.py` | Stage 03 패키지 완전성, 루트-DESIGN 경계, 레지스트리로 해석된 Spec 섹션, 픽스처-대상 일치(parity) 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/documents/test_operations_contracts.py` | Stage 05 2요소 Incident Package, 포스트모템(postmortem) 처분, 폐기된 Release 계열(family) 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/references/test_reference_contracts.py` | Stage 90 정확한 토폴로지, DAT 패키지, 비권위(non-authority), 폐기된 경로(retired-route) 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/documents/test_stage99_registry.py` | Stage 99 라이프사이클/아이덴티티 소유권, 대상 해석(target-resolution), 스키마 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/runtime/test_runtime_contracts.py` | 프로바이더-역할 픽스처, Claude 프론트매터, 활성 경로, 중복 정책, 공유 애셋 회귀 테스트를 실행합니다. |
| `python3 tests/template_contract/workspace/test_workspace_identity.py` | 워크스페이스 아이덴티티와 셸 어댑터 회귀 테스트를 직접 실행합니다. |
| `python3 scripts/validation/documents.py contracts --mode registry` | 템플릿이나 생성된 소비자를 검증하지 않고 문서 계약 레지스트리를 자체 검증합니다. |
| `python3 scripts/validation/documents.py contracts --mode templates [--path REPO_RELATIVE_FILE_OR_DIRECTORY]...` | 등록된 모든 템플릿 애셋을 검증하거나, 명시적으로 선택된 등록 애셋과 디렉터리만 결정적으로 확장합니다. |
| `python3 scripts/validation/documents.py contracts --mode paths --path REPO_RELATIVE_FILE_OR_DIRECTORY [--path ...]` | 전역 레지스트리 불변량(invariant)과 선택된 프로파일의 대상 및 폼 의존성을 강제하면서 선택된 거버넌스 문서를 검증합니다. |
| `python3 scripts/validation/runtime.py harness-contract`                | 폐기되었거나 금지된 프로바이더와 하니스 서페이스, 프로바이더별 훅/Skill 경계, 정규 진행-메모리(progress-memory) 경계를 확인합니다. |
| `python3 scripts/validation/workspace.py paths [--repo-root PATH] [--workspace-root PATH]` | 아티팩트 내용이나 시크릿 값을 출력하지 않으면서, 현재 추적되는 생산자/명령과 저장소가 명시적으로 선택한 무시되는 워크스페이스 트리를 검증합니다. 선택된 저장소 밖의 경로는 거부됩니다. |
| `python3 scripts/validation/workspace.py path-portability`                | 상대·절대 경로, 세그먼트, 공백, Windows 예약 문자에 대한 이식성(portability) 한도를 초과하는 저장소 경로에 대해 경고합니다.                             |
| `python3 scripts/validation/workspace.py script-inventory`                | 스크립트 인벤토리, 보유 분류, 직접 명령 등록, 활성 소비자, 폐기된 참조 경계를 검증합니다. |
| `python3 scripts/validation/workspace.py version-drift`                   | 활성 스택 매니페스트와 락파일(lockfile)의 선언 일치, Docker 이미지 태그의 고정 여부를 검증합니다. |
| `python3 scripts/validation/workspace.py containers`                      | 선택적 도구 경고와 건너뛰기(skip) 동작을 보존하면서 조건부 Dockerfile과 이미지 검사를 실행합니다. |
| `python3 scripts/validation/workspace.py template-distribution [--strict\|--warn-only]` | 릴리스 스켈레톤 레지스트리 계약과 허용된 문서 풋프린트를 검증합니다. 브랜치 인식(branch-aware) 모드가 기본값입니다. |
| `python3 scripts/validation/workspace.py example-admissions [--root PATH] [--surface tracked\|filesystem] [--release-surface]` | 거버넌스된 예제 수용(example-admission) 원장, 일반 파일 경계, 추적되거나 파일시스템 기반의 릴리스 동작을 검증합니다. |
| `python3 scripts/validation/runtime.py contracts`               | 폐쇄된 역할 프로젝션 매니페스트, 생성된 어댑터 바이트, 프로바이더 모델 정책, `.claude/settings.json` 훅 형태, Codex 구성, 로컬 설정 분리를 확인합니다. |
| `python3 scripts/validation/runtime.py skill-quality`               | 거버넌스된 Skill 메타데이터, 권위 경로, 크기를 검증합니다. |
| `python3 scripts/validation/runtime.py doc-governance`               | 정확한 루트와 프로바이더 라우터 구조, 폴더 `AGENTS.md` 라우터 계약, 권위 링크, 중복 거버넌스 부재를 검증합니다. |
| `python3 scripts/validation/delivery.py workflows` | 파생된 GitHub Actions 워크플로 아이덴티티, 안정적인 증거 레인(lane), 고유한 설정/실행 목적, 권한, 타임아웃, 보호된 브랜치 안전성, 액션 고정(pinning), PR 자동 승인 금지를 검증합니다. |
| `python3 scripts/validation/delivery.py metadata [--strict-derived]` | 워크플로가 아닌 GitHub 메타데이터, PR 템플릿 커버리지 문구, 인간 승인 요구 문구, CODEOWNERS, 워크플로 역할 분류, 엄격 모드가 활성화되었을 때의 파생 프로젝트 플레이스홀더를 검증합니다. |
| `python3 scripts/validation/security.py dependency-audit` | CI 필수 동작과 로컬 선택적 도구 동작을 보존하면서 활성 npm, pnpm, yarn, requirements, pyproject 의존성 서페이스를 감사합니다. |
| `python3 scripts/validation/security.py secret-scan` | 거버넌스된 detect-secrets 베이스라인으로 추적되거나 추적되지 않지만 무시되지 않는 저장소 파일을 스캔하고, 경로 기반 결과만 출력합니다. |
| `python3 tests/template_contract/runtime/test_security_contracts.py` | 보안 소유자 의존성, 스캐너 정책, 편집된 진단(redacted-diagnostic) 계약에 초점을 맞춘 테스트를 실행합니다. |
| `python3 tests/template_contract/runtime/test_root_router_contracts.py`               | 정확히 지원되는 루트 경로, 의미 링크, 씬(thin) 프로바이더 경계, 중복 거버넌스 제거에 대해 뮤테이션 테스트(mutation-test)를 수행합니다. |
| `python3 tests/template_contract/runtime/test_folder_router_contracts.py` | 폴더 `AGENTS.md` 라우터의 위치, 섹션, 길이, 라우트 링크, 중첩 금지를 검증합니다. |
| `python3 tests/template_contract/runtime/test_governance_runtime_contracts.py` | 정확히 지원되는 프로바이더 토폴로지, 네이티브 어댑터 집합, 씬(thin) 공통 라우팅 요약, 폐기된 프로바이더 부재를 확인합니다. |

###### Remediation Workflow

스크립트 정리·통합·헬퍼 변경 절차는 AI 에이전트용
[AGENTS.md](./AGENTS.md)가 안내합니다.

###### Authority Boundary

[Environment Readiness](../docs/00.workspace/05.environment/0001-environment-readiness.md)가
전제 조건 클래스와 도구 누락이 무엇을 의미하는지를 소유합니다.
[Quality Standards](../docs/00.workspace/04.quality/0005-quality-standards.md)가
무엇이 통과인지를 소유합니다. [Formatting and Linting Ownership](../.agents/governance/formatting-and-linting.md)가
어떤 도구가 어떤 파일 유형을 담당하는지를 소유합니다. 이 서페이스는 그 규칙들을
반영할 뿐 어느 것도 결정하지 않습니다.

이 서페이스가 실제로 소유하는 것은 프로즈(prose)가 아니라 머신 계약인 아래
인벤토리입니다:

- `scripts/README.md`는 `python3 scripts/validation/workspace.py script-inventory`가 검증하는 스크립트 인벤토리 소스입니다.
- `bash scripts/ws.sh validate`는 표준적인 전체 로컬 검사입니다.
- 직접 명령은 인벤토리와 Direct Commands 표 양쪽에 나열된 상태를 유지해야 합니다.
- 추적되는 모든 파이썬 스크립트는 선언된 줄 수 한도를 지키거나, 동일한 인벤토리 검사가 소유하는 기록되고 근거가 있는 예외를 가져야 합니다.
- 모든 활성 인벤토리 행은 그 스크립트가 왜 활성 `scripts/` 서페이스에 남아 있는지 설명하는 `Basis:` 마커를 가져야 합니다.

##### Change and Retirement

이 README는 상태 전이나 승격 절차를 소유하지 않습니다. 새 `ws` 명령이나 스크립트는 위 Script Inventory와 Direct Commands에 등록되고 `python3 scripts/validation/workspace.py script-inventory`를 통과할 때에만 활성 상태가 됩니다. 스크립트 제거는 [Scripts agent route](./AGENTS.md)의 제거 규칙(활성 참조를 검색한 뒤 승인된 Plan과 Governance Audit Skill로 수행)을 따릅니다.

#### Related Documents

##### Upstream and Downstream

- [Docs Home](../docs/README.md)
- Operations Index (`docs/05.operations/README.md`)

##### Policy and Templates

- [Environment Readiness](../docs/00.workspace/05.environment/0001-environment-readiness.md)
- [Documentation Protocol](../docs/00.workspace/03.process/0002-documentation-protocol.md)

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
