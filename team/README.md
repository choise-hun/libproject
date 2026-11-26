# team — 동네한권 기술 계약 (private)

동네한권의 기술 계약서와 공통 규칙을 보관하는 비공개 레포입니다. 코드 레포(`axteamc/localone`, PUBLIC)에는 올리지 않습니다.

> 2026-11-24: 역할 분배(A·B·C·D)와 주니어 팀 협업 방식은 폐기했습니다. 팀원 온보딩 프롬프트, 기능 배정표, 자동 동기화·알림 훅, 주니어 출력 검사, 팀 PR 리뷰 스킬, 규칙 점검 시나리오를 이 레포에서 지웠습니다(이전 내용은 git 이력에 있습니다).

## 구성

| 경로 | 내용 |
| :--- | :--- |
| [CLAUDE.md](CLAUDE.md) | 공통 규칙(계약서·가드레일·Git) |
| [PROJECT.md](PROJECT.md) | 저장소·스택·불변 조건 |
| `contracts/<기능>.md` | 기능별 기술 계약서(Step마다 절). `contracts/baselines/`는 과거 기준선 |
| `templates/` | 계약서·명세서·시안 양식 |
| `docs/` | 문서 운영 규칙, 앱 표준 패턴, 과거 적용 기록 |
| `setup/claude-settings.json` | 코드 레포 `.claude/settings.json` 권한 목록(훅 없음) |
| `tools/check_contract_copy.py`, `tools/check_mockup.*` | 계약 사본 보존 검사, 시안 HTML 검사 |

## 받는 법

코드 레포에서 `sh setup-team.sh`를 실행하면 `../team`에 받습니다. 수정은 `main`에 바로 커밋·push합니다.
