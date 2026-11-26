# 홈 화면 (`library-visit`) 기술 계약서

> 이 파일은 A의 홈 화면(파사드 홈 + 홈 하단 창) 계약서다. Step마다 절을 둔다: **VISIT-1**(홈 파사드, 2026-11-17 전에는 지도 홈), **VISIT-1b**(홈 하단 창).
> **2026-11-17 파사드 판(코드 레포 C-65, PR #141 사후 검토 ③-1):** 홈 시안 C(사용자 결정)로 홈에서 지도를 뺐다. VISIT-1의 V1~V5·V7·V8~V16·V18(새 줄)·C2·C3·C6·C7·P1·P2·P4·P5와 VISIT-1b의 지도 문구를 실제 홈(코드 레포 `main`, PR #141 통합 + 사후 수정 PR-B `fix/home-facade-news`)에 맞췄다. 지도 판 문장은 git 이력(이 파일의 `af21532`)에 있다. 없어진 결정은 줄을 남기고 **폐기**로 적는다.
> **2026-11-18 위치 없는 시작점(코드 레포 C-68, 시연 전 개선 S2, D 결정):** V1·V7·V12(지역 가운데를 평균 → 중앙값)·C3 기기 줄·P1 시험 2줄. 위치를 못 쓰면 마지막으로 고른 지역 코드(좌표 아님)를 시작점으로 쓰고, 임시 시작점 0곳이면 "지역 골라 시작"으로 찾기 창을 연다. 서버·API 변경 없음.
> **2026-11-26 홈 지도 모드·반경 2km(C-96, 코드 레포 `개발산출물/진행_홈_지도모드.md`, 사용자 결정):** V1 기점 이름(주인공 보기 `"지도 보기"`), V2 반경 2 고정, V3 "기점 누르기 → 전체 보기"를 지도 모드로 대체, 반경 안이 비면 가장 가까운 곳(`#10` `nearest`)을 주인공으로 하고 "더 넓게 찾기"를 없앰(V7·C3·예외 #2), #10 `nearest=` 사용, 시험 줄. 주인공 보기 배치는 그대로.
>
> **2026-11-26 지도 모드 2차(C-96 v2, 코드 레포 시안 `개발산출물/시안/홈_지도모드_v2_시안.html`, 사용자 결정):** 바닥 = 현위치(가운데) 기준 거리 고리 2개 + `N`(격자 없음, 판 색 `paper`), 최대 4곳(`nearest=4`), 배치 = 방향은 실제 방위·거리는 √로 눌러 담고 겹치면 바깥 밀기 → ±10·20·30° 틀기(실제 비례 + 반경 자동 축척·축척 막대 대체), 고리 글자는 둥근 값만(`1.5KM`), 왼쪽 아래 `가까운 4곳`. V3·#10 줄·시험 줄.

> **2026-11-19 홈 큐브 개편(코드 레포 `개발산출물/진행_홈큐브_디자인.md` H1·H3, D 채택 E1-A · E2-2 · E3-2):** V3 주인공 크기·이웃 배열·이름 자리·크기·옆면 흐림·끌기 판정, V18 판 안 크기, C2 `direction.ts`(`pickByDragScene`·상수)·`FacadeHome.tsx`(`topFont`) 줄. 서버·API·기기 키 변경 없음. 정확한 방향은 전체 보기(그대로)가 맡는다.
> **2026-11-19 큐브 이름 v2(D 위임 결정 "큰 글자 + 작은 글자"):** V3 이름 문장·C2 `shortName.ts` 함수 줄(`cubeNames` 반환이 `{big, small}` 쌍, 입력에 `dtl_region_code` 선택). 서버·API·기기 키 변경 없음.
> **2026-11-19 L6(페이지 디자인 후순위, D 결정 "핵심 이름만"·"방문 ⋯에 같이 추가"):** V3 윗면 이름 줄이는 규칙·처음 주인공 설정을 방문 페이지 ⋯에서도 바꿈·홈 복귀 때 다시 읽기, C2 함수 줄(`shortName.ts`·`heroText.ts`). 서버·API·기기 키 변경 없음.
> **2026-11-18 홈 큐브(코드 레포 C-72, 페이지 디자인 P0.5, D 결정 "홈 파사드 블록 형태"·"홈 큐브 배치"):** V3·V4·V5·V18·C2 함수 줄·C3 기기 줄·파사드 시험 줄. 방위 블록(사분면 칸·`+N곳 ↻`·룰러·따로 그린 축 선)을 등각 큐브 + 주인공 포커스·가장자리 걸침·기점 전체 보기로 바꿨다. 이전 줄은 git 이력(이 파일의 이 커밋 직전)에 있다.
> 상태: **D+A 확정 판(2026-11-16).** 두 세부 명세서가 모두 `main`에 머지됐다(VISIT-1 PR #51 `96252c7`, VISIT-1b PR #77 `42a42c9`). 이 계약서의 파트는 머리말 4칸(계약서 커밋)이 채워지면 바로 착수한다.
> 공통 함수·공공 엔드포인트·화면 경로·기기 저장 키는 [`core.md`](core.md)가 원본이다. 여기서는 A가 **어떻게 쓰는지**만 적는다. 다르면 `core.md`를 따른다.

## Pre-flight 5대 관문 (코드 레포 `main` `3b51c69`)

| 관문 | 확인한 것 | 이 계약서의 처리 |
| :--- | :--- | :--- |
| ① 격리·권한·호환 | A는 서버 테이블·엔드포인트가 없다(05 §2 "A는 M1에 자기 테이블이 없다", 06 §2.5). 쓰는 #9·#10·#11은 인증 없음, B의 #26은 선택 인증 | 개인 데이터를 서버에 보내지 않는다. 좌표는 요청마다 보내고 저장·기록하지 않는다(NFR-05). 방문 기록은 기기에만(core C3) |
| ② 동시성·외부 I/O | 늦은 응답 폐기는 `core.md` APP-0 K14 `createLatestRunner`. 지도·목록·찾기 창·알약 전환이 모두 요청을 바꾼다 | 화면 상태마다 러너 하나(아래 P4). 같은 버튼 연타는 요청 하나 |
| ③ 전제 실재성 | `mobile/src/theme`·`mobile/src/lib`·`(tabs)`는 **아직 없다**(core APP-0-P1·P2·P3에서 만듦). `useAuth` `mobile/src/auth/AuthProvider.tsx:253`은 있다 | APP-0 머지 전에는 core C7 가짜 값 + `TODO(연결): D` |
| ④ 담당 파일 충돌 | 열린 코드 PR 0건. 홈 탭 파일 `mobile/app/(tabs)/index.tsx`는 APP-0-P2가 스텁을 만들고 A가 VISIT-1-P1에서 내용을 바꾼다(core K15) | A의 파일은 `mobile/src/features/library-visit/` 아래와 홈 탭 파일 하나뿐 |
| ⑤ 승인 게이트 | VISIT-1 결정 1~3·VISIT-1b 결정 1~3은 사용자 확인(명세서 0절). 06 #10 `q`는 2026-11-16 D 결정(C-63) | 새 라이브러리 없음(지도·위치는 core가 들임). 하단 창은 React Native 기본 `Animated`·`PanResponder`로 만든다 |

---

## VISIT-1 홈 파사드 (2026-11-17 전: 지도 홈)

- **담당 역할**: A · **대상 브랜치**: `main`
- **기준 명세서**: `specs/library-visit/세부/VISIT-1.md` (커밋 SHA: `96252c7`), 큰 틀 `specs/library-visit/명세서.md`
- **파사드 기준(2026-11-17)**: 시안 `specs/library-visit/세부/VISIT-1_시안.html`(`data-chosen="C"`), 조형·배치 규칙 `개발산출물/명세/VISIT-1_시안C_전환_및_지도분리_총정리.md` §2·§3.1·§3.2, 색 `DESIGN.md` 2026-11-17 확정. 세부 명세서 머리에 "구현 중 변경" 안내가 있다
- **기준선**: `B1` + 이 판(B2 준비)
- **선행 설계**: 05 §2·§6(도서관 기본값·방문 횟수는 기기), 06 §2.2 10행(C-63)·§2.5
- **작성자**: D (시니어)

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### 계약

#### C1. 결정 (명세서 결정을 기술 약속으로 옮김)

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| V1 | 홈 기점(가운데 `+` 매스)은 **항상 현재 위치**. 앱을 켤 때마다 `locate()`를 한 번 부른다. 보는 위치(좌표)는 저장하지 않는다. 예외: 위치를 못 쓸 때의 시작점으로 **마지막으로 고른 지역 코드**만 기기에 둔다(V7, 2026-11-18 D 결정 C-68). 기점 이름: 주인공 보기에서는 늘 `"지도 보기"`(C-96, 반경 줄 없음), 지도 모드에서는 현재 위치 `"현위치"`, 임시 시작 위치 `"임시 시작점"`, 찾기 창으로 옮김 `"이동한 지역"` | 확인 / 기점 이름 기본값(Claude) | 큰 틀 결정 1, VISIT-1 1절 표, 시안 C |
| V2 | 블록의 도서관은 `#10 ?lat=&lng=&radius_km=2`(반경 안만, core K7). **홈 반경은 설정과 상관없이 늘 2km**(C-96). 반경 안이 비면(응답 `items: []`) 응답 `nearest`(가장 가까운 1곳)를 주인공으로 — 안내 없음. `nearest`가 없으면(예전 서버) 예외 #2 문구 | 사용자 결정(C-96, 2026-11-26: "2km 서버에 추가 … 큐브는 2km 기본", "가장 가까운 곳을 주인공으로 + 더 넓게 찾기 없앰으로 확정") | 06 #10, 02 LIB-02 |
| V3 | **큐브 배치(2026-11-18 개정, 이전: 방위 블록 사분면)**: 좌표가 있는 도서관만 기점에서 본 방위(진북 0° 시계 방향)·거리로 놓고, 가까운 7곳을 판 후보로 둔다(주인공이 그 밖이면 마지막 자리를 준다). 주인공 모드에는 주인공 + 이웃 3곳(총 4곳), 전체 보기에는 7곳 다(2026-11-19 홈 큐브 개편 E1-A). **모양**: 등각 큐브(C2) — 윗면 = 색 + **이름 = 큰 글자 + 작은 글자**(2026-11-19 큐브 이름 v2, D 위임 결정 — 코드 레포 `개발산출물/결과/큐브이름_v2_결정.md`. 이전 L6: 핵심 이름 한 줄): `cubeNames`가 판에 보이는 도서관마다 `{big, small}`을 낸다. 큰 글자 = 고유 이름(앞말 `○○특별시·광역시·도`·통합 행정명·`○○교육청`·설립주체·이름에 박힌 구 이름과 끝 `도서관`·`작은도서관`·`공공도서관`을 뗀 것, 예 `"서울특별시교육청정독도서관"` → `정독`), 작은 글자 = 부가정보 **하나**(순서: 시도 구별 `경기`(경기 광주시) > `분관` > 괄호 안 말 > 기관 종류 `평생교육관`·`학생교육문화회관` 등 > 이용 대상 `어린이`·`청소년`·`영어` > `국립` > 지역 > `시립`·`구립`·`군립`). 고유 이름이 없으면 기관 종류·범용어(`중앙`)·이용 대상을 큰 글자로 하고 지역(이름에서 뗀 가장 좁은 지역, 없으면 도서관 시군구)을 작은 글자로(`중앙`+`광주`), 그것도 없으면 지역을 큰 글자로(`세종`+`시립`). 지역은 `dtl_region_code` → 주소 순서로 판정하고, 이름 속 시도와 도서관 시도가 다르면 원래 이름. 영문명·떼면 1글자·범용어만 남고 지역 모름이면 원래 이름(작은 글자 없음). 판에서 큰·작은 쌍이 겹치면 겹친 것끼리 작은 글자 앞에 시군구 → 시도+시군구를 붙이고, 그래도 겹치면 원래 이름. 낱말 목록·순서는 `cubeNameRule.ts` 표 하나에서 바꾼다. **이름 자리·크기(2026-11-19 홈 큐브 개편 E3-2, 기준 `ewm` 비율 -10%)**: 윗면 마름모에 포개지는 110.85×110.85 상자(등각 변환)의 **왼쪽 아래**에 붙이고(안쪽 여백 위·오른쪽·아래 8, 왼쪽 9), 작은 글자는 큰 글자 **왼쪽 위** 한 줄(말줄임). 크기는 큐브 기본 좌표값이고 화면에서는 큐브 배율을 곱하며, 주인공·이웃·전체 보기 모두 같은 규칙: 큰 글자 수(`len`)로 정한다 — `len >= 6`이면 두 줄(앞줄에 `ceil(len/2)`자), 한 줄 최대 30.6 · 두 줄 최대 19.8, `per = len`(두 줄이면 `ceil(len/2) + 0.3`, 7자는 `+ 0.6`), 크기 = `max(10, min(최대, 90/per, 67.5/max(1.5, per×0.92)))`, 줄 높이 1.08배. 작은 글자 = 큰 글자의 0.38배(최소 9). 예: 2자 30.6(390 화면 주인공 41.8px), 작은 글자 11.6. 접근성 이름·찾기 창·하단 창은 원래 `name`, 왼쪽 면 = `OPEN`/`CLOSED`/`—`(`is_closed`)·거리(`distance_m`이 0 이상 유한하면 그 값, 아니면 직선거리를 `formatDistance`)·`ADDRESS`(`area_label`, 없으면 `address`), 오른쪽 면 = `TODAY`(`is_closed === true` → `"오늘 휴관"`, 아니면 `hours_text`, 없으면 `"운영시간 미확인"`)·`BEARING` 방위 코드(`"NW 315°"`). **주인공(2026-11-19 E2-2, +20%)**: 배율 = `max(0.55, min(판 폭×0.77/220, 판 높이×0.94/206, 1.7))`(390×325 → 1.365, 폭 300px). 판 가운데에서 주인공 방향 칸(북 315°~45° · 동 45°~135° · 남 · 서, 가로 > 세로×1.6이면 북·남도 동·서) 쪽으로 비킨다(칸 방향 가로 `min(24, 남은 폭×0.35)` · 세로 `min(14, 남은 높이×0.4)`, 칸과 직각인 축은 실제 방향 부호로 0.3·0.2만큼). **기점**은 반대쪽 모서리 8% 안쪽(동 칸이면 `판 폭×0.08+16`, 서 `×0.92−16`, 남 `판 높이×0.08+12`, 북 `×0.92−4`, 칸과 직각인 축은 실제 방향 반대쪽 18%/82%(가로)·92%(세로)), 받침 58×44는 판 안에 다 보이게 자르고 주인공 바닥·모퉁이와 조금 겹쳐도 된다(기점이 위). **이웃(2026-11-19 E1-A)**: 주인공의 0.88배 큐브 최대 3곳을 판 네 모서리 자리(큐브 몸 가운데: 왼쪽 위 `(−0.04pw, 0.22ph)`, 오른쪽 위 `(W+0.04pw, 0.16ph)`, 왼쪽 아래 `(0.02pw, H+0.22ph)`, 오른쪽 아래 `(W−0.02pw, H+0.24ph)`, pw·ph = 이웃 큐브 폭·높이) 중 주인공·기점에서 가장 먼 3곳(거리 = min(주인공까지×0.8, 기점까지))에 놓는다. 모서리마다 그 모서리 방위(315°·45°·225°·135°)와 가장 가까운 도서관(점수 = 180 − 방위 차 − 거리 m/250, 높은 곳)을 먼 모서리부터 하나씩 고른다. 상자 넓이 기준 위 모서리는 약 67~69%, 아래 모서리는 윗면 위쪽 끝만 보여 약 86%가 판 밖으로 잘린다. 이웃끼리는 겹치지 않고, 주인공이 위에 그려진다. 이웃·전체 보기 큐브의 옆면 글자는 흐리게(0.38). **처음 주인공**: 찾기 창에서 고른 도서관(V12 `selectedId`)이 판에 있으면 그곳, 아니면 설정이 "최근 방문"이고 그곳이 판에 있으면 그곳, 아니면 **가장 가까운 곳**(기본). 보는 위치·목록·설정이 바뀌면 고른 주인공과 전체 보기를 처음으로 되돌린다. **바꾸기**: 걸친 큐브 누르기, 빈 판(큐브·기점 위에서 시작해도 됨) 6px 넘게 끌기 → 손을 떼면 먼저 **판에 걸친 이웃** 중 끈 반대 방향과 화면 방향(주인공 → 이웃)이 가장 가까운 곳(코사인 0.3 초과), 없으면 판 후보 7곳 중 실제 방위가 가장 가까운 곳(2026-11-19 기본값(Claude): 이웃이 모서리에 놓여 실제 방위와 어긋날 수 있어서), 40px 미만이면 제자리. 움직임 0.8초(`cubic-bezier(.22,1,.36,1)`). **기점 누르기 → 지도 모드(C-96, 2026-11-26 사용자 결정, 코드 레포 `개발산출물/진행_홈_지도모드.md`·시안 `개발산출물/시안/홈_지도모드_시안.html` 채택안 C. 이전 "전체 보기"(판 폭 46% 같은 크기 큐브·거리 0.72~1 압축·겹침 밀어내기)를 대체)**: 주인공 보기의 기점 이름은 `"지도 보기"`(반경 줄 없음), 누르면 지도 모드. 지도 모드(2026-11-26 2차, v2 시안 채택 S·바닥 A — 이전 "실제 비례 + 반경 자동 축척 + 축척 막대 + 가까운 5곳"을 대체)는 지도와 100% 같지 않게 **방향과 가깝다·멀다만** 살린다: 북쪽이 위인 기울인 평면(세로 0.6배)에 **화면 가운데에서 가까운 4곳**(`#10 ?lat=&lng=&nearest=4`, 반경과 상관없이)을 놓되, 방향은 가운데에서 본 **실제 방위**, 판 위 반지름(기울이기 전 px) = 안쪽 여백 65 + (판 끝 − 65) × √(거리 ÷ 가장 먼 곳 거리), 판 끝 = min(판 폭/2 − 28, (판 높이/2 − 40)/0.6), 화면 자리 = 가운데 + (r·sin θ, −r·cos θ·0.6). 현위치 받침(58×44)을 먼저 놓고 가까운 순으로 하나씩 놓으며, 큐브 몸([x−폭/2, y−높이×0.75, x+폭/2, y+높이×0.25])이 받침·앞서 놓은 큐브와 2px 안으로 붙으면 **같은 방향 바깥으로 3px씩 밀고**, 판 끝에서도 붙으면 **방향을 ±10·20·30° 튼다**(그래도 없으면 겹친 넓이가 가장 작은 자리). `mapMode.ts` `layoutMap`. 바닥은 격자 없이 판 색 `paper`(주인공 보기 `panelFrosted`보다 한 단 밝게), 화면 가운데 기준 **거리 고리 2개**(타원, 1px 점선 `inkStrong` 0.35): 바깥 = 가장 먼 곳×1.05 이하 가장 큰 둥근 값, 안쪽 = 그 절반 이하 가장 큰 둥근 값(0.1·0.2·0.3·0.5·1·1.5·2·3·5·10·15·20·30·50km), 반지름은 같은 √ 식, 고리 동쪽 끝에 그 값만(`"1.5KM"`·`"500M"`, 10 `type.gauge`), 오른쪽 위 `N`과 북쪽 삼각형. 큐브는 판 폭의 11% 작은 등각 큐브(면 글자 없음, 윗면 = V3 색), 큐브 위 **이름표**는 배경 없이 두 줄 왼쪽 정렬(이름 12/500 본문색 = 사람 목소리, 거리 10 `type.gauge` 대문자 = 계기판 목소리, 판 색 번짐만)이고 받침·큐브·앞선 이름표를 피해 위→아래→오른쪽→왼쪽 첫 빈 자리(없으면 겹침이 가장 작은 자리). 이름표 거리는 현위치 기준 **실제** 직선거리. 기점 받침은 늘 맨 위, 이름은 V1 기점 이름. 왼쪽 아래 `"가까운 4곳"`(축척 막대 없음). **빈 판 끌기**(6px 넘게, 웹은 누르는 순간 받음): 끄는 동안 판 전체(고리·큐브·받침)를 그대로 옮기고, 손을 떼면 끈 길이 × (가장 먼 곳 거리 ÷ 판 끝 반지름)만큼 옮긴 자리 기준 4곳을 다시 받아 같은 방식으로 놓는다. 현위치 받침은 가운데에서 본 방향으로 판 끝 × √(거리 ÷ 가장 먼 곳 거리)에 놓고(안쪽 여백 없음), 가장 먼 곳보다 멀면 받침을 그리지 않고 판 오른쪽 아래 둥근 **현위치 버튼**(40, 조준 아이콘, 접근성 `"현위치로"`) → 누르면 현위치 기준 4곳 다시. 큐브를 누르면 그 도서관 방문 페이지(V5), 기점을 누르면 원래 주인공 보기. 받기 실패·늦은 응답은 판을 마지막 그대로 둔다. **꾹 누르기**: 주인공 큐브 0.6초 → 메뉴 `"홈을 열면 처음 크게 보일 도서관"`(`"가장 가까운 곳"` + `기본` / `"최근 방문한 곳"`), 고르면 기기에 저장(C3)하고 바로 반영. **방문 페이지 ⋯ 메뉴(local-feed VISIT-2 G4)에서도 같은 설정을 같은 키로 바꾼다**(2026-11-19 L6). 홈은 방문 페이지로 가도 unmount되지 않으므로 **홈에 돌아올 때(focus) 저장값을 다시 읽어** 지금 값과 다르면 반영한다(설정 변경이라 고른 주인공을 되돌림, "최근 방문"이면 최근 방문도 다시 읽음). 홈에서 고른 값의 저장이 끝난 뒤에 읽고, 읽는 중에 홈에서 고르면 늦게 온 값은 버린다 **색(2026-11-20 홈 큐브 개편 H6, D 결정, 이전: 거리순 `fill1` → `fill2`·`fill3` 번갈아)**: 윗면 색은 휴관 `pinClosed`, 나머지는 룩과 무관한 20색 `CUBE_PALETTE`(`theme/tokens.ts`, D가 고른 값)에서 도서관 id로 고른 색(`paletteIndexOf(id, 20)`, 곱셈 해시 — 같은 도서관은 늘 같은 색). 거리순으로 앞선 곳이 먼저 갖고 이미 쓴 번호면 다음 번호로 넘겨 20곳까지는 겹치지 않는다. 2026-11-23 D안 뚜껑 글자 고정 페어: `marshmallow #51504D`, `neutral #535151`, `porcelain #505052`, `eggshell #504D4C`, `vanillaCanvas #4E4D4A`. 그 밖의 15색과 휴관 `pinClosed`는 `#FFFFFF`. 큰·작은 이름과 모든 큐브 모드에 같은 페어를 쓰며 뚜껑 글자는 대비 기준 및 혼합 계산에서 제외한다. 페어의 원본은 `theme/tokens.ts`에 둔다. **축**: 따로 그린 축 선·룰러 없음 — 96px 격자를 기점에 맞춰 기점을 지나는 격자선이 축 | 사용자 결정(C2 큐브·배치 v2 3차·전체 보기·0.8초·처음 주인공 기본값, 2026-11-18 D · 주인공 크기 E2-2·이웃 E1-A·이름 E3-2, 2026-11-19 D) / 7곳 상한·이름 6자 두 줄·옆면 흐림 0.38·끌기 시작 위치·이웃 먼저 끌기 판정·전체 보기 끌기 없음 기본값(Claude) | 코드 레포 `DESIGN.md` 결정 기록 "홈 파사드 블록 형태"·"홈 큐브 배치"·"홈 큐브 주변 배열/주인공 크기/이름 크기·자리 (H1)", 시안 `개발산출물/시안/홈_파사드_큐브_시안.html` 3번·`개발산출물/시안/홈_큐브_개편_시안.html`, `direction.ts` `facadeItems`·`heroScene`·`ringScene`·`pickByDrag`·`initialHeroId` |
| V4 | ~~같은 방향 여러 곳: 한 칸 안 거리순, `"+N곳 ↻"`로 넘김~~ **폐기(2026-11-18 홈 큐브)**: 칸 안에 쌓지 않고 모든 도서관이 각자 큐브로 걸친다(V3). 이전 지도 판의 `cluster`도 폐기 | 폐기(D 결정 "홈 큐브 배치") | 이전: 시안 C 총정리 §3.1 |
| V5 | **주인공 큐브**를 누르면(2026-11-18: 걸친 큐브·전체 보기 큐브는 주인공으로 바꾸기만, V3) **미리보기 없이** `router.push({ pathname: "/libraries/[libraryId]", params: { libraryId: String(id), ...(distanceM == null ? {} : { distanceM: String(distanceM) }) } })`. distanceM은 해당 #10 항목의 distance_m이 0 이상 안전한 정수일 때만 사용하며 null/잘못된 값은 생략한다(core K15, 2026-11-17 D 확정). 방문 페이지가 머지되기 전에는 core 스텁 화면이 열린다(`TODO(연결): B`) | 확인 | 큰 틀 결정 3·5, core K15 |
| V6 | 맨 위 검색창(문구 `"책 제목·저자를 검색"`)의 본문을 누르면 `router.push("/search")`. 검색창 안 오른쪽 `"도서관 찾기"` 버튼은 터치 영역을 따로 둔다(본문 누름과 겹치지 않음) | 확인 / 문구 기본값(Claude) | 결정 11·13, 명세서 8절 순서 9 |
| V7 | 위치를 못 쓰면(`locate` 결과 `ok: false`) 임시 시작 위치를 기점으로 블록을 놓고, 홈 하단 창 위쪽 끝 바로 위 가운데에 `"위치 허용하기"`. 누르면 `requestLocationPermission()` → 허용이면 현재 위치로 다시 불러온다. **임시 시작 위치 순서(core K18):** ① 기본 도서관이 있으면 그 좌표로 `#10 ?lat=&lng=` ② 없으면 `getLastRegion()`의 지역을 `#10 ?dtl_region=`로 받아 좌표 가운데(V12와 같은 중앙값 계산)을 기점으로, 블록은 그 결과(받기 실패·좌표 0곳이면 ③) ③ `DEFAULT_START`. 기점 이름은 모두 `"임시 시작점"`. **지역 기억(2026-11-18):** 찾기 창에서 지역을 고르면 그 코드, 도서관을 고르면 그 도서관의 `dtl_region_code`(없으면 쓰지 않음)를 `setLastRegion()`으로 둔다. **임시 시작점에서 0곳(예외 #2, `nearest`도 없을 때)이면** `"지역 골라 시작"`을 보이고, 누르면 "도서관 찾기" 창(V11)을 연다 | 확인 · 시작 위치 값 미확인(임시) Q-17 / 지역 기억·"지역 골라 시작" D 결정(2026-11-18, C-68) · 문구 기본값(Claude) | 큰 틀 결정 12, 코드 레포 `진행_시연전개선.md` S2 |
| V8 | ~~목록 모드(지도 `onError` → 시군구 도서관 목록)~~ **폐기(2026-11-17)**: 홈에 지도가 없어 지도 실패 경로가 없다. 서버 오류는 예외 #1로 처리한다 | 폐기(시안 C) | 이전: 결정 2, 예외 #1 |
| V9 | ~~목록 모드 `"새로고침"` → 지도 다시 만들기~~ **폐기(2026-11-17)**(V8과 같음) | 폐기 | 이전: 명세서 2절 12 |
| V10 | **보는 위치 바꾸기**: 지도 끌기와 `"이 지역에서 다시 찾기"`는 **폐기**(2026-11-17). 보는 위치는 "도서관 찾기"(V11·V12)로만 바꾼다. 보는 위치가 현재 위치와 다르면(`origin === "moved"`) 홈 하단 창 위쪽 끝 바로 위 가운데에 `"현재 위치로"`(누르면 현재 위치 주변으로 돌아옴). `"위치 허용하기"`와 `"현재 위치로"`는 같은 자리이고 함께 뜨지 않는다 | 확인 / 버튼 자리 기본값(Claude) | 결정 13 보완(끌기 부분 폐기), 시안 C |
| V11 | **"도서관 찾기" 창**: 위에서 반쯤 내려오는 하얀 창(`paper`, 입력칸 테두리 선), 아래 홈은 흐리게(검정 30% 덮개). 열리면 입력칸에 바로 키보드. 입력 300ms 뒤 찾는다: 지역은 `searchRegions(q)`(core `regions.ts`, 최대 12 — 2026-11-20 D: "광주"·"중구"가 잘리지 않게, 이전 5), 도서관은 `#10 ?q=`(최대 20). 목록은 지역 먼저, 그 아래 도서관. 결과 줄 앞에 핀 그림 없음. 찾기 전 추천 검색어 없음, 안내 한 줄만 | 확인(결정 1) / 300ms·개수·덮개 기본값(Claude) | 결정 1, 명세서 0절 |
| V12 | 찾기 결과를 누르면 창을 닫고 기점을 그곳으로 옮긴다: 도서관이면 그 좌표 + 그 블록 테두리(`selectedId`), 지역이면 그 지역 `#10 ?dtl_region=` 결과 좌표의 가운데(위도·경도 각각 **중앙값**, 2026-11-18 C-68: 좌표가 잘못 들어간 도서관 하나에 평균이 수십 km 끌려가서)를 기점으로 하고 블록을 그 결과로 바꾼다. **방문 페이지로 바로 가지 않는다**. 이전의 "목록 모드에서는 목록을 바꾼다"는 V8 폐기로 없음 | 확인 / 지역 중심 계산 기본값(Claude) | 명세서 0절 "도서관 찾기 결과를 누르면", 2절 7·10 |
| V13 | 창은 창 밖 흐린 곳 누르기, 뒤로 가기(Android 기기 버튼), 창 안 `"‹"`로 닫힌다 | 확인(명세서 8절 순서 9) | |
| V14 | 같은 버튼 연타·지역 바꾸기 중 늦은 응답: 화면 상태마다 `createLatestRunner` 하나(늦은 응답은 버린다). (`"이 지역에서 다시 찾기"` 흐림은 V10 폐기로 없음) | 확인(예외 #3) | AC-RACE |
| V15 | 불러오는 중: 파사드 위에 `"도서관을 찾는 중…"` 작은 알약. 화면을 가리는 큰 동그라미는 쓰지 않는다 | 기본값(Claude)(명세서 8절 순서 1) | |
| V16 | 홈은 로그인 없이 그대로 보인다. 남의 기록을 보여 주는 곳이 없다 | 확인(예외 #4) | NFR-01 |
| V17 | 홈 탭 화면은 B의 `DefaultLibraryGate`(앱을 켤 때 기본 도서관이면 방문 페이지로 보내는 부품, `local-feed.md` VISIT-2)를 화면 맨 위에 한 번 놓는다. B가 머지하기 전에는 놓지 않고 `// TODO(연결): B DefaultLibraryGate` 한 줄만 | 기본값(Claude) | `기능_배정.md` B절 "앱을 켤 때 지도를 건너뛰는 분기 … 누가 만들지 정한다" |
| V18 | **큐브와 홈 하단 창(2026-11-18 개정)**: 파사드와 하단 창은 같은 영역을 쓴다. 큐브 배치(V3)는 판 폭 × **창이 평소 높이일 때 창 위로 보이는 높이**(`snapOffsets(boardHeight).half`) 안에서 계산한다(재기 전에는 390×325). 주인공은 그 판 폭의 77%·높이의 94% 안에서 가장 크고(2026-11-19 E2-2), 이웃은 그 판의 모서리에서 잘린다(E1-A). 가로 화면(844×412 웹)은 보이는 높이가 약 120px라 주인공이 최소 0.55배로 작다(남은 일) | 기본값(Claude) | 이전: 사후 검토 ③-2 `quadLayout`, PR-B |

#### C2. 엔드포인트 / 주요 함수

A는 자기 엔드포인트가 없다. 부르는 것(모두 `core.md` LIB-0 C2·C3의 모양, 앱 함수는 `mobile/src/lib/publicApi.ts`):

| 메서드·경로 | 인증 | 부르는 때 | 앱 함수 | 목록 정렬 | 연타 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/libraries?lat=&lng=&radius_km=` (#10) | 없음 | 앱 시작, 오류 뒤 "새로고침", "현재 위치로", 찾기 창 도서관 결과(늘 `radius_km=2`, C-96. "더 넓게 찾기" 없앰) | `fetchLibrariesNearby` | 거리순(서버), 비면 `nearest` | 러너가 앞 요청 폐기 |
| `GET /api/v1/libraries?lat=&lng=&nearest=4` (#10, C-96 v2) | 없음 | 지도 모드 들어갈 때·끌고 손 뗄 때·현위치 버튼 | `fetchLibrariesNearest` | 거리순(서버) | 지도 모드 러너가 앞 요청 폐기 |
| `GET /api/v1/libraries?dtl_region=` (#10) | 없음 | 찾기 창 지역 결과 누름 | `fetchLibrariesInRegion` | 이름순(서버) | 같음 |
| `GET /api/v1/libraries?q=` (#10) | 없음 | 찾기 창 입력 | `searchLibrariesByName` | 이름순, 최대 20 | 같음 |

A가 만드는 앱 함수(다른 기능은 쓰지 않는다):

- `mobile/src/features/library-visit/useHomeLibraries.ts`: `useHomeLibraries(): { mode: "map" | "list"; center: LatLng; viewSeq: number; origin: "current" | "start" | "moved"; libraries: LibrarySummary[]; status: "loading" | "ready" | "empty" | "error"; radiusKm: 3 | 5; selectedId: number | null; reloadHere(center: LatLng, stillHere?: () => boolean): void; backToCurrent(): void; widen(): void; showRegion(code: string): void; focusLibrary(lib: LibrarySummary): void; onMapError(): void; retryMap(): void; allowLocation(): Promise<void> }`
  - 실제 코드에 맞춤(2026-11-17): `viewSeq`(기점을 다시 정할 때마다 바뀜, 파사드가 넘겨 둔 칸을 되돌리는 신호), `reloadHere`의 `stillHere`(지도 판 잔재, 지금 부르는 곳은 오류 뒤 새로고침뿐이고 넘기지 않음).
  - **`mode`·`onMapError`·`retryMap`은 V8·V9 폐기로 홈이 부르지 않는다.** 코드에는 남아 있고(늘 `"map"`), 다음에 VISIT 홈 코드를 고칠 때 이 셋과 `stillHere`를 함께 뺀다(그 PR에서 이 줄도 고친다). 그 전까지 새 코드에서 쓰지 않는다
- `mobile/src/features/library-visit/direction.ts`(순수 함수, 2026-11-18 개정): `computeBearingDeg(from, to): number`, `computeDistanceMeters(from, to): number`, `formatCompassCode(bearingDeg): string`, `facadeItems(center: LatLng, libs: LibrarySummary[]): FacadeItem[]`, `shownItems(items, heroId): FacadeItem[]`, `assignSpineTones(items: FacadeItem[]): Map<number, SpineTone>`, `initialHeroId(items, rule: HeroRule, recentId): number | null`, `sectorOf(bearingDeg, W, H): Sector`, `heroScene(items, heroId, W, H): FacadeScene`, `ringScene(items, W, H): FacadeScene`, `pickByDrag(items, heroId, dx, dy): number | null`, `pickByDragScene(scene: FacadeScene, items, heroId, dx, dy): number | null`(2026-11-19, 주인공 모드 끌기 — 걸친 이웃 먼저), 상수 `HERO_W_F = 0.77`·`PEEK_RATIO = 0.88`·`PEEK_MAX = 3` (V3). `groupLibrariesForFacade`·`FacadeSlot`·`FacadeKind`는 없앰
- `mobile/src/features/library-visit/FacadeHome.tsx`: `FacadeHome(props: { center; viewSeq?; libraries; originTitle; originSub; selectedId; heroRule?; recentId?; onHeroRuleChange?(rule); onLibraryPress(lib) })`(V3·V18, 2026-11-18: `radiusKm`·`quadLayout`·`upperLayout`·`horizontalPlace` 없앰), `topFont(big: string, small?: string | null): { fontSize; lineHeight; lines: 1 | 2; text; smallSize }`(V3 이름 크기, 2026-11-19 E3-2 — 이전 `topFont(name, role, scale)`), 상수 `TWO_LINE_FROM = 6`·`SMALL_RATIO = 0.38`
- `mobile/src/features/library-visit/shortName.ts`(2026-11-19 큐브 이름 v2, 순수, 이전 L6 `coreLibraryName`은 없앰): `type CubeName = { big: string; small: string | null }`, `cubeName(name: string, lib?: { address; area_label; dtl_region_code? }): CubeName`, `cubeNameText(n: CubeName): string`, `regionOf(lib: { address; area_label }): string | null`(그대로), `cubeNames(libs: { id; name; address; area_label; dtl_region_code? }[]): Map<number, CubeName>`(V3 이름·겹침 처리). 규칙 표: `cubeNameRule.ts`(`BIG_ORDER`·`SMALL_ORDER`·낱말 목록)
- `mobile/src/features/library-visit/heroText.ts`(2026-11-19 L6, 순수): `HERO_MENU_TEXT = { menuTitle, nearest, recent, basic }` — 홈 꾹 누르기 메뉴와 local-feed 방문 ⋯ 메뉴가 함께 쓴다
- `mobile/src/features/library-visit/heroPref.ts`(2026-11-18, 홈은 `deps.ts`로 부름 · 2026-11-19 L6부터 local-feed `VisitMenu.tsx`도 직접 부름): `getHeroRule(): Promise<HeroRule>`(저장 없음·실패면 `"nearest"`), `setHeroRule(rule): Promise<void>`(실패는 조용히), `getRecentVisitedLibraryId(): Promise<number | null>`(`getFrequentLibraries`에서 `lastVisitedOn`이 가장 늦은 곳, 같은 날이면 많이 간 곳)
- `mobile/src/features/library-visit/useFindLibrary.ts`: `useFindLibrary(): { query: string; setQuery(q: string): void; regions: Region[]; libraries: LibrarySummary[]; status: "idle" | "loading" | "ready" | "empty" | "error" }`
- `mobile/src/features/library-visit/format.ts`: `formatDistance(m: number): string`(1000 미만 `"420m"`, 이상 소수 한 자리 `"1.3km"`), `todayLine(t: Today): string | null`(`is_closed === true` → `"휴관"`, `hours_text` 있으면 그 값, 그 밖 `null`)

#### C3. 쓰는 응답 필드와 화면 문구

| 구분 | 필드/키 | 타입 | 필수 | 어디에 (명세서 대응) |
| :--- | :--- | :--- | :--- | :--- |
| 응답(#10) | `items[].id` | `int` | Y | 블록 → 방문 페이지 `libraryId` (V5) |
| 응답(#10) | `items[].name` | `str` | Y | 블록 이름 (V3) |
| 응답(#10) | `items[].latitude`, `longitude` | `float \| null` | Y | 방위·블록 칸(V3). `null`이면 블록을 만들지 않는다(목록 모드가 없어져 홈에 안 보임). 결과가 있는데 모두 `null`이면 하단 창 위 안내 카드 `"이 지역 도서관은 위치 정보가 없어 여기에 놓지 못했어요."`(2026-11-17 사후 검토 ③-3, 사용자 결정: 안내만) |
| 응답(#10) | `items[].distance_m` | `int \| null` | Y | 블록 거리 글자·거리순(V3·V4). `null`·잘못된 값이면 직선거리 |
| 응답(#10) | `items[].area_label` | `str \| null` | Y | 블록 지역 줄(V3) |
| 응답(#10) | `items[].address` | `str \| null` | Y | `area_label`이 없을 때 블록 지역 줄 |
| 응답(#10) | `items[].dtl_region_code` | `str \| null` | Y | (V8 폐기로 홈에서 안 씀) |
| 응답(#10) | `items[].today.is_closed`, `hours_text` | `bool \| null`, `str \| null` | Y | V3 TODAY·상태 배지. 휴관 미확인과 시간 미확인을 독립 표시하고 공용 Today는 core LIB-0 C3을 따른다 |
| 화면 문구 | 큐브 TODAY | — | — | 휴관 확정 `오늘 휴관`, 유효 시간은 그대로, 나머지 `운영시간 미확인`. 배지는 휴관 판정만 따른다 |
| 기기 | `localone:default_library:v1` | core C3 | N | 임시 시작 위치(V7) — `getDefaultLibrary()`로만 읽는다 |
| 기기 | `localone:last_region:v1` | core C3 | N | 임시 시작 위치(V7) 두 번째 — `getLastRegion()`으로 읽고 `setLastRegion()`으로 쓴다(2026-11-18, C-68) |
| 화면 문구 | 검색창 | — | — | `"책 제목·저자를 검색"` (기본값(Claude)) |
| 화면 문구 | 찾기 버튼 | — | — | `"도서관 찾기"` |
| 화면 문구 | 위치 버튼 | — | — | `"위치 허용하기"` |
| 화면 문구 | 돌아오기 버튼 | — | — | `"현재 위치로"` |
| 화면 문구 | 불러오는 중 | — | — | `"도서관을 찾는 중…"` |
| 화면 문구 | 블록 휴관 | — | — | `"오늘 휴관"` |
| 화면 문구 | 같은 방향 넘기기 | — | — | `"+N곳 ↻"` (읽기 이름 `"같은 방향 도서관 N곳 더 보기"`) |
| 화면 문구 | 기점 이름 | — | — | 주인공 보기 `"지도 보기"`(C-96 사용자 결정) / 지도 모드 `"현위치"` / `"임시 시작점"` / `"이동한 지역"` (기본값(Claude)) |
| 화면 문구 | ~~"이 지역에서 다시 찾기"·"도서관 n곳"·"지도를 불러오지 못했어요"~~ | — | — | 폐기(V4·V8·V10, 2026-11-17) |
| 화면 문구 | 예외 #1 | — | — | `"지금은 도서관을 불러올 수 없어요."` + `"↻ 새로고침"` |
| 화면 문구 | 예외 #2 | — | — | `"가까운 곳에서 도서관을 찾지 못했어요."`(응답에 `nearest`가 없을 때만, "더 넓게 찾기" 없음 — C-96) |
| 화면 문구 | 찾기 창 안내(입력 전) | — | — | `"지역이나 도서관 이름을 적어 주세요"` (기본값(Claude)) |
| 화면 문구 | 찾기 결과 없음 | — | — | `"‘<입력한 글자>’에 맞는 지역·도서관을 찾지 못했어요."` |
| 화면 문구 | 찾기 실패 | — | — | `"지금은 도서관을 불러올 수 없어요."` + `"↻ 새로고침"` (예외 #1과 같음) |

#### C4. 플랫폼 분기 표

A의 코드에는 분기가 없다. 지도·위치·기기 저장의 분기는 `core.md` APP-0 C4가 맡는다.

| 분기 지점 | 공통 처리 | iOS | Android | 웹 | 모아 둘 곳 | 확인 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 찾기 창의 키보드 | 창이 화면 위 절반이라 키보드를 피하지 않는다. 결과 목록은 `keyboardShouldPersistTaps="handled"` | 같음 | 같음 | 같음 | 분기 없음 | 키보드가 결과 첫 줄을 가리지 않음(웹·Android: A / iOS: D) |
| 뒤로 가기로 창 닫기 | `BackHandler.addEventListener("hardwareBackPress")` — 다른 플랫폼에서는 아무 일도 안 일어나는 공통 API | 해당 없음 | 기기 뒤로 버튼 | 해당 없음(`‹`·창 밖으로 닫음) | 분기 없음 | Android 뒤로 버튼에 창만 닫힘 |

#### C5. 테이블

해당 없음: A는 서버 테이블이 없다(05 §2). 기기 저장은 `core.md` C3의 키를 읽기만 한다.

#### C6. 검증과 에러 처리 (명세서 3절 예외와 1:1)

| 명세서 예외 # | 발생 조건 | 받는 응답 | 화면 문구·동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| 예외 #1 | 인터넷 끊김·서버 오류 | `ApiCallError`(`status 0`·`503 DB_UNAVAILABLE` 등) | 하단 창 위쪽 끝 위 안내 카드에 C3 예외 #1 문구 + 새로고침(같은 기점으로 다시 조회) | 기기 저장 무변경 |
| ~~예외 #1-b~~ | ~~지도만 안 뜸~~ | — | 폐기(홈에 지도 없음, V8) | — |
| 예외 #2 | 반경 안 0곳 | `200`, `items: []`, `nearest` | `nearest`를 주인공으로(안내 없음). `nearest`도 없으면 C3 예외 #2 문구 | 같음 |
| 예외 #3 | 버튼 연타, 지역을 빨리 바꿈 | 늦은 `200` | 러너가 `stale` → 화면 무변경. 다시 찾기 버튼은 요청 중 흐림 | 요청 하나만 반영 |
| 예외 #4 | 로그인 안 함 | — | 모습 같음(V16) | — |
| (추가) 찾기 창 결과 0건 | 지역 0 + `#10 ?q=` `items: []` | `200` | C3 찾기 결과 없음 | — |
| (추가) 입력이 31자 이상 | 서버 422가 나지 않게 앱이 30자에서 자른다 | — | 자른 글자로 찾음 | — |
| (추가) 위치 거부·시간 초과 | `locate` `ok: false` | — | V7 | 좌표 저장 없음(지역 코드만, V7) |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | 상대 머지 전 가짜 값 |
| :--- | :--- | :--- |
| D `core` LIB-0-P1 | #10(세 방식) | `core.md` LIB-0 C7의 #10 JSON. `q`면 같은 `items`를 이름으로 거른 것, `mode: "search"` |
| D `core` APP-0-P1 | `theme`, `locate`, `requestLocationPermission`, `createLatestRunner`, `publicApi`, `searchRegions`, `getDefaultLibrary`, `DEFAULT_START` | `core.md` APP-0 C7. 지역 표 가짜: `[{ code: "11010", sido: "서울", sigungu: "종로구", label: "서울 종로구" }, { code: "11030", sido: "서울", sigungu: "용산구", label: "서울 용산구" }]` |
| D `core` APP-0-P2 | 홈 탭 파일·`/libraries/[libraryId]`·`/search` 경로 | 머지 전에는 `mobile/src/features/library-visit/HomeScreen.tsx`만 만들고 시험으로 확인한다. 경로 이동은 `router.push` 호출을 시험에서 단언 |
| D `core` APP-0-P3 | ~~`KakaoMap`~~ | 홈은 2026-11-17부터 쓰지 않는다. 어댑터(`mobile/src/lib/map/*`)는 지우지 않는다(책 찾기 쪽 사용은 코드 레포 `00` §5 "제안", book-search A8과 충돌해 채택 전) |
| (없앰, C-96) | 홈 반경은 설정을 읽지 않는다(늘 2). 검색 반경 설정 2·3·5는 기기 저장(`lib/searchRadius.ts`) | — |
| B VISIT-2 | 방문 페이지 화면, `DefaultLibraryGate` | core 스텁 화면 / 놓지 않음(V17) |
| C LIB-1 | 책 검색 화면 | core 스텁 화면 |

### 구현 계획

#### P1. 확인한 기존 코드 전제

| 참조 대상 | 실제 경로와 줄 | 재사용 |
| :--- | :--- | :--- |
| 로그인 상태 | `mobile/src/auth/AuthProvider.tsx:253` | `useAuth().status` (반경 설정 연결 때만) |
| 서버 호출 | `mobile/src/auth/apiFetch.ts:72` | 직접 쓰지 않고 `publicApi`를 쓴다 |
| 공통 부품 | `core.md` APP-0 C2 표 | `theme`, `lib/*` — 다시 만들지 않는다(CLAUDE.md 8절 3항). `lib/map/KakaoMap`은 홈에서 안 쓴다(2026-11-17) |
| 시험 도구 | `mobile/package.json` `jest-expo`, `@testing-library/react-native` | `@jest/globals` import, `await render`, `mock*` 이름(DEF-005) |
| 화면 기준 | `specs/library-visit/세부/VISIT-1_시안.html`(시안 C) | 값·배치. 색은 토큰 이름으로 |

#### P2. 파트 분할과 담당 파일

> **구현 이력(2026-11-17)**: 아래 VISIT-1-P1~P3은 지도 판으로 머지된 기록이다. 홈 시안 C 전환(PR #141 통합)에서 `LibraryMap.tsx`·`LibraryList.tsx`·`__tests__/home-map.test.tsx`를 지우고 `FacadeHome.tsx`·`direction.ts`·`__tests__/home-facade.test.tsx`·`__tests__/direction.test.ts`를 더했다. 지금 VISIT-1 파일(A 담당, `mobile/src/features/library-visit/`): `HomeScreen.tsx`, `FacadeHome.tsx`, `direction.ts`, `useHomeLibraries.ts`, `FindLibrarySheet.tsx`, `useFindLibrary.ts`, `format.ts`, `deps.ts`, `__fakes__/publicApi.ts`, `__tests__/home-list.test.tsx`·`home-facade.test.tsx`·`direction.test.ts`·`home-move.test.tsx` + `mobile/app/(tabs)/index.tsx`. 다음 VISIT-1 수정은 이 목록을 허용 파일로 새 파트 머리말을 만든다

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 명세서 항목 |
| :--- | :--- | :--- | :--- |
| `VISIT-1-P1` 홈 틀·위치·도서관 목록 | `feat/library-visit-VISIT-1-part1` | `mobile/app/(tabs)/index.tsx`, `mobile/src/features/library-visit/HomeScreen.tsx`, `mobile/src/features/library-visit/useHomeLibraries.ts`, `mobile/src/features/library-visit/LibraryList.tsx`, `mobile/src/features/library-visit/format.ts`, `mobile/src/features/library-visit/__fakes__/publicApi.ts`, `mobile/src/features/library-visit/__tests__/home-list.test.tsx` | 결정 2, V1·V2·V5~V9·V15·V16, 예외 #1·#2·#4, 2절 1·3·9·11·12 |
| `VISIT-1-P2` 지도·핀·묶음 | `feat/library-visit-VISIT-1-part2` | `mobile/src/features/library-visit/HomeScreen.tsx`, `mobile/src/features/library-visit/LibraryMap.tsx`, `mobile/src/features/library-visit/useHomeLibraries.ts`, `mobile/src/features/library-visit/__tests__/home-map.test.tsx` | 결정 3, V3·V4·V5, 2절 1·2·2-1·2-2 |
| `VISIT-1-P3` 보는 위치 바꾸기·도서관 찾기 창 | `feat/library-visit-VISIT-1-part3` | `mobile/src/features/library-visit/HomeScreen.tsx`, `mobile/src/features/library-visit/FindLibrarySheet.tsx`, `mobile/src/features/library-visit/useFindLibrary.ts`, `mobile/src/features/library-visit/useHomeLibraries.ts`, `mobile/src/features/library-visit/__tests__/home-move.test.tsx` | 결정 1, V10~V14, 예외 #3, 2절 4~8·10·13 |

- 공유 파일 구역: 없음. `mobile/app/(tabs)/index.tsx`는 VISIT-1-P1부터 A 파일이다(내용은 `HomeScreen`을 그리는 한 줄과 `DefaultLibraryGate` 자리 주석).

##### 파트 머리말 — VISIT-1-P1

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `VISIT-1-P1` |
| 2. 담당 역할 | A |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `82fb574fb59d4a73beabcbf4b77fa200998a5852` (본문 커밋) |
| 5. 선행 태스크 | 없음. `APP-0-P1`·`APP-0-P2`·`LIB-0-P1` 머지 전이면 C7 가짜 값으로 진행 |
| 6. 수정 허용 파일 | 위 표 `VISIT-1-P1` 7개 |
| 7. 금지된 결정 | 새 엔드포인트·새 라이브러리·새 기기 저장 키 금지. `Platform.OS` 금지. 방문 페이지·책 검색 화면 만들기 금지 |
| 8. 완료 조건 | 결정 2, V1·V2·V5~V9·V15·V16, 예외 #1·#2·#4 + P5 `VISIT-1-P1` 시험 통과 + 웹·Android 실제 화면 |
| 9. 검증 명령 | `mobile`에서 `npm ci` → `npx tsc --noEmit` → `npx jest --runInBand src/features/library-visit` → `npx expo export --platform web` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

##### 파트 머리말 — VISIT-1-P2

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `VISIT-1-P2` |
| 2. 담당 역할 | A |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `82fb574fb59d4a73beabcbf4b77fa200998a5852` (본문 커밋) |
| 5. 선행 태스크 | `VISIT-1-P1` 머지. `APP-0-P3`(지도 어댑터) 머지 전이면 `KakaoMap` 가짜(받은 `markers`를 시험에서 읽을 수 있게 그리는 목)로 진행하고 실제 지도 확인은 머지 뒤 |
| 6. 수정 허용 파일 | 위 표 `VISIT-1-P2` 4개 |
| 7. 금지된 결정 | 지도 SDK를 직접 부르지 않는다(`KakaoMap`만). 지도에 대출 가능 표시 금지 |
| 8. 완료 조건 | 결정 3, V3·V4·V5 + P5 `VISIT-1-P2` 시험 + 웹·Android 실제 지도(iOS는 D `needs-ios`) |
| 9. 검증 명령 | VISIT-1-P1과 같음 |
| 10. 보고 형식 | 위와 같음 |

##### 파트 머리말 — VISIT-1-P3

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `VISIT-1-P3` |
| 2. 담당 역할 | A |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `82fb574fb59d4a73beabcbf4b77fa200998a5852` (본문 커밋) |
| 5. 선행 태스크 | `VISIT-1-P2` 머지 |
| 6. 수정 허용 파일 | 위 표 `VISIT-1-P3` 5개 |
| 7. 금지된 결정 | 보는 위치를 기기에 저장 금지. 찾기 결과에서 방문 페이지로 바로 가기 금지(V12) |
| 8. 완료 조건 | 결정 1, V10~V14, 예외 #3 + P5 `VISIT-1-P3` 시험 + 웹·Android |
| 9. 검증 명령 | VISIT-1-P1과 같음 |
| 10. 보고 형식 | 위와 같음 |

#### P3. 새 라이브러리

| 쪽 | 패키지 | 용도 | 설정 |
| --- | --- | --- | --- |
| 앱 | 없음(`expo-location`·`react-native-webview`는 core APP-0이 들인다) | — | — |

#### P4. 핵심 흐름 골격

```ts
// useHomeLibraries.ts — 위치 → 주변 조회, 실패는 목록 모드, 늦은 응답 폐기
const runner = useMemo(() => createLatestRunner(), []);       // 한 화면에 하나 (리렌더로 새로 만들지 않는다)
async function load(center: LatLng, origin: Origin, radiusKm: 3 | 5) {
  setStatus("loading");
  const r = await runner.run((signal) => fetchLibrariesNearby(center.lat, center.lng, radiusKm, signal));
  if (r.status === "stale") return;                           // 예외 #3: 화면 무변경
  if (r.status === "error") { setStatus("error"); return; }   // 예외 #1
  setLibraries(r.value.items);
  setStatus(r.value.items.length === 0 ? "empty" : "ready");  // 예외 #2
  setCenter(center); setOrigin(origin);
}
async function start() {
  const loc = await locate(abort.signal);
  if (loc.ok) return load({ lat: loc.lat, lng: loc.lng }, "current", radius);
  const defId = await getDefaultLibrary();                    // 기본 도서관이 있으면 그 좌표 (V7)
  const def = defId != null ? await fetchLibrary(defId).catch(() => null) : null;
  const startAt = def?.latitude != null && def.longitude != null
    ? { lat: def.latitude, lng: def.longitude } : { lat: DEFAULT_START.lat, lng: DEFAULT_START.lng };
  return load(startAt, "start", radius);
}
async function enterListMode() {                              // 2026-11-17 폐기(V8): 부르는 곳 없음, 다음 수정 때 뺀다
  setMode("list");
  const code = libraries.find((l) => l.dtl_region_code)?.dtl_region_code ?? DEFAULT_START.dtlRegion;
  const r = await runner.run((s) => fetchLibrariesInRegion(code, s));
  if (r.status === "ok") { setLibraries(r.value.items); setStatus(r.value.items.length ? "ready" : "empty"); }
  else if (r.status === "error") setStatus("error");
}
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| VISIT-1-P1 | `starts at current location and lists nearby` | `locate` ok(정독 좌표), 가짜 #10 | 화면 렌더 | `fetchLibrariesNearby(37.5815,126.9831,3)` 1번, 도서관 3곳 이름 | 위치 무시 |
| VISIT-1-P1 | `location denied opens start position with allow button` | `locate` denied, 기본 도서관 없음 | 렌더 | `DEFAULT_START` 좌표로 조회, `"위치 허용하기"` 보임, `"현재 위치로"` 안 보임 | V7 누락 |
| VISIT-1-P1 | `default library position is used when location denied` | denied, `getDefaultLibrary()`=101 | 렌더 | 101 좌표로 조회 | V7 |
| VISIT-1-P1 | `last region is used when location denied and no default` | denied, 기본 도서관 없음, `getLastRegion()`=`"11030"` | 렌더 | `fetchLibrariesInRegion("11030")`, 그 결과 블록, `"임시 시작점"` | V7 ②(C-68) |
| VISIT-1-P1 | `empty start offers region pick and remembers it` | denied, 기본·지역 없음, #10 `items: []` | `"지역 골라 시작"` → 찾기 창 지역 누름 | 찾기 창 열림, `"더 넓게 찾기"` 없음, `setLastRegion(code)` | V7(C-68) |
| VISIT-1-P1 | ~~`map error switches to region list`~~ **폐기(2026-11-17, 홈에 지도 없음)** | `KakaoMap` 가짜가 `onError("no_key")` | 렌더 | `fetchLibrariesInRegion("11010")`, `"지도를 불러오지 못했어요"`, 줄 `정독도서관 · 화동 · 09:00~22:00`, 종로 줄 `"휴관"` | 결정 2 |
| VISIT-1-P1 | ~~`list row press opens visit page`~~ **폐기(2026-11-17, 홈에 지도 없음)** | 목록 모드 | 정독 줄 누름 | `router.push({pathname:"/libraries/[libraryId]", params:{libraryId:"101",distanceM:"420"}})`(#10 distance_m=420). null/잘못된 거리면 distanceM 키 없음 | 경로·값 오기 |
| VISIT-1-P1 | `search bar opens book search` | — | 검색창 본문 누름 | `router.push("/search")`, 찾기 창 안 열림 | V6 터치 겹침 |
| VISIT-1-P1 | `network error shows reload and retries` | #10 `NETWORK` 오류 | 렌더 → "새로고침" | 예외 #1 문구, 두 번째 호출 | 오류 삼킴 |
| C-96 | `home asks 2km; empty radius shows the nearest library as hero without a notice (C-96)` | #10 `items: []`, `nearest` | 홈 열기 | `radius_km=2`로 호출, `nearest`가 주인공, 예외 #2 문구·"더 넓게 찾기" 없음 | V2 |
| C-96 | `old server without nearest keeps the empty notice but no widen button` | #10 `items: []`, `nearest` 없음 | 홈 열기 | 예외 #2 문구, "더 넓게 찾기" 없음 | V2 |
| C-96 | `지도 보기 opens the map mode: nearest 4 around the origin, distance rings, name·distance labels, count, back restores (C-96 v2)` | 기본 | 기점 누름 → 큐브 누름 → 기점 | `nearest=4` 호출, 큐브·이름표(이름+거리)·`"가까운 3곳"`, 거리 고리·`N`(격자 없음), 현위치 버튼 없음, 큐브 누르면 방문 페이지, 기점 다시 → 주인공 | V3 |
| C-96 v2 | `map-mode.test.ts` 8건: √ 눌러 담기(안쪽 여백·판 끝), 고리 둥근 값(`1.5KM`·`500M`), 광주 캡처 4곳 겹침 없음·방향 30° 안·같은 방향 가까운 곳이 안쪽, 멀리 끌면 받침 없음, 빈 결과, 이름표 자리 | 순수 | — | 값 그대로 | V3 |
| VISIT-1-P1 | `no hardcoded colors in library-visit` | 소스 읽기 | `#[0-9a-f]{6}` 검색 | 0건 | PROJECT §3-14 |
| VISIT-1-P1 | `works signed out` | `useAuth` signedOut | 렌더 | 목록이 보임, 로그인 요구 없음 | 예외 #4 |
| VISIT-1-P2 | ~~`markers carry name distance and closed tone`~~ **폐기(2026-11-17, 홈에 지도 없음)** | 가짜 #10 | 지도 모드 렌더 | `markers` 3개: 정독 `subtitle "420m"` normal, 종로 closed, 남산 normal(모름) | V3 휴관 단정 |
| VISIT-1-P2 | ~~`libraries without coords are not markers`~~ **폐기(2026-11-17, 홈에 지도 없음)** | 좌표 없는 항목 | 렌더 | `markers`에 없음 | NULL 좌표 |
| VISIT-1-P2 | ~~`cluster is enabled`~~ **폐기(2026-11-17, 홈에 지도 없음)** | — | 렌더 | `KakaoMap` `cluster === true` | 결정 3 |
| VISIT-1-P2 | ~~`marker press opens visit page without preview`~~ **폐기(2026-11-17, 홈에 지도 없음)** | — | `onMarkerPress(102)` | `router.push` 102, 미리보기 창 없음 | V5 |
| VISIT-1-P3 | ~~`drag shows search here and reloads at center`~~ **폐기(2026-11-17, 홈에 지도 없음)** | — | `onRegionChange({lat:37.57,lng:126.99})` → "이 지역에서 다시 찾기" | 그 좌표로 조회, `"현재 위치로"` 보임 | V10 |
| VISIT-1-P3 | ~~`search here double press makes one request`~~ **폐기(2026-11-17, 홈에 지도 없음)** | deferred | 버튼 두 번 | 호출 1번, 버튼 흐림 | 예외 #3 |
| VISIT-1-P3 | `late response does not overwrite newer area` | deferred 2개 | 1번 시작 → 2번 시작 → 1번 늦게 끝 | 화면은 2번 결과 | AC-RACE |
| VISIT-1-P3 | `back to current restores current location` | 옮긴 상태 | "현재 위치로" | 현재 좌표로 조회, 버튼 사라짐 | |
| VISIT-1-P3 | `find sheet searches regions and libraries` | 입력 "종로" | 300ms 진행(가짜 타이머) | 지역 줄 먼저, `searchLibrariesByName("종로")` 1번 | 매 글자마다 요청 |
| VISIT-1-P3 | `find result moves map not visit page`(지금 이름 `find library result closes the sheet without opening the visit page`, 기점 이동) | 도서관 결과 | 누름 | 창 닫힘, `selectedId 101`, 중심 이동, `router.push` 없음 | V12 |
| VISIT-1-P3 | ~~`find result in list mode swaps region list`~~ **폐기(2026-11-17, 홈에 지도 없음)** | 목록 모드, 지역 결과 | 누름 | `fetchLibrariesInRegion("11030")` | V12 목록 |
| VISIT-1-P3 | `find sheet empty message` | 0건 | 입력 "연동" | `"‘연동’에 맞는 지역·도서관을 찾지 못했어요."` | |
| VISIT-1-P3 | `find sheet closes three ways` | 열린 창 | 창 밖·`‹`·`hardwareBackPress` | 각각 닫힘 | V13 |
| VISIT-1-P3 | `query longer than 30 is trimmed` | 35자 | 입력 | 요청 `q` 30자 | 422 노출 |
| 파사드(2026-11-17) | `blocks carry name, distance, compass code and closed band` | 가짜 #10 | 렌더 | 블록에 이름·거리·`"NW 315°"` 꼴 방위·`"오늘 휴관"` | V3 |
| 파사드 | `libraries without coords get no block` | 좌표 없는 항목 | 렌더 | 블록 없음 | NULL 좌표 |
| 파사드 | `distance falls back to straight-line when the server gives none` | `distance_m: null` | 렌더 | 직선거리 글자 | V3 |
| 파사드 | `two libraries sit west and east by longitude` | 2곳 | 렌더 | W·E 칸 | V3 dual |
| 파사드 | `same-direction libraries stack and the +N pill cycles without leaving the page` | 한 사분면 여러 곳 | `"+N곳 ↻"` 누름 | 다음 곳 보임, `router.push` 없음 | V4 |
| 파사드 | `block press opens visit page without preview` / `block press omits distanceM when distance is null or invalid` | — | 블록 누름 | V5 경로·값 | V5 |
| 파사드 | `origin plinth says current location and radius` | — | 렌더 | `"현위치"`·`"3KM"` | V1 |
| 파사드(PR-B) | `south blocks stay above the half sheet (board %ipx)` ×650·450·400, `quad layout keeps full blocks on tall boards and shrinks them on short ones` | 남쪽 도서관 | 판 `layout` | 남쪽 블록 아래 끝 ≤ half | V18 |
| 파사드 | `direction.test.ts` 9개(방위·하버사인·방위 코드·empty/single/dual/quad·거리 대체·스파인 색) | 순수 함수 | — | V3·V4 규칙 | 계산 오기 |

---

#### 2026-11-23 D 개정 시험 (VISIT-1)

| 대상 | 준비·실행 | 기대 단언 |
| --- | --- | --- |
| 뚜껑 | 20색과 휴관색, 큰·작은 이름 및 주인공·이웃·전체 보기 | V3 고정 페어 전수 일치 |
| TODAY | 휴관 미확인+유효 시간, 확정 휴관, 개관+유효 시간, 시간 없음 | V3 문구와 판정 배지가 독립적으로 표시 |

## VISIT-1b 홈 하단 창

- **담당 역할**: A · **대상 브랜치**: `main`
- **기준 명세서**: `specs/library-visit/세부/VISIT-1b.md` (커밋 SHA: `42a42c9`)
- **기준선**: `B1` + 이 판(B2 준비)
- **선행 설계**: 02 VISIT-06(C-61), 05 §6(방문 횟수 기기), 06 §2.5(하단 창은 26·9번 후보 → 아래 W2·W5에서 정함)
- **작성자**: D (시니어)

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| W1 | 창 순서: 맨 위 `"요즘 많이 읽는 책"`(2026-11-25 개정 C-88, 이전 `"이 동네 인기 도서"`) 옆으로 넘기는 한 줄(4~5권 보임, 최대 10권, **시리즈의 한 권(띄어 쓴 권수·권/부/편·(상)(중)(하) 표기)은 뺀다**(사용자 2026-11-25 "만화책과 시리즈물은 제외"). 순위 번호는 보이지 않고, 상위 10권을 받을 때마다 순서를 섞으며 같은 시리즈 다른 권은 붙지 않게 벌린다 — 2026-11-18 D 지시) → 그 아래 소식 칸(도서관 이름 알약 + 게시물 2열, 계속 이어짐). **가로 넘김 버튼(2026-11-25 개정 C-88, 시안 `실기기개선_P2-P4_시안.html` #el-arrows 후보 A — 이전: 웹에서만 머리 줄 오른쪽 버튼)**: 웹·iOS·Android 모두 책 줄 위 왼쪽·오른쪽 끝, 표지 높이 가운데에 유리 원 버튼(보이는 지름 32, 누르는 자리 44×44, 바탕 `paper` 62% + `paper` 75% 테두리 + `shadowSoft`, 웹은 뒤 흐림 8). 더 갈 곳이 없는 쪽 버튼은 숨긴다. 손가락 밀기는 그대로. 공통 부품 `mobile/src/lib/HorizontalArrows.tsx`(`useHorizontalScroll`·`GlassArrows`), 접근성 이름 `"<줄 이름> 이전/다음"`. 한 번 이동은 보이는 폭의 85%. | 확인(결정 1) / 10권 기본값(Claude) | 결정 1 |
| W2 | **(2026-11-25 개정 C-88, 설계명세 Y-4 A안 반영. 이전: 단골·가까운 도서관 기준 `#9 ?library_id=`)** 홈 책 줄은 늘 `#9`를 쿼리 없이 부른다 = YES24 스테디셀러(만화·성인물은 서버가 이미 뺌), YES24 실패·미설정이면 서버가 정보나루 전국 인기로 폴백. 응답 `basis_label`을 칸 제목 옆 작은 글자로, YES24면 `출처: YES24` 한 번. 도서관별 대출 인기는 방문 페이지 책장(VISIT-3 `popular`)에서 본다 | 확인(사용자 2026-11-25 "YES24 인기도서를 활용하기로 한 것") | 명세서 0절 "인기 도서 범위 … 집계 기준은 Q-31(D)" → 도서 인기는 Q-42, 게시물 인기 Q-31과 별개 |
| W3 | 창 높이 세 군데: **반쯤(기본, 화면의 50%)** / 올림(맨 위 검색창 바로 아래까지) / 내림(제목 한 줄 높이 56px만). 손을 떼면 가까운 자리로 붙는다(속도 0.5 이상이면 그 방향 다음 자리). 홈 파사드는 창 뒤에 그대로 있다(2026-11-17 전: 지도) | 확인(결정 2) / 숫자 기본값(Claude) | 결정 2 |
| W4 | **단골 도서관**: `getFrequentLibraries(3)`(core C2, 방문 기록은 B가 방문 페이지에서 쓴다). 알약은 많이 간 순, 첫째가 켜짐. 이름은 `#11`로 받는다(한 곳 실패하면 그 알약만 빼고 나머지로) | 확인(결정 1) / 방문 기록을 고르는 기준으로 쓰는 것 기본값(Claude) | 명세서 6절 "계약에서 정한다" |
| W5 | **방문한 곳이 없으면 가까운 도서관**: 홈이 이미 받은 주변 도서관(V2 결과, 거리순) 앞 3곳. 칸 제목 `"가까운 도서관 소식"` + 작은 글 `"자주 가는 곳이 생기면 바뀌어요"`, 알약에 거리. 위치를 못 쓰면 지금 홈에서 보는 지역 기준 3곳, 알약에 거리 대신 `area_label`, 제목 옆 `"지금 보는 지역 기준"`. 후보 최대 3곳을 자체 글만 순서대로 조회해 자체 글이 있는 첫 곳을 선택한다. 그곳의 자체 글이 6개 미만이면 W6 보충. 모든 후보가 성공적으로 비면 첫 후보 기준 보충으로 글이 있을 때만 필을 켠다. 후보가 없으면 조회하지 않는다. | 확인(결정 3·예외 #5) | 결정 3 |
| W6 | 게시물: `GET /api/v1/libraries/{library_id}/posts?sort=latest&limit=20`(B #26, `local-feed.md` LOCAL-2 C3). 명시 선택·단골 첫째의 첫 조회, W5의 보충 조회만 `expand=region`. 아래로 내리면 자체 글의 `next_cursor`로 보충 옵션 없이 이어 받으며 ID 중복과 같은 커서의 동시 호출을 막는다. 카드는 **B의 `PostCard`를 그대로** 쓴다(새로 그리지 않는다). 다른 도서관 글에만 오른쪽 위 도서관명 필을 표시한다(LOCAL-2 H4). 누르면 `router.push({ pathname: "/posts/[postId]", params: { postId } })` | 확인(결정 1) / 20개 기본값(Claude) | `기능_배정.md` A절 "모양은 B가 정한 것을 그대로" |
| W7 | 인기 도서 한 권을 누르면 `router.push({ pathname: "/books/[isbn13]", params: { isbn13 } })`(C의 책 상세) | 확인 | 결정 1 플로우 |
| W8 | 알약·기준 위치·단골 변경은 이전 선택의 첫 조회·다음 페이지·오류 응답을 폐기한다. 알약 연타: 마지막에 누른 도서관 게시물만 보인다(러너). 게시물·책을 두 번 눌러도 상세는 한 번만 열린다(이동 중 500ms 동안 두 번째 누름 무시) | 확인(예외 #3) / 500ms 기본값(Claude) | AC-RACE |
| W9 | 로그인과 무관하게 같은 모습. 게시물은 공개된 것만(서버가 거름). 선택 인증과 공감·북마크 플래그는 LOCAL-2 H3, 방문 기록은 기기에만. 남의 방문 기록은 볼 수 없다 | 확인(예외 #4) | 02 AC-VISIT |
| W10 | 칸마다 따로 실패한다: 인기 도서 실패는 인기 칸만, 소식 실패는 소식 칸만 문구를 바꾼다. 후보 실패는 빈 결과로 건너뛰지 않고 소식 오류·새로고침을 표시한다. 다음 페이지 실패는 카드와 커서를 유지해 재시도한다. | 확인(예외 #1) | |
| W11 | "내 최근 독서 기록"은 넣지 않는다(빈 자리도 만들지 않는다) | 확인 | READ는 M2 |

#### C2. 엔드포인트 / 주요 함수

| 메서드·경로 | 인증 | 부르는 때 | 앱 함수 | 정렬·개수 | 연타 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/books/recommendations?library_id=` (#9, D) | 없음 | 창이 처음 보일 때, 기준 도서관이 바뀔 때, 새로고침 | `fetchRecommendations` | 순위 상위 10권을 골라 순서를 섞어 보임(번호 없음, 같은 시리즈 벌림 — W1) | 러너 |
| `GET /api/v1/libraries/{library_id}` (#11, D) | 없음 | 단골 알약 이름 | `fetchLibrary` | — | 알약마다 한 번(같은 화면에서 다시 안 부름) |
| `GET /api/v1/libraries/{library_id}/posts?sort=latest&cursor=&limit=20&expand=` (#26, B) | 선택 | 자체 후보 탐색·첫 조회·다음 페이지(W5·W6) | `fetchLibraryPosts`(B `mobile/src/features/local-feed/api.ts`, `local-feed.md` LOCAL-2 C2) | 최신순, 20개씩 | 러너(알약 바꾸면 앞 요청 폐기) |

A가 만드는 앱 함수:

- `mobile/src/features/library-visit/useHomeSheet.ts`: `useHomeSheet(): { snap: "half" | "full" | "peek"; translateY: Animated.Value; panHandlers: GestureResponderHandlers; snapTo(s: "half" | "full" | "peek"): void }`
- `mobile/src/features/library-visit/useHomeFeed.ts`: `useHomeFeed(nearby: LibrarySummary[], origin: "current" | "start" | "moved"): { popular: { status: "loading" | "ready" | "empty" | "error"; basisLabel: string | null; books: Book[] }; news: { kind: "frequent" | "nearby"; pills: NewsPill[]; activeId: number | null; status: "loading" | "ready" | "empty" | "error"; posts: FeedPost[]; hasMore: boolean }; selectPill(id: number): void; loadMore(): void; reloadPopular(): void; reloadNews(): void }`; `type NewsPill = { libraryId: number; name: string; caption: string | null }`(`caption`: 거리 글자 또는 `area_label`)

#### C3. 쓰는 응답 필드와 화면 문구

| 구분 | 필드/키 | 타입 | 필수 | 어디에 |
| :--- | :--- | :--- | :--- | :--- |
| 응답(#9) | `basis_label` | `str` | Y | 인기 칸 제목 옆 작은 글자 (W2) |
| 응답(#9) | `books[].isbn13`, `title`, `cover_url` | core `Book` | Y | 표지 한 줄, 누르면 책 상세 (W1·W7). 표지 없으면 제목 글자 표지(`surface2` 바탕) |
| 응답(#11) | `name` | `str` | Y | 단골 알약 (W4) |
| 응답(#26) | `items[]` | `FeedPost` (`local-feed.md` LOCAL-2 C3) | Y | `PostCard`에 그대로 넘김 (W6) |
| 응답(#26) | `next_cursor` | `str \| null` | Y | 이어 받기 (W6) |
| 요청(#26) | `expand` | `"region"` | N | 첫 보충 조회만. 다음 페이지는 생략 |
| 기기 | `localone:visits:v1` | core C3 | N | `getFrequentLibraries`로만 읽음 (W4) |
| 화면 문구 | 인기 칸 제목 | — | — | `"이 동네 인기 도서"` |
| 화면 문구 | 소식 칸 제목(단골) | — | — | `"자주 가는 도서관 소식"` |
| 화면 문구 | 소식 칸 제목(대신) | — | — | `"가까운 도서관 소식"` + 작은 글 `"자주 가는 곳이 생기면 바뀌어요"` |
| 화면 문구 | 위치 못 쓸 때 | — | — | 제목 옆 `"지금 보는 지역 기준"` |
| 화면 문구 | 단골 게시물 없음 | — | — | `"<도서관 이름>에는 아직 게시물이 없어요."` |
| 화면 문구 | 가까운 곳도 없음 | — | — | `"가까운 도서관에도 아직 게시물이 없어요."` |
| 화면 문구 | 인기 도서 없음 | — | — | `"이 동네 인기 도서를 아직 모으지 못했어요."` |
| 화면 문구 | 인기 실패 | — | — | `"인기 도서를 불러오지 못했어요."` + `"↻ 새로고침"` |
| 화면 문구 | 소식 실패 | — | — | `"소식을 불러오지 못했어요."` + `"↻ 새로고침"` |

#### C4. 플랫폼 분기 표

| 분기 지점 | 공통 처리 | iOS | Android | 웹 | 모아 둘 곳 | 확인 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 창 끌어 올리기 | React Native `PanResponder` + `Animated`(`useNativeDriver: false` — 웹과 같게) | 같음 | 같음 | 같음(마우스 끌기) | 분기 없음, `useHomeSheet.ts` | 세 자리 멈춤(웹·Android: A / iOS: D) |
| 창 안 스크롤과 끌기 | 창이 `full`이 아니면 끌기 우선, `full`이고 목록이 맨 위일 때만 아래로 끌기 | 같음 | 같음 | 같음 | 같은 파일 | 게시물 스크롤 중 창이 내려가지 않음 |
| 인기 도서 가로 이동 | 스크롤/콘텐츠 폭·현재 오프셋 | 기존 스와이프 | 기존 스와이프 | 넘칠 때만 키보드 가능한 이전·다음, 폭 한 번, 끝에서 비활성 | 공통 플랫폼 분기와 `PopularBooksRow.tsx` | 창 높이·브라우저 폭 변경 뒤 끝 상태 |

#### C5. 테이블

해당 없음: 서버 테이블 없음. 기기 저장은 core C3를 읽기만 한다.

#### C6. 검증과 에러 처리 (명세서 3절 예외와 1:1)

| 명세서 예외 # | 발생 조건 | 받는 응답 | 화면 문구·동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| 예외 #1 | 끊김·서버 오류 | `ApiCallError` | 칸별 실패 문구 + 새로고침(W10) | 기기 저장 무변경 |
| 예외 #1-b | #9 `503 PROVIDER_UNAVAILABLE`·`429 PROVIDER_LIMIT` | 오류 | 인기 실패 문구(W10) | — |
| 예외 #2 | 방문 기록 0 | — | W5 | — |
| 예외 #2-b | 선택한 도서관과 보충 범위에 글 0 | #26 `items: []` | 선택 도서관 게시물 없음 문구, 알약 그대로 | — |
| 예외 #2-c | 가까운 3곳 모두 게시물 0 | 후보 전부 빈 성공 및 첫 후보 보충도 빈 성공, 또는 후보 없음 | 미선택·가까운 곳도 없음 문구 | — |
| 예외 #2-d | 인기 도서 0권 | #9 `books: []` | 인기 도서 없음 문구 | — |
| 예외 #3 | 알약 연타, 카드 두 번 | 늦은 `200` | W8 | 상세 한 번 |
| 예외 #4 | 로그인 안 함 | — | W9 | — |
| 예외 #5 | 위치 못 씀 | — | W5 뒷부분 | 좌표 저장 없음 |
| (추가) 단골 도서관이 없어짐 | #11 `404 NOT_FOUND` | 오류 | 그 알약만 뺀다. 모두 빠지면 W5 | 방문 기록은 지우지 않음 |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | 상대 머지 전 가짜 값 |
| :--- | :--- | :--- |
| D `core` LIB-0-P1·P2 | #9·#11 | `core.md` LIB-0 C7의 #9·#11 JSON |
| D `core` APP-0-P1 | `getFrequentLibraries`, `createLatestRunner`, `theme`, `publicApi` | core C7. 방문 기록 가짜: `[{ libraryId: 101, count: 5, firstVisitedOn: "2026-11-01", lastVisitedOn: "2026-11-15", streakDays: 1, defaultAsked: true }, { libraryId: 102, count: 2, firstVisitedOn: "2026-11-10", lastVisitedOn: "2026-11-12", streakDays: 1, defaultAsked: false }]` |
| B LOCAL-2-P1 | #26 `fetchLibraryPosts` | `{"items":[{"id":"7c9e6679-7425-40de-944b-e07fc1f90ae7","library_id":101,"library_name":"정독도서관","image_kind":"color","image_url":null,"image_color":"fill2","overlay_text":"마음에 남은 문장","book":{"isbn13":"9788936434120","title":"소년이 온다","author":"한강"},"published_at":"2026-11-15T19:20:00+09:00","my_reaction":false,"my_bookmark":false}],"next_cursor":null}` + `TODO(연결): B` |
| B LOCAL-2-P3 | `PostCard` | 가짜 카드: 이미지(또는 `image_color` 토큰 바탕 + `overlay_text`)만 그리는 같은 props의 부품(`__fakes__/PostCard.tsx`) + `TODO(연결): B`. 머지 뒤 import만 바꾼다 |
| B LOCAL-2-P4 | `/posts/[postId]` | core 스텁 |
| C LIB-1-P2 | `/books/[isbn13]` | core 스텁 |
| A VISIT-1 | 주변 도서관 목록·보는 위치 | `useHomeLibraries()`의 `libraries`·`origin`을 `useHomeFeed`에 넘긴다(같은 화면, 다시 부르지 않음) |

### 구현 계획

#### P1. 확인한 기존 코드 전제

| 참조 대상 | 실제 경로와 줄 | 재사용 |
| :--- | :--- | :--- |
| 홈 화면 | VISIT-1-P1~P3의 `HomeScreen.tsx`, `useHomeLibraries.ts` | 창은 `HomeScreen` 아래에 붙인다 |
| 공통 부품 | `core.md` APP-0 C2 | `getFrequentLibraries`, `fetchRecommendations`, `fetchLibrary`, `createLatestRunner`, `theme` |
| 화면 기준 | `specs/library-visit/세부/VISIT-1b_시안.html` | 값·배치 |

#### P2. 파트 분할과 담당 파일

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 명세서 항목 |
| :--- | :--- | :--- | :--- |
| `VISIT-1b-P1` 하단 창과 인기 도서 한 줄 | `feat/library-visit-VISIT-1b-part1` | `mobile/src/features/library-visit/HomeScreen.tsx`, `mobile/src/features/library-visit/HomeSheet.tsx`, `mobile/src/features/library-visit/useHomeSheet.ts`, `mobile/src/features/library-visit/PopularBooksRow.tsx`, `mobile/src/features/library-visit/useHomeFeed.ts`, `mobile/src/features/library-visit/__tests__/home-sheet.test.tsx` | 결정 2, W1(인기 칸)·W2·W3·W7·W10·W11, 예외 #1(인기)·#2-d, 2절 1~3·7~9 |
| `VISIT-1b-P2` 자주 가는·가까운 도서관 소식 | `feat/library-visit-VISIT-1b-part2` | `mobile/src/features/library-visit/HomeSheet.tsx`, `mobile/src/features/library-visit/LibraryNewsSection.tsx`, `mobile/src/features/library-visit/useHomeFeed.ts`, `mobile/src/features/library-visit/__fakes__/PostCard.tsx`, `mobile/src/features/library-visit/__fakes__/localFeedApi.ts`, `mobile/src/features/library-visit/__tests__/home-news.test.tsx` | 결정 1·3, W4~W6·W8·W9, 예외 #1(소식)·#2·#3·#4·#5, 2절 4~6·10~12 |

##### 파트 머리말 — VISIT-1b-P1

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `VISIT-1b-P1` |
| 2. 담당 역할 | A |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `82fb574fb59d4a73beabcbf4b77fa200998a5852` (본문 커밋) |
| 5. 선행 태스크 | `VISIT-1-P1` 머지(`HomeScreen`). `LIB-0-P2`(#9) 머지 전이면 C7 가짜 값 |
| 6. 수정 허용 파일 | 위 표 `VISIT-1b-P1` 6개 |
| 7. 금지된 결정 | 제스처 라이브러리 추가 금지(C4). 인기 기준 도서관 규칙 변경 금지(W2) |
| 8. 완료 조건 | 결정 2, W1·W2·W3·W7·W10·W11, 예외 #1·#2-d + P5 `VISIT-1b-P1` 시험 + 웹·Android |
| 9. 검증 명령 | `mobile`에서 `npm ci` → `npx tsc --noEmit` → `npx jest --runInBand src/features/library-visit` → `npx expo export --platform web` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

##### 파트 머리말 — VISIT-1b-P2

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `VISIT-1b-P2` |
| 2. 담당 역할 | A |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `82fb574fb59d4a73beabcbf4b77fa200998a5852` (본문 커밋) |
| 5. 선행 태스크 | `VISIT-1b-P1` 머지. B `LOCAL-2-P1`(#26)·`LOCAL-2-P3`(`PostCard`) 머지 전이면 C7 가짜 값으로 진행하고 머지 뒤 연결 PR 한 번 |
| 6. 수정 허용 파일 | 위 표 `VISIT-1b-P2` 6개 |
| 7. 금지된 결정 | 게시물 카드를 새로 디자인하지 않는다. 방문 기록을 쓰지 않는다(읽기만, 쓰기는 B) |
| 8. 완료 조건 | 결정 1·3, W4~W6·W8·W9, 예외 #1~#5 + P5 `VISIT-1b-P2` 시험 + 웹·Android |
| 9. 검증 명령 | VISIT-1b-P1과 같음 |
| 10. 보고 형식 | 위와 같음 |

#### P3. 새 라이브러리

| 쪽 | 패키지 | 용도 | 설정 |
| --- | --- | --- | --- |
| 앱 | 없음 | 하단 창은 RN 기본 `Animated`·`PanResponder` | — |

#### P4. 핵심 흐름 골격

```ts
// useHomeFeed.ts — 기준 도서관 정하기와 칸별 실패
const popularRunner = useMemo(() => createLatestRunner(), []);
const newsRunner = useMemo(() => createLatestRunner(), []);
async function resolveNews(nearby: LibrarySummary[], origin: Origin) {
  const frequent = await getFrequentLibraries(3);                 // 기기 방문 기록 (W4)
  if (frequent.length > 0) {
    const named = await Promise.all(frequent.map((v) => fetchLibrary(v.libraryId).then((l) => l, () => null)));
    const pills = named.filter(Boolean).map((l) => ({ libraryId: l!.id, name: l!.name, caption: null }));
    if (pills.length > 0) return { kind: "frequent" as const, pills };
  }
  const near = nearby.slice(0, 3).map((l) => ({                  // 대신 가까운 도서관 (W5)
    libraryId: l.id, name: l.name,
    caption: origin === "current" && l.distance_m != null ? formatDistance(l.distance_m) : l.area_label }));
  return { kind: "nearby" as const, pills: near };
}
async function loadPopular(basisLibraryId: number | null) {     // W2
  const r = await popularRunner.run((s) => fetchRecommendations(basisLibraryId ?? undefined, s));
  if (r.status === "stale") return;
  if (r.status === "error") return setPopular({ status: "error", basisLabel: null, books: [] });   // W10
  setPopular({ status: r.value.books.length ? "ready" : "empty", basisLabel: r.value.basis_label, books: r.value.books.slice(0, 10) });
}
async function selectPill(libraryId: number) {                  // W6·W8: 명시 선택·단골 첫째
  setActive(libraryId);
  const r = await newsRunner.run((s) => fetchLibraryPosts(libraryId, { cursor: null, limit: 20, expand: "region" }, s));
  if (r.status === "ok") setPosts(r.value.items, r.value.next_cursor);
  else if (r.status === "error") setNewsStatus("error");
}
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| VISIT-1b-P1 | `sheet starts half and snaps to three positions` | — | 끌기 흉내(위·아래·끝까지) | `snap` half → full → peek, 손 떼면 가까운 자리 | 결정 2 |
| VISIT-1b-P1 | `popular uses first frequent library` | 방문 기록 101·102 | 렌더 | `fetchRecommendations(101)`, `basis_label` 보임 | W2 |
| VISIT-1b-P1 | `popular falls back to nearest then national` | 방문 기록 없음 / 주변도 없음 | 렌더 | `fetchRecommendations(101)`(가까운 첫째) / 인자 없이 | W2 |
| VISIT-1b-P1 | `popular shows at most 10 books` | 20권 응답 | 렌더 | 표지 10개 | W1 |
| VISIT-1b-P1 | `book press opens book detail once` | — | 같은 책 두 번 빠르게 | `router.push({pathname:"/books/[isbn13]",params:{isbn13:"9788936434120"}})` 1번 | W7·W8 |
| VISIT-1b-P1 | `popular failure only affects popular section` | #9 503 | 렌더 | 인기 실패 문구 + 새로고침, 소식 칸은 정상 | W10 |
| VISIT-1b-P1 | `popular empty message` | `books: []` | 렌더 | 인기 도서 없음 문구 | 예외 #2-d |
| VISIT-1b-P1 | `no reading log section` | — | 렌더 | "독서 기록" 글자 없음 | W11 |
| VISIT-1b-P2 | `frequent pills ordered and first active` | 방문 기록 2곳 | 렌더 | 알약 정독·종로 순, 정독 켜짐, `fetchLibraryPosts(101)` | W4 |
| VISIT-1b-P2 | `no visits falls back to nearby with distance` | 기록 없음, origin current | 렌더 | 제목 `"가까운 도서관 소식"` + 작은 글, 알약 캡션 `"420m"` | 결정 3 |
| VISIT-1b-P2 | `location unavailable uses area label` | origin start | 렌더 | `"지금 보는 지역 기준"`, 캡션 `"화동"` | 예외 #5 |
| VISIT-1b-P2 | `pill rapid switch shows last library only` | deferred 2개 | 101 → 102 → 101 응답 늦게 | 화면은 102 게시물 | 예외 #3 |
| VISIT-1b-P2 | `post press opens post detail once` | — | 두 번 빠르게 | `router.push` `/posts/[postId]` 1번 | W8 |
| VISIT-1b-P2 | `frequent library without posts` | #26 빈 | 렌더 | `"정독도서관에는 아직 게시물이 없어요."`, 알약 그대로 | 예외 #2-b |
| VISIT-1b-P2 | `missing frequent library pill is dropped` | #11 102 → 404 | 렌더 | 알약 1개(정독), 방문 기록 무변경 | 사라진 도서관 |
| VISIT-1b-P2 | `load more uses next cursor` | `next_cursor:"c1"` | 끝까지 내림 | `fetchLibraryPosts(101,{cursor:"c1"})` | 이어 받기 |
| VISIT-1b-P2 | `news failure only affects news section` | #26 NETWORK | 렌더 | 소식 실패 문구, 인기 칸 정상 | W10 |
| VISIT-1b-P2 | `same view signed out` | signedOut | 렌더 | 같은 알약·게시물 | W9 |
| 홈·피드 가로 이동 | 인기 도서 웹 버튼 | 넘치는 목록·웹 크기 변경 | Tab·Enter·Space·연타 | 폭 한 번씩 범위 내 이동, 끝에서 비활성, 네이티브는 기존 제스처 | W1 |
| 홈·피드 지역 보충 | 빈 후보보다 자체 글 우선 | 첫 후보 빈·둘째 자체 글, 전부 빈 경우도 준비 | 방문 기록 없이 열기 | 자체 조회가 먼저, 둘째에 보충. 전부 빈 경우 첫 후보만 보충, 여전히 비면 미선택 | W5 |
| 홈·피드 지역 보충 | 오래된 소식 폐기 및 출처 필 | 보충·페이지 응답을 지연하고 필 또는 기준 전환 | 늦은 응답·재시도·카드 터치 | 이전 글·커서·오류 폐기, 다른 관만 출처 필, 상세 이동 1회 | W6·W8·W10 |

## P8 대략 위치 진입 계약 (2026-11-25)

V7에서 위치를 받지 못하면 기존 권한 요청과 별도로 **주소·장소로 시작** 필을 표시한다. 선택한 A의 동선은 건물 이름 입력 → 최대 다섯 후보 → 한 곳 선택 → 홈 주변 도서관이다. 0건이면 다른 이름 검색·지역 선택을 제공한다. 선택 후 칩에는 시·도와 시·군·구를 표시한다. 홈에서 수동 시작점은 기본 도서관보다 우선한다. 설정에서 삭제한 뒤 기기 위치도 없으면 V7의 기존 순서로 돌아간다. API·기기 저장·권한 회복·오류·경합 검증은 [core의 P8 대략 위치 계약](core.md#p8-대략-위치-계약-2026-11-25)을 따른다.
