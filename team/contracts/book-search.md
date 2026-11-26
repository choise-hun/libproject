# 도서 탐색 (`book-search`) 기술 계약서

> 이 파일은 C의 도서 탐색 계약서다. Step마다 절을 둔다: **LIB-1**(도서 검색·상세) → **LIB-2**(도서관 위치·거리·소장·대출 가능 조회) → **LIB-3**(빌릴 예정 저장·조회).
> 상태: **M1 전 Step(`LIB-1` · `LIB-2` · `LIB-3`) D+C 확정판(2026-11-17).** 큰 틀은 승인(PR #17), 세부 LIB-1은 머지(PR #79 `af1d822` · 구현 머지 `origin/main` `ebcb70b`), `LIB-2`·`LIB-3`은 주니어 기획 대기 없이 바로 구현할 수 있도록 D가 `기본값(Claude)` 및 D 결정으로 열린 칸을 채워 확정판으로 보완했다.
> **2026-11-18 페이지 디자인 1차(코드 레포 C-74, 병렬 작업 L3a·L3b, 코드 레포 `DESIGN.md` 결정 기록 "책 검색 결과 줄 모양"·"책 상세 위쪽 머리 구성"·"대출·반납 D-day 표시와 카드 구성"·"페이지 적용 레시피"):** LIB-1 B5·B9 대응표 2줄·B11, LIB-2 A11·A12·A13, LIB-3 N7·N10의 **화면 칸**만 바꿨다. 바탕 `cream` → 유리판 `panelFrosted`, 정보·상태 카드·시트·입력 곡률 12·18·필 → 9, 결과 1열 줄은 큰 표지 + 계기판 연도, 상세 위쪽은 밝은 판 안에 두 버튼 한 줄, 한 화면 주 버튼 하나(빈 결과 카드 버튼은 보조로), 빌릴 예정 카드 행동은 아래 줄눈 `"빼기"` · `"빌렸어요->"`. **API·필드·테이블·에러 코드·정렬은 바뀌지 않는다.** 반영 코드는 L4(코드 레포 `개발산출물/병렬작업_페이지디자인/진행_L4_책검색.md`·`진행_L4_책상세.md`·`진행_L4_대출.md`). 이전 줄은 git 이력(이 파일의 이 커밋 직전)에 있다.
> **06 #7~#15(검색·상세·추천·도서관·소장·구매)의 서버는 D가 만든다**(2026-11-16 D 결정, [`core.md`](core.md) LIB-0 K1, `origin/main` `ebcb70b`에 머지 완료). C는 그 응답을 쓰는 화면과 #16~#18(빌릴 예정)을 만든다. 응답 모양의 원본은 `core.md` LIB-0 C3이다.

## Pre-flight 5대 관문 (코드 레포 `origin/main` `ebcb70b` · `libtalk` `6944ce1`)

| 관문 | 확인한 것 | 이 계약서의 처리 |
| :--- | :--- | :--- |
| ① 격리·권한·호환 | 05 §3.2 `loan_plans`(소유자 `user_id`, 활성 예정 부분 UNIQUE), §4 소유자 조건·404 은닉. 06 #16~#18 필수 인증. `server/app/auth.py:133-140,175-184`, `server/app/main.py:89-92` | 모든 SQL에 `user_id = :uid`. 남의 것·없는 것 모두 `404 NOT_FOUND`. RLS. 422 `detail`은 쉼표 구분 필드 문자열 |
| ② 동시성·외부 I/O | `server/app/db.py:16-28`(`run_db`), `server/app/services/provider_engine.py:426-455`(`get_book`), `mobile/src/lib/latest.ts:6-25`(`createLatestRunner`) | 책 조회는 트랜잭션 밖. 담기는 부분 UNIQUE + `ON CONFLICT DO NOTHING`으로 연타 한 건. 쓰기 첫 SQL `lock_active_user` |
| ③ 전제 실재성 | `origin/main` `ebcb70b`에 `SRV-0`·`LIB-0`·`APP-0`·`LIB-1` 머지 완료(`0001`~`0003`, `publicApi.ts`, `platform.ts`, `regions.ts`, `tokens.ts`, `(tabs)/loans.tsx` 스텁). `AUTH-2`(`user_settings`)는 미구현 | `LIB-2`·`LIB-3`은 실제 `lib/*`·`auth.py` 심볼에 직접 연결하고 `AUTH-2`·`LOAN-1`·`AUTH-3`만 `TODO(연결)` 유지 |
| ④ 담당 파일 충돌 | `LIB-1` 머지 완료(`SearchScreen.tsx`, `BookDetailScreen.tsx`). `(tabs)/loans.tsx`는 core 스텁 → C가 `LIB-3-P2`에서 교체(이후 LOAN도 C) | C 서버 라우터는 `# ── [book-search-C] ──` 블록. Step마다 단일 브랜치/PR(`feat/book-search-LIB-2`, `feat/book-search-LIB-3`) |
| ⑤ 승인 게이트 | #7~#15 D 소유, `LIB-2` 검색 결과 `#12` 미호출·전화 텍스트만 사용자 D 확정(2026-11-17) | 새 라이브러리·표 밖 컬럼 없음 |

## 이 계약서 전체에 걸친 기준 충돌 기록

- `[기준 충돌]` 최근 본 도서 개수 — 02 LIB-01·`기능_배정.md` C절 "계정별 20권" ↔ 05 §6 "기기(최대 10개) `미확인(임시)`"·`모호점_해소_기록.md:25` "최대 10개" — **위쪽(02)을 따라 20권**(core `RECENT_BOOK_LIMIT = 20`). 05 §6 줄은 LIB-1 머지 뒤 D가 20권으로 맞췄다(2026-11-16, C-64).
- `[기준 충돌]` 검색 결과 넘기기 — 큰 틀 결정 6 "화면을 내리면 계속 나오기" ↔ `모호점_해소_기록.md:22` "20건씩 '더 보기' 버튼" — **승인된 큰 틀(계속 내리기)**을 따른다(LIB-1 검토 메모와 같음). 한 번에 20건은 그대로.
- 검색 진입 화면의 추천은 **항상 전국 기준**이다(`VISIT_LOCAL_D결정.md` 결정 10 영향: 방문 페이지에 검색창이 없어 "도서관 안에서 검색을 여는" 길이 M1에 없다). `#9`를 `library_id` 없이 부른다.

---

## LIB-1 도서 검색·상세

- **담당 역할**: C · **대상 브랜치**: `main`
- **기준 명세서**: `specs/book-search/세부/LIB-1.md` (PR #79 머지 `af1d822`, 대상 revision `2eb3d0b`), 시안 `specs/book-search/세부/LIB-1_시안.html`, 큰 틀 `specs/book-search/명세서.md`
- **판**: **D+C 판(2026-11-16)** — D 기준선에 세부 명세의 결정 3개·기본값·예외 5개와 #79 D 코멘트(2026-11-16) 기준을 옮겼다. 경로·오류 코드·저장 키·담당 파일은 기준선 그대로다. `Book` 필드 2개(`description`·`pub_year`)는 사용자(D) 답으로 core에 더했다(core K21, C-64)
- **기준선**: `B1` + 이 판(B2 준비)
- **선행 설계**: 06 §2.2 7~9행, core LIB-0 C3, core APP-0 C2·C3(`recent_books:*`)·theme
- **작성자**: D (시니어)

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| B1 | 검색 화면 `/search`는 키보드와 함께 열린다. 입력 전 **검색 진입 화면**은 위에서부터 ① **최근 본 도서**: 글자 알약(제목 10글자를 넘으면 `…`), 옆으로 밀어 보고 알약마다 `×`, 칸 머리에 `전체 삭제` ② **인기 도서**: 순위 번호 + 제목, 2열. 쿼리 `q`를 받으면 그 검색어로 바로 결과를 보인다(B의 카드 메뉴가 연다). 웹에서만 넘길 양이 있을 때 위 컨트롤 줄 오른쪽에 이전·다음 버튼을 둔다. 첫 위치의 이전과 끝 위치의 다음은 비활성화한다. 포커스가 보이고 Tab·Enter·Space로 조작하며 접근성 이름은 항목과 방향을 함께 알린다. 보이는 폭만큼 이동하며 전체 삭제와 별도 조작이다. | 확정(C-46 E1~E5) / 배치 확인(LIB-1 기본값, D가 스크린샷대로 정함) / `q` 쿼리 기본값(Claude) | LIB-1 §0 기본값 1, `기능_배정.md` C절, `local-feed.md` H10 |
| B2 | 인기 칸 머리는 `인기 도서` + 옆 작은 글로 응답 `basis_label`을 그대로 보인다(전국이면 서버가 `"전국 · 최근 30일 대출"`을 준다). 세부 명세의 `"전국 인기 도서 · 최근 한 달"`은 같은 뜻이고, 기준 문구는 서버 한 곳에서 온다. 조회 실패는 S-10 | 확정 / 머리 문구 정리 기본값(Claude) | 02 LIB-01, LIB-1 §0 기본값 2 |
| B3 | 검색은 `#7 ?q=&start=`. 결과는 **아래로 내리면 계속**(`next_start`가 있을 때만 다음 요청). 다음을 부르는 동안 맨 아래 `"책을 더 불러오는 중이에요"`, `next_start = null`이면 `"여기까지예요"` 한 줄 | 확인(큰 틀 결정 6) / 끝 문구 기본값(Claude) | LIB-1 §0 기본값 4 |
| B4 | **최근 본 도서**: 검색 결과·입력 중 추천 책·인기 도서·최근 본 도서에서 상세를 연 책만, 최대 20권, 다시 본 책은 맨 앞, 개별·전체 삭제. 키는 로그인하면 `recent_books:<user_id>`, 아니면 `recent_books:guest`(core C3 원문). 로그인 전 기록을 계정으로 옮기지 않는다. **0권이면 칸을 숨기고** 인기 도서만 보인다. 개별·전체 삭제, 키보드 및 웹 창 크기 변경 뒤 오프셋과 끝 상태를 다시 계산한다. | 확정(02 LIB-01) / 옮기지 않음·0권 숨김 기본값(Claude) | DEF-022, LIB-1 예외 2 |
| B5 | 상세 `/books/[isbn13]`(결정 2): **(2026-11-18 개정, D 결정 "책 상세 위쪽 머리 구성" B — 이전: ① 왼쪽 표지 + 오른쪽 제목·저자·출판사·연도 ② 그 아래 큰 `빌릴 예정에 저장` 버튼, 세로 배치)** 바탕은 유리판 `panelFrosted`. 위에서부터 ① **상단 밝은 판**(`panelLit`, 아래 1px `seamHairline` + `seamHighlight`, 곡률 `radii.block` 3) 하나에 왼쪽 표지(84×118) + 오른쪽 제목(`type.title` 22/400 `inkSoft`)·저자·출판사 + 연도·ISBN(`type.gauge`, 한글과 한 줄에 섞지 않음)을 담고, 같은 판 아래쪽에 **두 버튼을 한 줄로** — 왼쪽 주 버튼 `빌릴 예정에 저장`(B12, `actionColors().primary` 무광 판) · 오른쪽 보조 버튼 `빌렸어요`(`loan-assistant.md` M10 ①, `actionColors().secondary`), 폭 비율 약 1.55 : 1. 두 버튼 글자와 `"어제(추정) 기준 · 대출 가능"`·`"실시간 ↗"` 같은 한 줄 표기는 좁은 화면에서도 두 줄로 줄바꿈하지 않는다(`numberOfLines={1}`) ② (2026-11-18부터 ①에 합침) ③ 가까운 도서관 목록 자리(LIB-2가 채운다. LIB-1에서는 그리지 않는다) ④ 맨 아래 `책 소개`(`description`, `null`이면 칸을 숨김). 표지가 없거나 깨지면 글자 표지: `surface3` 바탕 + `inkSoft` 글자로 제목 | 확인(결정 2) / 글자 표지 기본값(Claude) | LIB-1 결정 2·§0 기본값 5, core K21 |
| B6 | 결과 목록은 **책마다 소장 조회(#12)를 자동으로 부르지 않는다.** LIB-1에서는 카드의 대출 표시 줄, 결과 위 기준 줄의 `"내 주변 3km 도서관 기준"` 글자, 검색창 아래 `현재 도시 내 모든 도서관 검색` ○ 체크를 **그리지 않는다**(LIB-2에서 함께 켠다). 표시 문구(`"어제 기준 · 대출 가능"`·`"어제 기준 · 대출 중"`·`"알 수 없음"`)와 점 색 토큰(B9)만 미리 정해 둔다. 부르는 방식·호출 상한은 LIB-2 D+C 판 | 기본값(Claude) · `[계약 보완 필요]` LIB-2 | 정보나루 하루 상한(core K12), 큰 틀 결정 1·10, 디자인_기준 §5 |
| B7 | **입력 중 추천**(결정 3, 출처는 사용자 D 답 2026-11-16): 앞뒤 공백을 뺀 입력이 `SUGGEST_MIN_CHARS`(2)글자 이상이고 `SUGGEST_DEBOUNCE_MS`(400ms) 동안 안 바뀌면 `searchBooks(입력, 1)`을 한 번 부른다(러너, 새 엔드포인트·저장 키 없음). **책 2권** = `items[0]`·`items[1]`. **검색어 3개** = `items[2]`부터의 제목에서 첫 `(`·`:`·` - ` 앞까지만 남기고 앞뒤 공백을 지운 글 중 빈 글·서로 같은 글·지금 입력과 같은 글을 뺀 앞 3개. 모자라면 있는 만큼. 결과 0건·실패면 추천 칸을 숨기고 검색 버튼은 그대로 쓴다. 책을 누르면 상세, 검색어를 누르면 `submit(그 검색어)` → 결과. 검색을 제출하면 추천 요청은 취소한다 | 확인(사용자 D, 2026-11-16) / 수치 기본값(Claude) | LIB-1 결정 3, 큰 틀 결정 5 |
| B8 | 다른 검색어·다음 쪽·추천 요청이 겹치면 늦은 응답은 버린다(`createLatestRunner`, 검색과 추천은 러너를 따로 둔다) | 확정(AC-RACE) | |
| B9 | **색·곡률은 공통 토큰만 쓴다**(#79 D 코멘트 2번): `theme.colors.*`·`theme.radii.*`만 참조하고 화면 파일에 `#RRGGBB`·`rgb(`·색 이름·숫자 곡률을 쓰지 않는다(점 모양의 `50%`만 예외). 시안의 직접 값은 아래 대응표의 토큰으로 옮기고 **색은 다시 고르지 않는다.** 표에 없는 토큰이 필요하면 C가 만들지 않고 D에게 알린다(D가 core APP-0 `theme/tokens.ts`에 의미별 임시 토큰을 더한다) | 확인(D 코멘트 2026-11-16) | 디자인_기준 §1-4·5, PROJECT §3-14 |
| B10 | 시안 맨 아래 `테마 도서` 띠는 **M1에 그리지 않는다**(M1의 #9는 `theme`이 늘 `null`, core K8). 테마 표가 생길 때(M2) D+C 판에서 켠다 | 기본값(Claude) | core K8, PR #79 리뷰 §3 |
| B11 | 결과 모양(결정 1): 기본은 **2열 표지 큰 카드**(한 화면 6권쯤). 기준 줄 오른쪽 버튼 `☰ 목록으로` / `▦ 표지로`로 **1열 목록**(작은 표지 + 제목·저자·출판사·연도, `pub_year`가 `null`이면 출판사만)과 오간다. 바꿔도 **같은 결과 목록**을 다시 부르지 않고 그대로 보인다. 바꾼 모양은 기억하지 않는다(다시 열면 2열). **(2026-11-18 추가, D 결정 "책 검색 결과 줄 모양" C + A의 오른쪽 계기판 연도, 점선 없음)** 바탕은 유리판 `panelFrosted`. **1열 목록 줄**은 평면 + 아래 1px `seamHairline` 줄눈(카드 아님): 표지 52×74 + 오른쪽 위 제목(14/500 `type.name`)·저자 + 오른쪽 끝 출간 연도·ISBN(`type.gauge`) + 오른쪽 아래(점선 없이 여백으로) 출판사와 계기판 띠 `PUB <연도> · →`. `pub_year`가 `null`이면 연도·`PUB` 띠를 숨기고 출판사만. **2열 표지 칸**은 표지 아래 제목(14/500) + 저자(왼쪽)·연도(오른쪽 `type.gauge`). 출판사와 연도를 `창비 · 2022`처럼 한 줄에 섞지 않는다. 검색 입력 칸은 `paper` + 1px `seamHairline`·`radii.infoCard` 9, 오른쪽 `검색`은 주 버튼(무광 판), `☰ 목록으로`/`▦ 표지로`는 보조 버튼 | 확인(결정 1) / 버튼 글자·위치·기억 안 함 기본값(Claude) | LIB-1 결정 1, #79 D 코멘트 3번(같은 책 집합) |
| B12 | 상세의 `빌릴 예정에 저장`: 로그인 안 했으면 `"로그인하면 빌릴 예정을 저장할 수 있어요"` + `로그인` 버튼(→ `/login`). 로그인했으면 LIB-3이 머지될 때까지 `"준비 중이에요"` 한 줄(`TODO(연결): C LIB-3`) | 확인(예외 4) / 로그인 뒤 임시 기본값(Claude) | LIB-1 예외 4, 큰 틀 결정 4(D 조정: 상세 맨 위 큰 버튼) |
| B13 | 검색 버튼·결과 카드·추천 책·인기 도서·최근 본 도서를 빠르게 두 번 눌러도 결과·상세는 **한 번만** 열린다(이동이 끝날 때까지 다시 누름을 무시) | 확인(예외 3) | LIB-1 예외 3 |

**B9 대응표 — 시안 직접 값 → 토큰** (값은 core APP-0 `theme/tokens.ts` 한 곳. 임시 토큰의 최종 색은 D가 토큰 정의에서 조정한다)

| 시안(`LIB-1_시안.html` `af1d822`)의 값 | 토큰 | 쓰는 곳 | 상태 |
| :--- | :--- | :--- | :--- |
| `#1D1D1F` | `colors.text` | 본문 글자 | 확정(디자인_기준 §2) |
| `--ink-sub` `#70706F` | `colors.textSub` | 저자·작은 글·`basis_label` | 확정 |
| `--bg`·`--surface2`·`--surface3`·`--fill1~3`·`--cream`·`--paper`·`--ink-strong` | 같은 이름 토큰(`bg`·`surface2`·`surface3`·`fill1`~`fill3`·`cream`·`paper`·`inkStrong`) | 배경·구분선·표지 채움·카드·버튼 | 확정 |
| `#4d4d4b`(글자 표지 글자), `#444`(상세 책 소개), `#555`(탈락안 1열 큰 카드 소개) | `colors.inkSoft` `#4D4D4B` | 글자 표지 글자, 책 소개 | **임시**(세 값을 하나로 모음) |
| `#5b8a5b` | `colors.loanAvailable` | 대출 가능 점(LIB-2에서 그림) | **임시** |
| `#b27a3d` | `colors.loanOut` | 대출 중 점(LIB-2) | **임시** |
| `#9a9a98` | `colors.loanUnknown` | 알 수 없음 점(LIB-2) | **임시** |
| `--r-card` 18 / `--r-pill` 18 / `--r-cover` 5·9·9·5 | `radii.card` / `radii.pill` / `radii.bookCover` | 카드 / 알약·보기 버튼·작은 저장 버튼 / 표지. **(2026-11-18 개정)** 이 계약의 정보·상태 카드·빈 상자·시트·입력 칸은 `radii.infoCard` 9, 버튼은 `radii.control`. 18은 게시물·모임 카드만(코드 레포 `DESIGN.md` 곡률 위계) | 확정(디자인_기준 §3) |
| `border-radius:12px` | `radii.inner` `12` | (2026-11-18 개정, 이전: 큰 저장 버튼, 도서관 줄) **쓰지 않음** — 버튼은 `radii.control`, 카드·상자는 `radii.infoCard` 9 | 폐기(C-74) |

**세부 명세(LIB-1 `af1d822`)에서 정한 것 → 이 판의 자리**: 검색 진입 화면 배치(B1), 인기 칸 기준(B2), 결과 끝 모습(B3), 첫날 최근 칸 숨김(B4), 상세 배치·글자 표지(B5), 대출 표시 문구(B6 — 그리기는 LIB-2), 입력 중 추천(B7), 결과 모양 2열 ↔ 1열(B11), 저장 버튼 로그인 안내(B12), 연타(B13), 예외 문구 5개(C3·C6). **LIB-2·LIB-3에 남긴 것**: 대출 표시 줄·3km 기준 글자·도시 전체 체크·상세 도서관 목록(LIB-2), 저장 동작(LIB-3).

#### C2. 엔드포인트 / 주요 함수

| 메서드·경로 | 인증 | 부르는 때 | 앱 함수(core `publicApi`) | 정렬·페이지 | 연타 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/books/recommendations` (#9, D) | 없음 | 검색 화면 진입·인기 칸 `다시 해 보기` | `fetchRecommendations()` | 순위 | 러너 |
| `GET /api/v1/books/search?q=&start=` (#7, D) | 없음 | 검색·더 내리기·입력 중 추천(B7) | `searchBooks(q, start)` | 제공자 순, 20건 | 러너(검색어 바뀌면 앞 요청 폐기), 같은 `start` 두 번 금지. 추천은 따로 된 러너 |
| `GET /api/v1/books/{isbn13}` (#8, D) | 없음 | 상세 진입·`다시 해 보기` | `fetchBook(isbn13)` | — | 러너 |

C가 만드는 앱 함수:

- `mobile/src/features/book-search/recentBooks.ts`: `listRecentBooks(userId: string | null): Promise<RecentBook[]>` · `pushRecentBook(userId: string | null, book: Book, now?: Date): Promise<void>` · `removeRecentBook(userId: string | null, isbn13: string): Promise<void>` · `clearRecentBooks(userId: string | null): Promise<void>`; `type RecentBook = { isbn13: string; title: string; author: string | null; cover_url: string | null; viewed_at: string }`
- `mobile/src/features/book-search/useBookSearch.ts`: `useBookSearch(initialQuery?: string): { query: string; submit(q: string): void; items: Book[]; status: "idle" | "loading" | "ready" | "empty" | "error"; loadMore(): void; hasMore: boolean; retry(): void }`
- 같은 파일(B7): `useSearchSuggestions(input: string): { books: Book[]; queries: string[]; visible: boolean; cancel(): void }` · `suggestionQueries(items: Book[], input: string, limit?: number): string[]`(기본 3, 순수 함수)

#### C3. 쓰는 필드와 화면 문구

| 구분 | 필드/키 | 어디에 |
| :--- | :--- | :--- |
| #9 | `basis_label`, `books[]`(`isbn13`·`title`), `fallback_reason` | 인기 칸(B2). `theme`은 읽지 않는다(B10) |
| #7 | `items[]`(`isbn13`·`title`·`author`·`publisher`·`pub_year`·`cover_url`), `next_start`, `source`, `fallback_reason` | 결과(B3·B11)·추천(B7). `source = "cache"`면 결과 아래 작은 글 `"저장된 정보에서 찾은 결과예요"`(기본값) |
| #8 | `Book` 전 필드(`description`·`pub_year` 포함) | 상세(B5) |
| 경로 값 | `isbn13` | 13자리가 아니면 `"찾을 수 없어요."` |
| 기기 | `recent_books:<user_id>` / `recent_books:guest` | B4 |
| 화면 문구 | 검색·상세 실패(429·503·끊김) — 예외 1 | `"지금은 책을 찾을 수 없어요. 잠시 후 다시 해 주세요."` + `다시 해 보기` |
| 화면 문구 | 결과 없음 — 예외 2 | `"‘<검색어>’는 찾지 못했어요. 글자를 바꿔서 다시 찾아보세요."` + `다시 찾기`(검색창의 글자를 그대로 두고 입력으로 돌아감) |
| 화면 문구 | 저장 버튼, 로그인 안 함 — 예외 4 | `"로그인하면 빌릴 예정을 저장할 수 있어요"` + `로그인` |
| 화면 문구 | 인기 도서 실패 — 예외 5 | 인기 칸 자리에 `"인기 도서를 불러오지 못했어요"` + `다시 해 보기` |
| 화면 문구 | 결과 끝 | `"책을 더 불러오는 중이에요"` / `"여기까지예요"`(B3) |
| 화면 문구 | 보기 바꾸기 | `☰ 목록으로` / `▦ 표지로`(B11) |
| 화면 문구 | 상세 | `빌릴 예정에 저장`, `책 소개`, 로그인 뒤 임시 `"준비 중이에요"`(B12) |

#### C4. 플랫폼 분기 표

- 최근 본 도서 가로 넘김 버튼은 공통 부품 `HorizontalArrows.tsx`로 칩 줄 위 좌우 끝·칩 높이 가운데에 둔다(B1·B4, 2026-11-25 C-88). 웹·iOS·Android 모두.

해당 없음: 기기 저장은 core `deviceStorage`.

#### C5. 테이블

해당 없음: 최근 본 도서는 기기(05 §6). 서버 테이블은 D LIB-0(`books`·`popular_books_cache`).

#### C6. 검증과 에러 처리

예외 상태 화면은 A의 `specs/library-visit/세부/VISIT-1_시안.html` 상태 화면처럼 **안내 문구 + 행동 버튼 + 그대로 남는 화면**을 함께 정한다(#79 D 코멘트 1번).

| 예외 # | 세부 예외 | 발생 조건 | 받는 응답 | 동작(바뀌는 곳 → 그대로 남는 곳) | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S-1 | — | 검색어 빈 값 | (보내지 않음) | 검색 버튼 흐림 | — |
| S-2 | — | 101자 이상 | (앱이 100자에서 자름) | | — |
| S-3 | 1 | 검색 `429 PROVIDER_LIMIT` / `503 PROVIDER_UNAVAILABLE` / 끊김 | 오류 | 결과 자리 → C3 예외 1 문구 + `다시 해 보기`(같은 검색어·같은 `start`로 다시) / 검색창·입력 글자 그대로. 더 내리기 중 실패면 이미 보인 결과는 두고 맨 아래 줄만 바뀜 | 최근 본 도서 무변경 |
| S-4 | — | 상세 `404 NOT_FOUND`·`422` | 오류 | 상세 자리 → `"찾을 수 없어요."` | 최근 본 도서에 넣지 않음 |
| S-5 | — | 검색어를 빨리 바꿈 | 늦은 `200` | 버림(B8) | — |
| S-6 | — | 기기 저장 실패·깨짐 | — | 최근 본 도서 칸 숨김(B4), 화면 계속 | 덮어쓰지 않음(core P-#7) |
| S-7 | 2 | 검색 `200` `items: []`(첫 쪽) | 빈 목록 | 결과 자리 → C3 예외 2 문구 + `다시 찾기` / 검색창·입력 글자 그대로 | — |
| S-8 | 3 | 같은 버튼·카드를 빠르게 두 번 | — | 결과·상세 한 번만(B13) | 최근 본 도서 1번만 기록 |
| S-9 | 4 | 로그인 안 하고 `빌릴 예정에 저장` | — | 버튼 아래 → C3 예외 4 문구 + `로그인` / 상세 그대로. 검색·최근 본 도서는 로그인 없이 계속 됨 | — |
| S-10 | 5 | #9 `503`·끊김 | 오류 | 인기 칸 자리만 → C3 예외 5 문구 + `다시 해 보기` / 최근 본 도서·검색창 그대로 | — |
| S-11 | 1 | 상세 #8 `429`·`503`·끊김 | 오류 | 상세 자리 → C3 예외 1 문구 + `다시 해 보기` | 최근 본 도서에 넣지 않음 |
| S-12 | — | 입력 중 추천 요청 실패·0건 | 오류 / 빈 목록 | 추천 칸 숨김(B7) / 입력·검색 버튼 그대로. 문구 없음 | — |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | 상대 머지 전 가짜 값 |
| :--- | :--- | :--- |
| D LIB-0-P2 | #7·#8·#9(`Book`의 `description`·`pub_year` 포함) | `core.md` LIB-0 C7(#9 JSON의 `Book`에 두 필드가 있음. #7은 그 `Book` 2개). **연결 완료(2026-11-18, 시연 전 개선 S1 W-1):** `useBookSearch.ts`·`SearchEntry.tsx`·`BookDetailScreen.tsx`가 `mobile/src/lib/publicApi.ts`를 직접 import. 시험은 `jest.mock("../../../lib/publicApi")`로 가짜를 끼우고, 쓰지 않게 된 `book-search/__fakes__/publicApi.ts`는 지웠다 |
| D APP-0-P1·P2 | `publicApi`, `deviceStorage`, `createLatestRunner`, `theme`(B9 토큰 포함), `policy`(`RECENT_BOOK_LIMIT`·`SUGGEST_MIN_CHARS`·`SUGGEST_DEBOUNCE_MS`), `/search`·`/books/[isbn13]` 스텁 | core C7. `policy`는 머지 전 `useBookSearch.ts`·`recentBooks.ts` 맨 위에 같은 이름·같은 값 상수 + `TODO(연결): D policy` |
| D AUTH-1 | 로그인 상태 `useAuth`(`mobile/src/auth/AuthProvider.tsx:253`), `/login` | 있음 |
| C LIB-2 | 결과 카드 대출 표시 줄, 3km 기준 글자, 도시 전체 체크, 상세 도서관 목록 | LIB-1에서는 그리지 않음(B5·B6) |
| C LIB-3 | 저장 버튼 로그인 뒤 동작 | `"준비 중이에요"`(B12) |
| B LOCAL-2 | 카드 메뉴 → `/search?q=` | B가 이 계약대로 연다 |
| A VISIT-1 | 홈 검색창 → `/search` | A가 이 계약대로 연다 |

### 구현 계획

#### P2. 파트 분할과 담당 파일

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 항목 |
| :--- | :--- | :--- | :--- |
| `LIB-1-P1` 검색 진입·결과 | `feat/book-search-LIB-1-part1` | `mobile/app/search.tsx`, `mobile/src/features/book-search/SearchScreen.tsx`, `mobile/src/features/book-search/SearchEntry.tsx`, `mobile/src/features/book-search/useBookSearch.ts`, `mobile/src/features/book-search/recentBooks.ts`, `mobile/src/features/book-search/__fakes__/publicApi.ts`, `mobile/src/features/book-search/__tests__/search.test.tsx` | B1~B4·B6~B11·B13, S-1~S-3·S-5~S-8·S-10·S-12 |
| `LIB-1-P2` 책 상세 | `feat/book-search-LIB-1-part2` | `mobile/app/books/[isbn13].tsx`, `mobile/src/features/book-search/BookDetailScreen.tsx`, `mobile/src/features/book-search/recentBooks.ts`, `mobile/src/features/book-search/__tests__/detail.test.tsx` | B4·B5·B9·B12·B13, S-4·S-8·S-9·S-11 |

##### 파트 머리말 (LIB-1-P1·P2 공통 칸)

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LIB-1-P1` / `LIB-1-P2` |
| 2. 담당 역할 | C |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `492425ddf3d5985a336c368d5c320d82fd044bc1` (LIB-1 D+C 판 본문 커밋) |
| 5. 선행 태스크 | `specs/book-search/세부/LIB-1.md` 머지됨(`af1d822`). P2 ← P1. D `LIB-0-P2`·`APP-0-P1`·`APP-0-P2` 미머지면 core C7 가짜 값(위 C7) |
| 6. 수정 허용 파일 | 위 표의 그 행 |
| 7. 금지된 결정 | 서버 라우터 수정 금지(D 파일). 결과 목록에서 #12 자동 호출 금지(B6). 저장 키 변경·새 저장 키 금지(B7은 키 없음). **색·곡률 직접 값 금지 — B9 대응표의 토큰만, 없는 토큰은 만들지 않고 D에게 알림.** 테마 띠 그리기 금지(B10) |
| 8. 완료 조건 | 위 표의 항목 + P5 그 파트 시험 + 웹·Android |
| 9. 검증 명령 | `mobile`에서 `npm ci` → `npx tsc --noEmit` → `npx jest --runInBand src/features/book-search` → `npx expo export --platform web` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

#### P1·P3·P4

- P1: `core.md` APP-0 C2, `libtalk` `mobile/src/features/book-search/recentBooks.ts:1-35`(키 고친 판, `4f136d0`), `SearchScreen.tsx`·`BookDetail.tsx`(참고만 — 화면은 세부 명세대로). 새 라이브러리 없음.
- P4 골격(`recentBooks.ts`):

```ts
const keyFor = (userId: string | null) => STORAGE_KEYS.recentBooks(userId);   // "recent_books:<id>" | "recent_books:guest"
export async function pushRecentBook(userId: string | null, book: Book, now = new Date()) {
  const list = (await listRecentBooks(userId)).filter((b) => b.isbn13 !== book.isbn13);   // 다시 본 책은 맨 앞
  const next = [{ isbn13: book.isbn13, title: book.title, author: book.author, cover_url: book.cover_url,
                  viewed_at: now.toISOString() }, ...list].slice(0, RECENT_BOOK_LIMIT);
  await deviceStorage.setItem(keyFor(userId), JSON.stringify(next));
}
```

- P4 골격(`useBookSearch.ts`, B7):

```ts
export function suggestionQueries(items: Book[], input: string, limit = 3): string[] {
  const typed = input.trim();
  const seen = new Set<string>();
  const out: string[] = [];
  for (const b of items.slice(2)) {                       // 앞 2권은 '책 2권' 칸
    const q = b.title.split(/\(|:| - /)[0].trim();         // 부제 앞까지
    if (!q || q === typed || seen.has(q)) continue;
    seen.add(q); out.push(q);
    if (out.length === limit) break;
  }
  return out;
}
// useSearchSuggestions: typed.length < SUGGEST_MIN_CHARS → 숨김. 아니면 SUGGEST_DEBOUNCE_MS 뒤
// runner.run((signal) => searchBooks(typed, 1, signal)) → ok면 books = items.slice(0, 2), queries = suggestionQueries(items, typed),
// visible = items.length > 0. error·stale → 숨김(stale은 화면을 바꾸지 않음). submit 때 cancel().
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LIB-1-P1 | `entry shows national recommendations with basis label` | 가짜 #9 | `/search` 진입 | `fetchRecommendations()` 인자 없이, `인기 도서`와 `basis_label` 보임 | 도서관 기준으로 부름 |
| LIB-1-P1 | `entry order is recent then popular` | 최근 2권·가짜 #9 | 진입 | 최근 본 도서 칸이 인기 칸보다 위, 인기는 순위 번호와 함께 | B1 배치 |
| LIB-1-P1 | `first day hides recent section` | 최근 0권 | 진입 | 최근 본 도서 칸 없음, 인기 칸 있음 | B4 |
| LIB-1-P1 | `long recent title is cut at 10 chars` | 제목 15자 | 진입 | 알약 글자 10자 + `…` | B1 |
| LIB-1-P1 | `no theme band in M1` | #9 `theme: null` | 진입 | `테마` 글자 없음 | B10 |
| LIB-1-P1 | `recommendation failure keeps recent and search` | #9 503, 최근 2권 | 진입 → `다시 해 보기` | 인기 칸 자리에 예외 5 문구, 최근 칸·검색창 그대로, `fetchRecommendations` 2번 | S-10 |
| LIB-1-P1 | `query param searches immediately` | — | `/search?q=소년` | `searchBooks("소년", 1)` | B1 |
| LIB-1-P1 | `infinite scroll uses next_start once` | `next_start: 21` | 끝까지 두 번 빠르게 | `searchBooks(q, 21)` 1번, 그동안 `책을 더 불러오는 중이에요` | 중복 요청 |
| LIB-1-P1 | `no more when next_start null` | `null` | 끝까지 | 추가 요청 0, `여기까지예요` | B3 |
| LIB-1-P1 | `late response for old query is dropped` | deferred 2개 | "소년" → "편의점" → "소년" 늦게 | 화면은 편의점 결과 | AC-RACE |
| LIB-1-P1 | `search failure shows retry` | 503 | 검색 → `다시 해 보기` | 예외 1 문구, 입력 글자 그대로, 같은 인자로 재호출 | 오류 삼킴 |
| LIB-1-P1 | `empty result shows message with query` | `items: []` | "해리해리" 검색 → `다시 찾기` | 예외 2 문구에 `해리해리`, 검색창 글자 그대로 | S-7 |
| LIB-1-P1 | `results do not call availability` | — | 결과 렌더 | `fetchAvailability*` 0번, `대출 가능`·`3km` 글자 없음 | B6 |
| LIB-1-P1 | `view toggle keeps same items` | 결과 6권 | `☰ 목록으로` → `▦ 표지로` | 세 화면 모두 같은 `isbn13` 순서, `searchBooks` 추가 호출 0 | #79 코멘트 3번 |
| LIB-1-P1 | `list row shows publisher and year` | `pub_year` 2014 / `null` | 목록 보기 | 한 줄 혼합 없음 · `창비` · `2014` · `PUB 2014 · →` / `PUB` 없음 (2026-11-18 C-74) | B11 |
| LIB-1-P1 | `suggestions wait for 2 chars and debounce` | 가짜 타이머 | "해" 입력 → 400ms / "해리" 입력 → 399ms → 1ms | 호출 0 / 0 / `searchBooks("해리", 1)` 1번 | B7 수치 |
| LIB-1-P1 | `suggestionQueries strips subtitle and dedupes` | 제목 6개(`해리 포터와 마법사의 돌 (1)`·같은 앞글 2개·입력과 같은 것 포함) | `suggestionQueries(items, "해리")` | 앞 2권 제외, 부제 없음, 중복·입력 같은 것 없음, 최대 3개 | B7 |
| LIB-1-P1 | `suggestion book opens detail and query opens results` | 추천 보임 | 책 누름 / 검색어 누름 | `/books/<isbn13>` 이동 / `searchBooks(그 검색어, 1)` | 결정 3 플로우 |
| LIB-1-P1 | `suggestion failure or empty hides panel` | 503 / `items: []` | "해리" 입력 → 400ms | 추천 칸 없음, 문구 없음, 검색 버튼 됨 | S-12 |
| LIB-1-P1 | `submit cancels pending suggestion` | 추천 deferred | 입력 뒤 바로 검색 → 추천 늦게 끝남 | 추천 칸 안 보임 | B8 |
| LIB-1-P1 | `double tap opens results once` | — | 검색 버튼 두 번 빠르게 | 결과 요청 1번 | S-8 |
| LIB-1-P1 | `recent books keys are exact` | 로그인 A / 비로그인 | 기록 | 키 `recent_books:00000000-0000-4000-8000-00000000000a` / `recent_books:guest` | DEF-022 |
| LIB-1-P1 | `recent books max 20 and revisit moves to front` | 20권 | 21번째·기존 책 다시 | 20권, 다시 본 책 첫째 | |
| LIB-1-P1 | `remove and clear recent books` | 3권 | 하나 지움·전체 지움 | 2권 / 0권(칸 숨김) | |
| LIB-1-P1 | `no hard-coded colors in book-search screens` | — | `src/features/book-search/*.tsx`(테스트·가짜 제외) 소스 검사 | `#[0-9A-Fa-f]{3,8}`·`rgb(`·`borderRadius: <숫자>` 0건 | B9(가드 제거 변이: 화면에 `#5b8a5b`를 넣으면 실패해야 함) |
| LIB-1-P2 | `opening detail from results records recent` | — | 결과 → 상세 | `pushRecentBook` 1번 | B4 |
| LIB-1-P2 | `opening detail from suggestion or popular records recent` | — | 추천 책 / 인기 도서 → 상세 | `pushRecentBook` 각 1번 | B4 |
| LIB-1-P2 | `detail order is info, save, then description` | `description` 있음 | 렌더 | 표지·제목·저자·출판사·연도 → `빌릴 예정에 저장` → `책 소개` 순서, 도서관 목록 칸 없음 | B5 |
| LIB-1-P2 | `no description hides section` | `description: null` | 렌더 | `책 소개` 칸 없음 | B5 |
| LIB-1-P2 | `detail not found does not record` | #8 404 | 진입 | `찾을 수 없어요.`, 기록 0 | S-4 |
| LIB-1-P2 | `detail provider failure shows retry and does not record` | #8 503 | 진입 → `다시 해 보기` | 예외 1 문구, 기록 0, `fetchBook` 2번 | S-11 |
| LIB-1-P2 | `save while logged out shows login prompt` | 비로그인 | `빌릴 예정에 저장` → `로그인` | 예외 4 문구, `/login`으로 이동 | S-9 |
| LIB-1-P2 | `save while logged in shows preparing` | 로그인 A | `빌릴 예정에 저장` | `준비 중이에요`, 로그인 안내 없음 | B12 |
| LIB-1-P2 | `double tap on result card opens detail once` | — | 카드 두 번 빠르게 | 이동 1번, `pushRecentBook` 1번 | S-8 |
| LIB-1-P2 | `no cover shows text cover` | `cover_url: null` | 렌더 | 제목 글자 표지, 바탕 `surface3`·글자 `inkSoft` 토큰 | 하드코딩 색 |

---

#### 2026-11-23 D 개정 시험 (LIB-1)

| 대상 | 준비·실행 | 기대 단언 |
| --- | --- | --- |
| 최근 본 도서 웹 | 키보드 열린 상태에서 Tab·Enter·Space·연타, 양 끝, 창 크기 변경 및 개별·전체 삭제 | 버튼 조작으로 한 폭 이동, 끝 상태 갱신, 최근 목록이 비면 버튼 없음 |

## LIB-2 도서관 위치·거리·소장·대출 가능 조회

- **담당 역할**: C · **대상 브랜치**: `main`
- **기준 명세서**: 큰 틀 `specs/book-search/명세서.md` (PR #17 머지), `LIB-1` `specs/book-search/세부/LIB-1.md` (`af1d822`), D 직접 확정(`기본값(Claude)` — 별도 주니어 세부 명세 PR 대기 없음)
- **판**: **D+C 확정판(2026-11-17)** — D 기준선에 열린 칸(검색 결과 vs 상세 조회 경계, 전화번호 텍스트만, 카드 4단 배치·크기, 빈 결과 안내, 지역 고르는 화면, 도시 전체 `unknown` 표시, `origin/main` `ebcb70b` 기반 연결, 단일 브랜치/PR 규칙)을 `기본값(Claude)` 및 사용자 D 결정으로 채워 확정한 판이다.
- **기준선**: `B2` + M1 `LIB-2` D+C 확정판
- **선행 설계**: 06 §2.2 10·12~14행, core LIB-0 K5·K6·K10·K11·C3
- **작성자**: D (시니어)
- **상태**: **계약 확정 — LIB-1 머지 후 별도 기획 대기 없이 구현 가능.**
- **발행 본문 SHA**: `11f0bfaa9e6608ca3305324cde62008777813fb3`

> **구현 Claude 필수 지침**: 위와 같음.

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| A1 | 책 상세 아래에 **내 주변 도서관의 소장·대출 가능 목록**: `#12 ?scope=nearby&lat=&lng=&radius_km=`. 반경은 로그인했으면 내 설정(AUTH-2 전까지 `TODO(연결): D(AUTH-2)`로 3), 아니면 3. 목록은 **가까운 순**(서버 정렬 그대로) | 확인(큰 틀 결정 2) / 확정(LIB-02) | |
| A2 | 도서관 카드: 이름·거리·소장·대출 가능(기준일과 함께)·주소·전화(카드를 펼쳤을 때만, A11 ③ — 2026-11-18 D 결정 C-70)(큰 틀 결정 7, **텍스트로만 표시·클릭 전화 걸기 미지원**)·오늘 휴관(큰 틀 결정 8, `today.is_closed`; 모르면 표시 없음)·카드 오른쪽 작은 `"실시간 ↗"`(결정 9, `live_check`가 `null`이면 숨김, `openExternalUrl`. 배치는 A11 ④) | 확인(큰 틀 결정 7~9) / 전화번호 텍스트만 확정(사용자 D, 2026-11-17) / 버튼 위치 "맨 아래 큰" → "카드 오른쪽 작은": 2026-11-18 D 결정(큰 틀 결정 9 변경, C-69) | 큰 틀 결정 7~9, `platform.ts:78-87` `https?://` 제한 |
| A3 | 세 갈래 글자: 소장 `있음`/`없음`/`알 수 없음`, 대출 `가능`/`불가`/`알 수 없음`. 대출 가능 줄은 `"<기준일> 기준 · 대출 <가능\|불가>"`(기준일은 `data_date`가 서울 어제면 `"어제"`, 그 밖은 `"M월 D일"`, `data_date_assumed`면 뒤에 `"(추정)"`). `"알 수 없음"` 옆에 `"다시 시도"`(같은 요청을 다시 보냄). **"실시간"·"지금 바로"·"방금 반납"`을 쓰지 않는다** | 확정(PROJECT §3-2) / 날짜 글자 기본값(Claude) | LIB-03·04·06 |
| A4 | `"현재 도시 내 모든 도서관 검색"` 버튼은 **책 상세(`/books/[isbn13]`)의 `"빌릴 예정에 저장"` 아래 도서관 구역 머리에 늘 보인다**(결정 10·A10, 도시 전체 모드에서는 `"내 주변 다시 보기"` 보조 버튼 함께 표시). 누르면 `#13 ?scope=city&dtl_region=`. 시군구는 주변 결과 첫 도서관의 `dtl_region_code`, 주변 결과가 없으면 위치 근처 도서관 조회(`#10` 5km) 첫 도서관의 코드, 그것도 없으면 지역 고르기(A6) | 확인(결정 10·사용자 D, 2026-11-17) / 자리·시군구 기본값(Claude) | Q-51 ① 해소(시군구), `BookDetailScreen.tsx:122` |
| A5 | 반경 안에서 못 찾으면(소장 `yes`가 0곳) 빈 결과 자리에 안내 글 + 큰 `"도시 전체 도서관에서 다시 찾기"` + `"나중에 빌릴 책으로 저장"`(LIB-3, 결정 12: 지금 찾아본 가까운 도서관 중에서 고름). `"찾지 못했어요"`라고 쓰고 없다고 단정하지 않는다 | 확인(결정 11·12) | 02 LIB-07 |
| A6 | 위치를 거부하면 시군구를 고르는 목록(core `searchRegions`)으로 같은 탐색을 한다(`#13`). 정확한 위치는 저장하지 않는다 | 확정 | `기능_배정.md` C절 |
| A7 | 다른 책·도시 전체로 바꾸면 늦은 응답은 버린다(러너) | 확정(AC-RACE) | |
| A8 | 지도에는 대출 가능을 표시하지 않는다(이 기능은 지도를 그리지 않는다) | 확정 | `기능_배정.md` C절 |
| A9 | "빌릴 수 있는 것만" 거르기 스위치는 두지 않는다 | 확인(큰 틀 결정 3) | |
| A10 | **검색 결과 vs 상세 조회 경계(큰 틀 결정 1·LIB-1 B6 해소)**: `/search` 결과 목록은 `#7` 책 목록을 그대로 보여 주고 `#12`를 자동 호출하지 않는다(검색 결과가 비면 안 됨). 소장·대출 가능 조회(`#12`/`#13`)는 **책 상세(`/books/[isbn13]`) 진입 시에만** 실행한다 | 확정(사용자 D, 2026-11-17) | LIB-1 B6, 정보나루 일 21,000건 한도 |
| A11 | **도서관 카드 배치·크기(`LibraryAvailabilityCard`)** — 2026-11-18 D 결정(C-70, S4 디자인): `colors.panelFrosted` 바탕(**2026-11-18 C-74 개정:** 화면 바탕이 유리판 `panelFrosted`가 되므로 카드는 `cardSurface(theme, { onPanel: true })` = `panelLit` 바탕, 나머지 테두리·받침·곡률은 그대로), 1px `colors.seamHairline` 테두리, 아래 2px 받침 `colors.reliefBottomMid`(그림자 없음), `radii.infoCard`(`9`, modern `6`), 안쪽 여백 `12`, 카드 간 간격 `12`. 위에서부터: ① **머리 줄**(도서관 이름 16px bold·`colors.text` + 오른쪽 거리 `distance_m < 1000`이면 `Nm`, 이상이면 `(m/1000).toFixed(1) + "km"`, `null`이면 숨김 + 오늘 상태 `today.is_closed === true`면 `"오늘 휴관"`, `false`고 `hours_text`가 있으면 `"오늘 " + hours_text`, `null`이면 표시 없음) ② **상태 한 줄**(점 `8×8` 원 + 글자 하나. 소장 있음·대출 확인됨이면 `"<기준일> 기준 · 대출 가능|불가"`만(“소장 있음”은 따로 쓰지 않음), 소장 없음이면 `"소장 없음"`, 소장 모름이면 `"소장 알 수 없음"`, 소장 있음·대출 모름이면 `"소장 있음 · 대출 알 수 없음"`, 모르는 것이 있으면 옆에 `"다시 시도"`. 점 색은 `loanAvailable`·`loanOut`·`loanUnknown`) ③ **주소·전화 접기**(`address`나 `tel`이 있으면 `"주소·전화 ⌄"` 글자 버튼, 누르면 그 카드만 펼쳐 `address`와 `"전화 " + tel`(선택 가능 텍스트, 걸기 없음) + `"접기 ⌃"`. 처음엔 접힘, 펼침 상태는 화면 안에서만. 둘 다 없으면 버튼 없음) ④ **오른쪽 작은 버튼**(C-69 위치, C-70 글자·크기): `live_check !== null`이면 `"실시간 ↗"`을 머리 줄 아래 상태·접기 줄의 **오른쪽에 세로 가운데**로 둔다. 높이 `38`, 글자 13px bold, 좌우 여백 `12`, `radii.control`, 보조 버튼 `actionColors().secondary`(평면 `panelFrosted` + 1px `seamHairline`, 2026-11-18 C-74 개정 — 이전 `colors.cream` 바탕·1px `colors.surface3` 테두리)·`colors.text` 글자, 한 줄 고정, 누르는 영역 44×44 이상(`hitSlop`). `null`이면 버튼과 그 칸이 없다. A14 `limit` 카드의 `"다시 시도"`는 왼쪽 칸 상태 줄 안. 목록 아래 작은 글: `"HH:mm에 확인 · 출처 도서관 정보나루"`. 기준일 비교 `today`는 응답 `checked_at.slice(0, 10)`(서버 서울 오늘)을 쓴다 | 확인(D, 2026-11-18 S4 — DESIGN.md 결정 기록) | 02 LIB-03·06, `tokens.ts` |
| A12 | **빈 결과 안내 문구(`EmptyAvailability`)**: `scope === "nearby"`에서 `items.length === 0`(V-2) 또는 소장 `yes` 0곳(V-3)이면 `"내 주변 도서관에서 소장 도서를 찾지 못했어요. 시군구 전체 도서관에서 다시 찾아보거나 나중에 빌릴 책으로 저장해 보세요."` + 1순위 버튼 `"도시 전체 도서관에서 다시 찾기"` + 2순위 버튼 `"나중에 빌릴 책으로 저장"`. **(2026-11-18 개정, C-74 — 이전: 1순위 큰 주 버튼 + 2순위 `radii.inner`)** 책 상세 위쪽에 이미 주 버튼(`빌릴 예정에 저장`)이 있으므로 두 버튼 모두 보조 버튼(`actionColors().secondary`, `radii.control`)으로 그리고 1순위는 위에 둔다(한 화면 주 버튼 하나). 안내 상자는 `cardSurface(theme, { onPanel: true })`(곡률 9). V-3에서는 기존 카드 목록을 아래 그대로 둔다. 이미 `scope === "city"`에서 0건/`yes` 0곳이면 `"이 지역의 도서관에서도 찾지 못했어요."` + `"지역 다시 고르기"` | 기본값(Claude) | 02 LIB-07, 큰 틀 결정 11·12 |
| A13 | **지역 고르는 화면 모양(`RegionPicker`)**: `locate` 거부·실패(V-5) 또는 시군구 미발견(A4) 시 표시. 상단 `"위치를 쓰지 않고 지역을 골라 찾을 수 있어요."` + `"위치 허용해서 주변 찾기"`(보조 버튼 `actionColors().secondary` — 2026-11-18 C-74 개정, A12와 같은 이유. `requestLocationPermission()` 허용 시 주변 재조회) + 입력창(`"시·도 또는 시·군·구 이름 입력 (예: 종로구, 광주)"`; 입력이 비면 목록은 시·도 17개(`sido-<이름>`), 누르면 그 시·도 이름이 입력칸에 들어가 시·군·구 전체가 나옴, 검색 결과 최대 60 — 2026-11-20 D, 이전: 서울 앞 10곳), `colors.paper` + 1px `seamHairline`·`radii.infoCard` 9, 포커스 1.5px `inkStrong` — 2026-11-18 개정, 이전 `colors.paper`·`radii.pill`, 상자는 `cardSurface(theme, { onPanel: true })`, `searchRegions(q, 20)` 필터, 입력 전 `REGIONS.slice(0, 10)`) + 행(최소 높이 44, `region.label`) 누르면 `chooseRegion(region.code)` → `#13`. 검색 결과 0건이면 `"일치하는 지역이 없어요. 시·군·구 이름으로 다시 입력해 주세요."` | 기본값(Claude) | [regions.ts](file:///c:/seokhunchoi_Ax_Fullstack/libproject/mobile/src/lib/regions.ts#L269-L281), A6 |
| A14 | **도시 전체 `unknown` 표시**: 서버 이름순 정렬을 유지하고 `unknownCount > 0`이면 목록 위에 `"총 N곳 중 확인 K곳 · 미확인 U곳"`(`colors.textSub`)를 표시한다. `fallback_reason === "limit"` 카드는 `"요청 한도로 확인하지 못했어요"` + `"다시 시도"` + `"실시간 ↗"`(`live_check` 있으면)으로 구분해 `없음`/`불가`로 보이지 않게 한다 | 기본값(Claude) | `core.md` K10(요청당 40곳), AC-UNKNOWN |

**세부 명세(LIB-2)에서 정할 것 — D+C 확정판 반영 완료**: 카드 배치·크기·전화 텍스트만 = A2·A11, 빈 결과 안내 문구 = A12, 지역 고르는 화면 모양 = A13, 도시 전체 `unknown` 표시 방법 = A14, 검색 결과 vs 상세 조회 경계(결정 1·LIB-1 B6) = A10.

#### C2. 엔드포인트 / 주요 함수

| 메서드·경로 | 인증 | 부르는 때 | 앱 함수(core) | 정렬 | 연타 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/books/{isbn13}/availability?scope=nearby&lat=&lng=&radius_km=` (#12, D) | 없음 | 상세 진입, 다시 시도 | `fetchAvailabilityNearby` | 거리순 | 러너. 서버도 하루 한 번만 제공자 호출 |
| `GET /api/v1/books/{isbn13}/availability?scope=city&dtl_region=` (#13, D) | 없음 | 도시 전체 버튼 | `fetchAvailabilityInCity` | 이름순 | 러너 |
| `GET /api/v1/libraries?lat=&lng=&radius_km=5` (#10, D) | 없음 | A4의 시군구 찾기 | `fetchLibrariesNearby` | 거리순 | 러너 |

C가 만드는 앱 함수:

- `mobile/src/features/book-search/useAvailability.ts`: `useAvailability(isbn13: string): { scope: "nearby" | "city"; items: AvailabilityItem[]; status: "locating" | "loading" | "ready" | "empty" | "error" | "need_region"; checkedAt: string | null; searchCity(dtlRegion?: string): void; retry(): void; chooseRegion(code: string): void; selectedRegionLabel?: string | null; errorMessage?: string | null; reloadNearby?: () => void }`
- `mobile/src/features/book-search/availabilityText.ts`: `dataDateLabel(dataDate: string | null, today: string, assumed: boolean): string | null` · `holdingText(t: Tri): "있음" | "없음" | "알 수 없음"` · `loanableText(t: Tri): "가능" | "불가" | "알 수 없음"` · `distanceLabel(distanceM: number | null): string | null` · `availabilitySummary(items: AvailabilityItem[]): { total: number; checked: number; unknown: number }`

#### C3. 쓰는 필드와 화면 문구

| 구분 | 필드 | 어디에 |
| :--- | :--- | :--- |
| #12·#13 | `items[].library.{id,name,address,tel,area_label,distance_m,today}` | 카드(A2·A11) |
| #12·#13 | `items[].holding`, `loanable`, `data_date`, `data_date_assumed`, `basis`, `fallback_reason` | 세 갈래·기준일·한도 안내(A3·A11·A14) |
| #12·#13 | `items[].live_check` | 실시간 확인(A2·A11) |
| #12·#13 | `checked_at` | 목록 아래 작은 글 `"HH:mm에 확인 · 출처 도서관 정보나루"`(A11), 서울 오늘 기준일(`checked_at.slice(0, 10)`) |
| 화면 문구 | 구역 머리 / 전환 | `"가까운 도서관"` / `"도시 전체 도서관"` / `"현재 도시 내 모든 도서관 검색"` / `"내 주변 다시 보기"`(A4) |
| 화면 문구 | 상태 줄 | `"<기준일> 기준 · 대출 가능"` / `"<기준일> 기준 · 대출 불가"` / `"소장 없음"` / `"소장 알 수 없음"` / `"소장 있음 · 대출 알 수 없음"` / `"요청 한도로 확인하지 못했어요"`(A11·A14), 접기 `"주소·전화 ⌄"`·`"접기 ⌃"` |
| 화면 문구 | 빈 결과 안내·버튼 | `"내 주변 도서관에서 소장 도서를 찾지 못했어요. 시군구 전체 도서관에서 다시 찾아보거나 나중에 빌릴 책으로 저장해 보세요."` / `"도시 전체 도서관에서 다시 찾기"` / `"나중에 빌릴 책으로 저장"` / `"이 지역의 도서관에서도 찾지 못했어요."` / `"지역 다시 고르기"`(A12) |
| 화면 문구 | 지역 고르기 | `"위치를 쓰지 않고 지역을 골라 찾을 수 있어요."` / `"위치 허용해서 주변 찾기"` / `"일치하는 지역이 없어요. 시·군·구 이름으로 다시 입력해 주세요."`(A13) / 위치 허용을 다시 거부하면 `"위치 권한이 꺼져 있어요. 휴대폰 설정에서 켜거나 아래에서 지역을 골라 주세요."`(2026-11-17 사후 검토 ②-4) |
| 화면 문구 | 도시 전체 `unknown` 요약 | `"총 N곳 중 확인 K곳 · 미확인 U곳"`(A14) |
| 화면 문구 | 실시간 확인 | `"실시간 ↗"`(도서관 사이트로 나간다는 표시. "실시간" 낱말은 이 버튼에만, H-ARCH-06. 2026-11-18 C-70 "실시간 확인 ↗"에서 줄임) |
| 화면 문구 | 알 수 없음 | `"알 수 없음"` + `"다시 시도"` |
| 화면 문구 | 전부 상한(429) / 일반 오류 | `"지금은 조회가 많아요. 잠시 뒤 다시 시도해 주세요."` / `"지금은 도서관 정보를 불러오지 못했어요. 다시 시도해 주세요."`(V-4·V-9) |

#### C4. 플랫폼 분기 표

해당 없음: 위치·외부 주소는 core `locate`·`requestLocationPermission`·`openExternalUrl`. 전화번호는 텍스트 표시만(A2).

#### C5. 테이블

해당 없음: `availability_observations`는 D LIB-0.

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | 받는 응답 | 동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| V-1 | 일부 도서관 실패·시간 초과·상한 | `200`, 그 항목 `unknown` | 그 카드만 `"알 수 없음"`(또는 `limit` 문구) + 다시 시도. `없음`으로 바꾸지 않는다 | — |
| V-2 | 반경 안 도서관 0곳 | `200 items: []` | A12 빈 결과 | — |
| V-3 | 소장 `yes` 0곳(전부 `no`·`unknown`) | `200` | A12 빈 결과 + 카드 목록은 그대로 보임 | — |
| V-4 | 모두 상한 | `429 PROVIDER_LIMIT` | C3 문구 + `"다시 시도"` | — |
| V-5 | 위치 거부·시간 초과 | `locate` `ok: false` | A13 지역 고르기(`need_region`) | 위치 저장 없음 |
| V-6 | 다른 책으로 빨리 이동 | 늦은 `200` | 버림(A7) | — |
| V-7 | `live_check`가 `null` | — | 버튼 숨김 | — |
| V-8 | 외부 주소를 못 엶 | `openExternalUrl` `false` | `"주소를 열지 못했어요."`(기본값) | — |
| V-9 | #12·#13 전체 네트워크 오류·`503` | `ApiCallError` (`503` / `NETWORK`) | `"지금은 도서관 정보를 불러오지 못했어요. 다시 시도해 주세요."` + `"다시 시도"` | 위치·기록 무변경 |
| V-10 | 조회 중 책 변경 또는 unmount | 늦은 `200` / 늦은 오류 | `runner.cancel()`, `stale`은 화면·오류·상태 무변경 | — |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | `main` 연결 상태 및 TODO |
| :--- | :--- | :--- |
| D LIB-0-P3 | #10·#11·#12·#13 | `origin/main` `ebcb70b`에 **머지 완료**. `useAvailability.ts`는 `mobile/src/lib/publicApi.ts` 직접 import (`BookDetailScreen.tsx`의 `fetchBook`도 2026-11-18 시연 전 개선 S1 W-1에서 `lib/publicApi`로 연결) |
| D APP-0-P1 | `locate`, `requestLocationPermission`, `openExternalUrl`, `searchRegions`, `createLatestRunner`, `theme` | `origin/main` `ebcb70b`에 **머지 완료** — 직접 import |
| D AUTH-2 | 내 설정 반경 | 미구현: `3` + `TODO(연결): D(AUTH-2)` |
| C LIB-3 | "나중에 빌릴 책으로 저장" | LIB-3 구현 전에는 버튼만 두고 누르면 아무 일 없음 + `TODO(연결): C LIB-3` |

### 구현 계획

#### P2. 파트 분할과 담당 파일

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 항목 |
| :--- | :--- | :--- | :--- |
| `LIB-2-P1` 내 주변 소장·대출 목록 | `feat/book-search-LIB-2` | `mobile/src/features/book-search/BookDetailScreen.tsx`, `mobile/src/features/book-search/useAvailability.ts`, `mobile/src/features/book-search/LibraryAvailabilityCard.tsx`, `mobile/src/features/book-search/availabilityText.ts`, `mobile/src/features/book-search/__tests__/availability-nearby.test.tsx` | A1~A3·A7~A11, V-1·V-4·V-6~V-10 |
| `LIB-2-P2` 도시 전체·지역 고르기·빈 결과 | `feat/book-search-LIB-2` (같은 PR) | `mobile/src/features/book-search/BookDetailScreen.tsx`, `mobile/src/features/book-search/useAvailability.ts`, `mobile/src/features/book-search/RegionPicker.tsx`, `mobile/src/features/book-search/EmptyAvailability.tsx`, `mobile/src/features/book-search/__tests__/availability-city.test.tsx` | A4~A6·A12~A14, V-2·V-3·V-5 |

##### 파트 머리말 (LIB-2-P1·P2 공통 칸 — Step 하나 = 브랜치 `feat/book-search-LIB-2` 하나 = PR 하나)

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LIB-2-P1` / `LIB-2-P2` |
| 2. 담당 역할 | C |
| 3. 기준선 버전 | B2 + M1 LIB-2 D+C 확정판 |
| 4. 계약서 커밋 | `11f0bfaa9e6608ca3305324cde62008777813fb3` (LIB-2·LIB-3·LOAN-1~3 발행 본문 커밋) |
| 5. 선행 태스크 | **이 D+C 확정판 발행(별도 주니어 세부 명세 PR 불필요)**, `LIB-1`·`LIB-0-P3`·`APP-0-P1` `origin/main` 머지 완료(`ebcb70b`). 같은 PR 안에서 `LIB-2-P1` 검증·커밋·CI 완료 후 `LIB-2-P2` 진행 |
| 6. 수정 허용 파일 | 위 표의 그 행 |
| 7. 금지된 결정 | `unknown`을 `없음·불가`로 바꾸기 금지. "실시간" 낱말은 실시간 확인 버튼에만. 위치 저장 금지. 검색 결과 목록(`/search`)에서 `#12` 자동 호출 금지(A10). 전화 `tel:` 링크·`platform.ts` 수정 금지(A2). 색·곡률 하드코딩 금지(`tokens.ts`만) |
| 8. 완료 조건 | 위 표의 항목 + P5 그 파트 시험 + 기존 `LIB-1` 시험(`detail.test.tsx`) 통과 + 웹·Android |
| 9. 검증 명령 | LIB-1과 같음 (`mobile`에서 `npm ci` → `npx tsc --noEmit` → `npx jest --runInBand src/features/book-search` → `npx expo export --platform web`) |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

#### P1·P3·P4

- P1 (`origin/main` `ebcb70b` 확인): `mobile/src/lib/publicApi.ts:30-39,74-88`, `mobile/src/lib/platform.ts:26-88`, `mobile/src/lib/latest.ts:6-25`, `mobile/src/lib/regions.ts:269-281`, `mobile/src/lib/policy.ts:6`, `mobile/src/theme/tokens.ts:87-121`, `mobile/src/features/book-search/BookDetailScreen.tsx:10,62,122`. 새 라이브러리 없음.
- P4 골격(A4 시군구 고르기 + `useAvailability` 러너·취소 제어):

```ts
async function cityRegion(nearbyItems: AvailabilityItem[], loc: LocateResult): Promise<string | null> {
  const fromNearby = nearbyItems.find((i) => i.library.id)?.library;
  if (fromNearby) { const lib = await fetchLibrary(fromNearby.id); if (lib.dtl_region_code) return lib.dtl_region_code; }
  if (loc.ok) {
    const r = await fetchLibrariesNearby(loc.lat, loc.lng, 5);
    const code = r.items.find((l) => l.dtl_region_code)?.dtl_region_code;
    if (code) return code;
  }
  return null;                       // → status "need_region" (A6 지역 고르기)
}

// useAvailability(isbn13):
// useEffect(() => { void loadNearby(); return () => runner.cancel(); }, [isbn13]);
// loadNearby: setStatus("locating") → runner.run(async (sig) => {
//   const loc = await locate(sig); if (sig.aborted) throw new AbortError();
//   if (!loc.ok) return { kind: "need_region" as const };
//   return { kind: "data" as const, res: await fetchAvailabilityNearby(isbn13, loc.lat, loc.lng, 3, sig) };
// });
// r.status === "stale"이면 상태/오류 무변경 반환(V-6·V-10).
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LIB-2-P1 | `nearby list keeps server distance order` | 가짜 #12 | 상세 | 정독 → 종로 순 | 앱이 다시 정렬 |
| LIB-2-P1 | `unknown is never shown as none` | `unknown` 항목 | 렌더 | `"알 수 없음"` + 다시 시도, `"없음"`·`"불가"` 없음 | AC-UNKNOWN |
| LIB-2-P1 | `data date label yesterday and assumed` | `data_date` 어제·추정 | 렌더 | `"어제(추정) 기준 · 대출 가능"`(`checked_at` 서울 날짜 기준) | 기준일 누락 |
| LIB-2-P1 | `no realtime wording except live check button` | — | 화면 글자 전부 | "실시간"은 `"실시간 ↗"`에만 | H-ARCH-06 |
| LIB-2-P1 | `address and phone are folded until opened` | 주소·전화 있음 | 렌더 → `"주소·전화 ⌄"` 누름 | 처음엔 주소·전화 글자 없음, 누르면 보임, `"접기 ⌃"`로 다시 숨김 | A11 ③(C-70) |
| LIB-2-P1 | `live check opens external url` | `live_check` 있음 / `null` | 누름 / 렌더 | `openExternalUrl(url)` / 버튼 없음 | |
| LIB-2-P1 | `live check sits on the card right beside status and info` | `live_check` 있음, `address`·`tel` 있음 | 렌더 | 버튼이 상태·정보 줄과 같은 가로 줄(오른쪽 칸)에 있고 정보 줄 아래에 없음, `hitSlop` 44 이상 | A11 ④ 바닥 버튼 회귀(C-69) |
| LIB-2-P1 | `retry refetches same scope` | `unknown` | 다시 시도 | 같은 인자로 다시 호출 | |
| LIB-2-P1 | `late response for previous book dropped` | deferred | 책 A → 책 B | 화면은 B | AC-RACE |
| LIB-2-P1 | `all limited shows 429 message` | 429 | 렌더 | C3 문구 | |
| LIB-2-P1 | `card renders 4-row layout, phone as plain text, and source label` | `tel: "02-2011-5799"`, `is_closed: true` / `hours_text` | 상세 렌더 · 전화 텍스트 누름 | `"오늘 휴관"`, `"전화 02-2011-5799"` 표시, `openExternalUrl` 0번, `"HH:mm에 확인 · 출처 도서관 정보나루"` 보임 | 전화 `tel:` 호출·출처 누락(A2·A11) |
| LIB-2-P1 | `nearby error shows retry` | #12 503 | 상세 진입 → `"다시 시도"` | V-9 문구, `fetchAvailabilityNearby` 2번 | V-9 오류 삼킴 |
| LIB-2-P1 | `late error and unmount do not update state` | deferred 101 실패, 책 102 전환 또는 unmount | 101 reject 뒤 확인 | 102 화면 유지·오류 문구 없음, `runner.cancel` 호출 | V-10 late error 덮어쓰기 |
| LIB-2-P2 | `city search uses nearest library region` | 주변 결과 있음 | 도시 전체 버튼 | `fetchAvailabilityInCity(isbn, "11010")` | |
| LIB-2-P2 | `empty nearby shows city retry and save` | `items: []` | 렌더 | A12 안내 문구·두 버튼, "없어요" 단정 문구 없음 | LIB-07 |
| LIB-2-P2 | `location denied asks region` | `locate` denied | 상세 | 지역 고르기, 고르면 `#13` | V-5 |
| LIB-2-P2 | `no location stored` | — | 흐름 전체 | `deviceStorage.setItem`에 좌표 없음 | NFR-05 |
| LIB-2-P2 | `city search button stays visible above nearby list` | 주변 결과 2곳 | 상세 렌더 | 목록 위에 `"현재 도시 내 모든 도서관 검색"` 보임 | A4 빈 결과만 노출 |
| LIB-2-P2 | `all no or unknown keeps cards below empty box` | 소장 전부 `no`·`unknown` | 상세 렌더 | A12 빈 결과 안내 상자 + 기존 도서관 카드 모두 보임 | V-3 카드 목록 숨김 |
| LIB-2-P2 | `region picker filters regions and retries location` | `need_region` | `"종로"` 입력 → 행 선택 / `"위치 허용해서 주변 찾기"` | `searchRegions("종로", 20)` 결과만 보임, 선택 시 `#13("11010")`, 권한 허용 시 `locate` 재시도 | A13 검색·복귀 누락 |
| LIB-2-P2 | `city search summarizes unknown limit items without marking absent` | #13 2건(`yes`, `limit` `unknown`) | 도시 전체 조회 | `"총 2곳 중 확인 1곳 · 미확인 1곳"` + `"요청 한도로 확인하지 못했어요"` 보임, `"없음"`/`"불가"` 없음 | A14 `limit` 카드 오표시 |

---

## LIB-3 빌릴 예정 저장·조회

- **담당 역할**: C (서버 파트 포함) · **대상 브랜치**: `main`
- **기준 명세서**: 큰 틀 `specs/book-search/명세서.md` (PR #17 머지), D 직접 확정(`기본값(Claude)` — 별도 주니어 세부 명세 PR 대기 없음)
- **판**: **D+C 확정판(2026-11-17)** — D 기준선에 열린 칸(도서관 고르는 창 모양, 저장 뒤 메모 안내 문구, `/loans` 탭 구역 배치, `"빼기"` 해제·빈 화면, `origin/main` `ebcb70b` 기반 연결, `get_book` 404 `detail="isbn13"` 보강, 단일 브랜치/PR 규칙, `LIB-3-P2` P5 테스트 전수)을 `기본값(Claude)`으로 채워 확정한 판이다.
- **기준선**: `B2` + M1 `LIB-3` D+C 확정판
- **선행 설계**: 05 §3.2 `loan_plans` 행·§7 `loan_plans (user_id, status)`, 06 §2.3 16~18행
- **작성자**: D (시니어)
- **상태**: **계약 확정 — LIB-2 구현에 이어 별도 기획 대기 없이 구현 가능.**
- **발행 본문 SHA**: `11f0bfaa9e6608ca3305324cde62008777813fb3`

> **구현 Claude 필수 지침**: 위와 같음.

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| N1 | 빌릴 예정은 **본인만 보는 메모이고 도서관 예약이 아니다.** 화면에 "예약"·"예약됨"·"확보" 같은 낱말을 쓰지 않는다 | 확정 | `기능_배정.md` C절 |
| N2 | 저장 단위는 **책 + 도서관**, 또는 **책만(도서관 미지정, C-84)**. 같은 사람·책·도서관의 활성(`planned`) 예정은 하나, 같은 사람·책의 미지정 활성 예정도 하나(부분 UNIQUE 각각). 지정·미지정은 공존한다. 같은 요청을 다시 보내면 **있는 것을 200**으로 준다 | 확정(R3, AC-PLAN) · 미지정은 확정(사용자 D, 2026-11-24, LIB-3b U1~U7) | 05 §3.2 |
| N3 | 책 옆 버튼에서 시작해 **도서관을 고르는 작은 창**에서 한 곳을 골라 저장한다. 고를 도서관은 그 책의 소장 조회 결과(LIB-2) 목록, 못 찾은 경우는 지금 찾아본 가까운 도서관 중에서 | 확인(큰 틀 결정 4·12) | |
| N4 | 해제는 행을 지우지 않고 `status = 'released'`. 이미 해제한 것을 다시 해제해도 200. "빌렸어요"로 바뀐 것(`converted`)은 해제할 수 없다(409) | 확정 / 기본값(Claude) | 06 #18 |
| N5 | 내 빌릴 예정 목록은 대출·반납 탭(`/loans`) 안 "빌릴 예정" 구역(결정 13). `#16`은 기본 `planned`만, 최근 저장이 위 | 확인(결정 13) / 정렬 기본값(Claude) | |
| N6 | `converted` 전환은 LOAN-1의 `#20`(`plan_id`)만 한다(`loan-assistant.md`) | 확정 | 05 R3·R4 |
| N7 | **도서관 고르는 창 모양(`SavePlanSheet`)**: 책 상세 `"빌릴 예정에 저장"`(로그인 시) 또는 `LIB-2` 빈 결과 `"나중에 빌릴 책으로 저장"`(로그인 시)에서 연다. 비로그인 시에는 창을 열지 않고 `LIB-1` B12/S-9 안내(`"로그인하면 빌릴 예정을 저장할 수 있어요"` + `"로그인"` → `/login`)를 그대로 유지한다. 로그인 복원 중(`authStatus === "loading"`)에는 누름을 무시한다(창·안내 모두 없음, 2026-11-17 사후 검토 ②-3). 저장 요청 중 창을 닫은 뒤 요청이 실패하면 다음에 열 때 실패 문구를 남기지 않는다(②-2). 창은 하단 시트(`Modal`, **2026-11-18 C-74 개정** — 이전 `colors.paper` 바탕·위 모서리 `radii.card` 18 → `panelLit` 바탕 + 1px `seamHairline`, 그림자 없음, 위 모서리만 `radii.infoCard` 9)이며 제목(`type.title` 22/400 `inkSoft`) `"어느 도서관에서 빌릴 예정인가요?"`, 부제 `"본인만 보는 메모예요. 도서관에 예약되지는 않아요."`, 오른쪽 위 `"닫기"`를 둔다. 후보 목록은 현재 `LIB-2` 조회 목록(없거나 미조회 시 `"먼저 아래에서 지역을 골라 도서관을 찾아 주세요"`)이며, 행마다 도서관명·`area_label`/거리·소장 상태·`"선택"` 보조 버튼(`actionColors().secondary`, 한 줄 고정, 요청 중 비활성화. 2026-11-18 C-74 개정 — 이전 `colors.inkStrong` 바탕·`colors.paper` 글자)을 둔다 | 기본값(Claude) | 큰 틀 결정 4·12, N1·N3, `BookDetailScreen.tsx:58-63` |
| N8 | **저장 뒤 안내 문구**: `"예약"`·`"예약됨"`·`"확보"` 같은 낱말을 쓰지 않는다. `#17` 성공(`201` 또는 `200`) 시 시트를 닫고 저장 버튼 아래에 `"빌릴 예정 메모에 저장했어요. 대출·반납 탭에서 볼 수 있어요."` + `"대출·반납 보기"`(`router.push("/loans")`)를 보인다. 실패(`401` 외 4xx/5xx/네트워크) 시 시트를 닫지 않고 창 안에 `"저장하지 못했어요. 다시 시도해 주세요."`를 보인다 | 기본값(Claude) | N1, N2 |
| N9 | **`"빌릴 예정"` 구역 배치(`(tabs)/loans.tsx` · `LoanPlansSection`)**: `/loans` 탭은 위에서부터 ① **`"내 대출"` 구역**(`LOAN-1` 구현 전에는 `"빌린 책은 곧 여기에 표시돼요"` 안내 자리, `TODO(연결): C LOAN-1-P2`) ② **`"빌릴 예정"` 구역**(`#16` 기본 `planned` 목록) 순서로 둔다. 비로그인 시에는 두 구역 대신 `"로그인하면 빌릴 예정과 내 대출을 볼 수 있어요"` + `"로그인"`(`/login`)만 보이고 `#16`을 호출하지 않는다 | 기본값(Claude) | 큰 틀 결정 13, N5, `loan-assistant.md` C7 |
| N10 | **지우는 방법 · 빈 화면 · 목록 상태(`LoanPlansSection`)**: 각 카드(**2026-11-18 C-74 개정** — 이전 `colors.paper`·`radii.card`, 오른쪽 `"빼기"` 알약 → `cardSurface(theme, { onPanel: true })` 곡률 9)는 작은 표지(44×62) + 책 제목·저자 + 도서관명(`area_label`)이고, 카드 아래 1px `seamHairline` 줄눈 행동 줄에 왼쪽 `"빼기"` · 오른쪽 `"빌렸어요->"`(`loan-assistant.md` M10 ②, 텍스트 행동 500 `inkStrong`)를 둔다. 행동 글자는 한 줄 고정. 0건·오류 상자도 같은 카드 면, `"책 찾아보기"`·`"다시 시도"`·`"더 보기"`는 보조 버튼. `"빼기"`를 누르면 확인창 없이 즉시 `#18`을 호출해(요청 중 해당 버튼 비활성화) 목록에서 제거하며, 실패 시 `"빼지 못했어요. 다시 시도해 주세요."`를 보이고 항목을 유지한다. 0건이면 `"아직 빌릴 예정에 담은 책이 없어요. 책을 찾은 뒤 '빌릴 예정에 저장'을 눌러 보세요."` + `"책 찾아보기"`(`router.push("/search")`), 조회 실패 시 `"빌릴 예정 목록을 불러오지 못했어요."` + `"다시 시도"`, `next_cursor !== null`이면 하단 `"더 보기"`로 이어 받는다. 0건 안내는 `next_cursor`도 없을 때만 보이고, 보이는 예정을 다 뺐는데 다음 쪽이 남아 있으면 다음 쪽을 바로 읽는다(2026-11-17 사후 검토 ②-1) | 기본값(Claude) | N4, N5 |

**세부 명세(LIB-3)에서 정할 것 — D+C 확정판 반영 완료**: 도서관 고르는 창 모양 = N7, 저장 뒤 안내 문구 = N8, `"빌릴 예정"` 구역 배치 = N9, 지우는 방법·빈 화면 = N10.

#### C2. 엔드포인트

| 메서드·경로 | 인증 | 성공 | 날짜 형식 | 목록 페이지·정렬 | 연타·재시도 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/me/loan-plans?status=&cursor=&limit=` (#16) | 필수 | `200` | `created_at` ISO `+09:00` | 기본 `status=planned`, `created_at DESC, id DESC`, 커서(base64url `(created_at,id)`), `limit` 기본 20·1~50 | 읽기만 |
| `POST /api/v1/me/loan-plans` (#17) | 필수 | `201`(새로) / `200`(이미 있음) | 같음 | N/A | 행 1개(부분 UNIQUE + `ON CONFLICT DO NOTHING`) |
| `DELETE /api/v1/me/loan-plans/{plan_id}` (#18) | 필수 | `200` | — | N/A | 두 번째도 `200 released` |

- 서버: `server/app/routers/loan_plans.py`(C). `main.py` `# ── [book-search-C] ──` 블록.
- 앱(`mobile/src/features/book-search/api.ts`): `listLoanPlans(page: { cursor: string | null; limit?: number }, signal?): Promise<LoanPlanPage>` · `saveLoanPlan(isbn13: string, libraryId: number): Promise<LoanPlan>` · `releaseLoanPlan(planId: string): Promise<{ id: string; status: "released" }>`

#### C3. 요청·응답 필드와 화면 문구

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청(#16) | `status` | `"planned" \| "released" \| "converted"` | N | 기본 `planned` |
| 요청(#16) | `cursor`, `limit` | `str`, `int` | N | C2 |
| 요청(#16) | `include_unassigned` | `bool` | N | 기본 `false`(구 앱 호환: 지정 예정만). `true`면 미지정 예정도 포함(LIB-3b U5, C-84) |
| 요청(#17) | `isbn13` | `str` | Y | 13자리 유효 |
| 요청(#17) | `library_id` | `int \| null` | N | 없거나 `null`이면 도서관 미지정 예정(LIB-3b U4, C-84). 이전 판은 필수 |
| 요청(#17) | (그 밖) | — | — | `user_id` 등은 무시 |
| 응답 `LoanPlan` | `id` | `str (UUID)` | Y | |
| `LoanPlan` | `book` | `{ isbn13: str; title: str; author: str \| null; cover_url: str \| null }` | Y | |
| `LoanPlan` | `library` | `{ id: int; name: str; area_label: str \| null } \| null` | Y | `null`은 미지정 예정이고 `#16 include_unassigned=true`·`#17` 미지정 저장 응답에서만 나온다(C-84) |
| `LoanPlan` | `status` | `"planned" \| "released" \| "converted"` | Y | |
| `LoanPlan` | `created_at` | `str (ISO, +09:00)` | Y | |
| 응답(#16) `LoanPlanPage` | `items`, `next_cursor` | `LoanPlan[]`, `str \| null` | Y | |
| 응답(#18) | `id`, `status` | `str`, `"released"` | Y | |
| 화면 문구 | `SavePlanSheet` 머리·부제 | — | — | `"어느 도서관에서 빌릴 예정인가요?"` / `"본인만 보는 메모예요. 도서관에 예약되지는 않아요."` / `"닫기"`(N7) |
| 화면 문구 | 저장 성공·실패 | — | — | `"빌릴 예정 메모에 저장했어요. 대출·반납 탭에서 볼 수 있어요."` + `"대출·반납 보기"` / `"저장하지 못했어요. 다시 시도해 주세요."`(N8) |
| 화면 문구 | `/loans` 구역·비로그인 | — | — | `"내 대출"` / `"빌릴 예정"` / `"로그인하면 빌릴 예정과 내 대출을 볼 수 있어요"` + `"로그인"`(N9) |
| 화면 문구 | 해제·빈 화면·목록 오류 | — | — | `"빼기"` / `"빼지 못했어요. 다시 시도해 주세요."` / `"아직 빌릴 예정에 담은 책이 없어요. 책을 찾은 뒤 '빌릴 예정에 저장'을 눌러 보세요."` + `"책 찾아보기"` / `"빌릴 예정 목록을 불러오지 못했어요."` + `"다시 시도"`(N10) |

#### C4. 플랫폼 분기 표

해당 없음.

#### C5. 테이블

**`loan_plans`** — 역할: 빌릴 예정(본인 메모) · 소유자 컬럼: `user_id` · 담당 마이그레이션: LIB-3-P1에서 만듦(`NNNN_loan_plans.py`, 머지 순서상 `0004_` 이후)

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `uuid` | 아니오 | `gen_random_uuid()` | PK | |
| `user_id` | `uuid` | 아니오 | 없음 | FK → `users.id` | 소유자 |
| `book_id` | `bigint` | 아니오 | 없음 | FK → `books.id` | |
| `library_id` | `bigint` | 예(C-84) | 없음 | FK → `libraries.id` | `NULL` = 도서관 미지정 예정(LIB-3b U1). 이전 판 NOT NULL |
| `status` | `text` | 아니오 | `'planned'` | CHECK `IN ('planned','released','converted')` | |
| `created_at` | `timestamptz` | 아니오 | `now()` | — | |
| `updated_at` | `timestamptz` | 아니오 | `now()` | — | 해제·전환 때 바뀜 |

- 인덱스: `uq_loan_plans_active UNIQUE (user_id, book_id, library_id) WHERE status = 'planned'`(05 핵심 제약), `uq_loan_plans_active_unassigned UNIQUE (user_id, book_id) WHERE status = 'planned' AND library_id IS NULL`(C-84), `ix_loan_plans_user_status (user_id, status, created_at DESC, id DESC)`.
- `libtalk`의 `memo` 컬럼은 요구사항이 없어 넣지 않는다.

| 삭제 동작 | 값 |
| :--- | :--- |
| 행을 지울 때 | 지우지 않는다(`released`). 탈퇴 때 처리는 AUTH-3 계약서 |
| 부모가 지워질 때 | `NO ACTION` |
| 허용하지 않는 값 | 같은 활성 예정 → 부분 UNIQUE(C6 L3-#3), 상태 세 값 밖 → CHECK |
| 행 수준 보안(RLS) | `ENABLE ROW LEVEL SECURITY`, 정책 없음 + `test_loan_plans_rls_enabled` |

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | HTTP / `code` | 화면 동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| L3-#1 | 로그인 안 함 | `401` / `AUTH_REQUIRED` | 로그인 안내(`LIB-1` S-9 / N9) | 행 0 |
| L3-#2 | `isbn13` 형식, `library_id` 없음·형식, `status` 값 밖, 깨진 `cursor`, `limit` 범위 밖 | `422` / `VALIDATION_ERROR` + 필드(`detail`) | | 행 0 |
| L3-#3 | 같은 책·도서관 다시 저장(연타 포함) | `200`, 있는 예정 | 저장된 것처럼(N8) | 행 1개 그대로 |
| L3-#4 | 없는 도서관 / 찾을 수 없는 책 | `404` / `NOT_FOUND`(`detail`=`library_id`·`isbn13`) | `"저장하지 못했어요. 다시 시도해 주세요."`(또는 `"찾을 수 없어요."`) | 행 0 |
| L3-#5 | 책 조회 제공자 실패·상한 | `503` / `PROVIDER_UNAVAILABLE` · `429` / `PROVIDER_LIMIT` | 시트 내 다시 시도 | 행 0 |
| L3-#6 | 남의 예정·없는 예정 해제 | `404` / `NOT_FOUND` | 목록 재조회/실패 안내 | 상대 행 그대로 |
| L3-#7 | `converted` 예정 해제 | `409` / `CONFLICT` | `"이미 바뀐 내용이에요. 새로 고친 뒤 다시 시도해 주세요."` | 행 그대로 |
| L3-#8 | 탈퇴 경합 중 쓰기 | `403` / `ACCOUNT_WITHDRAWN` | | 행 0 |

- 순서(#17): 인증 → 형식 → 트랜잭션 밖 `get_book`(`404`면 `detail="isbn13"`으로 보강해 재발생, `429`·`503` 그대로 전파) → 트랜잭션: `lock_active_user` → 도서관 존재(없으면 `404 detail="library_id"`) → `INSERT … ON CONFLICT DO NOTHING RETURNING` → 없으면 활성 행 SELECT(200).

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | `main` 연결 상태 및 TODO |
| :--- | :--- | :--- |
| D SRV-0-P1 | `lock_active_user` | `origin/main` `ebcb70b` `server/app/auth.py:133-140`에 **머지 완료** — 직접 import |
| D LIB-0-P1·P2 | `libraries`·`books`, `ProviderEngine.get_book` | `origin/main` `ebcb70b` `0002_public_reference.py`·`provider_engine.py:426`에 **머지 완료** — 직접 연결 |
| D APP-0-P2 | `(tabs)/loans.tsx` 스텁 | `origin/main` `ebcb70b`에 **머지 완료** — `LIB-3-P2`에서 교체 |
| C LOAN-1 | `#20 plan_id` → `converted`, 상단 `"내 대출"` 구역 | `loan-assistant.md` LOAN-1 (`LOAN-1-P2` 전까지 상단 안내 자리 `TODO(연결): C LOAN-1-P2`) |
| D AUTH-3 | 탈퇴 정리 | AUTH-3 계약서에 `loan_plans` 행 추가 |

### 구현 계획

#### P2. 파트 분할과 담당 파일

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 항목 |
| :--- | :--- | :--- | :--- |
| `LIB-3-P1` 서버: 빌릴 예정 | `feat/book-search-LIB-3` | `server/migrations/versions/NNNN_loan_plans.py`, `server/app/routers/loan_plans.py`, `server/app/main.py`(`[book-search-C]` 블록), `server/tests/test_loan_plans.py` | N1~N4·N6, C5, L3-#1~#8 |
| `LIB-3-P2` 앱: 담기 창·빌릴 예정 구역 | `feat/book-search-LIB-3` (같은 PR) | `mobile/app/(tabs)/loans.tsx`, `mobile/src/features/book-search/SavePlanSheet.tsx`, `mobile/src/features/book-search/LoanPlansSection.tsx`, `mobile/src/features/book-search/api.ts`, `mobile/src/features/book-search/BookDetailScreen.tsx`(저장 버튼 연결), `mobile/src/features/book-search/EmptyAvailability.tsx`(저장 버튼 연결), `mobile/src/features/book-search/__tests__/plans.test.tsx` | N1·N3·N5·N7~N10 + P5 시험 |

##### 파트 머리말 (LIB-3-P1·P2 공통 칸 — Step 하나 = 브랜치 `feat/book-search-LIB-3` 하나 = PR 하나)

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LIB-3-P1` / `LIB-3-P2` |
| 2. 담당 역할 | C |
| 3. 기준선 버전 | B2 + M1 LIB-3 D+C 확정판 |
| 4. 계약서 커밋 | `11f0bfaa9e6608ca3305324cde62008777813fb3` (LIB-2·LIB-3·LOAN-1~3 발행 본문 커밋) |
| 5. 선행 태스크 | **이 D+C 확정판 발행(별도 주니어 세부 명세 PR 불필요)**, `SRV-0-P1`·`LIB-0-P1·P2`·`APP-0-P2` 머지 완료(`origin/main` `ebcb70b`). 같은 PR 안에서 `LIB-3-P1` 검증·커밋·CI 완료 후 `LIB-3-P2` 진행(`EmptyAvailability.tsx` 연결은 `LIB-2` 머지 기준) |
| 6. 수정 허용 파일 | 위 표의 그 행 |
| 7. 금지된 결정 | `memo` 등 표에 없는 컬럼 금지. `"예약"`·`"예약됨"`·`"확보"` 문구 금지(N1). `converted` 전환 금지(LOAN 몫). 색·곡률 하드코딩 금지(`tokens.ts`만) |
| 8. 완료 조건 | 위 표의 항목 + P5 그 파트 시험 + (앱) 웹·Android |
| 9. 검증 명령 | 서버: 루트 `docker compose up -d --wait db` → `server`에서 `APP_ENV=test python -m uv run alembic upgrade head` → `APP_ENV=test python -m uv run pytest -W error` / 앱: LIB-1과 같음 |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

#### P1·P3·P4

- P1 (`origin/main` `ebcb70b` 확인): `server/app/auth.py:133-140`(`lock_active_user`), `:175-184`(`get_current_user`), `server/app/db.py:16-28`(`run_db`), `server/app/services/provider_engine.py:426-455`(`get_book` — 404 시 `detail=""`이므로 라우터에서 `detail="isbn13"` 보강), `mobile/src/auth/apiFetch.ts:69-85`, `mobile/app/(tabs)/loans.tsx`, `mobile/src/features/book-search/BookDetailScreen.tsx:58-63`, `libtalk` `0002_m1_core.py` `loan_plans`(:284-342, `memo` 뺌). 새 라이브러리 없음.
- P4 골격(#18):

```python
def release_tx(c: Connection, uid: UUID, plan_id: UUID) -> dict:
    lock_active_user(c, uid)
    row = c.execute(text("SELECT id, status FROM loan_plans WHERE id = :id AND user_id = :uid FOR UPDATE"),
                    {"id": plan_id, "uid": uid}).first()
    if row is None:
        raise ApiError(404, "NOT_FOUND", MSG_NOT_FOUND)              # 남의 것·없는 것 같음
    if row.status == "converted":
        raise ApiError(409, "CONFLICT", MSG_CONFLICT)
    if row.status == "planned":
        c.execute(text("UPDATE loan_plans SET status='released', updated_at=now() WHERE id=:id"), {"id": plan_id})
    return {"id": str(plan_id), "status": "released"}
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LIB-3-P1 | `test_save_plan_then_list` | — | #17 → #16 | `201`, 목록 1개, C3 필드 전수 | |
| LIB-3-P1 | `test_save_same_plan_twice_one_row` | — | #17 두 번(동시 포함) | `201` 뒤 `200`, 같은 `id`, 활성 행 1 | AC-PLAN |
| LIB-3-P1 | `test_same_book_other_library_is_separate` | — | 도서관 101·102 | 행 2 | 단위 오류 |
| LIB-3-P1 | `test_release_then_save_again_creates_new` | 해제한 예정 | #17 | `201`, 새 `id` | 부분 UNIQUE 조건 |
| LIB-3-P1 | `test_release_twice_is_200` | — | #18 두 번 | 둘 다 `200 released` | |
| LIB-3-P1 | `test_release_other_users_plan_is_404_unchanged` | B의 예정 | A가 #18 | `404`, B 행 `planned` 그대로 | 소유자 조건 누락 |
| LIB-3-P1 | `test_list_only_mine` | A·B 예정 | A가 #16 | A 것만 | 격리 |
| LIB-3-P1 | `test_release_converted_is_409` | `converted` | #18 | `409 CONFLICT`, 그대로 | |
| LIB-3-P1 | `test_unknown_library_is_404_detail_library_id` | — | `library_id=999999` | `404`, `detail == "library_id"`, 행 0 | `L3-#4` detail 누락 |
| LIB-3-P1 | `test_unknown_book_is_404_detail_isbn13` | `get_book` 404 | #17 | `404`, `detail == "isbn13"`, 행 0 | `get_book` 빈 detail 전파 |
| LIB-3-P1 | `test_invalid_cursor_is_422_detail_cursor` | — | #16 `cursor=bad!` | `422`, `detail == "cursor"` | 커서 오류 500 노출 |
| LIB-3-P1 | `test_body_user_id_ignored` | 본문에 B의 id | A가 #17 | 행 `user_id` = A | |
| LIB-3-P1 | `test_save_while_withdrawing_is_403_no_row` | 탈퇴 경합 | #17 | `403`, 행 0 | `lock_active_user` |
| LIB-3-P1 | `test_list_cursor_no_dup_on_ties` | 같은 `created_at` 5개 | `limit=2` 끝까지 | 5개 한 번씩 | H-ARCH-10 |
| LIB-3-P1 | `test_loan_plans_rls_enabled` | — | 카탈로그 | RLS, 정책 0 | |
| LIB-3-P2 | `save sheet opens only when signed in` | 비로그인 / 로그인 + 주변 2곳 | `"빌릴 예정에 저장"` | 비로그인은 S-9 로그인 안내·시트 0, 로그인은 `SavePlanSheet` 열림 | 비로그인 창 노출(N7) |
| LIB-3-P2 | `save plan double tap sends once and shows memo wording` | 로그인 + `SavePlanSheet` | 도서관 `"선택"` 두 번 빠르게 | `saveLoanPlan` 1번, 시트 닫힘, `"빌릴 예정 메모에 저장했어요. 대출·반납 탭에서 볼 수 있어요."`, `"예약"`·`"확보"` 글자 0 | 연타·예약 문구(N1·N8) |
| LIB-3-P2 | `save failure keeps sheet open for retry` | #17 503 | `"선택"` → `"선택"` | 시트 안 `"저장하지 못했어요. 다시 시도해 주세요."` 유지, 재시도 가능 | 실패 시 시트 닫힘(N8) |
| LIB-3-P2 | `empty availability save button opens sheet` | 소장 `yes` 0곳, 로그인 | `"나중에 빌릴 책으로 저장"` | `SavePlanSheet`에 가까운 도서관 목록 보임 | 빈 결과 저장 미연결(N3·N7) |
| LIB-3-P2 | `loans tab shows loans slot above planned list and guards signed out` | 비로그인 / 로그인 + 예정 2개 | `/loans` 진입 | 비로그인은 로그인 안내(`listLoanPlans` 0번), 로그인은 `"내 대출"` 구역 아래 `"빌릴 예정"` 2건 | 구역 순서·비로그인 호출(N9) |
| LIB-3-P2 | `release button removes item without confirm dialog` | 예정 2개 | `"빼기"` 누름(지연 중 재클릭 포함) | 확인창 없이 `releaseLoanPlan` 1번, 완료 뒤 목록에서 제거 | 확인창 노출·중복 해제(N10) |
| LIB-3-P2 | `empty planned list guides to search` | 예정 0개 | `/loans` 진입 → `"책 찾아보기"` | 안내 문구 + `router.push("/search")` | 빈 화면 안내 누락(N10) |

---

## LIB-3b 도서 상세 개편·도서관 미지정 예정·여러 권 소장 조회·일괄 빌림 (Y-6, D 확정판)

- **판**: D 확정판(2026-11-24, 사용자 D 결정 Y6-1~Y6-8, 코드 레포 C-84). 담당 D(YES24 후속, 주니어 세부 명세 없음).
- **기준**: 코드 레포 `feat/yes24-y6-book-detail` `cd756c3`, 시안 `개발산출물/시안/Y-6_도서상세_YES24_시안.html`, 원문 `개발산출물/명세/Y-6_계약개정안.md`.
- **발행 본문 SHA**: `28434580a8db4a2fa0b0ba426b3df1805a005e2a`(core K23·K24, loan-assistant M6 같은 커밋)
- **엔진**: `core.md` LIB-0 K24 `bulk_availability`. 단일 조회 `#12~#14`·`#15`는 응답·동작을 바꾸지 않는다.
- **선행 설계**: 05 §3.2 `loan_plans`(C-84 개정), 06 #16·#17·#70.

#### 3. 도서관 없이 담기 (`#16`·`#17`, `loan_plans`)

| # | 규칙 |
| :--- | :--- |
| U1 | `loan_plans.library_id`를 **NULL 허용**으로 바꾼다. 기존 행·FK·소유자·RLS는 그대로. 새 마이그레이션 `0027_loan_plans_unassigned`(번호는 구현 시점 head 다음). downgrade는 미지정 행을 `released`로 바꾸지 않고 **미지정 행이 하나라도 있으면(해제·전환 포함) 실패**시킨다(데이터 보존, `NOT NULL`로 되돌릴 수 없어서. 확정 — 사용자 D 2026-11-24 채택, C-85) |
| U2 | 기존 `uq_loan_plans_active (user_id, book_id, library_id) WHERE status='planned'`는 유지(지정 예정 중복 방지). 새 `uq_loan_plans_active_unassigned (user_id, book_id) WHERE status='planned' AND library_id IS NULL` |
| U3 | 같은 책의 지정 예정과 미지정 예정은 **공존**한다(서로 막지 않는다) |
| U4 | `#17` 요청의 `library_id`는 선택. 키가 없거나 `null`이면 미지정 예정. 같은 미지정 요청 재전송은 **같은 ID로 `200`**(기존 N2와 같은 `ON CONFLICT DO NOTHING` + SELECT) |
| U5 | `#16`에 쿼리 `include_unassigned: bool`(기본 `false`). `false`면 기존과 똑같이 지정 예정만 준다(구 앱 호환). `true`일 때만 미지정 행이 섞이고, 그 행의 `LoanPlan.library`는 `null` |
| U6 | 앱 저장 함수: `saveLoanPlan(isbn13: string, libraryId: number \| null)`. 도서 상세 하단 `대출 예정`은 `libraryId = null`. 기존 도서관 고르는 창(N3·N7) 흐름은 그대로 |
| U7 | 미지정 예정 카드의 도서관 자리는 "도서관 미정"(확정, C-85) |


#### 2. `#70 POST /api/v1/me/loan-plans/availability`

##### 2.1 요청

| 필드 | 타입 | 필수 | 규칙 |
| :--- | :--- | :--- | :--- |
| `plan_ids` | `str(UUID)[]` | N | 생략 또는 `null` = 내 활성(`planned`) 예정 전체(미지정 포함). 주면 1~50개, 중복 불가 |
| `lat`, `lng` | `float` | Y | `#12`와 같은 범위 검사 |
| `radius_km` | `int` | N | `#12`와 같은 `check_radius`(기본값 동일) |
| 그 밖 | — | — | 무시(`#17`과 같음) |

- 서버는 예정에서 `book_id`→`isbn13`을 뽑아 **중복 제거**한다. 순서는 예정 `created_at DESC, id DESC`의 첫 등장 순.
- 서로 다른 ISBN이 **20권을 넘으면 `422 VALIDATION_ERROR`, `detail="plan_ids"`**. `plan_ids`를 생략했는데 활성 예정의 ISBN이 20권을 넘어도 같다.
- 남의 예정·없는 예정·`planned`가 아닌 예정이 하나라도 있으면 `404 NOT_FOUND`, `detail="plan_ids"`(소유 은닉, `#18`과 같은 방식).
- 활성 예정이 0건이면 `200` + 빈 결과(`complete = true`).

##### 2.2 처리 순서

1. 인증 → 형식 검사 → DB 읽기(예정·책, `user_id = :uid`) → `libraries_nearby(lat, lng, radius)`. **외부 호출은 트랜잭션 밖**(기존 규칙).
2. 주변 도서관이 0곳이면 `200`, `candidates = []`, `complete = true`.
3. 엔진 `bulk_availability(isbn13s, libraries_with_distance)`:
   - **오늘 관측 먼저**: 모든 (도서관, ISBN) 쌍에 오늘(`observed_on == 서울 오늘`) `bookExist` 관측이 있으면 그 `holding`·`loanable`을 확정값으로 쓴다.
   - **① 소장 1차(`libSrchByBook`)**: ISBN 순서대로, 주변 도서관의 서로 다른 `region_code`(시·도 2자리)마다, 그 지역 쌍 중 오늘 관측이 없는 것이 남아 있으면 `holdings_page(isbn13, region, page, 100)`를 끝 페이지까지 부른다. 기존 `sync_theme_holdings`의 페이지 무결성 검사(총건수·크기·누락·중복)를 그대로 적용한다.
     - 모든 페이지를 받으면 그 지역 도서관 중 목록에 있는 곳은 `holding = "yes"`, `loanable = "unknown"`, 없는 곳은 `holding = "no"`.
     - 중간에 실패하거나 한도에 걸리면 그 ISBN·지역의 미확정 쌍은 전부 `unknown`(`fallback_reason = "provider_error" | "limit"`). 일부 페이지 결과로 `no`를 단정하지 않는다.
     - 응답의 도서관 코드 중 우리 `libraries`에 없는 것은 무시한다.
     - ① 결과는 **요청 안에서만** 쓰고 저장하지 않는다(`기본값(Claude)`: `availability_observations`는 `bookExist` 관측만 저장해 단일 조회 의미를 지킨다).
   - **② 대출 가능(`bookExist`)**: ①·오늘 관측까지 반영한 임시 순위(소장 권수 ↓ → 거리 ↑ → ID ↑)로 도서관을 줄 세우고, 앞에서부터 `holding = "yes"`이면서 `loanable = "unknown"`인 쌍을 남은 예산 안에서 부른다. 성공한 결과는 기존 `_store_observations`로 저장한다(단일 조회와 같은 하루 1회 규칙).
   - **예산**: ①의 페이지 호출과 ②의 호출을 합쳐 **요청당 40건**, 동시 8건(`AVAILABILITY_MAX_CALLS_PER_REQUEST`·`AVAILABILITY_MAX_CONCURRENCY` 재사용). 예산이 떨어진 뒤의 쌍은 `fallback_reason = "limit"`. `ProviderLimitReached`(일 한도)도 `limit`. 제공자 미설정은 `not_configured`.
   - **구현 세부(확정 — 사용자 D 2026-11-24 채택, C-85)**:
     - `region_code`가 시·도 2자리가 아닌 도서관은 ①을 할 수 없어 `holding = "unknown"`, `fallback_reason = "provider_error"`(운영 `_store_libraries`는 항상 채우므로 실제로는 0곳).
     - 예산은 실제 호출 순서대로 쓴다: 동시 8 안에서 앞 ISBN의 첫 페이지부터, 여러 페이지인 지역의 뒤 페이지는 나중.
4. **최종 순위**: `holding_count ≥ 1`인 도서관만 후보. 소장 권수 ↓ → 대출 가능 권수 ↓ → 거리 ↑(없으면 뒤) → ID ↑로 최대 3곳(`BATCH_AVAILABILITY_TOP_LIBRARIES = 3`)을 고르고, 응답에는 거리 ↑(없으면 뒤) → ID ↑ 순으로 담는다.

##### 2.3 응답 `200`

```text
{
  checked_at: str(ISO +09:00),
  radius_km: int,
  complete: bool,                 // 주변 도서관 × ISBN 모든 쌍의 holding이 yes/no로 확정됐으면 true
  unknown_pairs: int,             // holding이 unknown인 쌍 수
  fallback_counts: { limit: int, provider_error: int, not_configured: int },
  books: [ { isbn13: str, plan_ids: str[], status: "held" | "not_held" | "unknown" } ],
  candidates: [                   // 0~3곳, 표시 순서(거리순)
    {
      library: { id, name, address, area_label, distance_m, today, tel, homepage },
      holding_count: int,
      loanable_count: int,        // loanable == "yes"로 확인된 권수만
      held_isbn13s: str[],
      loanable_isbn13s: str[],
      link: { url: str, kind: "homepage" } | null
    }
  ]
}
```

- `books[].status`: 주변 도서관 중 한 곳이라도 `holding = "yes"`이면 `held`, 모든 도서관이 `no`로 확정이면 `not_held`, 그 밖은 `unknown`. **`unknown`을 `not_held`로 보지 않는다**(구매 버튼 조건, §5). 주변 도서관이 0곳이면 `not_held`(모든 쌍이 `no`라는 공허한 참, 확정 C-85).
- `fallback_counts`는 사유가 있고 `holding` 또는 `loanable`이 `unknown`인 쌍 수다(①로 소장은 확정됐지만 ②를 예산·오류로 못 본 쌍도 센다). `complete`·`unknown_pairs`는 `holding`만 본다(확정 C-85).
- `library` 칸은 `#12`의 `library`(`library_summary`) + `homepage`(`fix_homepage` 적용값). 여러 ISBN을 대표하므로 `live_check`(ISBN 검색 주소) 대신 `link`에 도서관 홈페이지를 준다. 홈페이지가 없으면 `null`.

##### 2.4 오류

| 경우 | 응답 | 앱 문구 |
| :--- | :--- | :--- |
| 비로그인 | `401` | 기존 로그인 안내 |
| 형식(`plan_ids` UUID·중복·개수, `lat`·`lng`·`radius_km`) | `422 VALIDATION_ERROR`, `detail` 필드명 | "조회하지 못했어요. 다시 시도해 주세요." |
| ISBN 20권 초과 | `422 VALIDATION_ERROR`, `detail="plan_ids"` | "한 번에 20권까지 조회할 수 있어요. 책을 골라 주세요." |
| 남의·없는·활성 아닌 예정 | `404 NOT_FOUND`, `detail="plan_ids"` | "이미 바뀐 내용이에요. 목록을 새로 고쳤어요." + `#16` 재조회 |
| 제공자 오류·한도·미설정 | **`200`** + `unknown`·`complete=false` | "일부 도서관만 확인했어요." + "다시 조회" |
| DB 오류 | 기존 공통 envelope(5xx) | "조회하지 못했어요. 다시 시도해 주세요." |


#### 4. 일괄 빌림 (`#20` 재사용)

| # | 규칙 |
| :--- | :--- |
| B1 | 새 API를 만들지 않는다. 선택한 예정마다 `#20 POST /api/v1/me/loans`를 `plan_id`와 함께 **순차로** 부른다(`기본값(Claude)`: 같은 사용자 잠금 경쟁을 피한다) |
| B2 | 확인 창에서 예정마다 도서관을 보인다. 지정 예정은 그 도서관이 기본값, 미지정 예정은 사용자가 "빌린 도서관" 또는 "기록 안 함"을 고른다. **조회 창(#70)에서 고른 도서관은 후보로만 미리 채우고 자동 확정하지 않는다** |
| B3 | 미지정 예정에서 `library_id`를 안 보내면 대출의 `library_id`는 `null`(M6 "예정의 도서관을 쓴다"의 결과가 `null`) |
| B4 | 모든 호출이 끝나면 `#16`을 다시 불러, **서버에서 `converted`가 확인된 예정만** 목록에서 뺀다. 실패한 예정은 선택을 유지하고 "n권은 옮기지 못했어요. 다시 시도해 주세요."를 보인다 |
| B5 | 같은 책이 이미 대출 중이면 `#20`은 기존 대출을 `200`으로 주고 예정을 바꾸지 않는다(기존 M5). 이 경우 예정은 목록에 남고 "n권은 이미 빌린 책이에요. 빌릴 예정에 남겨 두었어요."를 보인다. 성공 문구는 "n권을 내 대출로 옮겼어요."(시안). 판정: `#20` 응답 `plan_id`가 그 예정이면 옮김, 아니면 이미 빌림(확정 C-85) |
| B7 | 확인 창의 미지정 예정 후보 칩은 마지막 일괄 검색 후보 중 **그 ISBN을 소장한 곳** + `기록 안 함`. 일괄 검색 없이 열면 `기록 안 함`만. 미리 채움은 일괄 검색에서 고른 도서관이 그 책을 소장한 후보일 때만(확정 C-85) |
| B8 | B4 재조회는 `#16 include_unassigned=true&limit=50` 첫 쪽. 다음 쪽이 있으면 "목록에 없음"만으로 옮긴 것으로 보지 않고 `#20` 응답이 옮김이었던 것만 뺀다(확정 C-85) |
| B9 | 일괄 빌림 뒤와 `#70` `404` 뒤에는 일괄 검색 패널을 닫는다(낡은 결과로 다시 묻지 않게, 확정 C-85) |
| B6 | 응답 유실·네트워크 오류 뒤 재시도는 같은 `plan_id`로 다시 보낸다. 이미 `converted`면 기존 `409`/`200` 규칙을 따르고, 앱은 `#16` 재조회로 상태를 맞춘다 |


#### 5. 화면 규칙 (시안 확정 내용의 계약 표기)

| # | 규칙 |
| :--- | :--- |
| V1 | 도서 상세 순서: 큰 표지 → 제목·저자 → 책 소개(더 보기) → 도서 정보(출판사·출판 연도·ISBN) → **본문 맨 아래 `빌렸어요` 사각 버튼(`loan-assistant.md` M10 ①) → YES24 링크(V2)**. `Book.source === "yes24"`면 책 정보에 `출처: YES24` 한 번. **모양(Y-6 시안, C-86)**: 표지 띠(바탕 `panelFrosted`·아래 1px `seamHairline`, 표지 폭 133), 제목·저자 **왼쪽 정렬**(제목 24/400), 구역(책 소개·도서 정보·본문 끝)마다 위 1px 줄눈 + 위아래 16 여백, 구역 제목 16/400, 도서 정보는 **테두리 칸**(출판사·출판 연도 2칸 + ISBN 1칸, 이름 12 `textSub` / 값 14). 없는 값의 칸은 빼고 ISBN 칸은 늘 둔다 |
| V2 | **본문 맨 아래, `빌렸어요` 다음**(2026-11-24 C-86 사용자 결정 — 이전: 책 소개 끝) `YES24에서 도서 상세 보기 ↗`(`#15`, `kind="product"` 상품 상세) / `YES24에서 도서 검색 ↗`(`kind="search"` ISBN 검색). `#15` 실패면 링크를 숨긴다 |
| V3 | 하단 버튼 `대출 예정 | 도서관 확인`. 대출 예정 = 미지정 저장(U6). 도서관 확인 = 현재 책 단일 조회 창(`#12`, 기존) |
| V4 | 우측 상단 리스트 아이콘(숫자 없음) → 대출·반납 탭의 빌릴 예정. 권수는 빌릴 예정 제목 옆 |
| V5 | 조회 카드 본문 탭 = 한 곳 선택·해제(테두리·왼쪽 표시선·`선택됨`). 오른쪽 필 버튼은 링크만 열고 선택과 독립 |
| V6 | 필 버튼 `실시간 ↗` ↔ 열기 성공 후 초록 점 `확인 완료`, **두 상태 같은 크기, 터치 높이 최소 44px**. 다시 누르면 같은 링크, 실패 시 재시도 가능. 링크 열기 상태와 대출 상태는 별개. 단일 조회에서 `live_check = null`이면 버튼 없음, 일괄 조회에서 `link = null`이면 버튼 없음 |
| V7 | `YES24에서 구매하기 ↗`는 **단일 조회 결과가 모두 `holding = "no"`로 확정된 때만**(`unknown` 섞이면 숨김). `useAvailability.ts`의 `empty`만으로 판단하지 않는다 |
| V8 | 빌릴 예정 구역: 선택 없으면 전체, 선택 있으면 선택 예정만 `#70`. 카드에 `소장 n권 · 대출 가능 m권`. `complete = false`면 "일부 도서관만 확인했어요." + "다시 조회". 후보 0곳이면 `complete`에 따라 "가까운 도서관에서 찾지 못했어요" / "일부만 확인해서 찾지 못했어요" |
| V9 | 선택·조회 범위(ISBN 집합, 위치, 반경)가 바뀌면 이전 요청은 취소하고 늦게 온 응답은 버린다(단일·일괄 모두) |
| V10 | SNS 게시물 도서 카드는 이번 범위가 아니다(`LOCAL-2` 별도 제안) |
| V11 | 단일 조회 창의 카드 선택(V5)은 **표시만** 한다. 하단 `대출 예정`은 U6대로 항상 미지정 저장. 도서관을 골라 담는 창(N3·N7)은 조회 결과가 비었을 때의 "나중에 빌릴 책으로 저장"에서만 연다(확정 C-85) |
| V12 | 단일 조회 창은 화면 안 겹침 패널(RN `Modal` 아님 — 담기 창 `Modal`과 겹치지 않게). 닫으면 조회를 취소하고, 다시 열면 새로 묻는다. 카드 선택 레이어는 카드 맨 뒤에 깔아 안쪽 버튼(주소·전화·다시 시도·필)을 감싸지 않는다(웹 `<button>` 중첩 방지, 2026-11-24 웹 확인)(확정 C-85) |
| V13 | V7의 결과 0곳(빈 목록)은 "모두 `no` 확정"으로 보지 않고 구매 버튼을 숨긴다(확정 C-85) |
| V14 | 일괄 검색 위치를 못 잡으면 "위치를 확인하지 못했어요. 위치 권한을 켠 뒤 다시 조회해 주세요."(지역 고르기 없음 — `#70`은 `lat`·`lng` 필수). 반경은 `NEARBY_DEFAULT_RADIUS_KM`(확정 C-85) |
| V15 | `422 detail="plan_ids"`는 모두 "한 번에 20권까지 조회할 수 있어요. 책을 골라 주세요."로 보인다(앱은 형식·중복·50개 초과 요청을 만들지 않는다). 서로 다른 ISBN 20권 초과 선택은 묻기 전에 앱에서 막는다(확정 C-85) |
| V16 | 일괄 버튼 줄(`빌렸어요(선택한 n권) | 일괄 검색`)은 시안의 하단 고정 대신 빌릴 예정 제목 아래에 두고, 일괄 검색 결과도 구역 안에 펼친다(탭 화면 `ScrollView` 구조 유지, 확정 C-85. 2026-11-24 실기기 화면을 본 뒤 사용자가 "지금 방식이 더 좋다"며 유지 확인, C-86) |
| V17 | **조회 창·카드 모양(Y-6 시안, C-86)**: 창 머리 `가까운 도서관`(16/400) + 오른쪽 **X 아이콘 버튼**(44×44, 접근성 이름 `도서관 창 닫기`). 그 아래 한 줄: 왼쪽 안내 `현재 책의 대출 상태`(12 `textSub`) + 오른쪽 **밑줄 글자 버튼** `현재 도시 내 모든 도서관 검색`(도시 전체 모드면 앞에 `내 주변 다시 보기`, 12, 높이 44). 카드 간격 6. 카드: 바탕 `panelFrosted`·1px 줄눈·곡률 `radii.infoCard`, 받침 없음. 왼쪽 글자 묶음(최소 높이 54) = 1줄 `이름 · 거리`(13) + 오른쪽 작은 `오늘 운영`(11) / 2줄 상태 점(6)·글(12) + `다시 시도` / 3줄 `주소·전화 ⌄`(11, LIB-2 A2 유지 — 시안에는 없음). 오른쪽 V6 필(96×44, 글자 12). 선택 = 크림 바탕 + `inkStrong` 테두리 + 왼쪽 3px 선. `YES24에서 구매하기 ↗`는 창 맨 아래 가로 전체·위 1px 줄눈 |
| V18 | **일괄 검색 결과 카드·머리(2026-11-25 C-87)**: 일괄 검색 구역 머리의 닫기는 V17과 같은 **X 아이콘 버튼**(44×44, 접근성 이름 `일괄 검색 닫기`). 후보 카드는 V17 단일 조회 카드와 **같은 모양·값**(바탕 `panelFrosted`·1px `seamHairline`·곡률 `radii.infoCard`, 선택 = 크림 바탕 + `inkStrong` 테두리 + 왼쪽 3px 선): 첫 줄 `이름 · 거리`(13) + 선택 시 `선택됨`, 둘째 줄 상태 점(대출 가능 권수 > 0이면 `loanAvailable`, 아니면 `loanOut`) + `소장 n권 · 대출 가능 m권`(12), 오른쪽 세로 가운데 V6 필(96×44). 선택 레이어는 카드 맨 뒤에 깔아 필을 감싸지 않는다 — 필을 눌러도 선택은 그대로, `확인 완료` 뒤 다시 누르면 같은 링크를 다시 연다(단일·일괄 두 진입점 같음) |


#### 6. 정책 수치 (`server/app/policy.py`, 05 §11)

| 이름 | 값 | 상태 |
| :--- | :--- | :--- |
| `BATCH_AVAILABILITY_MAX_ISBNS` | 20 | 확정(Y6-3) |
| `BATCH_AVAILABILITY_MAX_PLAN_IDS` | 50 | 기본값(Claude) — `#16` `limit` 상한과 같음 |
| `BATCH_AVAILABILITY_TOP_LIBRARIES` | 3 | 확정(시안) |
| 요청당 호출·동시 | 기존 40·8 재사용 | 확정(Y6-4) |
| `libSrchByBook` 페이지 크기 | 기존 `SHELF_HOLDINGS_PAGE_SIZE` 100 재사용 | 기본값(Claude) |

#### 7. 미확인(임시) 항목

| 항목 | 임시 처리 | 확인 방법 |
| :--- | :--- | :--- |
| `libSrchByBook` 소장 데이터 갱신 주기(전날 기준인지) | `bookExist`와 같은 "전날 기준"으로 보고 오늘 `bookExist` 관측이 있으면 그것을 우선 | 구현 전 정보나루 API 문서 확인, 같은 ISBN·도서관으로 두 API 결과 대조 1회 — **대조 완료(2026-11-24 mac, 실제 키)**: ISBN 7권 × 광주 북구 7곳 = 49쌍에서 `libSrchByBook`(region 24) 소장 여부와 `bookExist hasBook`이 **모두 일치**(없음 10쌍 포함). 두 권은 소장한 곳 전부 `loanAvailable=N`. 같은 날 같은 결과라 **갱신 주기(전날 기준인지)는 여전히 미확인** — 임시 처리 유지 |
| 주변 반경이 두 시·도에 걸칠 때 호출 수 | 지역마다 따로 부른다(ISBN 20권 × 2지역 = 40건으로 ② 예산 0 가능) | 테스트로 예산 소진 시 `complete=false` 동작만 보장 |
| 도서관 홈페이지가 대표 링크로 충분한지 | 홈페이지, 없으면 버튼 숨김 | 시연 뒤 사용자 확인 |

#### 8. 확인 기록 (2026-11-24, 코드 레포 `main` `3853871` · PR #304 머지 및 운영 반영 완료)

- **운영 반영(2026-11-24 mac)**: 운영 DB `0017` → `0027_loan_plans_unassigned (head)`, `YES24_API_KEY` Secret Manager 등록·Cloud Run 연결, `localone-api` 활성 리비전 **`localone-api-00009-5t2`**(`POST /api/v1/me/loan-plans/availability` 401 확인), `sync-yes24-curated` 첫 적재 20권(`YES24 스테디셀러 · 국내도서`, `stale=false`), `localone-web` 활성 리비전 **`localone-web-00003-t5k`**(HTTP 200 · 두 웹 URL CORS 허용 확인). iOS 서명 없는 Release IPA(`.env.production`, `main` `3853871`) 생성 완료(`mobile/ios/localone-unsigned.ipa`, `main.jsbundle` 운영 API URL 포함·사설 IP 없음 확인).

| 플랫폼 | 결과 | 범위 |
| :--- | :--- | :--- |
| 웹(Chromium 390×844, Expo 웹) | 로컬 확인 / **운영 미확인** | 로컬: 격리 DB(광주 북구 도서관 7곳 실제 동기화) + 실제 정보나루 호출 + 시험 서명 키 로그인. 상세 → 도서관 확인(카드 선택·필 96×44·새 창) → 대출 예정(미지정 201) 2권 → 리스트 아이콘 → 빌릴 예정 `2권`·`도서관 미정` → 일괄 검색(후보 3곳) → 일괄 빌림(1권 지정·1권 `기록 안 함`, `converted`) → 목록 갱신. 콘솔 오류 0건. **운영(`localone-web-00003-t5k`) 실로그인 최종 확인 대기** |
| Android(에뮬레이터 `UXN_Native_API_35` 1080×2092) | **부분 확인 (운영 미확인)** | 로컬 개발 빌드 기준: 사용자 직접 Google 로그인, 상세(`V1`·`V2`·`M10 ①`)·조회 창(`V17`, 지역 고르기 광주 북구 7곳 카드) 시안 대조 확인. **운영 API(`localone-api-00009-5t2`) 기준 상세 → 도서관 확인 → 대출 예정 → 일괄 검색(패널 카드 시안 대조 포함) → 일괄 빌림 전체 동선 미확인** |
| iOS(서명 없는 Release IPA → LiveContainer) | **빌드 완료 / 실기기 미확인** | `mobile/ios/localone-unsigned.ipa`(12M, `.env.production`) 생성 완료. **LiveContainer 설치 후 Google 로그인(`localone://` 복귀) 및 Y-6 전체 동선·시안 대조 미확인** |

- **다음 실기기 확인 체크리스트 (Android 에뮬레이터/기기 · iOS LiveContainer · 운영 웹)**:
  1. 로그인 및 YES24 큐레이션 노출 확인 (`#9` `YES24 스테디셀러 · 국내도서`, `출처: YES24`, `localone://` OAuth 복귀 — 특히 iOS LiveContainer)
  2. 도서 상세 (`V1`·`V2`·본문 맨 아래 `빌렸어요` 사각 버튼 → `YES24에서 도서 상세/검색 ↗`) — 시안 캡처와 나란히 대조
  3. `도서관 확인` 단일 조회 창 (`V17` 머리 X·`현재 책의 대출 상태`·밑줄 범위 링크·카드 선택/독립 필 `실시간 ↗` ↔ 초록 점 `확인 완료`·`YES24에서 구매하기 ↗` 조건) — 시안 대조
  4. `대출 예정` 미지정 저장 → 우측 상단 리스트 아이콘 → `대출·반납` 탭(`n권`·`도서관 미정` 카드)
  5. `일괄 검색` (`#70`, 위치 권한 허용 주변 조회 + **일괄 검색 패널 카드 시안 대조**, `소장 n권 · 대출 가능 m권`, `complete=false` 재조회)
  6. `일괄 빌림` (`#20` 확인 창 — 지정/미지정 후보 칩·미리 채움·`기록 안 함` → `converted` 목록 갱신)
  7. 확인 종료 후 운영 DB에 생성된 시험 대출·예정 기록 정리 (사용자 확인 후 진행)

## P8 조회 창에서 빌릴 예정 저장 계약 (2026-11-25)

LIB-3b U6·V3·V5·V11의 창 열린 상태를 개정하는 설계다. 창이 닫혔을 때는 기존 두 버튼과 U6의 미지정 저장을 사용한다.

| 조건 | 동작 및 검증 |
| --- | --- |
| 상세에서 열기 또는 게시물 링크로 바로 열기 | 창 아래에 기존 actionBtn 높이 48, 곡률 control, 글자 15의 필 하나를 전체 폭으로 둔다. 문구는 항상 ‘빌릴 예정에 추가’ 한 줄. 창을 닫으면 기존 두 버튼이 보인다. |
| 선택·해제 | 최초 선택 없음. 현재 목록의 카드 한 곳을 누르면 선택, 같은 카드를 다시 누르면 해제. 선택 표시는 카드 안에만 둔다. ISBN·계정·조회 범위·결과 교체·창 닫기에 이전 선택을 비운다. |
| 저장 | 탭 순간의 ISBN·현재 목록의 선택 ID(없으면 null)를 기존 `saveLoanPlan(isbn13, libraryId)`로 보낸다. 세션 복원 중 전송 0회, 비로그인·401은 로그인 안내. 진행 중 재탭 전송 0회. 201·동일 계획 200에서만 성공 안내(2초), 창은 계속 열린다. 실패는 재시도 가능. 이전 계정·ISBN의 늦은 응답은 새 화면에 안내하지 않는다. |
| 이미 담은 경우 | 같은 책·같은 도서관(또는 미정)은 기존 멱등 저장, 다른 도서관을 선택하면 기존 LIB-3 계획 단위로 저장. 기존 계획 덮어쓰기·삭제 API를 추가하지 않는다. 빈 목록·조회 오류에서도 미정 저장 가능. |
| 위치 기준 | 수동 시작점을 선택한 사용자의 주변 조회는 core P8 대략 위치 계약을 따른다. 기존 도시 전체 조회와 별개다. |

**회귀 조건** — 일반·바로 열기 모두 같은 CTA, 카드 선택 전후 문구·높이 동일, 선택 ID/해제 후 null 전송, 닫고 재개 시 null, 인증·중복 탭·저장 실패, 늦은 응답, 새 계정의 선택 격리. 닫힌 상세 U6와 기존 빈 결과 N3·N7도 검증한다. 서버는 기존 JWT 소유권, 유효한 도서관 검사, planned 고유 키와 200/201 규약을 재사용한다.
