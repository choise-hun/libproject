# 반납 비서 (`loan-assistant`) 기술 계약서

> 이 파일은 C의 반납 비서 계약서다(도서 탐색 다음). Step마다 절을 둔다: **LOAN-1**(빌렸어요·D-day) → **LOAN-2**(기한 수정·반납) → **LOAN-3**(기기 예약 알림·알림 진입).
> 상태: **M1 전 Step(`LOAN-1` · `LOAN-2` · `LOAN-3`) D+C 확정판(2026-11-17).** 주니어 기획 대기 없이 바로 구현할 수 있도록 D가 `기본값(Claude)` 및 사용자 D 결정(단일 브랜치/PR, `LOAN-1` D-day 색 기존 `tokens.ts` 토큰 임시 매핑)으로 열린 칸을 채워 확정판으로 보완했다.
> 공통 함수·화면 경로는 [`core.md`](core.md), 빌릴 예정(`loan_plans`)은 [`book-search.md`](book-search.md) LIB-3이 원본이다.
> **2026-11-18 페이지 디자인 1차(코드 레포 C-74, 병렬 작업 L3a·L3b, 코드 레포 `DESIGN.md` 결정 기록 "대출·반납 D-day 표시와 카드 구성"·"책 상세 위쪽 머리 구성"·"페이지 적용 레시피"):** LOAN-1 M8·M9·M10·C3 문구 3줄·P2 시험 1줄, LOAN-2 E6·E7·E8·C3 문구 3줄·P2 시험 3줄, LOAN-3 T9·T11·문구 줄의 **화면 칸**만 바꿨다. 색 채움 D-day 알약 → 계기판 숫자 + 6px 상태 점, 카드는 무광 면 곡률 9, 날짜 한 줄은 계기판 목소리, 카드 버튼 글자 `"기한 수정"` → `"수정"`·`"반납했어요"` → `"반납->"`·예정 카드 `"빌렸어요"` → `"빌렸어요->"`(확인 창 안 `"반납했어요"`는 그대로), 웹 안내 `"알림은 휴대폰 앱에서만 와요"` → `"알림은 앱에서만 와요"`, 시트·확인 창·배너 무광 면 곡률 9, 세그먼트 탭은 채움 없이 밝은 판, 버튼·섹션 머리·날짜 줄은 한 줄 고정. **API·필드·테이블·에러 코드·정렬은 바뀌지 않는다.** 반영 코드는 L4(코드 레포 `개발산출물/병렬작업_페이지디자인/진행_L4_대출.md`(책 상세 M10 ①은 `진행_L4_책상세.md`)). 이전 줄은 git 이력(이 파일의 이 커밋 직전)에 있다.

## Pre-flight 5대 관문 (코드 레포 `origin/main` `ebcb70b` · `libtalk` `6944ce1`)

| 관문 | 확인한 것 | 이 계약서의 처리 |
| :--- | :--- | :--- |
| ① 격리·권한·호환 | 05 §3.2 `loans`(소유자 `user_id`, CHECK 2개, `plan_id` UNIQUE, 대출 중 같은 책 부분 UNIQUE), `library_return_stats`(**`user_id`·`loan_id` 없음**). 06 #19~#22 필수 인증, `server/app/auth.py:132-140,170-178`, `server/app/main.py:89-92` | 모든 SQL에 `user_id = :uid`, 남의 것·없는 것 `404`. 집계 표에 사용자 연결 컬럼을 두지 않는다. RLS. 422 `detail`은 쉼표 구분 필드명 |
| ② 동시성·트랜잭션 | `run_db` `server/app/db.py:16-28`, `get_book` `server/app/services/provider_engine.py:426-454`, `createLatestRunner` `mobile/src/lib/latest.ts:6-25` | `get_book`은 트랜잭션 밖(404 시 `detail="isbn13"` 보강). 부분 UNIQUE + `ON CONFLICT DO NOTHING`. 대상 행 `SELECT … FOR UPDATE`. 첫 SQL `lock_active_user`. 앱 목록은 러너 |
| ③ 전제 실재성 | `origin/main` `ebcb70b` 확인: `server/app/common.py:11-37` (`today_kst`), `server/app/policy.py:1-39`, `mobile/src/auth/apiFetch.ts:72-116`, `mobile/src/theme/tokens.ts:39-94`, `mobile/app/(tabs)/loans.tsx:1-34`, `BookDetailScreen.tsx:10-183`. `loan_plans`는 `LIB-3`에서 생성, `registerSignOutCleanup`은 미구현(`AUTH-2`) | 대출일은 서버 `today_kst()`만. D-day 색은 `tokens.ts` 기존 토큰 임시 매핑(최종 색 보정은 최종본). 로그아웃 알림 정리는 `TODO(연결): D(AUTH-2)` |
| ④ 담당 파일 충돌 | `BookDetailScreen.tsx`·`LoanPlansSection.tsx`·`(tabs)/loans.tsx`는 모두 C 소유(`LIB-1`~`LIB-3`). 같은 화면에 "내 대출" 구역과 "빌릴 예정" 구역 | 두 구역·두 진입점(`BookDetailScreen.tsx`·`LoanPlansSection.tsx`) 모두 C. 서버 라우터는 `# ── [loan-assistant-C] ──` 블록. Step마다 단일 브랜치/PR |
| ⑤ 승인 게이트 | 06 경로 그대로. 알림 시각 Q-19, 중복 대출 기준 Q-21, 반납 집계 Q-49 `미확인(임시)`. `LOAN-1` D-day 색 `tokens.ts` 기존 토큰 임시 매핑(사용자 D, 2026-11-17) | 새 앱 라이브러리 `expo-notifications` 1개(LOAN-3 P3), `LOAN-1`·`LOAN-2` 새 라이브러리·표 밖 컬럼 없음 |

---

## LOAN-1 빌렸어요·D-day 타이머

- **담당 역할**: C (서버 파트 포함) · **대상 브랜치**: `main`
- **기준 명세서**: 큰 틀 없음 · D 직접 확정(`기본값(Claude)` — 별도 주니어 세부 명세 PR 대기 없음)
- **판**: **D+C 확정판(2026-11-17)** — D 기준선에 열린 칸(내 대출 화면 배치, D-day 4단계 표시와 `tokens.ts` 기존 토큰 임시 색 매핑, `"빌렸어요"` 책 상세·빌릴 예정 양쪽 진입 및 확인 화면, `origin/main` `ebcb70b` 연결·`get_book` 404 `detail="isbn13"` 보강, `policy.py`·`BookDetailScreen.tsx`·`LoanPlansSection.tsx` 파일 경계, 단일 브랜치/PR 규칙, `LOAN-1-P2` P5 테스트 전수)을 `기본값(Claude)` 및 사용자 D 결정으로 채워 확정한 판이다.
- **기준선**: `B2` + M1 `LOAN-1` D+C 확정판
- **선행 설계**: 05 §3.2 `loans` 행·§5 R4·§6(연체·D-day 저장 안 함), 06 §2.3 19·20행
- **작성자**: D (시니어)
- **상태**: **계약 확정 — `LIB-3` 머지 후 별도 기획 대기 없이 구현 가능.**
- **발행 본문 SHA**: `11f0bfaa9e6608ca3305324cde62008777813fb3`

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| M1 | 대출은 **사용자가 "빌렸어요"를 눌러야** 시작한다. 공공 데이터로 추정·자동 등록하지 않는다 | 확정(C-11) | PROJECT §3-3 |
| M2 | 대출일 `loaned_on` = 서버 `today_kst()`. **요청 본문의 날짜를 받지 않는다** | 확정(R4) | 05 §5 |
| M3 | 반납 예정일 기본 = 대출일 + 14일, `due_on_assumed = true`(화면에 "추정"으로 보인다). 도서관별 공식 기간이라고 쓰지 않는다 | 확정 | `기능_배정.md` C절 |
| M4 | 상태는 `on_loan`/`returned` 둘. 연체·D-day는 저장하지 않고 **응답 때 서버가 계산**한다: `d_day = due_on − 서울 오늘`(일), `is_overdue = d_day < 0` | 확정(R5) | 05 §6 |
| M5 | 연타·재시도: 같은 사람·같은 책의 `on_loan`은 하나(부분 UNIQUE). 두 번째 요청은 **있는 대출을 200**으로 준다 | 확정(연타) · 같은 책 두 권 동시 대출 금지는 미확인(임시) Q-21 | 05 §3.2 |
| M6 | 빌릴 예정에서 왔으면 `plan_id`를 보내고, 같은 트랜잭션에서 그 예정을 `converted`로 바꾼다. 예정의 책과 요청 책이 다르면 422. 도서관을 안 보내면 예정의 도서관을 쓴다(미지정 예정이면 대출 `library_id = null`, C-84). **일괄 빌림**은 새 API 없이 선택한 예정마다 이 `#20`을 순차로 부르고, 끝나면 `#16`을 다시 읽어 `converted`가 확인된 예정만 목록에서 뺀다. M10 ②의 `libraryId`는 미지정 예정이면 사용자가 확인 창에서 고른 도서관 또는 `null`(`book-search.md` LIB-3b §4 B1~B6) | 확정 · 일괄 빌림은 확정(사용자 D, 2026-11-24) | 06 #20, `book-search.md` N6 |
| M7 | 앱은 `#19` 목록으로 기기 알림을 다시 맞춘다(LOAN-3) | 확정 | 06 #19 |
| M8 | **내 대출 화면 배치(`LoansSection`, `/loans`)**: 도서관별로 묶지 않고 **반납 임박 순 단일 목록**(`#19` `status=on_loan` 서버 정렬 `due_on ASC, id ASC` 그대로)으로 표시한다. `LIB-3` N9의 `/loans` 상단 `"내 대출"` 자리를 채우며(아래 `"빌릴 예정"` 구역 유지, 비로그인 시 로그인 안내 유지 및 `#19` 미호출), 각 카드는 **(2026-11-18 C-74 개정, D 결정 "대출·반납 D-day 표시와 카드 구성" A 압축·1줄 고정 — 이전: `colors.paper`·`radii.card` 18 카드에 `"대출 YYYY-MM-DD · 예정 YYYY-MM-DD (추정)"` 한 줄 + 오른쪽 D-day 알약)** `cardSurface(theme, { onPanel: true })`(`panelLit` + 1px `seamHairline` + 아래 2px `reliefBottomMid`, 곡률 9)이고, 왼쪽에 작은 표지(`44×62`, 없으면 `surface3`+`inkSoft` 글자 표지) + 제목·저자 + 도서관명(`library.name`, `null`이면 숨김) + 날짜 한 줄(`type.gauge`, `YYYY.MM.DD — MM.DD`: 앞 대출일·뒤 반납 예정일, 해가 다르면 뒤도 `YYYY.MM.DD`, `due_on_assumed === true`면 뒤에 `" · 추정"`), 오른쪽 세로 줄눈 칸에 M9 D-day 표시 + 그 바로 밑 `"수정"`(E6), 카드 아래 1px 줄눈 행동 줄 오른쪽에 `"반납->"`(E8)를 둔다. 구역 머리는 `type.title` `"내 대출"` + 계기판 `ACTIVE LOANS · NN`(대출 수 두 자리). 버튼·구역 머리·날짜 줄은 좁은 화면에서도 두 줄로 줄바꿈하지 않는다(`numberOfLines={1}`, `flexShrink: 0`). 빈 목록·오류 상자도 같은 카드 면, `"다시 시도"`·`"더 보기"`는 보조 버튼. 빈 목록(`items.length === 0`)은 `"지금 빌린 책이 없어요. 책 상세나 빌릴 예정에서 '빌렸어요'를 눌러 보세요."`, 오류는 `"내 대출을 불러오지 못했어요."` + `"다시 시도"`, `next_cursor !== null`이면 `"더 보기"`를 보인다 | 기본값(Claude) | `#19` 정렬(C2), 도서관 없는 대출 허용(C3·C5), `book-search.md` N9 |
| M9 | **남은 날짜(D-day) 표시 단계와 색(`dday.ts`)**: 앱은 기기 날짜로 계산하지 않고 서버가 준 `d_day`·`is_overdue`를 `ddayFormat(dDay, isOverdue)`·`ddayColors(tone, theme.colors)`로 표시한다(기존 `tokens.ts` 토큰 임시 매핑, 최종 색 보정은 최종본에서 수행). **(2026-11-18 C-74 개정 — 이전: 단계마다 배경을 채운 알약 ① `loanOut` ② `inkStrong` ③ `fill1` ④ `surface2`, 글자 `연체 N일`·`오늘 반납`·`D-N`)** 배경 채움 알약을 쓰지 않는다. 카드 오른쪽 칸에 **계기판 숫자**(`type.gauge` 계열, 크게) + 그 아래 **6px 상태 점 + 한글 상태**(13/500 `text`) 두 줄. 4단계: ① **연체**(`isOverdue === true` 또는 `dDay < 0`) → 숫자 `` `+${pad2(Math.abs(dDay))}D` ``(예 `+02D`), 점 `colors.loanOut`, 상태 `` `연체 ${Math.abs(dDay)}일` `` ② **당일**(`dDay === 0`, `isOverdue === false`) → `"D-DAY"`, 점 `colors.inkStrong`, `"오늘 반납"` ③ **임박**(`1 <= dDay <= 3`) → `` `D-${pad2(dDay)}` ``(예 `D-02`), 점 `colors.fill1`, `"임박"` ④ **여유**(`dDay >= 4`) → `` `D-${pad2(dDay)}` ``, 점 `colors.surface3`, `"여유"`. `pad2`는 두 자리(100 이상은 그대로). 상태 줄 바로 밑에 같은 크기·두께(13/500 `inkStrong`)의 `"수정"`(E6). 구성은 D 확인(2026-11-18 C-74), 숫자 모양·`pad2`는 기본값(Claude) | 기본값(Claude) · 색 임시 매핑(사용자 D 확정, 2026-11-17) | M4, `기능_배정.md` C절, `tokens.ts:39-91` |
| M10 | **`"빌렸어요"` 누르는 자리와 확인 화면(`StartLoanButton`)**: **책 상세(`BookDetailScreen.tsx`)**와 **빌릴 예정 목록(`LoanPlansSection.tsx`)** 두 곳에 모두 둔다. ① **책 상세**: **(2026-11-24 C-86 개정, 사용자 결정 — 시안 `개발산출물/시안/Y-6_빌렸어요_위치_시안.html` 후보 C. 이전: C-85 제목·저자 아래 둥근 보조 버튼, C-74 상단 밝은 판 안 `"빌릴 예정에 저장"` 오른쪽)** **본문 맨 아래(도서 정보 다음, YES24 링크 위)**에 가로로 꽉 찬 **사각 버튼** `"빌렸어요"` + 설명 한 줄 `"이 책을 빌렸으면 눌러 내 대출에 기록해요"`(1px `inkStrong` 테두리, 곡률 `radii.infoCard`, 글자 15/설명 11 `textSub`, 최소 높이 48) 하나를 두고, 하단 `대출 예정 | 도서관 확인`(`book-search.md` LIB-3b V3)과는 따로 둔다, 안내·성공 상자는 `cardSurface(theme, { onPanel: true })`(곡률 9), 비로그인 시 누르면 `"로그인하면 대출을 기록할 수 있어요"` + `"로그인"`(`/login`)만 보인다. 로그인 시 누르면 확인창 없이 즉시 `startLoan({ isbn13 })`을 호출(진행 중 `"기록 중…"` 비활성화)하고, 성공 시 버튼 아래에 `"내 대출에 기록했어요. 반납 예정일은 YYYY-MM-DD(추정)예요."` + `"내 대출 보기"`(`router.push("/loans")`)를 보인다. ② **빌릴 예정 목록**: 각 예정 카드 아래 줄눈 행동 줄에 왼쪽 `"빼기"`·오른쪽 `"빌렸어요->"`(2026-11-18 C-74 개정 — 이전 `"빼기"` 옆 `"빌렸어요"` 버튼, `book-search.md` N10)를 두고, 누르면 `startLoan({ isbn13: plan.book.isbn13, libraryId: plan.library?.id, planId: plan.id })`(미지정 예정이면 `libraryId` 없음, C-84)를 호출해 성공 시 예정 카드에서 제거 + 상단 `LoansSection` 재조회 + `"내 대출에 추가했어요. 반납 예정일은 YYYY-MM-DD(추정)예요."` 배너를 보인다. 실패 시 `409 CONFLICT`면 `"이미 바뀐 내용이에요. 목록을 새로 고쳤어요."` + 재조회, 그 밖의 오류는 `"대출을 기록하지 못했어요. 다시 시도해 주세요."`를 보인다 | 기본값(Claude) | 02 LOAN-01, M5·M6 |

**세부 명세(LOAN-1)에서 정할 것 — D+C 확정판 반영 완료**: 내 대출 화면 배치 = M8(반납 임박 순 단일 목록), 남은 날짜 표시 단계와 색 = M9(4단계 + `tokens.ts` 기존 토큰 임시 매핑), `"빌렸어요"` 누르는 자리와 확인 화면 = M10(책 상세 + 빌릴 예정 목록 양쪽 진입 및 결과 배너).

#### C2. 엔드포인트

| 메서드·경로 | 인증 | 성공 | 날짜 형식 | 목록 페이지·정렬 | 연타·재시도 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/me/loans?status=&cursor=&limit=` (#19) | 필수 | `200` | `loaned_on`·`due_on`·`returned_on`·`today` `YYYY-MM-DD`(서울) | `status=on_loan`(기본): `due_on ASC, id ASC` / `returned`: `returned_on DESC, id DESC`. 커서 base64url, `limit` 기본 50·1~100 | 읽기만 |
| `POST /api/v1/me/loans` (#20) | 필수 | `201`(새로) / `200`(대출 중인 같은 책) | 같음 | N/A | M5: 행 1개 |

- 서버: `server/app/routers/loans.py`(C). 함수 `loan_public(row, today: date) -> dict`는 #19~#22가 함께 쓴다.
- 앱(`mobile/src/features/loan-assistant/api.ts`): `listLoans(status: "on_loan" | "returned", page: { cursor: string | null; limit?: number }, signal?): Promise<LoanPage>` · `startLoan(input: { isbn13: string; libraryId?: number; planId?: string }): Promise<Loan>`
- 앱(`mobile/src/features/loan-assistant/dday.ts`): `type DdayTone = "overdue" | "urgent" | "soon" | "normal"` · `ddayFormat(dDay: number, isOverdue: boolean): { label: string; tone: DdayTone }` · `ddayColors(tone: DdayTone, colors: ThemeColors): { bg: string; fg: string }`

#### C3. 요청·응답 필드와 화면 문구

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청(#19) | `status` | `"on_loan" \| "returned"` | N | 기본 `on_loan` |
| 요청(#19) | `cursor`, `limit` | `str`, `int` | N | C2 |
| 요청(#20) | `isbn13` | `str` | Y | 13자리 유효 |
| 요청(#20) | `library_id` | `int \| null` | N | 대출 도서관(없어도 됨) |
| 요청(#20) | `plan_id` | `str (UUID) \| null` | N | M6 |
| 요청(#20) | `loaned_on`·`due_on`·`user_id` | — | — | **무시**(M2) |
| 응답 `Loan` | `id` | `str (UUID)` | Y | |
| `Loan` | `book` | `{ isbn13: str; title: str; author: str \| null; cover_url: str \| null }` | Y | |
| `Loan` | `library` | `{ id: int; name: str } \| null` | Y | |
| `Loan` | `plan_id` | `str \| null` | Y | |
| `Loan` | `loaned_on` | `str (YYYY-MM-DD)` | Y | |
| `Loan` | `due_on` | `str (YYYY-MM-DD)` | Y | |
| `Loan` | `due_on_assumed` | `bool` | Y | `true`면 화면에 "추정" |
| `Loan` | `status` | `"on_loan" \| "returned"` | Y | |
| `Loan` | `returned_on` | `str \| null` | Y | |
| `Loan` | `d_day` | `int` | Y | M4. `returned`면 `0` 고정(반납한 대출은 남은 날을 세지 않는다) |
| `Loan` | `is_overdue` | `bool` | Y | `returned`면 `false` |
| 응답(#19) `LoanPage` | `items`, `next_cursor` | `Loan[]`, `str \| null` | Y | |
| 응답(#19) | `today` | `str (YYYY-MM-DD)` | Y | 서버 서울 오늘(앱 알림 계산 기준, LOAN-3) |
| 화면 문구 | 내 대출 구역(M8) | — | — | `"내 대출"` / `ACTIVE LOANS · NN` / `"지금 빌린 책이 없어요. 책 상세나 빌릴 예정에서 '빌렸어요'를 눌러 보세요."` / `"내 대출을 불러오지 못했어요."` + `"다시 시도"` / `"더 보기"` / `"YYYY.MM.DD — MM.DD · 추정"`(2026-11-18 C-74, 이전 `"대출 YYYY-MM-DD · 예정 YYYY-MM-DD (추정)"`) / D-day `+NND`·`D-DAY`·`D-NN` + `연체 N일`·`오늘 반납`·`임박`·`여유`(M9) / `"수정"` / `"반납->"` |
| 화면 문구 | D-day 배지(M9) | — | — | `"연체 N일"` / `"오늘 반납"` / `"D-N"` |
| 화면 문구 | 빌렸어요·확인(M10) | — | — | `"빌렸어요"`(책 상세) · `"빌렸어요->"`(빌릴 예정 카드, 2026-11-18 C-74) / `"기록 중…"` / `"로그인하면 대출을 기록할 수 있어요"` + `"로그인"` / `"내 대출에 기록했어요. 반납 예정일은 YYYY-MM-DD(추정)예요."` + `"내 대출 보기"` / `"내 대출에 추가했어요. 반납 예정일은 YYYY-MM-DD(추정)예요."` / `"이미 바뀐 내용이에요. 목록을 새로 고쳤어요."` / `"대출을 기록하지 못했어요. 다시 시도해 주세요."` |

#### C4. 플랫폼 분기 표

해당 없음(알림은 LOAN-3).

#### C5. 테이블

**`loans`** — 역할: "빌렸어요"로 시작한 개인 대출 · 소유자 컬럼: `user_id` · 담당 마이그레이션: LOAN-1-P1에서 만듦(`NNNN_loans.py`, 머지 순서상 `LIB-3-P1` `loan_plans` 이후)

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `uuid` | 아니오 | `gen_random_uuid()` | PK | |
| `user_id` | `uuid` | 아니오 | 없음 | FK → `users.id` | 소유자 |
| `book_id` | `bigint` | 아니오 | 없음 | FK → `books.id` | |
| `library_id` | `bigint` | 예 | 없음 | FK → `libraries.id` | |
| `plan_id` | `uuid` | 예 | 없음 | FK → `loan_plans.id`, **UNIQUE** | 예정 하나는 대출 하나에만 |
| `loaned_on` | `date` | 아니오 | 없음 | — | 서버 서울 날짜(M2) |
| `due_on` | `date` | 아니오 | 없음 | **CHECK `due_on >= loaned_on`** | R4 |
| `due_on_assumed` | `boolean` | 아니오 | `true` | — | M3. 사용자가 고치면 `false` |
| `status` | `text` | 아니오 | `'on_loan'` | CHECK `IN ('on_loan','returned')` | |
| `returned_on` | `date` | 예 | 없음 | **CHECK `(status = 'returned') = (returned_on IS NOT NULL)`** | |
| `created_at` | `timestamptz` | 아니오 | `now()` | — | |
| `updated_at` | `timestamptz` | 아니오 | `now()` | — | |

- 인덱스: `uq_loans_user_book_on_loan UNIQUE (user_id, book_id) WHERE status = 'on_loan'`(M5, Q-21), `ix_loans_user_status (user_id, status, due_on, id)`.

| 삭제 동작 | 값 |
| :--- | :--- |
| 행을 지울 때 | 지우지 않는다. 탈퇴 처리는 AUTH-3 계약서 |
| 부모가 지워질 때 | `NO ACTION` |
| 허용하지 않는 값 | 날짜 역전·반납 상태와 반납일 불일치·같은 예정 두 번·대출 중 같은 책 → C6 |
| 행 수준 보안(RLS) | `ENABLE ROW LEVEL SECURITY`, 정책 없음 + `test_loans_rls_enabled` |

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | HTTP / `code` | 화면 동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| M-#1 | 로그인 안 함 | `401` / `AUTH_REQUIRED` | 책 상세 `"로그인하면 대출을 기록할 수 있어요"` + `"로그인"`, `/loans` 로그인 안내(M8·M10) | 행 0 |
| M-#2 | `isbn13`·`library_id`·`plan_id`·`status`·`cursor`(깨진 base64url)·`limit` 형식 | `422` / `VALIDATION_ERROR` + 필드(`detail`) | | 행 0 |
| M-#3 | 예정의 책과 요청 책이 다름 | `422` / `VALIDATION_ERROR`, `detail="plan_id"` | `"대출을 기록하지 못했어요. 다시 시도해 주세요."` | 행 0, 예정 그대로 |
| M-#4 | 남의 예정·없는 예정 | `404` / `NOT_FOUND`, `detail="plan_id"` | `"이미 바뀐 내용이에요. 목록을 새로 고쳤어요."` + 재조회 | 행 0 |
| M-#5 | 예정이 이미 `released`·`converted` | `409` / `CONFLICT` | `"이미 바뀐 내용이에요. 목록을 새로 고쳤어요."` + 예정/대출 재조회 | 행 0 |
| M-#6 | 없는 도서관(`detail="library_id"`)·찾을 수 없는 책(`get_book` 404 시 `detail="isbn13"` 보강) | `404` / `NOT_FOUND` + 필드(`detail`) | `"대출을 기록하지 못했어요. 다시 시도해 주세요."` | 행 0 |
| M-#7 | 책 조회 제공자 실패·상한 | `503` / `PROVIDER_UNAVAILABLE` · `429` / `PROVIDER_LIMIT` | `"대출을 기록하지 못했어요. 다시 시도해 주세요."` | 행 0 |
| M-#8 | 빌렸어요 연타·재시도(대출 중인 같은 책) | `200`, 있는 대출 | 성공 배너와 동일(진행 중 버튼 비활성화) | 행 1 그대로, 예정 전환은 처음 한 번 |
| M-#9 | 탈퇴 경합 | `403` / `ACCOUNT_WITHDRAWN` | | 행 0 |
| M-#10 | 본문에 `loaned_on`을 보냄 | (무시) `201` | | 행의 `loaned_on` = 서버 오늘 |

- 순서(#20): 인증 → 형식 → 트랜잭션 밖 `get_book`(`404` 시 `detail="isbn13"`으로 보강해 재발생) → 트랜잭션: `lock_active_user` → (`plan_id`) 예정 `FOR UPDATE` 확인(404·409·422) → 도서관 존재(없으면 `404 detail="library_id"`) → `INSERT … ON CONFLICT DO NOTHING RETURNING` → 없으면 대출 중 행 SELECT(200, 예정은 바꾸지 않음) → 새로 만들었고 `plan_id`가 있으면 예정 `converted`.

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | `main` 연결 상태 및 TODO |
| :--- | :--- | :--- |
| D SRV-0-P1 | `lock_active_user` | `origin/main` `ebcb70b` `server/app/auth.py:132-140`에 **머지 완료** — 직접 import |
| D LIB-0-P2 | `books`·`libraries`, `ProviderEngine.get_book` | `origin/main` `ebcb70b` `0002_public_reference.py`·`provider_engine.py:426-454`에 **머지 완료** — 직접 연결(`get_book` 404 시 `detail="isbn13"` 보강) |
| D APP-0-P1 | `theme`(`tokens.ts`), `createLatestRunner`, `apiFetch` | `origin/main` `ebcb70b`에 **머지 완료** — 직접 import |
| C LIB-3-P1·P2 | `loan_plans` 테이블, `(tabs)/loans.tsx`, `LoanPlansSection.tsx`, `BookDetailScreen.tsx` | `LIB-3` 머지 뒤 착수(마이그레이션 FK 및 화면 연결). `LOAN-1-P2`가 `(tabs)/loans.tsx` 상단 안내 자리를 `LoansSection`으로 교체하고 `BookDetailScreen.tsx`·`LoanPlansSection.tsx`에 `StartLoanButton`을 연결 |
| C LOAN-2-P2 | 대출 카드 기한 수정·반납 버튼 | `LOAN-2` 구현 전까지 버튼 자리 두지 않음(`TODO(연결): C LOAN-2-P2`) |
| 앱 가짜 #19 | `{"items":[{"id":"9b2f4c1e-6a0d-4f7e-9c3b-2d8a1e5f7b60","book":{"isbn13":"9788936434120","title":"소년이 온다","author":"한강","cover_url":null},"library":{"id":101,"name":"정독도서관"},"plan_id":null,"loaned_on":"2026-11-10","due_on":"2026-11-24","due_on_assumed":true,"status":"on_loan","returned_on":null,"d_day":8,"is_overdue":false}],"next_cursor":null,"today":"2026-11-16"}` | `LOAN-1-P1` 미머지 시 단독 앱 시험용 가짜 값 |

### 구현 계획

#### P2. 파트 분할과 담당 파일

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 항목 |
| :--- | :--- | :--- | :--- |
| `LOAN-1-P1` 서버: 빌렸어요·내 대출 | `feat/loan-assistant-LOAN-1` | `server/migrations/versions/NNNN_loans.py`, `server/app/routers/loans.py`, `server/app/main.py`(`# ── [loan-assistant-C] ──` 블록), `server/app/policy.py`(`# ── [loan-assistant-C] ──` 블록 `LOAN_DEFAULT_DAYS = 14`), `server/tests/test_loans_start.py` | M1~M6, C5, M-#1~#10 |
| `LOAN-1-P2` 앱: 빌렸어요·D-day 목록 | `feat/loan-assistant-LOAN-1` (같은 PR) | `mobile/app/(tabs)/loans.tsx`, `mobile/src/features/loan-assistant/LoansSection.tsx`, `mobile/src/features/loan-assistant/StartLoanButton.tsx`, `mobile/src/features/loan-assistant/api.ts`, `mobile/src/features/loan-assistant/dday.ts`, `mobile/src/features/book-search/BookDetailScreen.tsx`, `mobile/src/features/book-search/LoanPlansSection.tsx`, `mobile/src/features/loan-assistant/__tests__/loans.test.tsx` | M3·M4·M7·M8~M10 + 기존 `detail.test.tsx`·`plans.test.tsx` 통과 |

##### 파트 머리말 (LOAN-1-P1·P2 공통 칸 — Step 하나 = 브랜치 `feat/loan-assistant-LOAN-1` 하나 = PR 하나)

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LOAN-1-P1` / `LOAN-1-P2` |
| 2. 담당 역할 | C |
| 3. 기준선 버전 | B2 + M1 LOAN-1 D+C 확정판 |
| 4. 계약서 커밋 | `11f0bfaa9e6608ca3305324cde62008777813fb3` (LIB-2·LIB-3·LOAN-1~3 발행 본문 커밋) |
| 5. 선행 태스크 | **이 D+C 확정판 발행(별도 주니어 세부 명세 PR 불필요)**, `LIB-3`(`feat/book-search-LIB-3`) 머지, `SRV-0`·`LIB-0`·`APP-0`(`origin/main` `ebcb70b`) 완료. 같은 PR 안에서 `LOAN-1-P1` 검증·커밋·CI 완료 후 `LOAN-1-P2` 진행 |
| 6. 수정 허용 파일 | 위 표의 그 행 |
| 7. 금지된 결정 | 기기 날짜로 대출일·D-day 계산 금지(M2·M4·M9). 연체·D-day DB 컬럼 금지. 대출 자동 추정 금지. 색·곡률 하드코딩 금지(`tokens.ts` 기존 토큰만 사용) |
| 8. 완료 조건 | 위 표의 항목 + P5 그 파트 시험 + 기존 `book-search` 시험(`detail.test.tsx`·`plans.test.tsx`) 통과 + (앱) 웹·Android |
| 9. 검증 명령 | 서버: 루트 `docker compose up -d --wait db` → `server`에서 `APP_ENV=test python -m uv run alembic upgrade head` → `APP_ENV=test python -m uv run pytest -W error` / 앱: `mobile`에서 `npm ci` → `npx tsc --noEmit` → `npx jest --runInBand src/features/loan-assistant src/features/book-search` → `npx expo export --platform web` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

#### P1·P3·P4

- P1 (`origin/main` `ebcb70b` 확인): `server/app/auth.py:132-140,170-178`(`lock_active_user`·`get_current_user`), `server/app/common.py:11-37`(`ApiError`·`today_kst`), `server/app/db.py:16-28`(`run_db`), `server/app/main.py:89-92`(422 `detail`), `server/app/policy.py:1-39`, `server/app/services/provider_engine.py:426-454`(`get_book` — 404 시 `detail=""` 보강 필요), `mobile/src/auth/apiFetch.ts:72-116`, `mobile/src/lib/latest.ts:6-25`, `mobile/src/theme/tokens.ts:39-94`, `mobile/src/features/book-search/BookDetailScreen.tsx`, `libtalk` `0002_m1_core.py` `loans`(:345-427). 새 서버·앱 라이브러리 없음.
- P4 골격(#20):

```python
async def start_loan(request, body: LoanCreate, user=Depends(get_current_user)):
    try:
        book = await request.app.state.provider_engine.get_book(body.isbn13)    # 트랜잭션 밖
    except ApiError as exc:
        if exc.status_code == 404 and not exc.detail:
            raise ApiError(404, "NOT_FOUND", exc.message, "isbn13") from None
        raise
    today = today_kst()
    def tx(c):
        lock_active_user(c, user.id)
        lib_id = body.library_id
        if body.plan_id is not None:
            plan = c.execute(text("SELECT id, book_id, library_id, status FROM loan_plans "
                                  "WHERE id=:id AND user_id=:uid FOR UPDATE"), {"id": body.plan_id, "uid": user.id}).first()
            if plan is None: raise ApiError(404, "NOT_FOUND", MSG_NOT_FOUND, "plan_id")
            if plan.book_id != book.id: raise ApiError(422, "VALIDATION_ERROR", MSG_VALIDATION, "plan_id")
            if plan.status != "planned": raise ApiError(409, "CONFLICT", MSG_CONFLICT)
            lib_id = lib_id or plan.library_id
        if lib_id is not None:
            if c.execute(text("SELECT 1 FROM libraries WHERE id=:id"), {"id": lib_id}).first() is None:
                raise ApiError(404, "NOT_FOUND", MSG_NOT_FOUND, "library_id")
        row = c.execute(INSERT_LOAN_ON_CONFLICT_DO_NOTHING_RETURNING,
                        {"uid": user.id, "book": book.id, "lib": lib_id, "plan": body.plan_id,
                         "loaned": today, "due": today + timedelta(days=LOAN_DEFAULT_DAYS)}).first()
        if row is None:                                                           # 대출 중인 같은 책 (M5)
            return c.execute(SELECT_ON_LOAN_SAME_BOOK, {"uid": user.id, "book": book.id}).one(), False
        if body.plan_id is not None:
            c.execute(text("UPDATE loan_plans SET status='converted', updated_at=now() WHERE id=:id"), {"id": body.plan_id})
        return row, True
    row, created = await run_db(request.app.state.engine, tx)
    return JSONResponse(status_code=201 if created else 200, content=loan_public(row, today))
```

- `#19` 커서 파싱: `(due_on, id)` / `(returned_on, id)` base64url JSON 커서가 깨졌거나 타입이 다르면 `422 VALIDATION_ERROR`, `detail="cursor"`.
- `LOAN_DEFAULT_DAYS = 14`는 `server/app/policy.py`에 둔다(D 파일 — `LOAN-1-P1`이 이 한 줄만 `# ── [loan-assistant-C] ──` 주석 블록 안에 더한다).

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LOAN-1-P1 | `test_start_loan_uses_server_kst_today` | 서버 시각 2026-11-16 23:59 KST 고정, 본문 `loaned_on` 다른 날 | #20 | `loaned_on 2026-11-16`, `due_on 2026-11-30`, `due_on_assumed true` | 기기·본문 날짜 사용 |
| LOAN-1-P1 | `test_start_loan_twice_one_row` | — | #20 두 번(동시 포함) | `201` 뒤 `200`, 같은 `id`, 행 1 | 연타 |
| LOAN-1-P1 | `test_start_from_plan_converts_once` | 예정 1 | #20 `plan_id` 두 번 | 대출 1, 예정 `converted` | |
| LOAN-1-P1 | `test_plan_of_other_user_is_404` | B의 예정 | A가 #20 | `404 detail=plan_id`, 행 0 | 소유자 조건 |
| LOAN-1-P1 | `test_released_plan_is_409` | 해제 예정 | #20 | `409`, 행 0 | |
| LOAN-1-P1 | `test_plan_book_mismatch_is_422` | 다른 책 예정 | #20 | `422 detail=plan_id` | |
| LOAN-1-P1 | `test_unknown_book_is_404_detail_isbn13` | `get_book` 404 | #20 | `404 detail=isbn13`, 행 0 | `get_book` 빈 detail 전파 |
| LOAN-1-P1 | `test_unknown_library_is_404_detail_library_id` | — | #20 `library_id=999999` | `404 detail=library_id`, 행 0 | 없는 도서관 `detail` 누락 |
| LOAN-1-P1 | `test_invalid_cursor_is_422_detail_cursor` | — | #19 `cursor=bad!` | `422 detail=cursor` | 커서 500 노출 |
| LOAN-1-P1 | `test_list_dday_and_overdue` | 예정일 어제·오늘·+3 | #19 | `d_day` −1·0·3, `is_overdue` true·false·false, `today` | D-day 계산 |
| LOAN-1-P1 | `test_list_only_mine_sorted_by_due` | A·B 대출 | A #19 | A 것만, 예정일 순 | 격리 |
| LOAN-1-P1 | `test_loans_check_constraints` | — | 날짜 역전·상태 불일치 직접 INSERT | `IntegrityError` | R4 |
| LOAN-1-P1 | `test_start_while_withdrawing_is_403` | 탈퇴 경합 | #20 | `403`, 행 0 | |
| LOAN-1-P1 | `test_loans_rls_enabled` | — | 카탈로그 | RLS, 정책 0 | |
| LOAN-1-P2 | `start loan from detail double tap sends once and shows assumed due banner` | 비로그인 / 로그인 `BookDetailScreen` | `"빌렸어요"` 두 번 빠르게 | 비로그인은 로그인 안내·`startLoan` 0번, 로그인은 `startLoan` 1번·`"내 대출에 기록했어요. 반납 예정일은 YYYY-MM-DD(추정)예요."` + `"내 대출 보기"`(`/loans`) | 연타·비로그인 호출(M10) |
| LOAN-1-P2 | `start loan from loan plan passes planId and refreshes loans` | `/loans` 예정 1개 + 대출 0개 | 예정 카드 `"빌렸어요->"` 누름 (`409` 케이스 포함, 2026-11-18 C-74 문구) | `startLoan({ isbn13, libraryId, planId })` 호출, 예정 카드 제거 + `listLoans` 재조회 + 확인 배너(`409` 시 재조회) | 예정 미전환·목록 미갱신(M6·M10) |
| LOAN-1-P2 | `loans section renders server d_day verbatim without client recalculation` | 기기 날짜가 다르고 서버 `d_day: 8`, `due_on_assumed: true/false` | `LoansSection` 렌더 | 서버 `d_day` 그대로 `"D-8"` 표시, `due_on_assumed: true`일 때만 `(추정)` 표시 | 기기 날짜 계산·추정 누락(M3·M4·M9) |
| LOAN-1-P2 | `ddayFormat and ddayColors cover all 4 stages with theme tokens` | `d_day` `-2`·`0`·`3`·`8` | `ddayFormat`·`ddayColors` 및 소스 검사 | `"연체 2일"`(`loanOut`)·`"오늘 반납"`(`inkStrong`)·`"D-3"`(`fill1`)·`"D-8"`(`surface2`), `loan-assistant/*.ts(x)` 내 `#RRGGBB`·`rgb(` 0건 | 단계 누락·색 하드코딩(M9) |
| LOAN-1-P2 | `loans section handles loading, empty, error retry, pagination, and signed out` | 비로그인 / 빈 목록 / 503 / `next_cursor` 있음 | `/loans` 진입·`"다시 시도"`·`"더 보기"`·stale 응답 | 비로그인 `#19` 0번, 5상태 문구·재시도·더 보기 동작, 늦은 응답 폐기 | NFR-01·비로그인 호출·AC-RACE(M8) |

---

## LOAN-2 기한 수정·반납

- **담당 역할**: C (서버 파트 포함) · **대상 브랜치**: `main`
- **기준 명세서**: 큰 틀 없음 · D 직접 확정(`기본값(Claude)` — 별도 주니어 세부 명세 PR 대기 없음)
- **판**: **D+C 확정판(2026-11-17)** — D 기준선에 열린 칸(예정일 고르는 `DueDateSheet` 순수 RN 구성, `"빌린 책"`/`"지난 대출"` 탭 전환과 반납 책 이동, 반납 확인 창 문구, `R-#1`·`R-#3` 오류 보강, `#22` `return_loan_tx` 골격, 단일 브랜치/PR 규칙, `LOAN-2-P2` P5 테스트 전수)을 `기본값(Claude)`으로 채워 확정한 판이다.
- **기준선**: `B2` + M1 `LOAN-2` D+C 확정판
- **선행 설계**: 05 §3.2 `loans`·`library_return_stats` 행, 06 §2.3 21·22행
- **작성자**: D (시니어)
- **상태**: **계약 확정 — `LOAN-1` 머지 후 별도 기획 대기 없이 구현 가능.**
- **발행 본문 SHA**: `11f0bfaa9e6608ca3305324cde62008777813fb3`

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| E1 | 반납 예정일은 고칠 수 있고 **대출일보다 빠를 수 없다**(422). 고치면 `due_on_assumed = false` | 확정(R4) | 06 #21 |
| E2 | 반납한 대출의 예정일은 고칠 수 없다(409) | 확정 | 06 §3 `CONFLICT` 예 |
| E3 | "반납했어요": `status = 'returned'`, `returned_on = today_kst()`. 이미 반납했으면 그대로 200 | 확정 / 멱등 기본값(Claude) | 06 #22 |
| E4 | **M1에서는 반납 집계(`library_return_stats`)에 쓰지 않는다.** 테이블은 05대로 만들되 쓰는 코드가 없다 | 미확인(임시) Q-49 | 05 §3.2 "쓰기는 LOAN-2 계약서에서 켠다. 그 전에는 테이블만", `기능_배정.md` C절 "(M2) … M1에서는 만들지 않는다" |
| E5 | 반납하거나 예정일을 고치면 앱이 기기 알림을 다시 맞춘다(LOAN-3) | 확정 | `기능_배정.md` C절 |
| E6 | **예정일 고르는 화면(`DueDateSheet`)**: `"빌린 책"` 카드의 `"수정"`(M9 상태 줄 밑, 2026-11-18 C-74 개정 — 이전 `"기한 수정"`) 버튼으로 여는 하단 시트(`Modal`, **2026-11-18 C-74 개정** — 이전 `colors.paper` 바탕·위 모서리 `radii.card` 18 → `panelLit` + 1px `seamHairline`, 그림자 없음, 위 모서리만 `radii.infoCard` 9). 제목 `"반납 예정일 고치기"`(`type.title`), 부제 `` `대출일 ${loan.loaned_on}부터 고를 수 있어요.` ``(날짜는 계기판 목소리로 따로 두어도 된다), 오른쪽 위 `"닫기"`. ① 빠른 조정 칩(보조 버튼 `actionColors().secondary`, `radii.control`, 한 줄 고정 — 이전 `radii.pill`): `"하루 전"`(`-1일`, `loaned_on` 이전이면 비활성)·`"하루 뒤"`(`+1일`)·`"+3일"`·`"+7일"`·`"+14일"`(현재 선택일 기준 가감) ② 직접 입력 칸(`TextInput`, `YYYY-MM-DD`, `colors.paper` + 1px `seamHairline`·`radii.infoCard` 9, 포커스 1.5px `inkStrong` — 2026-11-18 C-74 개정, 이전 `colors.cream`·`radii.pill`) ③ 하단 `"저장"`(주 버튼 `actionColors().primary` 무광 판·`radii.control` — 2026-11-18 C-74 개정, 이전 `colors.inkStrong`·`radii.inner`, 요청 중 `"저장 중…"` 비활성화). 형식이 `YYYY-MM-DD`가 아니거나 달력에 없는 날짜(예: `2026-02-30`)거나 `due_on < loan.loaned_on`이면 요청을 보내지 않고 시트 안에 `"대출일(YYYY-MM-DD) 이후 날짜를 골라 주세요."`를 보이며 저장을 막는다(`422` 수신 시에도 동일 문구). `200` 성공 시 시트를 닫고 카드를 갱신(`due_on_assumed: false` 반영되어 `(추정)` 제거)하며, `409 CONFLICT`면 시트를 닫고 `"이미 바뀐 내용이에요. 새로 고친 뒤 다시 시도해 주세요."` 배너 + `#19` 목록 재조회, 그 밖의 오류는 시트를 유지하고 `"예정일을 바꾸지 못했어요. 다시 시도해 주세요."`를 보인다 | 기본값(Claude) | E1·E2, `mobile/package.json` (새 날짜 패키지 없음) |
| E7 | **반납한 책의 목록 처리(`LoansSection`)**: `LoansSection` 머리에 세그먼트 탭 2개(**2026-11-18 C-74 개정** — 이전 알약 `radii.pill`, 선택 탭 `inkStrong` 채움 → 유리판 틀 `panelFrosted` + 1px `seamHairline`·곡률 9 안에서 선택 탭만 밝은 판 `panelLit` + 1px 줄눈 + 1px 받침, 글자 한 줄 고정) — **`"빌린 책"`(`status="on_loan"`, 기본)** · **`"지난 대출"`(`status="returned"`)**을 둔다. `"반납했어요"`(`#22`) 성공(`200`) 시 `"빌린 책"` 목록에서는 즉시 제거하여 지난 기록으로 옮기고, `"지난 대출"` 탭을 누르면 `#19 ?status=returned`(`returned_on DESC, id DESC`)를 불러온다. `"지난 대출"` 카드에는 D-day 표시·`"수정"`·`"반납->"`를 두지 않고 표지 + 제목·저자 + 도서관명 + 날짜 한 줄(`type.gauge` `YYYY.MM.DD — MM.DD`, 앞 대출일·뒤 반납일) + 오른쪽 칸 계기판 `"반납 완료"`(채움 알약 없음, 6px `surface3` 점)만 보인다(2026-11-18 C-74 개정 — 이전 `` `대출 ${loaned_on} · 반납 ${returned_on}` `` + `surface2` 채움 알약). `"지난 대출"` 0건은 `"아직 반납한 책이 없어요."`. 탭 전환은 `createLatestRunner`로 늦은 응답을 폐기한다(`AC-RACE`) | 기본값(Claude) | 02 LOAN-03("반납한 책은 지난 대출로 남는다"), 06 #19, LOAN-1 C2 |
| E8 | **반납 확인 문구(`LoansSection`)**: 각 `"빌린 책"` 카드 아래 줄눈 행동 줄의 `"반납->"`(2026-11-18 C-74 개정 — 이전 `"기한 수정"` 옆 `"반납했어요"` 버튼)를 누르면 확인 창(`Modal`, `cardSurface(theme, { onPanel: true })` 곡률 9 — 이전 `colors.paper`·`radii.card`)을 띄운다: 제목 `"이 책을 반납했나요?"`(`type.title`), 본문 `` `${loan.book.title}을 지난 대출로 옮길게요.` ``, 버튼 `"취소"`(보조) / `"반납했어요"`(주 버튼, 확인 창 안 글자는 그대로, 진행 중 `"처리 중…"` 비활성화). 확인 시 `#22`를 호출해 성공하면 창을 닫고 `"빌린 책"`에서 제거한 뒤 `"반납 처리했어요. 지난 대출에서 다시 볼 수 있어요."` 배너를 보인다. 실패(`503`/네트워크) 시 창을 닫지 않고 `"반납 처리하지 못했어요. 다시 시도해 주세요."`를 보인다(`404`면 창을 닫고 `"이미 바뀐 내용이에요. 새로 고친 뒤 다시 시도해 주세요."` + 목록 재조회) | 기본값(Claude) | E3, 02 AC-RETURN |

**세부 명세(LOAN-2)에서 정할 것 — D+C 확정판 반영 완료**: 예정일 고르는 화면 = E6(`DueDateSheet` 순수 RN), 반납한 책의 목록 처리 = E7(`"빌린 책"` / `"지난 대출"` 탭 분리), 반납 확인 문구 = E8(`"이 책을 반납했나요?"`).

#### C2. 엔드포인트

| 메서드·경로 | 인증 | 성공 | 날짜 형식 | 목록 | 연타·재시도 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PATCH /api/v1/me/loans/{loan_id}` (#21) | 필수 | `200` `Loan` | `YYYY-MM-DD` | N/A | 같은 값이면 같은 결과 |
| `POST /api/v1/me/loans/{loan_id}/return` (#22) | 필수 | `200` `Loan` | 같음 | N/A | 두 번째도 `200`, `returned_on` 그대로 |

- 앱(`mobile/src/features/loan-assistant/api.ts`): `changeDueDate(loanId: string, dueOn: string): Promise<Loan>` · `returnLoan(loanId: string): Promise<Loan>`

#### C3. 요청·응답 필드와 화면 문구

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청(#21) | `due_on` | `str (YYYY-MM-DD)` | Y | 대출일 이상(E1). 그 밖의 필드는 무시 |
| 요청(#22) | 본문 없음 | — | — | `returned_on`을 보내도 무시 |
| 응답 | `Loan` | LOAN-1 C3 | Y | |
| 화면 문구 | 예정일 수정 시트(E6) | — | — | `"수정"`(2026-11-18 C-74, 이전 `"기한 수정"`) / `"반납 예정일 고치기"` / `"대출일 YYYY-MM-DD부터 고를 수 있어요."` / `"하루 전"`·`"하루 뒤"`·`"+3일"`·`"+7일"`·`"+14일"` / `"저장"`·`"저장 중…"`·`"닫기"` / `"대출일(YYYY-MM-DD) 이후 날짜를 골라 주세요."` / `"예정일을 바꾸지 못했어요. 다시 시도해 주세요."` |
| 화면 문구 | 탭·지난 대출(E7) | — | — | `"빌린 책"` / `"지난 대출"` / `"반납 완료"` / `"YYYY.MM.DD — MM.DD"`(2026-11-18 C-74, 이전 `"대출 YYYY-MM-DD · 반납 YYYY-MM-DD"`) / `"아직 반납한 책이 없어요."` |
| 화면 문구 | 반납 확인·결과(E8) | — | — | `"반납->"`(카드, 2026-11-18 C-74) · `"반납했어요"`(확인 창 버튼) / `"이 책을 반납했나요?"` / `"<제목>을 지난 대출로 옮길게요."` / `"취소"` / `"처리 중…"` / `"반납 처리했어요. 지난 대출에서 다시 볼 수 있어요."` / `"반납 처리하지 못했어요. 다시 시도해 주세요."` / `"이미 바뀐 내용이에요. 새로 고친 뒤 다시 시도해 주세요."` |

#### C4. 플랫폼 분기 표

해당 없음(순수 React Native 부품 사용, 새 날짜 패키지 없음).

#### C5. 테이블

**`library_return_stats`** — 역할: 동의한 이용자의 반납을 도서관-책-날짜로만 쌓을 집계(M1에는 쓰지 않음) · 소유자 컬럼: **없음(일부러)** · 담당 마이그레이션: LOAN-2-P1에서 만듦(`NNNN_library_return_stats.py`)

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `library_id` | `bigint` | 아니오 | 없음 | PK①, FK → `libraries.id` | |
| `book_id` | `bigint` | 아니오 | 없음 | PK②, FK → `books.id` | |
| `returned_on` | `date` | 아니오 | 없음 | PK③ | 서울 날짜 |
| `return_count` | `integer` | 아니오 | `1` | CHECK `return_count >= 1` | |

- **`user_id`·`loan_id` 컬럼을 두지 않는다**(05 R15).

| 삭제 동작 | 값 |
| :--- | :--- |
| 행을 지울 때 | M1에는 행이 없다 |
| 부모가 지워질 때 | `NO ACTION` |
| 허용하지 않는 값 | `return_count < 1` → CHECK |
| 행 수준 보안(RLS) | `ENABLE ROW LEVEL SECURITY`, 정책 없음 + `test_library_return_stats_rls_and_no_user_columns` |

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | HTTP / `code` | 화면 동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| R-#1 | `due_on < loaned_on`, 잘못된 날짜 형식(`"2026-02-30"` 포함), UUID 형식 오류(`loan_id`) | `422` / `VALIDATION_ERROR`, `detail="due_on"` 또는 `"loan_id"` | 시트 안 `"대출일(YYYY-MM-DD) 이후 날짜를 골라 주세요."`(사전 차단) | 행 그대로 |
| R-#2 | 반납한 대출의 예정일 수정 | `409` / `CONFLICT` | 시트 닫고 `"이미 바뀐 내용이에요. 새로 고친 뒤 다시 시도해 주세요."` + 목록 재조회 | 행 그대로 |
| R-#3 | 남의 대출·없는 대출 | `404` / `NOT_FOUND` | 창 닫고 `"이미 바뀐 내용이에요. 새로 고친 뒤 다시 시도해 주세요."` + 목록 재조회 | 상대 행 그대로 |
| R-#4 | 반납 두 번 | `200` | `"반납 처리했어요. 지난 대출에서 다시 볼 수 있어요."` | `returned_on` 처음 값 |
| R-#5 | 반납과 예정일 수정이 동시에 | 먼저 잠근 쪽 성공, 뒤는 `409`(수정) 또는 `200`(반납) | R-#2 또는 R-#4 | 반납된 행의 `due_on` 그대로 |
| R-#6 | 탈퇴 경합 | `403` / `ACCOUNT_WITHDRAWN` | | 행 그대로 |
| R-#7 | 반납 | `200` | `"빌린 책"`에서 제거 | `library_return_stats` 행 0(E4) |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | `main` 연결 상태 및 TODO |
| :--- | :--- | :--- |
| C LOAN-1-P1·P2 | `loans`, `loan_public`, `LoansSection.tsx`, `api.ts` | `LOAN-2`는 `LOAN-1` 머지 뒤 착수 |
| D SRV-0-P1 | `lock_active_user` | `origin/main` `ebcb70b` `server/app/auth.py:132-140`에 **머지 완료** — 직접 import |
| C LOAN-3-P1 | 기한 수정·반납 뒤 기기 알림 재동기화(E5) | `LOAN-3` 구현 전까지 `TODO(연결): C LOAN-3-P1` |

### 구현 계획

#### P2. 파트 분할과 담당 파일

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 항목 |
| :--- | :--- | :--- | :--- |
| `LOAN-2-P1` 서버: 기한 수정·반납 | `feat/loan-assistant-LOAN-2` | `server/migrations/versions/NNNN_library_return_stats.py`, `server/app/routers/loans.py`, `server/tests/test_loans_update.py` | E1~E4, C5, R-#1~#7 |
| `LOAN-2-P2` 앱: 기한 수정·반납 | `feat/loan-assistant-LOAN-2` (같은 PR) | `mobile/src/features/loan-assistant/LoansSection.tsx`, `mobile/src/features/loan-assistant/DueDateSheet.tsx`, `mobile/src/features/loan-assistant/api.ts`, `mobile/src/features/loan-assistant/__tests__/loan-update.test.tsx` | E1·E2·E5·E6~E8 + 기존 `loans.test.tsx` 통과 |

##### 파트 머리말 (LOAN-2-P1·P2 공통 칸 — Step 하나 = 브랜치 `feat/loan-assistant-LOAN-2` 하나 = PR 하나)

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LOAN-2-P1` / `LOAN-2-P2` |
| 2. 담당 역할 | C |
| 3. 기준선 버전 | B2 + M1 LOAN-2 D+C 확정판 |
| 4. 계약서 커밋 | `11f0bfaa9e6608ca3305324cde62008777813fb3` (LIB-2·LIB-3·LOAN-1~3 발행 본문 커밋) |
| 5. 선행 태스크 | **이 D+C 확정판 발행(별도 주니어 세부 명세 PR 불필요)**, `LOAN-1`(`feat/loan-assistant-LOAN-1`) 머지. 같은 PR 안에서 `LOAN-2-P1` 검증·커밋·CI 완료 후 `LOAN-2-P2` 진행 |
| 6. 수정 허용 파일 | 위 표의 그 행 |
| 7. 금지된 결정 | 반납 집계 쓰기 금지(E4). 반납일을 앱 날짜로 넣기 금지. 새 날짜 선택 라이브러리 추가 금지(`package.json` 무변경). 색·곡률 하드코딩 금지(`tokens.ts`만) |
| 8. 완료 조건 | 위 표의 항목 + P5 그 파트 시험 + 기존 `loans.test.tsx` 통과 + (앱) 웹·Android |
| 9. 검증 명령 | LOAN-1과 같음 |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

#### P4. 핵심 흐름 골격(#21 · #22)

```python
def change_due_tx(c, uid, loan_id, due_on: date):
    lock_active_user(c, uid)
    row = c.execute(text("SELECT id, loaned_on, status FROM loans WHERE id=:id AND user_id=:uid FOR UPDATE"),
                    {"id": loan_id, "uid": uid}).first()
    if row is None: raise ApiError(404, "NOT_FOUND", MSG_NOT_FOUND)
    if row.status == "returned": raise ApiError(409, "CONFLICT", MSG_CONFLICT)
    if due_on < row.loaned_on: raise ApiError(422, "VALIDATION_ERROR", MSG_VALIDATION, "due_on")
    return c.execute(text("UPDATE loans SET due_on=:d, due_on_assumed=false, updated_at=now() "
                          "WHERE id=:id RETURNING *"), {"d": due_on, "id": loan_id}).one()

def return_loan_tx(c, uid, loan_id, today: date):
    lock_active_user(c, uid)
    row = c.execute(text("SELECT * FROM loans WHERE id=:id AND user_id=:uid FOR UPDATE"),
                    {"id": loan_id, "uid": uid}).first()
    if row is None: raise ApiError(404, "NOT_FOUND", MSG_NOT_FOUND)
    if row.status == "returned":
        return row                                                               # 멱등: 첫 returned_on 유지 (E3)
    return c.execute(text("UPDATE loans SET status='returned', returned_on=:r, updated_at=now() "
                          "WHERE id=:id RETURNING *"), {"r": today, "id": loan_id}).one()
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LOAN-2-P1 | `test_change_due_before_loaned_is_422_unchanged` | 대출 | #21 전날 | `422 detail=due_on`, `due_on` 그대로 | R4 |
| LOAN-2-P1 | `test_invalid_due_on_format_is_422_detail_due_on` | 대출 | #21 `due_on="2026-02-30"` | `422 detail=due_on`, 행 그대로 | 달력 오류 500 노출 |
| LOAN-2-P1 | `test_change_due_sets_not_assumed` | — | #21 | `due_on` 바뀜, `due_on_assumed false` | |
| LOAN-2-P1 | `test_change_due_after_return_is_409` | 반납됨 | #21 | `409`, 그대로 | |
| LOAN-2-P1 | `test_other_users_loan_is_404` | B 대출 | A #21·#22 | `404`, B 행 그대로 | 격리 |
| LOAN-2-P1 | `test_return_twice_keeps_first_date` | 서버 날짜 고정 | #22 → 날짜 바꿔 #22 | `returned_on` 처음 값 | 멱등 |
| LOAN-2-P1 | `test_return_does_not_write_stats` | 동의·도서관 있음 | #22 | `library_return_stats` 0행 | E4 |
| LOAN-2-P1 | `test_return_and_change_race` | 두 연결 | 반납·수정 동시 | 반납 행의 `due_on` 그대로 또는 수정 뒤 반납 — 둘 다 CHECK 통과, 500 없음 | 경합 |
| LOAN-2-P1 | `test_library_return_stats_rls_and_no_user_columns` | — | 카탈로그 | RLS, 정책 0, 컬럼에 `user_id`·`loan_id` 없음 | R15 |
| LOAN-2-P2 | `due date sheet blocks dates before loaned_on and updates card on save` | 대출 `loaned_on: 2026-11-10`, `due_on_assumed: true` | `"수정"` → `2026-11-09` 입력 → `2026-11-28` 저장 | `2026-11-09`는 `"대출일(YYYY-MM-DD) 이후 날짜를 골라 주세요."`·`changeDueDate` 0번, `2026-11-28` 저장 후 시트 닫힘·`(추정)` 사라짐 | 사전 검증 누락·추정 미해제(E1·E6) |
| LOAN-2-P2 | `due date sheet handles 409 conflict by closing and refreshing list` | #21 `409` / `503` | `"수정"` → `"저장"` | `409`는 시트 닫고 `"이미 바뀐 내용이에요..."` + `listLoans` 재조회, `503`은 시트 유지 + 재시도 가능 | 409 미갱신·503 시트 닫힘(E2·E6) |
| LOAN-2-P2 | `return button asks confirmation and moves loan to returned tab` | 대출 1권 | `"반납->"` → `"취소"` / `"반납->"` → 확인 창 `"반납했어요"` | 확인 창(`"이 책을 반납했나요?"`) 노출, `"취소"` 시 `returnLoan` 0번, 확인 시 `returnLoan` 1번·`"빌린 책"`에서 제거·배너 표시 | 확인창 누락·중복 호출(E8) |
| LOAN-2-P2 | `loans section switches between on_loan and returned tabs with race guard` | `"빌린 책"`·`"지난 대출"`(0건/1건) | 탭 전환 및 빠른 왕복 | `"지난 대출"` 시 `listLoans("returned")` 호출 + `"반납 완료"`·`"아직 반납한 책이 없어요."`, 늦은 응답 폐기 | 탭 섞임·AC-RACE(E7) |
| LOAN-2-P2 | `no hard-coded colors or native date picker in loan-assistant` | — | `src/features/loan-assistant/*.ts(x)` 검사 | `#[0-9A-Fa-f]{3,8}`·`rgb(` 0건, 외부 날짜 라이브러리 import 0건 | 디자인 토큰·의존성 위반(E6) |

---

## LOAN-3 기기 예약 알림·알림 진입

- **담당 역할**: C · **대상 브랜치**: `main`
- **기준 명세서**: 큰 틀 없음 · D 직접 확정(`기본값(Claude)` — 별도 주니어 세부 명세 PR 대기 없음)
- **판**: **D+C 확정판(2026-11-17)** — D 기준선에 열린 칸(알림 권한 요청 시점·화면, 알림 진입 `/loans` 확정, 권한 거부 안내 배너, `notifications.platform.ts` 플랫폼 격리, `now?: Date` 결정적 테스트 지원, 단일 브랜치/PR 규칙, P5 테스트 보강)을 `기본값(Claude)`으로 채워 확정한 판이다.
- **기준선**: `B2` + M1 `LOAN-3` D+C 확정판
- **선행 설계**: 05 §6(기기 예약 알림은 기기, 서버 저장 없음), 06 §2.3 아래 줄(서버 엔드포인트 없음)
- **작성자**: D (시니어)
- **상태**: **계약 확정 — `LOAN-2` 머지 후 별도 기획 대기 없이 구현 가능.**
- **발행 본문 SHA**: `11f0bfaa9e6608ca3305324cde62008777813fb3`

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| T1 | 알림은 **앱이 기기에 직접 예약**한다(서버 작업자·알림함·푸시 없음). 차수는 D-3·D-1·당일 | 확정(C-11) | `기능_배정.md` C절 |
| T2 | 알림 시각은 그 날짜의 **서울 09:00** | 미확인(임시) Q-19 — `기능_배정.md` "LOAN-3 명세에서 D가 정한다" | |
| T3 | 잠금 화면 문구에 **책 제목을 넣지 않는다**: 제목 `"동네한권"`, 본문 D-3 `"반납일이 3일 남았어요"` / D-1 `"반납일이 내일이에요"` / 당일 `"오늘이 반납일이에요"` | 기본값(Claude) · D 확인 대기 | 개인정보 최소화 |
| T4 | 이미 지난 차수는 예약하지 않는다. `#19` 목록을 받을 때마다, 반납·기한 수정 뒤, 앱이 앞으로 올 때 **이 앱이 건 대출 알림을 모두 지우고 다시 건다**(식별자 `loan:<loan_id>:<d3\|d1\|d0>`) | 확정 / 식별자 기본값(Claude) | |
| T5 | 날짜 계산은 서버가 준 `today`와 `due_on`(서울 날짜)으로 한다. 기기 날짜를 쓰지 않는다 | 확정 | PROJECT §3-6 |
| T6 | 로그아웃하면 예약을 모두 지운다(`registerSignOutCleanup`, AUTH-2). AUTH-2 전에는 `TODO(연결): D(AUTH-2)` | 확정 | `기능_배정.md` C절 |
| T11 | **반납 알림 켜기·끄기(2026-11-25 C-90)**: 설정 화면 `"반납 알림"` 스위치, 기기 저장 `localone:loan_reminders:v1`(기본 켜짐). 끄면 그 자리에서 이 앱의 대출 알림(`loan:`)을 모두 지우고, 끈 동안 맞추기(T4)는 권한도 묻지 않고 지우기만 한다(결과 `status: "off"`). 다시 켜면 다음 맞추기부터 다시 건다. 웹은 스위치를 흐리게 | 확인(사용자 2026-11-25) | auth.md G6a |
| T7 | 알림이 오지 않아도 내 대출에서 D-day를 볼 수 있다. 도착을 약속하는 문구를 쓰지 않는다 | 확정 | |
| T8 | **알림 진입 화면**: 기본값 유지 — 알림을 누르면 **`/loans`(대출·반납 탭)**으로 이동한다(`mobile/app/_layout.tsx`의 `# ── [loan-assistant-C] ──` 블록에서 `subscribeNotificationTap(() => router.push("/loans"))` 연결). M1에는 별도 대출 상세 화면이 없으므로 `/loans` `"빌린 책"` 목록으로 바로 진입한다 | 기본값(Claude) 확정 | `기능_배정.md` C절, `mobile/app/_layout.tsx:1-12` |
| T9 | 웹은 기기 예약 알림을 하지 않는다(브라우저 알림 예약이 없다). 웹 화면에 `"알림은 앱에서만 와요"` 한 줄(2026-11-18 C-74 D 개정, 이전 `"알림은 휴대폰 앱에서만 와요"`, 한 줄 고정) | 기본값(Claude) / 문구 확인(D) | C4 |
| T10 | **알림 권한을 묻는 때와 화면(`LoansSection`)**: 앱 첫 실행 시 전역으로 묻지 않고, 로그인한 사용자가 `/loans` `"빌린 책"` 목록에 대출 중인 책이 1권 이상 있을 때 `syncLoanReminders`가 처음 실행되는 시점에 `requestNotificationPermission()`을 1회 요청한다(`LoansSection` 진입·`#19` 성공·기한 수정/반납 뒤·`AppState` `"active"` 복귀 시 동기화). 이미 거부(`denied`)된 상태에서는 매번 시스템 권한 창을 다시 띄우지 않고 `T11` 안내 배너만 보인다. 웹에서는 권한 요청 없이 `"빌린 책"` 상단에 `T9` 문구를 보인다 | 기본값(Claude) | T4·T9, 02 AC-NOTIFY |
| T11 | **권한 거부 안내(`LoansSection`)**: 알림 권한이 거부되면 예약을 시도하지 않고(`scheduled: 0`, 대출 데이터 무변경), `"빌린 책"` 구역 상단에 안내 배너(`cardSurface(theme, { onPanel: true })` 곡률 9, 2026-11-18 C-74 개정 — 이전 `colors.paper`·`radii.card` 18)로 **`"알림을 꺼 두셨어요. 알림이 오지 않아도 내 대출에서 D-day와 연체를 바로 볼 수 있어요."`** + 보조 버튼 **`"알림 설정 열기"`**(`openNotificationSettings()`)를 보인다. 도착을 보장하는 문구는 쓰지 않는다 | 기본값(Claude) | T7, 02 LOAN-05·AC-NOTIFY |

**세부 명세(LOAN-3)에서 정할 것 — D+C 확정판 반영 완료**: 알림 권한을 묻는 때와 화면 = T10, 알림 진입 화면 = T8(`/loans` 확정), 권한 거부 안내 = T11.

#### C2. 엔드포인트 / 주요 함수

서버 엔드포인트 없음(06). 앱 함수(`mobile/src/features/loan-assistant/reminders.ts`, C):

- `syncLoanReminders(loans: Loan[], today: string, now?: Date): Promise<{ scheduled: number; skipped: number; status: "scheduled" | "denied" | "web" }>` — T4·T5·T10
- `clearLoanReminders(): Promise<void>` — T6
- `reminderPlan(loan: Loan, today: string, now?: Date): Array<{ id: string; date: string; body: string }>` — 순수 함수(시험 대상)

#### C3. 화면 문구

T3·T9·T11의 글자 그대로(`"동네한권"`, `"반납일이 3일 남았어요"`, `"반납일이 내일이에요"`, `"오늘이 반납일이에요"`, `"알림은 앱에서만 와요"`, `"알림을 꺼 두셨어요. 알림이 오지 않아도 내 대출에서 D-day와 연체를 바로 볼 수 있어요."`, `"알림 설정 열기"`).

#### C4. 플랫폼 분기 표

| 분기 지점 | 공통 처리 | iOS | Android | 웹 | 모아 둘 곳 | 확인 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 알림 예약·진입·설정 | `scheduleLocal(id, date09KST, title, body)` / `cancelAllLoan()` / `requestNotificationPermission()` / `openNotificationSettings()` / `subscribeNotificationTap(onTap)` | `expo-notifications` 날짜 트리거·응답 구독·`Linking.openSettings` | 같음 + 알림 채널 `loan-reminders` | 아무 일도 안 함(`scheduled: 0`, `status: "web"`) + T9 | `mobile/src/features/loan-assistant/notifications.platform.ts` — **이 계약서가 허용하는 C의 분기 파일 하나**(`_layout.tsx`·`LoansSection.tsx`·`reminders.ts`에 `Platform.OS`·`expo-notifications` 직접 import 금지) | Android 기기에서 시각 맞춰 옴(C) / iOS(D) |

#### C5. 테이블

해당 없음(기기).

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | 동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- |
| T-#1 | 알림 권한 거부 | 예약하지 않음(`scheduled: 0`), `T11` 안내 배너 + `"알림 설정 열기"` 표시 | 대출 무변경 |
| T-#2 | D-1이 이미 지남 | 당일만 예약 | — |
| T-#3 | 반납한 대출 | 예약 없음 | — |
| T-#4 | 같은 목록으로 두 번 맞춤 | 알림 수 그대로(지우고 다시) | 중복 없음 |
| T-#5 | 로그아웃 | 모두 지움 | — |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | `main` 연결 상태 및 TODO |
| :--- | :--- | :--- |
| C LOAN-1·LOAN-2 | `#19` `today`·`items[].due_on`, `LoansSection.tsx` | `LOAN-3`은 `LOAN-2` 머지 뒤 착수 |
| D AUTH-2 | `registerSignOutCleanup` | `origin/main` `ebcb70b` 미구현 — 부르지 않고 `TODO(연결): D(AUTH-2)` |

### 구현 계획

#### P2. 파트 분할과 담당 파일

| 파트 | 브랜치 | 수정/생성 허용 파일(전수) | 완료 시 확인할 항목 |
| :--- | :--- | :--- | :--- |
| `LOAN-3-P1` 기기 예약 알림 | `feat/loan-assistant-LOAN-3` | `mobile/src/features/loan-assistant/reminders.ts`, `mobile/src/features/loan-assistant/notifications.platform.ts`, `mobile/src/features/loan-assistant/LoansSection.tsx`(맞추기·권한 배너 호출), `mobile/app/_layout.tsx`(알림 누름 → `/loans` 구독 한 줄, `# ── [loan-assistant-C] ──` 주석 블록 안), `mobile/app.json`(플러그인), `mobile/package.json`, `mobile/package-lock.json`, `mobile/src/features/loan-assistant/__tests__/reminders.test.ts` | T1~T11, T-#1~#5 |

##### 파트 머리말 — LOAN-3-P1 (Step 하나 = 브랜치 `feat/loan-assistant-LOAN-3` 하나 = PR 하나)

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LOAN-3-P1` |
| 2. 담당 역할 | C |
| 3. 기준선 버전 | B2 + M1 LOAN-3 D+C 확정판 |
| 4. 계약서 커밋 | `11f0bfaa9e6608ca3305324cde62008777813fb3` (LIB-2·LIB-3·LOAN-1~3 발행 본문 커밋) |
| 5. 선행 태스크 | **이 D+C 확정판 발행(별도 주니어 세부 명세 PR 불필요)**, `LOAN-2`(`feat/loan-assistant-LOAN-2`) 머지 |
| 6. 수정 허용 파일 | 위 표 8개 |
| 7. 금지된 결정 | 서버 푸시·알림함 금지. 잠금 화면 책 제목 금지(T3, 바꾸려면 D 확인). `notifications.platform.ts` 밖 `Platform.OS`·`expo-notifications` 직접 import 금지. `ios/`·`android/` 폴더 직접 생성·수정 금지 |
| 8. 완료 조건 | T1~T11 + P5 시험 + 기존 `loans.test.tsx`·`loan-update.test.tsx` 통과 + Android 실기기 알림(iOS는 D `needs-ios`) |
| 9. 검증 명령 | `mobile`에서 `npm ci` → `npx tsc --noEmit` → `npx jest --runInBand src/features/loan-assistant` → `npx expo export --platform web` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

#### P3. 새 라이브러리

| 쪽 | 패키지 | 용도 | 설정 |
| --- | --- | --- | --- |
| 앱 | `expo-notifications` (`npx expo install`) | 기기 예약 알림 | config plugin `expo-notifications`, Android 채널 `loan-reminders`. 웹은 쓰지 않음(T9) |

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LOAN-3-P1 | `plan has d3 d1 d0 at 09:00 KST` | `today 11-16`, `due 11-24` | `reminderPlan` | 11-21·11-23·11-24 09:00+09:00 3개 | 시각·날짜 |
| LOAN-3-P1 | `past reminders are skipped` | `due 11-17` | 같음 | d1(11-16 09:00은 지났으면 제외 — `today`와 현재 시각 기준)·d0만 | 지난 알림 |
| LOAN-3-P1 | `returned loan has no reminders` | `returned` | 같음 | 빈 배열 | |
| LOAN-3-P1 | `sync twice does not duplicate` | 목 스케줄러 | `syncLoanReminders` 두 번 | 예약 수 3 그대로 | 중복 |
| LOAN-3-P1 | `body never contains title` | 제목 "소년이 온다" | 같음 | 본문에 제목 없음 | T3 |
| LOAN-3-P1 | `uses server today not device date` | 기기 날짜 다름 | 같음 | `today` 인자 기준 | T5 |
| LOAN-3-P1 | `web schedules nothing` | 웹 목 | 같음 | `scheduled: 0`, `status: "web"` | T9 |
| LOAN-3-P1 | `permission denied skips scheduling and shows D-day fallback banner` | 권한 거부 목, 대출 1권 | `LoansSection` 동기화 | 예약 0, `T11` 문구(`"알림을 꺼 두셨어요..."`)·`"알림 설정 열기"` 표시, 대출 무변경 | 권한 거부 시 반복 팝업·오류 노출(T10·T11) |
| LOAN-3-P1 | `tapping notification navigates to /loans without Platform.OS in feature code` | 알림 응답 목 | 탭 콜백 + 소스 검사 | `router.push("/loans")`, `reminders.ts`·`LoansSection.tsx`·`_layout.tsx` 내 `Platform.OS`·`expo-notifications` 직접 import 0건 | 플랫폼 분기 누출(T8·C4) |
| LOAN-3-P1 | `sign out clears all loan reminders` | 예약 있음 | `clearLoanReminders()` | `cancelAllLoan` 호출, 예약 0건 | 로그아웃 잔여 알림(T6) |
