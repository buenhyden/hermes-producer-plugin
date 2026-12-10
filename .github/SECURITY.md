# Security policy / 보안 정책

## Report privately / 비공개 신고

이 저장소의 [GitHub Security Advisories](https://github.com/buenhyden/hermes-producer-plugin/security/advisories)에서 **Report a vulnerability**를 선택해 비공개로 제출하세요. 보안 신고는 공개 Issues, PR, 커밋 메시지에 올리지 마세요.

Open **Report a vulnerability** on the repository's Security Advisories page. Do not post vulnerability details in public issues, pull requests, or commit messages.

보고서에는 영향을 받는 태그 또는 커밋, 환경, 관찰한 동작과 영향을 적어 주세요. 필요한 진단 정보는 민감 값을 가린 뒤 첨부하세요. 실제 토큰, 비밀번호, 인증 헤더, 고객 데이터 또는 운영 보고서는 비공개 양식에도 넣지 마세요.

## Branch policy / 브랜치 정책

| Branch | Purpose | Security support |
| --- | --- | --- |
| main | Security corrections for the release line | Yes |
| dev | Integration security checks when the branch exists | Yes |

이 표는 브랜치의 역할을 설명합니다. 운영 설치나 지원 중인 릴리스가 있다는 뜻은 아닙니다. 공개 가능한 수정은 검토된 PR로 반영하며, 보호 브랜치에 직접 push하지 않습니다.

## Triage and disclosure / 분류 및 공개

- 유지관리자는 GitHub의 비공개 Advisory에서 보고서를 분류하고 신고자와 소통합니다. 조사와 수정은 공개 게시 전까지 그 채널에서 조율합니다.
- 영향을 받는 버전, 수정 버전 및 완화책은 확인된 내용만 Advisory에 기록합니다. 공개 시점은 신고자와 조율하고, 별도 승인 후 공개합니다.
- 자격증명 노출이 의심되면 보고서에 값을 붙이지 말고 종류와 노출 위치만 알리세요. 실제 폐기 및 재발급은 해당 자격증명 소유자가 담당합니다.

GitHub 안내: [비공개 취약점 신고](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately).
