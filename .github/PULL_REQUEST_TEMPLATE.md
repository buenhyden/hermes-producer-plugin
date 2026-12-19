# Pull Request / 제출된 변경 사항

> **Note**: Formatting, static lint (`ruff`, `yamllint`, `markdownlint-cli2`, `shellcheck`, `prettier`), Conventional Commit title (`pr-lint`), secret scanning, and automated tests/coverage run in hooks and CI. Use this form to focus human/agent review on **design, logic, security, lock boundaries, and rollback**.

## Related Spec Package / 관련 Spec 패키지

- **Spec Package (Spec 패키지):** [Link to `docs/03.specs/####-*/spec.md`]
- **Reduced-Package Rationale (if applicable / 해당 시):** N/A — ordinary docs-only; evidence: [link to change evidence]
- **Issue (optional when known/available / 이슈, 확인 가능한 경우):** Resolves #

## Change Type / 변경 유형

- [ ] Feature (기능 추가)
- [ ] Bug fix (버그 수정)
- [ ] Refactor (리팩토링)
- [ ] Documentation (문서화)
- [ ] Test (테스트)
- [ ] CI/CD (CI/CD 및 workflow)
- [ ] Chore (정리 및 유지보수)
- [ ] Operations / Runbook (운영 및 런북)

## Description / 변경 상세

[Summarize the problem, design choice, and scope boundary / 변경 목적, 설계 선택 및 범위를 설명해 주세요]

## Breaking Changes / 주요 변경 및 영향

- [ ] No breaking changes (준거성 유지)
- [ ] Breaking changes included (호환성 변경 포함)

[If breaking, describe migration path and impact / 호환성 변경 시 마이그레이션 경로와 영향을 기재해 주세요]

## Code Review Focus / 코드 리뷰 집중 항목

> Reviewers classify findings as **Blocking**, **Advisory**, or **Informational** and return **approve**, **request-changes**, or **reject** per `.agents/skills/change-review/SKILL.md`. Do not repeat automated style/lint checks in manual review.

- [ ] **Scope & Size Discipline:** Diff stays within the approved Spec/Plan scope (`1 PR = 1 logical change`; large diffs >500 LOC justify why splitting is impractical).
- [ ] **Design, Logic & Edge Cases:** Error paths, Windows NTFS/path/SACL/concurrency invariants, and failure behavior are verified against counterexamples.
- [ ] **Producer Lock & License Integrity:** Locked files under `producer/` and `source-lock.json` are untouched unless explicitly authorized; `REUSE.toml` MIT scope separation is preserved.
- [ ] **Security & Dependency Policy:** No secrets, untrusted external network calls, or unreviewed dependency cooldown bypasses (`.github/dependency-policy.json`).

## Validation Evidence / 검증 증거

List exact commands used and outcome. (실행한 명령어와 결과물을 기재해 주세요).
Classify evidence as local command output, hosted workflow run, repository settings/API evidence, derived-project activation evidence, or human approval evidence. Do not cite local validation as proof of branch protection, required checks, CODEOWNERS enforcement, or GitHub environments. (증거 유형을 구분하고, 로컬 검증을 GitHub 서버 측 설정 증거로 대체하지 마세요.)
For an active implementation stack, state the declared coverage threshold, product risk and baseline used to choose it, measurement environment, artifact, and observed result. (활성 구현 스택은 선언한 커버리지 기준과 제품 위험·기준선·측정 환경·산출물·실측 결과를 기록하세요.)

```bash
# Example:
# python scripts/qa/run-producer-tests.py --tier all --coverage --threshold 75
# bash scripts/ws.sh validate --profile changed --base HEAD --stage author
```

## Harness Impact / 하네스 영향

- [ ] No agent runtime or harness surface changed
- [ ] `.agents/governance/harness-library.md` changed
- [ ] `.claude/**` changed
- [ ] `.codex/**` changed
- [ ] `scripts/harness/**` changed
- [ ] `scripts/validation/**` changed
- [ ] `.github/workflows/**` changed

If any harness surface changed, list the applicable checks, their exact inputs,
results, and the review its Review risk requires. An observed `full` run already includes runtime
contracts; cite that leaf instead of running it again on the same input. Refresh
affected evidence when source, index, history, configuration, or trust changes.

## Risk Assessment / 리스크 평가

- **Review Risk (리뷰 위험 등급)**: [Low / Medium / High]
- **Rollback Plan (롤백 계획)**: [Describe rollback or mitigation / 장애 시 복구 계획]

## Validations / 필수 체크리스트

- [ ] I have followed `AGENTS.md` and `docs/00.workspace/03.process/0003-git-workflow.md`. (에이전트/PR 거버넌스를 읽고 준수함)
- [ ] My code strictly follows the governing Spec Package or Reduced-Package Rationale. (적용 Spec 패키지 또는 경량 근거를 준수함)
- [ ] Documentation has been updated using `docs/99.templates/` forms where applicable. (템플릿을 사용하여 문서를 최신화함)
- [ ] **Conditional Test Coverage:** Pull requests affecting an active implementation stack must meet the project's declared coverage threshold; ordinary document-only changes report N/A. The base template reports N/A when no active stack manifest is present. (활성 구현 스택에 영향을 주는 PR은 프로젝트가 선언한 커버리지 기준을 충족하며, 일반 문서 전용 변경과 구현 스택이 없는 기본 템플릿은 N/A로 기록)
- [ ] **Semantic Review:** Applicable checks and the review required by Quality Standards are recorded in the owning Task, including `solo_owner_review=performed` when applicable. (적용 가능한 검사와 품질 기준에 따른 검토를 기록하며, 해당 시 1인 소유자 검토 경로를 사용함)
- [ ] **Human Approval Requirement:** Record the human integration authorization: per-PR instruction or standing delegation under Approval Boundaries. Semantic review is separate; do not bypass branch protection. (사람의 PR별 병합 지시 또는 유효한 위임을 기록하며, 의미 검토와 별개로 브랜치 보호를 준수함)
- [ ] No secrets or credentials are included in this PR. (명시적인 토큰이나 비밀번호가 포함되지 않음)
- [ ] If operational behavior changed, runbook updates were added under `docs/05.operations/03.runbooks/`. (운영 변경 시 런북을 업데이트함)
