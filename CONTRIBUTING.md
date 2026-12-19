# Contributing

> 이 저장소에 기여하는 방법을 안내합니다. 상세 거버넌스 규칙은 `.agents/` 에 있습니다.

## Quick Start

1. **워크스페이스 규칙 숙지**: [`AGENTS.md`](./AGENTS.md) 와 [`.agents/governance/bootstrap.md`](.agents/governance/bootstrap.md) 를 먼저 읽으세요.
2. **브랜치 생성**: `main` 브랜치에서 [Git Workflow](docs/00.workspace/03.process/0003-git-workflow.md)가 정한 접두사(`feat/`, `fix/`, `docs/`, `chore/`, `ci/`, `release/` 등)로 브랜치를 만듭니다.
3. **변경 구현**: 비사소한 변경은 `docs/03.specs/####-*/` package에서 Spec, Plan, Task와 선택적 native contract를 함께 관리합니다.
4. **검증**: 개발 중에는 `python scripts/qa/run-producer-tests.py --tier unit`(경량 70건, ~1초) 및 `bash scripts/ws.sh validate --profile changed --base HEAD --stage author` 로 영향받는 검사를 실행합니다. 커밋 시에는 설치된 `pre-commit` 훅이 정적 린트·거버넌스를, 푸시 시에는 `pre-push` 훅이 `main` 보호·Bandit 및 Producer 경량 단위 테스트를 자동 실행합니다([Quality Standards](docs/00.workspace/04.quality/0005-quality-standards.md)).
5. **PR 제출**: `.github/PULL_REQUEST_TEMPLATE.md` 의 모든 항목을 채워 PR을 엽니다.

## Branch Strategy

```
main          ← integration & release line (PR-only merge, GitHub Flow)
  ├─ feat/<slug>
  ├─ fix/<slug>
  ├─ docs/<slug>
  ├─ chore/<slug>
  ├─ ci/<slug>
  └─ release/<version>
```

- `main` 에는 직접 push 금지 — PR-only.
- 브랜치 상세 규칙: [`docs/00.workspace/03.process/0003-git-workflow.md`](docs/00.workspace/03.process/0003-git-workflow.md)

## Commit Convention

[Conventional Commits](https://www.conventionalcommits.org/) 형식을 사용합니다.

```
<type>(<scope>): <subject>

<body — what and why>
```

허용 타입과 상세 규칙은 [Git Workflow](docs/00.workspace/03.process/0003-git-workflow.md)가 소유합니다.

1 commit = 1 logical change. 커밋 본문(body)에 변경 이유와 실제 검증 결과를 기재하세요.

## Pull Request Rules

- `.github/PULL_REQUEST_TEMPLATE.md` 의 모든 섹션을 완성하세요.
- 검증 명령어와 출력 결과를 **Validation Evidence** 섹션에 붙여넣으세요.
- PR 제목도 Conventional Commits 형식을 따릅니다.
- 비사소한 비-문서 변경은 먼저 owning `docs/03.specs/####-*/` package와 승인된 Plan을 준비하세요.

## Documentation Standards

- 새 lifecycle 문서(01, 02, 03, 05, 90)는 `docs/99.templates/registry.json`에서 profile과 form을 먼저 확인해야 합니다.
- SDLC transitions: [SDLC Gates](docs/00.workspace/03.process/0007-sdlc-gates.md)
- 문서 프로토콜: [`docs/00.workspace/03.process/0002-documentation-protocol.md`](docs/00.workspace/03.process/0002-documentation-protocol.md)

## Governance References

| 문서                                                                                                                     | 역할                                                   |
| ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| [`AGENTS.md`](./AGENTS.md)                                                                                               | 모든 provider의 공통 진입점; 폴더별 `AGENTS.md`로 라우팅 |
| [`docs/00.workspace/03.process/0003-git-workflow.md`](docs/00.workspace/03.process/0003-git-workflow.md)                     | 브랜치·커밋·PR 상세 규칙                               |
| [`docs/00.workspace/04.quality/0005-quality-standards.md`](docs/00.workspace/04.quality/0005-quality-standards.md)           | 코드 품질·테스트·커버리지 기준                         |
| [`docs/00.workspace/03.process/0002-documentation-protocol.md`](docs/00.workspace/03.process/0002-documentation-protocol.md) | 문서 작성·언어·링크 규칙                               |
| [`docs/00.workspace/03.process/0007-sdlc-gates.md`](docs/00.workspace/03.process/0007-sdlc-gates.md)                 | lifecycle 입력·승인·handoff·증거 기준                  |
| [`.agents/roles/README.md`](.agents/roles/README.md)                               | 역할별 ownership과 handoff 경계                        |
| `docs/05.operations/README.md` | 운영 스테이지 라우터. 신규 기여자·파생 프로젝트 온보딩 가이드가 있으면 이 라우터가 안내합니다 |

## For New Projects (Derived Repositories)

이 템플릿을 클론한 파생 프로젝트는 `docs/00.workspace/03.process/0005-project-initialization-intake.md` 에서
product/software 및 stack intake를 먼저 완료한 뒤 기여 절차를 프로젝트에 맞게 조정하세요.

파생 프로젝트 초기화: [`docs/00.workspace/03.process/0005-project-initialization-intake.md`](docs/00.workspace/03.process/0005-project-initialization-intake.md)
