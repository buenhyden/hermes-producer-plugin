# Contributing

> `hermes-producer-plugin` 저장소에 기여하고 코드 리뷰를 수행하는 방법을 안내합니다. 상세 거버넌스 규칙은 `.agents/`와 `docs/00.workspace/`에 있습니다.

## Quick Start

1. **워크스페이스 규칙 숙지**: [`AGENTS.md`](./AGENTS.md) 와 [`.agents/governance/bootstrap.md`](.agents/governance/bootstrap.md) 를 먼저 읽으세요.
2. **브랜치 생성**: `main` 브랜치에서 [Git Workflow](docs/00.workspace/03.process/0003-git-workflow.md)가 정한 접두사(`feat/`, `fix/`, `docs/`, `chore/`, `ci/`, `release/` 등)로 브랜치를 만듭니다.
3. **변경 구현**: 비사소한 변경은 `docs/03.specs/####-*/` package에서 Spec, Plan, Task와 선택적 native contract를 함께 관리합니다.
4. **검증**: 개발 중에는 `python scripts/qa/run-producer-tests.py --tier pure`(순수 로직 29건, ~0.3초) 또는 `--tier unit`(경량 70건, ~1.2초) 및 `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` 로 영향받는 검사를 실행합니다. 커밋 시에는 설치된 `pre-commit` 훅이 정적 린트·거버넌스(`final-index-style`이 `ruff format`/`ruff check` 단일 소유)를, 푸시 시에는 `pre-push` 훅이 `main` 보호·Bandit(`-ll -ii`) 및 Producer 경량 단위 테스트를 자동 실행합니다([Quality Standards](docs/00.workspace/04.quality/0005-quality-standards.md)).
5. **PR 제출**: `.github/PULL_REQUEST_TEMPLATE.md` 의 모든 항목을 채워 PR을 엽니다.

## Branch Strategy

```text
main          ← integration & release line (PR-only Squash merge, protected, GitHub Flow)
  ├─ feat/<slug>
  ├─ fix/<slug>
  ├─ docs/<slug>
  ├─ chore/<slug>
  ├─ ci/<slug>
  └─ release/<version>
```

- `main` 에는 직접 push·force-push·삭제 금지 — PR-only Squash Merge(병합 후 브랜치 자동 삭제).
- 브랜치 상세 규칙: [`docs/00.workspace/03.process/0003-git-workflow.md`](docs/00.workspace/03.process/0003-git-workflow.md)

## Commit Convention

[Conventional Commits](https://www.conventionalcommits.org/) 형식을 사용합니다.

```text
<type>(<scope>): <subject>

<body — what and why>
```

허용 타입과 상세 규칙은 [Git Workflow](docs/00.workspace/03.process/0003-git-workflow.md)가 소유합니다.

1 commit = 1 logical change. 커밋 본문(body)에 변경 이유와 실제 검증 결과를 기재하세요.

## Pull Request Rules

- `.github/PULL_REQUEST_TEMPLATE.md` 의 모든 섹션을 완성하고, **Code Review Focus** 항목을 중심으로 자가 점검하세요.
- 검증 명령어와 출력 결과를 **Validation Evidence** 섹션에 로컬·호스티드·API 증거로 구분해 기재하세요.
- PR 제목은 Conventional Commits 형식을 따르며 `pr-lint.yml`이 자동 검증합니다.
- 비사소한 비-문서 변경은 먼저 owning `docs/03.specs/####-*/` package와 승인된 Plan을 준비하세요.
- **권장 PR 크기:** `1 PR = 1 cohesive logical change`를 원칙으로 하며, 생성물·잠금 파일·문서를 제외한 코드 변경이 `500 LOC`(`size/L`)를 초과하면 분할을 권장합니다(`ci-global.yml`의 `pr-scope`가 Step Summary에 크기·Review Risk·잠금 변경 경보를 자동 요약).

## Code Review Guidelines

### 1. 자동 검증 vs 사람(에이전트) 리뷰 역할 분리

| 구분 | 담당 영역 | 원칙 |
| --- | --- | --- |
| **자동화 게이트 (Hooks · CI)** | 포맷(`ruff format`, `prettier`), 정적 린트(`ruff check`, `yamllint`, `markdownlint-cli2`, `shellcheck`, `zizmor`, `actionlint`), PR 제목(`pr-lint`), 비밀키(`detect-secrets`, `gitleaks`), 문서 스키마·링크, 단위·NTFS·SACL·번들 테스트 및 커버리지(`>= 75%`) | 자동화가 검사하는 스타일·포맷·제목 항목은 수동 리뷰에서 지적하지 않습니다. |
| **사람 / 시맨틱 리뷰** | Spec/Plan 범위 일치, 설계·모듈 경계, 로직·에지 케이스·Windows NTFS/SACL/경로 안전성, `producer/`·`source-lock.json` 잠금 무결성, `REUSE.toml` MIT 경계, 의존성 쿨다운(`.github/dependency-policy.json`), 잔존 리스크 및 롤백 가능성 | 리뷰어는 계약 위반 여부와 병합 시 결함 실현 여부에 집중합니다. |

### 2. 위험 등급별 리뷰 및 심각도·판정 기준

- **Review Risk 계층 ([Quality Standards](docs/00.workspace/04.quality/0005-quality-standards.md) §4):**
  - `low`: 일반 문서·README 변경 → 작성자 자가 diff 점검 + 자동 체크 통과.
  - `medium`: 일반 스크립트·비보안 로직·테스트 변경 → 작성자 외 리뷰어 1인(1인 소유자 프로젝트에서는 `solo_owner_review=performed` 기록).
  - `high`: `producer/**`, `source-lock.json`, `REUSE.toml`, `install_producer_windows.py`, `windows_producer_filesystem.py`, `producer_transaction_journal.py`, `producer_transaction_recovery.py`, `.github/workflows/**`, `.github/checks/**`, `.pre-commit-config.yaml`, `.gitleaks.toml`, `.secrets.baseline`, `scripts/harness/**`, `scripts/qa/validate-security.sh`, `bandit.yaml`, `docs/00.workspace/**`, `docs/99.templates/**`, 보안·권한·릴리스 경계 → 독립 read-only 검토 또는 소유자 대조 검토(`solo_owner_review=performed`) + 반례·롤백 확인.
- **심각도 분류 및 판정 ([Change Review](.agents/skills/change-review/SKILL.md)):**
  - **Blocking:** 현행 계약 위반 + 병합 시 결함 실현 → 해결 전 병합 차단.
  - **Advisory:** 현행 계약 위반이나 병합 즉시 실현되지 않거나 구조·가독성 개선 사항 → 비차단 권고.
  - **Informational:** 계약 위반 없는 맥락 공유·관찰 기록.
  - 최종 판정은 **`approve`**, **`request-changes`**, **`reject`** 중 하나로 owning Task에 기록합니다.

### 3. 소유권(`CODEOWNERS`) 및 병합 조건

- `.github/CODEOWNERS`는 **Product & Lock Layer**(`producer/**`, `source-lock.json`, `REUSE.toml`, 루트 Producer 모듈, `tests/application/producer/**`), **Governance Layer**, **Infrastructure & Operations Layer**로 분리되어 있습니다.
- **현재 1인 소유자(`@buenhyden`) 병합 조건:** 필수 체크 3종(`CI Result / selected checks`, `lint-pr`, `Local security and secret checks`) 통과 + 대화 스레드 해결(`required_conversation_resolution`) + `solo_owner_review=performed` 기록 + Squash Merge.
- **2인 이상 팀 확장 시:** GitHub `Settings → Branches → main`에서 `Required approvals >= 1`과 `Require review from Code Owners`를 활성화하고 `.github/CODEOWNERS`의 계층별 소유자를 팀/리뷰어 핸들로 교체합니다.

## Documentation Standards

- 새 lifecycle 문서(01, 02, 03, 05, 90)는 `docs/99.templates/registry.json`에서 profile과 form을 먼저 확인해야 합니다.
- SDLC transitions: [SDLC Gates](docs/00.workspace/03.process/0007-sdlc-gates.md)
- 문서 프로토콜: [`docs/00.workspace/03.process/0002-documentation-protocol.md`](docs/00.workspace/03.process/0002-documentation-protocol.md)

## Governance References

| 문서 | 역할 |
| --- | --- |
| [`AGENTS.md`](./AGENTS.md) | 모든 provider의 공통 진입점; 폴더별 `AGENTS.md`로 라우팅 |
| [`docs/00.workspace/03.process/0003-git-workflow.md`](docs/00.workspace/03.process/0003-git-workflow.md) | 브랜치·커밋·PR 상세 규칙 |
| [`docs/00.workspace/04.quality/0005-quality-standards.md`](docs/00.workspace/04.quality/0005-quality-standards.md) | 코드 품질·리뷰 위험 등급·테스트·커버리지 기준 |
| [`.agents/skills/change-review/SKILL.md`](.agents/skills/change-review/SKILL.md) | 코드 리뷰 심각도(`Blocking`/`Advisory`/`Informational`) 및 판정 절차 |
| [`docs/00.workspace/03.process/0002-documentation-protocol.md`](docs/00.workspace/03.process/0002-documentation-protocol.md) | 문서 작성·언어·링크 규칙 |
| [`docs/00.workspace/03.process/0007-sdlc-gates.md`](docs/00.workspace/03.process/0007-sdlc-gates.md) | lifecycle 입력·승인·handoff·증거 기준 |
| [`.agents/roles/README.md`](.agents/roles/README.md) | 역할별 ownership과 handoff 경계 |
| `docs/05.operations/README.md` | 운영 스테이지 라우터 및 릴리스·롤백 런북 안내 |
