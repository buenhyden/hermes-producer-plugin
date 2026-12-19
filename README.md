---
title: "hermes-producer-plugin"
version: "3.1.0"
type: "common/readme"
status: "active"
owner: "Project Maintainers"
updated: "2026-12-19"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---
# hermes-producer-plugin

## 문서 개요

### 목적과 독자

문서: hermes-producer-plugin. 목적과 독자: [Purpose](#purpose), [Audience](#audience).

### 책임과 적용 범위

소유자: Project Maintainers. 대상: hermes-producer-plugin. 책임 계층: `product`.

## 내용 계약

### 입력과 전제

입력과 전제: [Prerequisites](#prerequisites).

### 본문과 규칙

> Windows Native Hermes 연구 보고서 Producer의 소스와 검토용 배포물 저장소.

#### Purpose

##### Audience

- Hermes 연구 Producer를 유지보수하고 설치를 검토하는 소유자와 운영자
- 제품 소스와 재현 가능한 번들, 회귀 검증을 담당하는 maintainer
- `AGENTS.md`, `CLAUDE.md`를 통해 작업하는 AI agents
- GitHub metadata, CI/CD, 보안 검증을 검토하는 운영자

##### Outcome

이 저장소는 Hermes의 연구 원천 수집과 로컬 보고서 저장, digest, 기존 v3 Gateway
ingest 및 내구적 영수증 확인을 담당하는 Producer 후보를 보유합니다. `producer/`의
제품 파일(12개 및 공유 패치 1개)과 Docker 정본에서 해시로 고정한 공유 입력 8개를 합쳐
`source-lock.json` 기준 20개 멤버의 검토용 패키지를 만듭니다. 연구 프롬프트는 별도 입력입니다.

기존 반입과 CI 통과는 제품 릴리스, 실제 Hermes 설치·로드 또는 운영 전환의 증거가
아닙니다. 현재 승인과 미완료 조건은 도입 작업 기록에서 확인합니다.

###### Boundaries

제품과 작업 환경의 경계는 다음과 같습니다.

- Producer는 연구 수집·보고서·ingest를 담당합니다. Attester 서명, Receiver·Vault,
  Email·Telegram 실제 발송과 승인·배달 ACK는 각 기존 소유자의 범위입니다.
- `report.md`, `email.html`, `telegram.txt`는 기존 로컬 저장·읽기 계약의 일부입니다.
  발송 소유권과 로컬 산출물의 존재를 혼동하지 않습니다.
- `source-lock.json`은 원본, 로컬 수정과 공유 패치를 각각 고정합니다. 공유 8개는
  제품 원본 트리에 별도 정본으로 복사하지 않으며 빌드 시 고정된 입력이 필요합니다.
- `build_review_bundle.py`는 검토용 ZIP만 조립합니다. 설치·실제 로드·자연 실행을
  수행하지 않습니다. 대상 경로, 실행 중인 버전과 Hermes 호환성은 인수 때 별도로 확인합니다.
- `python verify_review_bundle.py <검토-ZIP>`은 같은 lock에 고정된 19개 멤버와
  로컬 수정·조립 해시를 추출 없이 확인합니다. 성공은 설치·운영 승인이 아닙니다.
- Windows에서 `python verify_installed_producer.py --home <HERMES_HOME>`은
  고정된 19개 설치 파일을 읽기 전용으로 확인합니다. 추가 파일이나 실행 중인
  프로세스의 로드 버전은 판정하지 않습니다.

아래 도구는 제품 실행기가 아닌 개발·검증용 workspace 자산입니다.

- `.agents/`의 governance, roles, skills와 provider adapter 경계
- Requirement → Architecture ↔ Spec → Plan → Task → 구현·검증 → Acceptance → Promotion → Retirement/Removal의 SDLC 흐름; SDLC 단계는 그것을 기록하는 문서 Stage와 별개의 축
- `docs/90.references/`의 stable-ID 비권위 참고 자료와 연구 증거
- `docs/98.archive/`의 disposition catalog와 `superseded/`에 보관된 대체된 결정 본문; 그 밖의 이전 본문은 Git 이력으로 복구
- `docs/99.templates/`의 문서 contract, governance, reusable forms
- `.claude/`, `.codex/` provider-native adapter, Antigravity `.agents/skills/` 정본 재사용·훅 어댑터(`scripts/harness/antigravity-hook-adapter.py`, `observed_live: false`), `scripts/` validation automation
- `bash scripts/ws.sh validate`로 연결되는 local/CI 품질 검증

사용자 전역 설정과 credential은 저장소의 관리 범위 밖입니다. `.workspace/**`는 분석과 dry-run 같은
repo-support 임시 산출물을 격리하며 log, token, auth file, shell history 저장소가 아닙니다.

#### Getting Started

##### Prerequisites

이 저장소는 이미 초기화된 파생 프로젝트이므로 bootstrap을 반복하지 않습니다.
제품 회귀에는 Native Windows와 고정된 공유 입력이 필요합니다. 현재 CI는 Python
3.12 하나를 검증 기준으로 사용합니다. 이전 3.13 실행 기록은 별도 과거 증거이며,
CI 통과만으로 설치된 Hermes 버전이나 다른 Python 버전의 운영 지원을 주장하지 않습니다.

##### First Use

처음 검증할 때는 Start에서 변경 절차를 확인하고, Verify의 명령으로 검사하며, 실패하면 Troubleshoot를 따릅니다.

###### Start

변경 작업은 [SDLC Gates](docs/00.workspace/03.process/0007-sdlc-gates.md)와
[Documentation Protocol](docs/00.workspace/03.process/0002-documentation-protocol.md)을 먼저 읽습니다.
비사소한 변경은 `docs/03.specs/####-*/` Spec Package와 해당 Stage 99 form에서 시작합니다.
작업 시작 전에 선택 검사와 필요한 도구를 확인합니다. 구현 변경의 최종 handoff에는
공통 전체 검증을 실행합니다.

###### Verify

```bash
bash scripts/harness/install-push-guard.sh
bash scripts/ws.sh setup
bash scripts/ws.sh validate --profile changed --base HEAD --stage author --plan
bash scripts/ws.sh validate
python -m unittest test_build_review_bundle test_verify_review_bundle test_verify_installed_producer test_reuse_licensing
```

`setup`은 사전 요건을 보고하며 도구를 설치하지 않습니다. `validate`의 기본값은
읽기 전용 `full` 검증입니다. 일반 현행 문서 변경에는
`--profile changed --base HEAD --stage author`로 profile·관계·링크·상태를 검사합니다.
구현·정책·미분류 변경은 해당 단계의 검사 집합으로 확대합니다. commit hook은
`--stage commit`, PR은 `--stage pr` 입력을 사용하며 worktree와 staged 입력을 혼동하지 않습니다.
실제 검사 구성과 사용법은 [Workspace commands](./scripts/README.md)가 안내합니다.
포맷 수정은 `bash scripts/ws.sh format`으로 명시적으로 실행하고 diff를 검토합니다.
전체 파일 hook 검사는 hook 자체나 설정을 변경했을 때 별도 입력으로 확인합니다.
같은 입력의 전체 검증을 commit·push·merge마다 반복하지 않습니다. 단계별 소유자는
[Git Workflow](docs/00.workspace/03.process/0003-git-workflow.md)를 따릅니다.

CI는 workspace identity와 대상 브랜치에 따라 유지보수 원본, 배포 skeleton,
초기화된 파생 프로젝트를 구분합니다. 적용 경계는
[CI/CD Workflow](docs/00.workspace/03.process/0001-ci-cd-workflow.md)를 따릅니다.
기본 템플릿의 application stack 부재는 측정된 application coverage를 의미하지 않습니다.

실제 secret은 환경 또는 secret store에서 관리하고 repository에는 placeholder 이름만 둡니다.
외부 배포나 publish는 명시적 승인과 보호된 environment 승인 요건을 통과해야 합니다.

###### Troubleshoot

검증 결과가 실패하거나 경로·프로필을 판정할 수 없으면 변경 소유 Task에 실제 입력과 결과를 기록하고 해당 소유자에게 넘깁니다. 실패한 검사를 건너뛰거나 약화하지 않으며, 원인이 승인된 변경 범위 밖이면 [Approval Boundaries](docs/00.workspace/04.quality/0001-approval-boundaries.md)에 따라 작업을 멈추고 새 승인을 받습니다. 적용되는 검사와 사용법은 [Workspace commands](./scripts/README.md)에서 확인합니다.

#### Repository Map

##### Current Paths

최상위 디렉터리와 주요 파일의 책임은 아래 Documents 표가 소유합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| `AGENTS.md`, `CLAUDE.md` | 지원 provider의 얇은 runtime adapter |
| 폴더별 `AGENTS.md` | 역할이 있는 폴더에서 README.md(사람용) 옆에 두는 AI 에이전트용 라우트 |
| `.claude/`, `.codex/` | Claude·Codex의 provider-native runtime configuration |
| `.github/` | repository metadata, pull request 양식, CI workflow, 의존성 대기 기간 정책(`.github/dependency-policy.json`) |
| `.agents/` | governance, roles, skills(Codex·Antigravity 정본 탐색), provider routes를 소유하는 공통 governance 권위 |
| `docs/00.workspace/` | 사람과 에이전트가 함께 지키는 워크스페이스(W) 정책·제어 평면·환경·유지보수 정본 |
| `docs/01.requirements/` | 숫자 경로의 단일 Requirement Package |
| `docs/02.architecture/` | 현재 architecture description과 지속적인 decision record |
| `docs/03.specs/` | Spec Package와 그 안의 Spec, Plan, Task, 선택적 native contract 및 검증 증거 |
| `docs/05.operations/` | 숫자 경로의 guide, policy, runbook과 incident/postmortem |
| `docs/90.references/` | research, audit, data package의 비권위 증거 |
| `docs/98.archive/` | disposition catalog와 대체된 결정 본문; 그 밖의 이전 본문은 Git 이력으로 복구 |
| `docs/99.templates/` | 문서 registry, contracts, template forms |
| `scripts/` | bootstrap, validation, security, maintenance automation |
| `tests/` | 템플릿 contract test와 파생 애플리케이션 test의 경계 |
| `.agents/evaluations/` | 템플릿과 파생 프로젝트의 평가 자료; 정책 권한 없음 |
| `.workspace/README.md` | 분석과 dry-run 같은 repo-support 임시 산출물을 위한 격리된 작업 공간 |

###### Canonical Entry Points

정본 정책의 진입점은 루트 [AGENTS.md](./AGENTS.md) 라우터와 [`.agents/`](.agents/README.md) 아래 governance 문서이며, 문서 계약의 기계 판독 정본은 `docs/99.templates/registry.json`입니다. 시작 절차는 위 Getting Started가, 현행 문서는 Support의 Related Documentation이, 유지 책임은 Repository Map의 Owners가 안내합니다.

##### Owners

각 디렉터리의 소유 역할은 그 폴더의 `AGENTS.md` Instruction Precedence가 정하며, 위 Documents 표는 그 정본을 복제하지 않습니다.

이 README의 유지 책임은 front matter의 `owner`인 Project Maintainers에 있습니다.

#### Support

##### Help

오류나 문의는 위 Troubleshoot에 따라 변경을 소유한 Spec Task에 실제 입력과 결과를 기록하고 해당 소유자에게 넘깁니다.

##### Related Documentation

- [Workspace agent router](./AGENTS.md)
- [Documentation hub](./docs/README.md)
- [Common agent governance](.agents/README.md)
- Spec Packages (`docs/03.specs/README.md`)
- Supporting reference evidence (`docs/90.references/README.md`)
- Template Catalog (`docs/99.templates/README.md`)
- [Workspace commands](./scripts/README.md)
- [Test surface](./tests/README.md)
- [Evaluation surface](./.agents/evaluations/README.md)
- [Design system](./DESIGN.md)

## 적용과 확인

### 적용 방법

내용: [본문과 규칙](#본문과-규칙).

### 확인 기준

내용: [본문과 규칙](#본문과-규칙).

## 관계와 출처

### 관련 문서

내용: [본문과 규칙](#본문과-규칙).

### 외부 근거

내용: [본문과 규칙](#본문과-규칙).
