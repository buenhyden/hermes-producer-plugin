---
title: "hermes-producer-plugin"
version: "3.5.0"
type: "common/readme"
status: "active"
owner: "Project Maintainers"
updated: "2026-12-24"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---
# hermes-producer-plugin

## 내용 계약

### 본문과 규칙

**이 저장소는 2026-12-24에 사용을 종료했습니다.** 마지막 릴리스는
[`v0.5.0`](https://github.com/buenhyden/hermes-producer-plugin/releases/tag/v0.5.0)입니다. 연구 수집과 서버의
Attester를 모두 멈췄고, 새 기능이나 릴리스를 낼 계획이 없습니다. 코드, 이력, 릴리스와 tag는 그대로 남깁니다. 아래
설명은 종료 당시의 상태입니다. 다시 쓰게 되면 `v0.5.0` tag에서 이어서 작업합니다.

> Windows Native Hermes 연구 보고서 Producer의 소스, 재현 가능한 검토 번들 조립·검증 도구, 트랜잭션 설치 후보와 회귀 검증 저장소.

#### Purpose

##### Audience

- Hermes 연구 Producer를 유지보수하고 설치·전환을 검토하는 소유자와 운영자
- 제품 소스, 재현 가능한 검토 번들, Windows 설치·검증 도구와 회귀 검증을 담당하는 maintainer
- `AGENTS.md`, `CLAUDE.md`를 통해 작업하는 AI agents
- GitHub metadata, CI/CD, 정적 린트·커버리지와 보안 검증을 검토하는 운영자

##### Outcome

이 저장소는 Hermes 수집 코드의 유일한 정본입니다. 제품은 두 가지이며 버전과 tag를 함께 씁니다.

- **Producer 플러그인**: Windows의 Hermes에서 연구 원천 수집, 로컬 보고서 저장, digest, 기존 v3 Gateway
  ingest와 내구적 영수증 확인을 담당합니다. `producer/hermes-plugin/` 9개와 `producer/publisher/`의 11개를 합친
  **20개 멤버**의 검토용 패키지를 오프라인으로 조립합니다.
- **Attester**: Linux에서 보고서의 출처를 다시 확인하고 서명합니다. `producer/attester/install.py`가
  `producer/publisher/`의 모듈과 해시로 고정한 외부 패키지로 릴리스를 만듭니다. 쓰지 않는 Publisher는 Attester가 그
  실행 파일로 시작하기 때문에 함께 있습니다.

연구 프롬프트(`prompt/research-submission-prompt.txt`)는 번들에 들어가지 않으며, 플러그인이 받는 필드와 맞는지 시험으로 확인합니다.

기존 반입과 CI 통과는 제품 릴리스, 실제 Hermes 설치·로드 또는 운영 전환의 증거가
아닙니다. 현재 승인과 미완료 조건은 도입 작업 기록에서 확인합니다.

###### Boundaries

제품과 작업 환경의 경계는 다음과 같습니다.

- 플러그인은 연구 수집·보고서·ingest만 담당합니다. 이 저장소는 Attester의 소스와 릴리스를 소유하지만,
  설치·운영과 서명 키는 `buenhyden/hy-home.docker`의 범위입니다. 실제 키·토큰·보고서는 저장소에 넣지 않습니다.
- Receiver·Vault, Email·Telegram 실제 발송과 승인·배달 ACK는 각 기존 소유자의 범위입니다.
- `report.md`, `email.html`, `telegram.txt`는 기존 로컬 저장·읽기 계약의 일부입니다.
  발송 소유권과 로컬 산출물의 존재를 혼동하지 않습니다.
- `source-lock.json`은 번들 20개 파일의 크기와 SHA-256을 고정합니다. 멤버 이름은 `build_review_bundle.py`의 고정
  목록이 정하므로 lock을 바꿔도 Attester 전용 모듈이 번들에 들어갈 수 없습니다. 제품 파일을 고치면
  `python build_review_bundle.py --refresh-lock`으로 갱신합니다.
- `build_review_bundle.py`는 검토용 ZIP만 오프라인으로 조립합니다. 설치·실제 로드·자연 실행을
  수행하지 않습니다. 대상 경로, 실행 중인 버전과 Hermes 호환성은 인수 때 별도로 확인합니다.
- `python verify_review_bundle.py <검토-ZIP>`은 같은 lock에 고정된 **20개 멤버**를
  추출 없이 확인합니다. 성공은 설치·운영 승인이 아닙니다.
- Windows에서 `python verify_installed_producer.py --home <HERMES_HOME>`은
  고정된 **20개 설치 파일**을 읽기 전용으로 확인합니다. 추가 파일이나 실행 중인
  프로세스의 로드 버전은 판정하지 않습니다.
- `install_producer_windows.py`(및 `windows_producer_filesystem.py`, `producer_transaction_journal.py`,
  `producer_transaction_recovery.py`)는 Windows 스테이징·검증·트랜잭션 전환 후보입니다.
  협력적 quiescence가 필요하며 특권 SACL 복원 및 전체 릴리스 경로는 비관리자 환경 기준 미검증 상태입니다.
- `REUSE.toml`과 `LICENSES/MIT.txt`는 라이선스 경계를 분리합니다. `producer/`, `source-lock.json`,
  루트 Producer CLI·모듈 7개, `prompt/`, 루트·`tests/application/` 테스트는 MIT 범위로 관리(`test_reuse_licensing.py` 검증)되며,
  템플릿 파생 파일은 MIT 적용 대상에서 제외됩니다.

아래 도구는 제품 실행기가 아닌 개발·검증용 workspace 자산입니다.

- `.agents/`의 governance, roles, skills와 provider adapter 경계
- Requirement → Architecture ↔ Spec → Plan → Task → 구현·검증 → Acceptance → Promotion → Retirement/Removal의 SDLC 흐름; SDLC 단계는 그것을 기록하는 문서 Stage와 별개의 축
- `docs/90.references/`의 stable-ID 비권위 참고 자료와 연구 증거
- `docs/98.archive/`의 disposition catalog; 현재 보관된 본문은 없으며 이전 본문은 Git 이력으로 복구
- `docs/99.templates/`의 문서 contract, governance, reusable forms
- `.claude/`, `.codex/` provider-native adapter, Antigravity `.agents/skills/` 정본 재사용·훅 어댑터(`scripts/harness/antigravity-hook-adapter.py`, `.agents/hooks.json`에 등록, `observed_live: false`), `scripts/` validation automation
- `bash scripts/ws.sh validate`로 연결되는 local/CI 품질 검증

사용자 전역 설정과 credential은 저장소의 관리 범위 밖입니다. `.workspace/**`는 분석과 dry-run 같은
repo-support 임시 산출물을 격리하며 log, token, auth file, shell history 저장소가 아닙니다.

#### Getting Started

##### Prerequisites

이 저장소는 이미 초기화된 파생 프로젝트(`workspace_mode: "derived"`)이므로 bootstrap을 반복하지 않습니다.
번들 조립은 어느 운영체제에서나 되지만, 설치 검증과 네이티브 회귀에는 Native Windows가 필요합니다.
관리형 검증 도구셋(Ruff, yamllint, pre-commit, PyYAML 등) 상태는 `bash scripts/ws.sh setup` 또는
`bash scripts/ws.sh env doctor`로 확인합니다. 현재 호스티드 CI는 Python 3.12를 검증 기준으로
사용하며, CI 통과만으로 설치된 Hermes 버전이나 다른 Python 버전의 운영 지원을 주장하지 않습니다.

##### First Use

처음 검증할 때는 Start에서 변경 절차를 확인하고, Verify의 명령으로 검사하며, 실패하면 Troubleshoot를 따릅니다.

###### Start

변경 작업은 [SDLC Gates](docs/00.workspace/03.process/0007-sdlc-gates.md)와
[Documentation Protocol](docs/00.workspace/03.process/0002-documentation-protocol.md)을 먼저 읽습니다.
브랜치와 PR은 `main` 단일 GitHub Flow([Git Workflow](docs/00.workspace/03.process/0003-git-workflow.md))를 따릅니다.
비사소한 변경은 `docs/03.specs/####-*/` Spec Package와 해당 Stage 99 form에서 시작합니다.
작업 시작 전에 선택 검사와 필요한 도구를 확인하며, 구현 변경의 최종 handoff에는 공통 전체 검증을 실행합니다.

###### Verify

```bash
# 1. 로컬 Git 훅(pre-commit, commit-msg, pre-push 가드) 설치 및 도구 상태 확인
bash scripts/harness/install-push-guard.sh
bash scripts/ws.sh setup

# 2. 워크스페이스 거버넌스·정적 검증(ruff check + 포맷 포함)
bash scripts/ws.sh validate --profile changed --base HEAD --stage author --plan
bash scripts/ws.sh validate

# 3. 루트 Producer 계층별 테스트 및 커버리지 (단일 통합 러너)
python scripts/qa/run-producer-tests.py --tier pure
python scripts/qa/run-producer-tests.py --tier unit
python scripts/qa/run-producer-tests.py --tier ntfs
python scripts/qa/run-producer-tests.py --tier all --coverage --threshold 75
```

`setup`은 사전 요건을 보고하며 도구를 설치하지 않습니다. `validate`의 기본값은
읽기 전용 `full` 검증입니다. 일반 현행 문서 변경에는
`--profile changed --base HEAD --stage author`로 profile·관계·링크·상태를 검사합니다.
commit hook은 `--stage commit`(중복 린트 제거), PR은 `--stage pr` 입력을 사용하며
worktree와 staged 입력을 혼동하지 않습니다. 포맷 수정은 `bash scripts/ws.sh format`으로
명시적으로 실행하고 diff를 검토합니다. 실제 검사 구성과 사용법은
[Workspace commands](./scripts/README.md)가 안내합니다.

Native Windows 환경에서는
`python scripts/qa/run-producer-tests.py --tier bundle --scratch <SCRATCH>`
(또는 `tests/application/producer/run_windows_bundle_tests.py`)로 번들 회귀(123건)를 실행하고,
`--tier all --coverage --threshold 75`로 단일 패스 Cobertura 커버리지(`>= 75%`)를 검증합니다.
`pre-push` 훅은 `main` 직접 푸시 차단, Medium+ Bandit(`-ll -ii`), Producer 경로 변경 시 `--tier unit`(72건, ~1.2초; 순수 로직만 필요하면 `--tier pure` 31건, ~0.3초)을 실행합니다.
단계별 중복 방지 및 소유자는
[Git Workflow](docs/00.workspace/03.process/0003-git-workflow.md)를,
호스티드 PR 파이프라인(`pr-scope` 3단계 분류, `pre-commit`·조건부 `windows-producer`·`linux-attester`·조건부 `windows-portability` 병렬 실행,
단일 패스 커버리지 `>= 75%`, Gitleaks 시크릿 스캔)과
예약·수동 실행 보안 검사(`producer/`·루트 모듈 보안 스캔, Python·Actions CodeQL)는
[CI/CD Workflow](docs/00.workspace/03.process/0001-ci-cd-workflow.md)를 따릅니다.

실제 secret은 환경 또는 secret store에서 관리하고 repository에는 placeholder 이름만 둡니다.
외부 배포나 publish는 명시적 승인과 보호된 environment 승인 요건을 통과해야 합니다.

###### Troubleshoot

검증 결과가 실패하거나 경로·프로필을 판정할 수 없으면 변경 소유 Task에 실제 입력과 결과를 기록하고 해당 소유자에게 넘깁니다. 실패한 검사를 건너뛰거나 약화하지 않으며, 원인이 승인된 변경 범위 밖이면 [Approval Boundaries](docs/00.workspace/04.quality/0001-approval-boundaries.md)에 따라 작업을 멈추고 새 승인을 받습니다. 적용되는 검사와 사용법은 [Workspace commands](./scripts/README.md)에서 확인합니다.

#### Repository Map

##### Current Paths

최상위 제품 경로와 워크스페이스 디렉터리의 책임은 아래 Documents 표가 소유합니다.

###### Documents

| Path | Purpose |
| --- | --- |
| `producer/` | 제품 소스. `hermes-plugin/`은 플러그인, `publisher/`는 공유 모듈·Attester·Publisher, `attester/`는 Attester 설치 도구와 외부 패키지 lock |
| `prompt/` | Hermes 작업에 넣는 연구 제출 프롬프트(`research-submission-prompt.txt`) |
| `source-lock.json` | 번들 멤버 20개의 크기와 SHA-256 목록 |
| `build_review_bundle.py`, `verify_review_bundle.py`, `verify_installed_producer.py` | 오프라인 검토 ZIP 조립, 비추출 번들 검증, 설치 파일 20개 읽기 전용 검증 CLI |
| `install_producer_windows.py`, `windows_producer_filesystem.py`, `producer_transaction_journal.py`, `producer_transaction_recovery.py` | Windows 스테이징·검증·트랜잭션 전환 후보 및 저널·복구·파일시스템 모듈 |
| `test_*.py` | 루트 Producer 단위 테스트 8개 모듈(번들·설치·파일시스템·저널·복구·REUSE 라이선스) |
| `REUSE.toml`, `LICENSES/` | Producer 코드·테스트의 MIT 라이선스 적용 범위 정의 및 라이선스 전문 |
| `CONTRIBUTING.md`, `CHANGELOG.md` | `main` 단일 GitHub Flow 기여 절차·PR 기준 및 릴리스 변경 이력 |
| `AGENTS.md`, `CLAUDE.md` | 지원 provider의 얇은 runtime adapter |
| 폴더별 `AGENTS.md` | 역할이 있는 폴더에서 README.md(사람용) 옆에 두는 AI 에이전트용 라우트 |
| `.claude/`, `.codex/` | Claude·Codex의 provider-native runtime configuration |
| `.github/` | repository metadata, pull request 양식, `main` 기준 CI/보안/릴리스 workflow, 의존성 정책(`.github/dependency-policy.json`) |
| `.agents/` | governance, roles, skills(Codex·Antigravity 정본 탐색), provider routes를 소유하는 공통 governance 권위 |
| `docs/00.workspace/` | 사람과 에이전트가 함께 지키는 워크스페이스(W) 정책·제어 평면·환경·유지보수 정본 |
| `docs/01.requirements/` | 숫자 경로의 단일 Requirement Package |
| `docs/02.architecture/` | 현재 architecture description과 지속적인 decision record |
| `docs/03.specs/` | Spec Package와 그 안의 Spec, Plan, Task, 선택적 native contract 및 검증 증거 |
| `docs/05.operations/` | 숫자 경로의 guide, policy, runbook과 incident/postmortem |
| `docs/90.references/` | research, audit, data package의 비권위 증거 |
| `docs/98.archive/` | disposition catalog; 현재 보관된 본문은 없으며 이전 본문은 Git 이력으로 복구 |
| `docs/99.templates/` | 문서 registry, contracts, template forms |
| `scripts/` | validation, security, harness, maintenance automation |
| `tests/` | `tests/application/producer/` 네이티브 회귀 테스트, `tests/application/attester/` Linux 테스트와 `tests/template_contract/` 거버넌스 계약 테스트 |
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
- [Contributing guide](./CONTRIBUTING.md)
- [License scope (`REUSE.toml`)](./REUSE.toml)
- [Documentation hub](./docs/README.md)
- [Common agent governance](.agents/README.md)
- Producer release and rollback runbook (`docs/05.operations/03.runbooks/0001-producer-release-and-rollback.md`)
- Spec Packages (`docs/03.specs/README.md`)
- Supporting reference evidence (`docs/90.references/README.md`)
- Template Catalog (`docs/99.templates/README.md`)
- [Workspace commands](./scripts/README.md)
- [Test surface](./tests/README.md)
- [Evaluation surface](./.agents/evaluations/README.md)
- [Design system](./DESIGN.md)
