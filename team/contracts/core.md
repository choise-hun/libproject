# D 공통 기반 (`core`) 기술 계약서 — 조회 엔진 · 서버 공통 가드 · 앱 공통 기반

> 이 파일은 D가 만들고 **A·B·C가 가져다 쓰는 것**의 계약이다. Step마다 절을 둔다: **SRV-0**(서버 공통 가드), **LIB-0**(공공 데이터 조회 엔진과 06 #7~#15), **APP-0**(앱 공통 부품·화면 경로·지도 어댑터).
> 상태: **첫 판(2026-11-16, D 작성).** 근거: 코드 레포 `개발산출물/결과/STEP2_libtalk_기반이식_판정.md`와 그 §3 정정, `libtalk` `6944ce1` 실제 소스. 구현은 시작하지 않았다.
> `LIB-0`·`APP-0`·`SRV-0`은 계획 §2의 "LIB (조회 엔진 D)"·INIT 몫을 D가 파트로 나눈 **태스크 묶음 이름**이다. 새 사용자 Step·Feature가 아니다(계획 §2 표는 Step 4에서 이름만 더한다).
> 주니어 Claude는 **`### 계약`(C1~C7)만** 읽으면 된다. `### 구현 계획`(P1~P5)은 D 파트의 작업 지시다.

- **담당 역할**: D · **대상 브랜치**: `main`
- **기준 명세서**: 주니어 세부 명세서 없음(D 담당). 근거는 02 LIB-01~07·VISIT-01·NFR-02~05, 05 §3.1·§4·§6, 06 §1·§2.2·§3, `개발산출물/명세/VISIT_LOCAL_D결정.md`, 이 절의 결정 표(K1~K21)
- **기준선**: `B1` + 이 판(**B2 준비, 선언 전**. 선언은 team push 뒤 D가 `개발산출물/기준선.md`에 적는다)
- **선행 설계**: 05 §3.1 `libraries`·`books`·`availability_observations`·`popular_books_cache`·`provider_daily_usage`·`user_profiles` 행, 06 §2.2 7~15행(10행은 2026-11-16 C-63 개정판), 06 §3
- **작성자**: D (시니어)

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

## Pre-flight 5대 관문 (작성 전 확인, 코드 레포 `main` `3b51c69` · `libtalk` `6944ce1`)

| 관문 | 확인한 것 (`file:line`) | 이 계약서의 처리 |
| :--- | :--- | :--- |
| ① 격리·권한·호환 | 사용자 식별 `server/app/auth.py:92-119`(`verify_access_token`), `:140-148`(`get_current_user`). 오류 형식 `server/app/common.py:18-23`. RLS 줄 `server/migrations/versions/0001_users.py:41`. 422 `detail`이 비어 있음 `server/app/main.py:89-91` | #7~#15는 인증 없음(공공 데이터, 06 §2.2). 새 테이블 6개 전부 RLS(정책 0개). 422 `detail`을 필드 이름 문자열로 채운다(SRV-0-P1, DEF-016) |
| ② 동시성·트랜잭션·외부 I/O | `server/app/db.py:16-28`(`run_db`, 503 변환만). `libtalk` `provider_engine.py:663-675`(`_guarded_call`: 상한 예약 트랜잭션 → 트랜잭션 밖 호출 → 저장 트랜잭션), `auth.py:132-144`(`lock_active_user`). 앱 세대 카운터 `mobile/src/auth/AuthProvider.tsx:57` | 외부 호출은 `ProviderEngine`만, `run_db` 밖. 호출 수 예약은 `UPDATE … SET call_count = call_count + 1` 원자 증가. 개인 데이터 쓰기 첫 SQL은 `lock_active_user`(B·C가 부른다). 앱의 늦은 응답 폐기는 `createLatestRunner`(K14) |
| ③ 전제 실재성 | 있는 것: `ApiError` `common.py:11-15`, `now_kst` `:26-32`, `today_kst` `:35-37`, `apiFetch` `mobile/src/auth/apiFetch.ts:72`(토큰 없으면 헤더 없이 보냄 `:17-20`·`:77-81`), `useAuth` `AuthProvider.tsx:253`. **없는 것(이 계약서에서 만듦)**: `server/app/policy.py`, `server/app/services/`, `server/app/routers/`, `mobile/src/theme/`, `mobile/src/lib/`, `get_optional_user`, `lock_active_user`(localone), `registerSignOutCleanup`(AUTH-2 몫) | 없는 심볼은 "이 파트에서 만듦"으로 적고, 만들기 전에는 C7 가짜 값을 쓴다 |
| ④ 담당 파일 충돌 | 열린 PR: #78(B `spec/local-feed-LOCAL-1` Draft), #79(C `spec/book-search-LIB-1b` Draft) — 둘 다 `specs/`만. 코드(`server/`·`mobile/`) PR 0건. `server/app/main.py`는 `# ── [auth-D] ──` 블록(`:50-58`)만 있음 | `main.py`는 기능마다 `# ── [<기능>-<역할>] ──` 블록 안에서만 고친다(아래 P2). 화면 경로 스텁은 D가 만들고 담당자가 자기 파트에서 내용을 바꾼다(K12) |
| ⑤ 승인 게이트 | 06 #10 `q` 추가·#7~#15 D 소유·하단 탭 3개: 사용자(D) 답 2026-11-16, 06 먼저 고침(C-63). 새 라이브러리 3개(`expo-location`·`react-native-webview`·서버 없음)는 P3 | 승인 밖 변경 없음. 05 테이블·핵심 제약은 그대로 옮긴다 |

---

## SRV-0 서버 공통 가드 (B·C의 쓰기·선택 인증이 기대는 함수)

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| S1 | **개인 데이터를 쓰는 모든 `run_db` 함수는 첫 SQL로 `lock_active_user(conn, user.id)`를 부른다.** 행이 없으면 `401 AUTH_NOT_REGISTERED`, `status != 'active'`면 `403 ACCOUNT_WITHDRAWN` | 기본값(Claude) | `계획/하네스_엔지니어링_규칙.md` H-ARCH-11, DEF-014(`libtalk` `d145fe5`). `get_current_user`의 확인은 별도 트랜잭션이라 사이에 탈퇴가 끼면 쓰기가 살아난다 |
| S2 | 선택 인증(06 §1 "선택")은 `get_optional_user`를 쓴다. **헤더가 없을 때만 `None`**이고, 헤더가 있는데 틀리면 `get_current_user`와 같은 오류로 거부한다(조용히 비로그인으로 낮추지 않는다) | 기본값(Claude) | 06 §1 인증 칸, 깨진 토큰을 비로그인으로 바꾸면 "내 공감"이 사라진 것처럼 보임 |
| S3 | 422 `VALIDATION_ERROR`의 `detail`은 문제 필드 이름을 쉼표로 이은 문자열(정렬, 중복 없음). 서비스 코드가 올리는 `ApiError`의 `detail`도 같은 형식이다 | 확정(06 §3 "detail에 필드 이름") | DEF-016(`libtalk` `dbed0a0`). 지금 `main.py:89-91`은 빈 문자열 |
| S4 | 게시물 작성자 표시 이름은 `user_profiles.nickname`. `POST /api/v1/auth/session`이 `users`와 **같은 트랜잭션**에서 없으면 만든다(`이웃-<sub 앞 4자리>`) | 미확인(임시) Q-55 | 05 §3.1 `user_profiles`, 05 §9 추천 ②(LOCAL-1 전 별도 파트), auth.md C7 첫 줄 |

#### C2. 다른 기능이 가져다 쓰는 서버 함수

| 함수 (`server/app/auth.py`) | 시그니처 | 쓰는 곳 | 만드는 파트 |
| :--- | :--- | :--- | :--- |
| `lock_active_user` | `def lock_active_user(conn: Connection, user_id: UUID) -> None` — `SELECT status FROM users WHERE id = :id FOR SHARE` | B `posts.py`(#24·#25·#29·#30), C `loan_plans.py`(#17·#18)·`loans.py`(#20~#22). **트랜잭션 안 첫 SQL** | SRV-0-P1 |
| `get_optional_user` | `async def get_optional_user(request: Request) -> CurrentUser \| None` | B #26·#27·#28 | SRV-0-P1 |
| `ensure_user_profile_if_absent` | `def ensure_user_profile_if_absent(conn: Connection, user_id: UUID) -> None` — `INSERT … ON CONFLICT (user_id) DO NOTHING` | `create_session`(auth.py) 안에서만 | SRV-0-P2 |
| `nickname_of` | `def nickname_of(conn: Connection, user_id: UUID) -> str` — 행이 없으면 `"이웃"`(예외 아님) | B #27 응답 `author.nickname` | SRV-0-P2 |
| `default_nickname_for_user` | `def default_nickname_for_user(user_id: UUID) -> str` → `"이웃-" + str(user_id).replace("-", "")[:4]` | `ensure_user_profile_if_absent` | SRV-0-P2 |

- `CurrentUser`·`get_current_user`·`run_db`·`ApiError`·`now_kst`·`today_kst`는 auth.md AUTH-1 C2 그대로다(바꾸지 않는다).

**P3 세부 (구현 때 정함, 기본값(Claude), 2026-11-19 D 발행)** — C2 표의 경로·상태 코드, C5 표는 그대로, 비어 있던 칸만 채움. Q-47·Q-42·Q-49 임시값 유지(D 2026-11-19):

- **룩 배정 시점:** `#11`이 `look`이 비어 있으면 같은 트랜잭션에서 `assign_look`으로 정해 저장한다(도서관 동기화 코드는 건드리지 않음). 그래서 `#11` 응답 `look`은 사실상 항상 값이 있다(C3 `null` 허용은 그대로, 앱 `warm` 대체도 그대로). 좌표 없는 도서관은 주변 없음으로 보고 고른다.
- **룩 고르기:** P4 골격 그대로 — 반경 5km 직선거리·자기 제외·이미 배정된 곳만 세고, `warm`·`toffee`·`oxford` 중 가장 적게 쓰인 것(동률은 이름순 → 첫 값 `oxford`). `modern`은 세지 않는다. 동시에 두 곳이 배정돼도 규칙이 지켜지게 전역 advisory xact lock(`libraries:look`) + 행 `FOR UPDATE`.
- **`PUT /ops/libraries/{id}/look`** 본문 `{look: "modern" | "auto", reason}`. `modern` = 운영자 지정(`look_assigned_by='operator'`), `auto` = 지금 주변 기준으로 다시 자동(`'auto'`). `warm`·`toffee`·`oxford`를 직접 고르면 `422`. 결과가 지금과 같으면 무변경 `200`(기록 없음), 바뀌면 `moderation_actions`(`look_assign`, `library`, 도서관 id). 없는 도서관 `404`. 응답 `{library_id, look, look_assigned_by}`.
- **서가 테마 본문 (2026-11-23 D Q-47 확정 반영)** (`POST /ops/shelf-themes` · `PUT /ops/shelf-themes/{id}` 같음, PUT은 전체 교체): `{library_id: int | null(키 필수, null = 전체 공통), title(공백 제거 1~40자), starts_on, ends_on(날짜, 둘 다 필수, ends_on ≥ starts_on), isbn13s(서로 다른 ISBN-13, 공통 1~20개·전용 1~3개, 순서 = 책장 순서), priority?: int(선택, 엄격한 정수 1~3·문자열/불리언/null 거부, POST 생략 시 1·PUT 생략 시 기존 값 유지), basis_label?: str | null(선택, 공백 제거 1~40자, C-94 출처 문구 — 책장 둘째 장 오른쪽 기준 문구로 그대로 보인다. POST 생략 = 없음·PUT 생략 시 기존 값 유지·null = 지움), reason}`. 응답 테마에도 `basis_label`이 있다. 모르는 키·형식 오류·범위별 권수 초과(`detail="isbn13s"`) `422`. 책은 쓰기 트랜잭션 전에 LIB-0 엔진 `get_book`으로 확보(없는 ISBN `404`, 제공자 오류는 엔진 그대로). 없는 도서관·없는 테마 `404`.
- **겹침(Z7 "같은 범위·같은 우선순위에서 기간 중첩 금지"):** 같은 범위(`library_id IS NOT DISTINCT FROM`)·같은 `priority`에서 기간이 하루라도 겹치면 `409 THEME_OVERLAP`. 서로 다른 우선순위나 다른 도서관은 같은 기간에 공존 가능. 쓰기는 전역 advisory xact lock(`shelf_themes`)으로 줄 세운다. **POST 연타 멱등:** 겹치는 테마가 하나이고 범위·우선순위·제목·기간·책 순서가 모두 같으면 그 테마를 `200`으로 돌려준다(새로 만들면 `201`). PUT은 자기 자신을 빼고 검사하고, 내용이 같으면 무변경 `200`. 바뀔 때마다 `moderation_actions`(`theme_edit`, `shelf_theme`, 테마 id). 응답 `{id, library_id, title, starts_on, ends_on, priority, books: [Book]}`. 지우기·목록 경로는 없다(끝내려면 PUT으로 `ends_on`을 당긴다).
- **`#31` 페이지(2026-11-25 C-92 3장 체제, 순서 ① → ② → ③, 빈 페이지는 뺌, 각 최대 4권(`SHELF_BOOKS_PER_PAGE`), 세 장 모두 비면 `200 {"pages": []}`):** ① `popular` 제목 「화제의 책」, `basis_label` 「YES24 베스트셀러」(고정, `SHELF_BESTSELLER_LABEL`), LIB-0 K23 `curated_books("bestseller")`(YES24 국내도서 `categoryId=001`, KST 일 1회 캐시 — 성인·비도서·만화 제외는 K23 필터 그대로, 오늘 받지 못하면 오래된 캐시를 씀, 캐시도 없으면 뺌) 상위 최대 4권. 도서관과 무관한 전국 목록이라 모든 도서관에 같다. ② `theme` 제목 = 테마 이름, `basis_label` = 테마의 `basis_label`(C-94, 없으면 `null`), 오늘 활성인 테마를 전용 → 공통, 각 범위 내 `priority ASC, id ASC` 순으로 평가해 해당 도서관의 유효 소장 스냅샷(72시간 TTL, 배치 `sync-theme-holdings` 적재)에 확인된 책이 전용 1권 이상·공통 2권 이상인 첫 테마에서 등록 순서대로 최대 4권(충족 테마 없으면 뺌) — 현행 그대로. ③ `recent_reads` 제목 「요즘 사람들이 읽고 간 책」, `basis_label` = 캐시 `period_label`(예 「정독도서관 · 최근 30일 대출」), LIB-0 `popular_books`(정보나루 `loanItemSrchByLib`, `POPULAR_PERIOD_DAYS = 30`, 엔진, 트랜잭션 밖)의 **도서관 범위 상위 20개**에서 만화 분류명(`popular_books_cache.provider_class_name`) 및 운영 제외 정책(ISBN·시리즈 제목·제목 앞부분)을 걸러낸 뒤 적격 도서 최대 4권(전국 대체·제공자 실패·전부 제외 시 뺌, 오래된 캐시는 씀). 30일 데이터가 없는 도서관도 전국 폴백 없이 이 장만 뺀다(정보나루 매뉴얼 v20260620 30쪽 "최소 3개월" 주석은 알고 30일 유지, `hotTrend`는 `libCode` 없는 전국 API라 쓰지 않음, `kdc`에는 만화 코드가 없어 후처리 필터 유지). **앱 반납 집계(`library_return_stats`)는 #31에서 더 이상 읽지 않는다**(이전 ① 「요즘 사람들이 읽은 책」은 Q-49 보류로 데이터가 쌓이지 않아 항상 빠졌다 — 표와 #22 쓰기 스위치는 그대로). `kind` 세 값의 이름은 그대로 두고 뜻만 바뀐다(이전: `recent_reads`=반납 집계, `popular`=도서관 대출 순위 — 2026-11-23 Q-47 판). 책은 core `Book` 네 칸(`isbn13`·`title`·`author`·`cover_url`)만. 없는 도서관 `404`. `#9`는 이번 개정에 포함하지 않는다.

#### C3. 요청·응답 필드

| 구분 | 필드/키 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 422 응답 | `error.detail` | `str` | Y | 예: `"lat,lng"`. 필드 위치(`loc`)의 마지막 요소 이름. 본문 전체 오류면 `"body"` |
| `POST /auth/session` 응답 | (변경 없음) | — | — | auth.md C3 그대로. `user_profiles` 행이 생겨도 응답 필드는 늘지 않는다 |

#### C4. 플랫폼 분기 표

해당 없음: 서버 함수만.

#### C5. 테이블

**`user_profiles`** — 역할: 남에게 보이는 표시 이름 · 소유자 컬럼: `user_id` · 담당 마이그레이션: SRV-0-P2에서 만듦(`NNNN_user_profiles.py`, 번호는 머지 순서)

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `user_id` | `uuid` | 아니오 | 없음 | PK, FK → `users.id` | 소유자 (05 §3.1) |
| `nickname` | `text` | 아니오 | 없음 | CHECK `char_length(btrim(nickname)) BETWEEN 1 AND 40` | 처음에는 `이웃-xxxx` (S4, Q-55) |
| `updated_at` | `timestamptz` | 아니오 | `now()` | — | |

| 삭제 동작 | 값 |
| :--- | :--- |
| 이 테이블의 행을 지울 때 | 지우지 않는다. 탈퇴 때 익명화(`nickname = '탈퇴한 이웃'`)할지 지울지는 AUTH-3 계약서(Q-23) |
| 부모(`users`)가 지워질 때 | `NO ACTION`(05 §0 공통 규칙, AUTH-3 전까지) |
| 허용하지 않는 값 | 빈 이름·41자 이상 → CHECK 거부(앱 경로 없음, 시험 `test_user_profiles_nickname_check`) |
| 행 수준 보안(RLS) | `ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY`, 정책 없음 + `test_user_profiles_rls_enabled` |

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | HTTP / `code` | 동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| S-#1 | 쓰기 트랜잭션 안에서 `users` 행 없음 | `401` / `AUTH_NOT_REGISTERED` | 앱 `apiFetch`가 등록 뒤 한 번 재시도(auth.md C2) | 쓰려던 행 0 |
| S-#2 | 쓰기 트랜잭션 안에서 `status = 'withdrawn'`(탈퇴와 경합 포함) | `403` / `ACCOUNT_WITHDRAWN` | `"탈퇴한 계정이에요."` | 쓰려던 행 0(롤백) |
| S-#3 | 선택 인증에 깨진·만료 토큰 | auth.md C6 #2·#3·#4·#5·#6과 같음 | 같음 | 무변경 |
| S-#4 | 요청 형식 오류 | `422` / `VALIDATION_ERROR`, `detail`=필드 이름 | `"요청 형식이 올바르지 않아요."` | 무변경 |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 함수/데이터 | 상대 머지 전 쓸 가짜 값 모양 |
| :--- | :--- | :--- |
| B·C → SRV-0-P1 | `lock_active_user` | 머지 전: 같은 이름의 함수를 자기 파일에 두지 않는다. 쓰기 함수 첫 줄에 `# TODO(연결): D lock_active_user`를 달고, 시험은 `get_current_user` override(auth.md C7)로 돌린다. 머지 뒤 한 줄로 바꾼다 |
| B → SRV-0-P1 | `get_optional_user` | 머지 전: `app.dependency_overrides[get_optional_user] = lambda: None`(비로그인) 또는 사용자 A(`CurrentUser(id=UUID("00000000-0000-4000-8000-00000000000a"), session_id=None)`) |
| B → SRV-0-P2 | `nickname_of` | 머지 전: `"이웃-0000"` 고정 + `TODO(연결): D` |
| D AUTH-3 | 탈퇴 정리 대상 | 이 계약서의 `user_profiles`와 B·C 계약서 C5의 테이블을 AUTH-3 계약서가 모은다(H-ARCH-08) |

### 구현 계획

#### P1. 확인한 기존 코드 전제

| 참조 대상 | 실제 경로와 줄 | 재사용할 심볼 |
| :--- | :--- | :--- |
| 오류 | `server/app/common.py:11-23` | `ApiError`, `error_response` |
| 422 처리기 | `server/app/main.py:89-91` | 여기서 `detail`을 채운다 |
| 사용자 조회 | `server/app/auth.py:122-148` | `select_user`, `get_current_user` |
| 로그인 등록 | `server/app/auth.py:152-170` | `create_session`의 `tx` 안에 `ensure_user_profile_if_absent` 한 줄 |
| 이식 원본 | `libtalk` `server/app/auth.py:132-144`(`lock_active_user`), `:154-174`(닉네임), `server/app/main.py:108-113`(422 detail) | 그대로 옮긴다. `to_regclass` 가드는 **넣지 않는다**(이 레포는 마이그레이션이 먼저 머지된다) |
| 시험 정리 | `server/tests/conftest.py:59-68` | `TRUNCATE TABLE users CASCADE`가 `user_profiles`도 비운다 |

#### P2. 파트 분할과 담당 파일

| 태스크 | 브랜치 | 수정/생성 허용 파일(전수) | 검증할 행동 |
| :--- | :--- | :--- | :--- |
| `SRV-0-P1` 쓰기 잠금·선택 인증·422 필드 | `feat/core-SRV-0-part1` | `server/app/auth.py`, `server/app/main.py`, `server/tests/test_auth_guards.py` | S1~S3 / S-#1~#4 |
| `SRV-0-P2` 작성자 표시 이름 | `feat/core-SRV-0-part2` | `server/migrations/versions/NNNN_user_profiles.py`, `server/app/auth.py`, `server/tests/test_user_profiles.py` | S4 / C5 / 등록 때 1행·재등록 그대로·RLS |

##### 파트 머리말 — SRV-0-P1

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `SRV-0-P1` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `82fb574fb59d4a73beabcbf4b77fa200998a5852` (본문 커밋) |
| 5. 선행 태스크 | 없음 |
| 6. 수정 허용 파일 | 위 표 3개 |
| 7. 금지된 결정 | 새 오류 코드·새 엔드포인트 금지. `get_current_user` 동작 변경 금지 |
| 8. 완료 조건 | S1~S3, S-#1~#4, P5 SRV-0-P1 시험 통과 |
| 9. 검증 명령 | 루트 `docker compose up -d --wait db` → `server`에서 `APP_ENV=test python -m uv run alembic upgrade head` → `APP_ENV=test python -m uv run pytest -W error` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계. 실행 명령·대상 revision·실제 출력 |

##### 파트 머리말 — SRV-0-P2

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `SRV-0-P2` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `82fb574fb59d4a73beabcbf4b77fa200998a5852` (본문 커밋) |
| 5. 선행 태스크 | 없음(LIB-0-P1과 마이그레이션 번호가 겹치면 나중에 머지되는 쪽이 올린다) |
| 6. 수정 허용 파일 | 위 표 3개 |
| 7. 금지된 결정 | 닉네임 바꾸는 엔드포인트 금지(06 §2.1). `POST /auth/session` 응답 필드 추가 금지 |
| 8. 완료 조건 | S4, C5 전 컬럼·제약·RLS, P5 SRV-0-P2 시험 통과 |
| 9. 검증 명령 | SRV-0-P1과 같음 + `alembic downgrade -1 && alembic upgrade head` |
| 10. 보고 형식 | 위와 같음 |

#### P3. 새 라이브러리

| 쪽 | 패키지 | 용도 | 설정 |
| --- | --- | --- | --- |
| 서버 | 없음 | — | — |

#### P4. 핵심 흐름 골격

```python
# server/app/auth.py (SRV-0-P1) — 쓰기 잠금과 선택 인증
def lock_active_user(conn: Connection, user_id: UUID) -> None:
    row = conn.execute(text("SELECT status FROM users WHERE id = :id FOR SHARE"), {"id": user_id}).first()
    if row is None:
        raise ApiError(401, "AUTH_NOT_REGISTERED", MSG_NOT_REGISTERED)
    if row.status != "active":
        raise ApiError(403, "ACCOUNT_WITHDRAWN", MSG_WITHDRAWN)

async def get_optional_user(request: Request) -> CurrentUser | None:
    if request.headers.get("authorization") is None:
        return None                      # 헤더가 없을 때만 비로그인
    return await get_current_user(request)  # 있으면 같은 검증·같은 오류(S2)

# 다른 기능의 쓰기 함수 모양(B·C가 따른다)
def tx(conn: Connection) -> Row:
    lock_active_user(conn, user.id)      # 첫 SQL (S1)
    ...                                  # 소유자 조건 user_id = :uid 를 모든 SQL에
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SRV-0-P1 | `test_lock_active_user_rejects_withdrawn` | `status='withdrawn'` 사용자 | 시험 전용 쓰기 함수에서 `lock_active_user` | `ApiError(403, ACCOUNT_WITHDRAWN)`, 쓰려던 시험 행 0 | 상태 확인 누락 |
| SRV-0-P1 | `test_lock_active_user_missing_user_is_401` | 행 없음 | 같음 | `401 AUTH_NOT_REGISTERED` | 없는 사용자 통과 |
| SRV-0-P1 | `test_withdraw_during_write_blocks_write` | 연결 2개: ① `UPDATE users SET status='withdrawn'` 커밋 전 대기 ② 쓰기 시작 | ① 커밋 → ② 진행 | ②가 403, 시험 행 0 | `FOR SHARE` 누락(동시성) |
| SRV-0-P1 | `test_optional_user_none_without_header` | 헤더 없음 | 시험 경로 | `None` | — |
| SRV-0-P1 | `test_optional_user_rejects_bad_token` | 깨진 토큰 | 같음 | `401 AUTH_INVALID`(None 아님) | 깨진 토큰을 비로그인으로 낮춤 |
| SRV-0-P1 | `test_validation_detail_lists_fields` | 필수 쿼리 둘 빠진 시험 경로 | GET | `422`, `detail == "a,b"` | DEF-016 재발 |
| SRV-0-P2 | `test_session_creates_profile_once` | 새 사용자 | `POST /auth/session` 두 번 | `user_profiles` 1행, `nickname` = `이웃-` + 4자 | 중복 생성·누락 |
| SRV-0-P2 | `test_session_rollback_leaves_no_profile` | `users` INSERT 뒤 예외 주입 | `POST /auth/session` | `users`·`user_profiles` 모두 0행 | 다른 트랜잭션에서 생성 |
| SRV-0-P2 | `test_user_profiles_nickname_check` | — | 빈 이름 INSERT | `IntegrityError` | CHECK 누락 |
| SRV-0-P2 | `test_user_profiles_rls_enabled` | — | `pg_class`·`pg_policies` 조회 | `relrowsecurity = true`, 정책 0 | RLS 누락 |

---

## LIB-0 공공 데이터 조회 엔진과 06 #7~#15 (D가 만들고 A·B·C가 쓴다)

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| K1 | **06 #7~#15의 조회 엔진과 라우터는 모두 D가 만든다**(`server/app/services/provider_engine.py`, `server/app/routers/books.py`, `server/app/routers/libraries.py`). C는 이 엔드포인트를 부르는 화면과 #16~#22를 만든다 | 확인(사용자 D, 2026-11-16) | 06 §2.2 머리 "D가 만들고 C·A·B가 쓴다". `libtalk` `59e4464`(Owner: C)·H-GIT-05와 다름 → STEP2 §3 R3 |
| K2 | #10에 **`q`(도서관 이름 일부)**를 더한다. `lat`·`lng`(`radius_km`) / `dtl_region` / `q` 셋 중 정확히 하나 | 확인(사용자 D, 2026-11-16, C-63) | VISIT-1 결정 1("지역·도서관 이름을 치면"), 06 §2.2 아래 줄 "지역은 앱 표" |
| K3 | #10 목록의 각 도서관에 **오늘 상태 `today`와 동네 이름 `area_label`**을 넣는다 | 기본값(Claude) | VISIT-1 결정 2(목록 "이름 · 동 · 오늘 운영시간/휴관"), 큰 틀 결정 9 보완(휴관 핀), VISIT-1b 예외 #5("거리 대신 동 이름") |
| K4 | `area_label`은 `address`에서 처음 나오는 `동`·`읍`·`면`·`가`로 끝나는 낱말(정규식 `\S+(동\|읍\|면\|가)(?=\s\|$)`의 첫 일치). 없으면 `null` — 앱은 그때 `address`를 줄여 보인다 | 기본값(Claude) | 제공자에 동 필드가 없다(`libtalk` `LibraryRow`에 없음) |
| K5 | 휴관·운영시간 계산: `closed_text`에서 오늘(서울 날짜)이 휴관인지 계산한다. **모르면 `is_closed = null`, `holiday_unchecked = true`**(단정하지 않음). `is_closed === true`이면 `hours_text = null`. `false`·`null`이면 현재 요일 문법과 시각 범위로 서울 오늘에 맞는 첫 유효 시간 조각을 반환하고, 없으면 `null`이다(2026-11-23 D). 원문은 #11에 그대로 준다 | 확정(Q-22) · 계산 규칙 기본값(Claude) | `libtalk` `routers/libraries.py:70-147`(`closed_today`·`today_hours`) |
| K6 | #12~#14 결과의 도서관에 `tel`·`area_label`·`today`를 넣는다 | 기본값(Claude) | book-search 큰 틀 결정 7(주소·전화)·8(휴관일) |
| K7 | 지도 핀과 "내 주변" 목록은 **반경 안 도서관만**이다. 반경 밖은 "이 지역에서 다시 찾기"·"도서관 찾기"로 본다 | 미확인(임시) Q-51 ④ | 06 #10 "핀과 목록에 같은 반경" |
| K8 | M1의 #9는 **항상 인기 도서**다(서가 테마 표가 없다). 요청에 `kind`를 두지 않고 응답 `kind`는 `"popular"` 고정, `theme`은 `null` | 기본값(Claude) | 05 §6 "서가 테마: M1에는 표가 없다", STEP2 §1.2 `_active_theme` 편차 |
| K9 | 도서관별 인기 도서를 못 받으면 전국으로 대체하고 응답 `scope`를 `"national"`로, `basis_label`에 기준을 적는다 | 확정(기능_배정 C절 "없으면 전국으로 대체하고 기준 표시") | 02 LIB-01 |
| K10 | 도시 전체 소장 조회(#13)는 그 시군구의 도서관마다 소장 조회를 하고 **요청당 40곳까지만** 부른다. 넘는 곳은 `holding = loanable = "unknown"`, `fallback_reason = "limit"` | 기본값(Claude) · 호출량 실측 미확인(임시) Q-18 | `libtalk` `provider_engine.py:807-884`. 모호점 기록의 `libSrchByBook` 한 번 조회는 LIB-2 실측 뒤 엔진 안에서만 바꾼다(응답 모양은 그대로) |
| K11 | 외부 조회가 실패해도 소장·대출은 **`unknown`이고 `no`로 저장·응답하지 않는다.** 상한·실패는 캐시가 있으면 캐시(`basis = "stale"`), 없으면 `unknown`(`basis = "none"`) | 확정(AC-UNKNOWN, H-ARCH-06) | 06 §1 "외부 조회 실패" |
| K12 | 정책 수치는 `server/app/policy.py` 한 곳: 정보나루 일 21,000(`확정`), 카카오 책 검색 일 17,500(카카오 한도 미확인, C-66)·카카오 page 50까지·호출 시간 초과 5초·동시 8·요청당 40·응답 2,000,000바이트·검색어 100자·검색 20건·추천 20권·도서관 이름 찾기 20곳·이름 찾기 30자·책 소개 2,000자(`기본값(Claude)`). **LIB-0-P1이 05 §11에 `기본값(Claude)` 행을 먼저 더하고 구현한다** | 확정 / 기본값(Claude) | H-DOC-04, STEP2 §3 R4 |
| K21 | `Book`에 **책 소개 `description`과 출판 연도 `pub_year`**를 더한다(#7·#8·#9 응답, `books` 컬럼). 소개는 제공자 원문에서 HTML 태그를 없애고 앞뒤 공백을 지운 글을 2,000자에서 자른다. 연도는 카카오 `datetime`(ISO 8601) 앞 4자리(C-66, 이전 네이버 `pubdate`), 정보나루는 `publication_year`. 없거나 숫자가 아니면 `null`. 이미 저장된 책은 다음 조회 때 채운다(`ON CONFLICT (isbn13) DO UPDATE`) | 확인(사용자 D, 2026-11-16, C-64) | LIB-1 결정 1(1열 목록 "출판사·연도")·결정 2(책 소개는 상세 맨 아래), `specs/book-search/세부/LIB-1.md` `af1d822` |
| K22 | **책 검색·상세·표지 제공자는 카카오 책 검색**(`GET https://dapi.kakao.com/v3/search/book`, `Authorization: KakaoAK {REST API 키}`). #7은 `start`(1·21·41…)를 `page=(start-1)/20+1`·`size=20`으로 바꾸고 `meta.is_end`·`pageable_count`로 다음 쪽을 정한다(page 50 넘으면 빈 결과). #8은 `target=isbn`. 표지 `thumbnail`이 빈 문자열이면 `cover_url = null`, 저자는 `authors` 배열을 `, `로 잇는다. 응답 모양·경로는 그대로이고 `source` 값만 `kakao` | 확인(사용자 D, 2026-11-18, C-66) | 네이버 개발자센터 사용 API 목록에 "검색"이 없음(사용자 확인). [카카오 검색 개발 가이드](https://developers.kakao.com/docs/latest/ko/daum-search/dev-guide) |
| K23 | **YES24 큐레이션·구매 직링크(C-81, 2026-11-24 D, Y-4 A안)**: ① 인증 HTTP 헤더 `X-Api-Key`만(쿼리 방식 `401 AUTH_001`), 실측 일 20,000·초당 10 → 앱 상한 `YES24_DAILY_LIMIT = 14_000`, 호출 간격 0.2초. 키는 `YES24_API_KEY`(서버 전용), 주소 `YES24_API_BASE_URL`(기본 `https://apis.yes24.com/v1`) ② **#9 전국(`library_id` 없음) 기본은 YES24 스테디셀러**(`categoryId=001` 상위 100권 1회 조회 → 성인(`adultYn="Y"`)·비도서·무효 ISBN 제외 → 20권, `curated_books_cache`, `basis_label` `"YES24 스테디셀러 · 국내도서"`). 실패·키 없음이면 정보나루 전국 인기로 폴백, 둘 다 오래됐으면 YES24 stale 유지. 선택 쿼리 `source: auto\|yes24_steady\|yes24_bestseller\|library_loan`(기본 `auto`, 잘못된 값 `422 detail="source"`). `library_id` 지정 요청은 현행 그대로(K9) ③ **#15**: `GET /v1/goods/itemDetail?searchType=ISBN13&query=` 응답 `items[0].isbn13 == 요청`·`goodsType ∈ {도서, 만화}`·`itemStatus ∈ {판매중, 예약판매}`·`link`가 `https://www.yes24.com/`로 시작할 때만 `kind = "product"`(상품 URL, `book_purchase_links` 14일 캐시). 그 밖·오류·한도·키 없음은 항상 `200` + `kind = "search"` ④ 약관: 섹션 단위 출처 표기 1회(`출처: YES24`), 상품 상세 연결, 재배포·영구 축적 금지, 표지는 `cover`만, 가격·재고 미저장 ⑤ `books.source`에 `yes24` 추가, 기존 서지는 `COALESCE`로 보존 | 확정(사용자 D, 2026-11-24, C-81). **원 발행 커밋 `cb25a44`는 원격에 반영되지 않아 이 판에서 코드 레포 `개발산출물/명세/YES24_1단계_실측_및_계약개정안.md` §4로 다시 썼다** | 코드 레포 `0026_yes24_curated.py`, `provider_engine.py` `purchase_link`·`curated_books`, PR #301·#302 |
| K24 | **여러 ISBN 소장 일괄 조회 엔진 `bulk_availability`(Y-6, C-84, 2026-11-24 D)** — `book-search.md` LIB-3b `#70`이 쓴다. ① 오늘(서울) `bookExist` 관측이 있는 (도서관, ISBN) 쌍은 그 값을 먼저 쓴다 ② **소장 1차**: ISBN마다, 주변 도서관의 서로 다른 `region_code`(시·도 2자리)마다 `libSrchByBook`(`holdings_page`, 페이지 100)을 끝 페이지까지 부르고 `sync_theme_holdings`와 같은 페이지 무결성 검사를 한다. 다 받으면 목록에 있는 곳 `holding="yes"`(`loanable="unknown"`), 없는 곳 `holding="no"`. 중간 실패·한도면 그 ISBN·지역의 미확정 쌍은 전부 `unknown`(일부 페이지로 `no` 단정 금지). 모르는 도서관 코드는 무시. 이 결과는 요청 안에서만 쓰고 저장하지 않는다 ③ **대출 가능 2차**: 임시 순위(소장 권수 ↓ → 거리 ↑ → ID ↑) 앞에서부터 `holding="yes"`·`loanable="unknown"` 쌍을 `bookExist`로 부르고 성공은 `_store_observations`로 저장(하루 1회 규칙 그대로) ④ **예산**: ②의 페이지 호출과 ③을 합쳐 요청당 `AVAILABILITY_MAX_CALLS_PER_REQUEST`(40)·동시 `AVAILABILITY_MAX_CONCURRENCY`(8), 일 한도는 `_guarded_call("data4library", 21,000)`. 넘는 쌍 `fallback_reason="limit"`, 제공자 오류 `provider_error`, 미설정 `not_configured` ⑤ **최종 순위**: `holding_count ≥ 1`만, 소장 권수 ↓ → 대출 가능 권수(`loanable="yes"`만) ↓ → 거리 ↑(없으면 뒤) → ID ↑로 최대 3곳, 반환은 거리 ↑(없으면 뒤) → ID ↑. 외부 호출은 트랜잭션 밖(K11·H-ARCH-03) | 확정(사용자 D, 2026-11-24) · `libSrchByBook` 데이터 기준일 `미확인(임시)`(전날 기준으로 보고 오늘 `bookExist` 우선) | 코드 레포 `개발산출물/명세/Y-6_계약개정안.md` §2.2, `provider_engine.py` `holdings_page`·`sync_theme_holdings` |
| K25 | **내 설정 `#71`(2026-11-25 C-90)**: `GET /api/v1/me/settings` → `{"club_notices": bool}`, `PATCH /api/v1/me/settings` 본문 `{"club_notices": bool}`(그 밖 칸·빈 본문 422, 필수 인증, 본인만, `lock_active_user`, 프로필 행이 없으면 만든다). DB `0028_user_settings`: `user_profiles.club_notices boolean NOT NULL DEFAULT true`(downgrade는 칸 삭제). `add_inbox_items`는 종류가 `club_*`이면 `club_notices = false`인 수신자를 뺀다(프로필 행 없음 = 켜짐). `moderation`은 늘 넣는다. 이미 받은 안내는 그대로, 다시 켜면 그다음 안내부터 | 확인(사용자 2026-11-25 "모임 안내 받기") | auth.md G6a |
| K26 | **카카오 책 표지 원본(2026-11-25 C-91)**: 카카오 책 검색 `thumbnail`은 120×174 축소본이라 상세·게시물에서 깨져 보였다 → `kakao_original_cover`가 `https://searchN.kakaocdn.net/thumb/...?fname=<tN.daumcdn.net 주소>`를 원본 `https://tN.daumcdn.net/...`(실측 458×668)로 바꿔 `books.cover_url`에 저장. `fname`이 다음(daumcdn) 이미지가 아니면 그대로. 이미 저장된 값은 데이터 마이그레이션 `0029_kakao_original_covers`가 `books.cover_url`과 표지형 게시물 `posts.image_value`를 같은 규칙으로 바꾼다(downgrade 없음 — 원본도 유효한 표지 주소). 이미지는 복사하지 않는다(05 §3.1 그대로) | 확인(사용자 2026-11-25 "더 높은 화질 검토") | 실측: 축소본 120×174, 원본 458×668, 다른 R 크기 요청은 실패 |

#### C2. 엔드포인트 / 주요 함수

| 메서드·경로 | 인증 | 성공 | 날짜 형식 | 목록 페이지·정렬 | 연타·재시도 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/books/search?q=&start=` (#7) | 없음 | `200` | — | `start`(1부터) 20건씩, 제공자 순서. 다음이 없으면 `next_start = null` | 읽기만. 같은 요청은 캐시·제공자에서 같은 결과 |
| `GET /api/v1/books/{isbn13}` (#8) | 없음 | `200` | — | N/A | 읽기만. 처음 본 책은 `books`에 저장(같은 ISBN은 한 행, `ON CONFLICT (isbn13) DO UPDATE`) |
| `GET /api/v1/books/recommendations?library_id=&source=` (#9) | 없음 | `200` | `fetched_at` ISO 8601 `+09:00` | 최대 20권, 순위 오름차순 | 읽기만. 전국은 서울 날짜가 바뀌면, 도서관별은 3일 지나면 다시 받음. 전국 기본 출처는 YES24 스테디셀러(K23) |
| `GET /api/v1/libraries?lat=&lng=&radius_km=` / `?dtl_region=` / `?q=` (#10) | 없음 | `200` | `today.date` `YYYY-MM-DD`(서울) | 주변: 거리 오름차순·동률 `id` 오름차순, 전부 / 시군구: `name`·`id` 오름차순, 전부 / 가까운 N곳(`?lat=&lng=&nearest=1..10`, C-96): 반경과 상관없이 거리 오름차순·동률 `id`, `mode="nearest"`, `radius_km=null` / 주변 방식은 `radius_km` 2·3·5(C-96: 2 추가, 생략 3)이고 반경 안이 비면 응답 `nearest`에 가장 가까운 1곳(그 밖에는 `null`) / 이름: 공백으로 나눈 단어가 모두 이름 또는 주소에 들어 있는 곳(2026-11-26), 순서는 공백 뺀 검색어로 이름 시작 → 이름에 포함 → 그 밖, 이름에 맞은 단어 수 내림차순, 이름 길이 오름차순, `name`·`id` 오름차순, 최대 20곳 | 읽기만(외부 호출 없음) |
| `GET /api/v1/libraries/{library_id}` (#11) | 없음 | `200` | 위와 같음 | N/A | 읽기만 |
| `GET /api/v1/books/{isbn13}/availability?scope=nearby&lat=&lng=&radius_km=` (#12) | 없음 | `200` | `checked_at`·`observed_at` ISO `+09:00`, `data_date` `YYYY-MM-DD` | 거리 오름차순·동률 `id` | 읽기만. 같은 (도서관, 책)은 서울 날짜 하루 한 번만 제공자 호출(`availability_observations` PK) |
| `GET /api/v1/books/{isbn13}/availability?scope=city&dtl_region=` (#13) | 없음 | `200` | 위와 같음 | `name`·`id` 오름차순 | 위와 같음 |
| `GET /api/v1/books/{isbn13}/availability?library_id=` (#14) | 없음 | `200` | 위와 같음 | 1곳 | 위와 같음 |
| `GET /api/v1/books/{isbn13}/purchase-link` (#15) | 없음 | `200`(항상) | — | N/A | 읽기만. 직링크 캐시(14일)가 없으면 YES24 `itemDetail` 1회(K23), 실패는 `search` 폴백 |

서버 주요 함수(`server/app/services/provider_engine.py`, LIB-0-P1~P3에서 만듦 — `libtalk` 같은 이름·시그니처):

- `isbn13_is_valid(value: str) -> bool` · `normalize_isbn(raw: str | None) -> str | None`(10자리 → 13자리) · `https_cover(url: Any) -> str | None`
- `get_library(conn: Connection, library_id: int) -> LibraryRow | None` · `libraries_nearby(conn: Connection, lat: float, lng: float, radius_km: float) -> list[tuple[LibraryRow, float]]` · `libraries_nearest(conn: Connection, lat: float, lng: float, limit: int) -> list[tuple[LibraryRow, float]]`(C-96, 반경 없이 거리순 limit곳) · `libraries_in_region(conn: Connection, dtl_region_code: str) -> list[LibraryRow]`(2026-11-20 D "하위 구 합치기": 끝자리가 0인 코드는 앞 4자리가 같은 구 코드 도서관도 함께 — 수원 `31010` → `31011~31014`. 구·군 코드는 자기 것만. 응답 모양 그대로) · **`libraries_by_name(conn: Connection, q: str, limit: int) -> list[LibraryRow]`(새로 만듦. 2026-11-26: `q`를 공백으로 나눠 단어마다 `name` 또는 `address` `ILIKE '%단어%'`(AND), `%`·`_`·`\`는 이스케이프. 이전 `name ILIKE '%q%'`는 "광주 중앙"처럼 공백 있는 검색어가 0건이고, 흔한 단어는 바이트 이름순 20곳에 잘렸다)**
- `live_check_link(library: LibraryRow, isbn13: str) -> tuple[str | None, str | None]`
- `class ProviderEngine`: `async search_books(query: str, start: int) -> SearchResult` · `async get_book(isbn13: str) -> BookRecord` · `async find_book_quietly(isbn13: str) -> BookRecord | None`(B #24가 쓴다: 못 찾거나 제공자 실패면 `None`, 예외 없음) · `async popular_books(library: LibraryRow | None) -> PopularResult` · `async availability(isbn13: str, libraries: Sequence[LibraryRow]) -> list[AvailabilityItem]` · `async bulk_availability(isbn13s: Sequence[str], libraries: Sequence[tuple[LibraryRow, float | None]]) -> BulkAvailabilityResult`(K24, `book-search.md` #70이 쓴다) · `async purchase_link(isbn13: str) -> PurchaseLinkResult`·`async curated_books(...)`(K23) · `async sync_libraries(dtl_region_codes: Sequence[str], page_size: int = 100) -> dict[str, int]`
- 앱 시작 때 `app.state.provider_engine = ProviderEngine(engine, build_providers(settings))`. 라우터·다른 기능은 `request.app.state.provider_engine`만 쓴다. **다른 기능의 라우터에 `httpx`·`requests`·`urllib` import 금지**(H-ARCH-07).

#### C3. 요청·응답 필드

**공통 모양** (앱 타입은 `mobile/src/lib/publicApi.ts`에 같은 이름으로 둔다, APP-0-P1)

| 모양 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| `Book` | `isbn13` | `str` (13자리 숫자) | Y | |
| `Book` | `title` | `str` | Y | |
| `Book` | `author` | `str \| null` | Y | |
| `Book` | `publisher` | `str \| null` | Y | |
| `Book` | `cover_url` | `str \| null` | Y | `https://`만. `http://`는 서버가 바꿔 준다. 이미지는 복사하지 않는다(05 §3.1) |
| `Book` | `source` | `"kakao" \| "naver" \| "data4library" \| "yes24" \| "manual"` | Y | `naver` = C-66 전에 저장된 책(새로 저장하지 않음). `yes24` = K23 큐레이션으로 처음 저장된 책(화면은 책 정보에 `출처: YES24` 한 번) |
| `Book` | `description` | `str \| null` | Y | 책 소개(태그 없앤 글, 최대 2,000자). 없으면 `null`(K21) |
| `Book` | `pub_year` | `int \| null` | Y | 출판 연도 4자리. 없으면 `null`(K21) |
| `Today` | `date` | `str (YYYY-MM-DD, KST)` | Y | 서버 서울 오늘 |
| `Today` | `is_closed` | `bool \| null` | Y | `null` = 계산 못 함(K5) |
| `Today` | `hours_text` | `str \| null` | Y | 서울 오늘의 유효한 시각 범위. 휴관 확정 또는 오늘 시간 파싱 불가면 `null`. 휴관 여부를 몰라도 시간이 유효하면 반환 |
| `Today` | `holiday_unchecked` | `bool` | Y | 휴관 원문을 해석하지 못함 |
| `LibrarySummary` | `id` | `int` | Y | `libraries.id` |
| `LibrarySummary` | `name` | `str` | Y | |
| `LibrarySummary` | `address` | `str \| null` | Y | |
| `LibrarySummary` | `latitude`, `longitude` | `float \| null` | Y | 둘 다 있거나 둘 다 `null` |
| `LibrarySummary` | `dtl_region_code` | `str \| null` | Y | 정보나루 시군구 5자리 |
| `LibrarySummary` | `area_label` | `str \| null` | Y | K4 |
| `LibrarySummary` | `distance_m` | `int \| null` | Y | 주변 조회에서만 숫자(반올림 미터), 그 밖은 `null` |
| `LibrarySummary` | `today` | `Today` | Y | K3 |
| `LiveCheck` | `url` | `str` | Y | `https://`·`http://`로 시작 |
| `LiveCheck` | `kind` | `"isbn_search" \| "homepage"` | Y | 책 검색 주소 규칙을 아는 도서관이면 `isbn_search` |

**#7 도서 검색**

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청 쿼리 | `q` | `str` | Y | 1~100자, 앞뒤 공백 제거 뒤 빈 값이면 422 `detail="q"` |
| 요청 쿼리 | `start` | `int` | N | 기본 1, 1~1000 |
| 응답 | `items` | `Book[]` | Y | 최대 20 |
| 응답 | `next_start` | `int \| null` | Y | 다음 요청의 `start` |
| 응답 | `source` | `"kakao" \| "cache"` | Y | `cache` = 제공자 대신 저장된 책에서 찾음(C-66: `naver` → `kakao`) |
| 응답 | `fallback_reason` | `"not_configured" \| "limit" \| "provider_error" \| "no_data" \| null` | Y | 왜 캐시를 썼는지 |

**#8 도서 상세**: 경로 `isbn13`(13자리, 검사 숫자까지 맞아야 함) → 응답 `Book`.

**#9 추천**

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청 쿼리 | `library_id` | `int` | N | 1 이상. 없으면 전국 |
| 응답 | `kind` | `"popular"` | Y | M1 고정(K8) |
| 응답 | `scope` | `"national" \| "library"` | Y | 도서관별을 못 받으면 `national`(K9) |
| 응답 | `library_id` | `int \| null` | Y | `scope = "library"`일 때만 숫자 |
| 응답 | `basis_label` | `str` | Y | 화면에 그대로 보이는 기준. 예: `"전국 · 최근 30일 대출"`, `"정독도서관 · 최근 30일 대출"` |
| 응답 | `theme` | `null` | Y | M1 고정 |
| 응답 | `books` | `Book[]` | Y | 최대 20, 순위 순 |
| 응답 | `fetched_at` | `str (ISO 8601, +09:00) \| null` | Y | 캐시를 받은 시각 |
| 응답 | `stale` | `bool` | Y | 보관 기간이 지난 캐시를 줬으면 `true` |
| 응답 | `fallback_reason` | 위 #7과 같은 값 | Y | |

**#10 도서관 목록**

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청 쿼리 | `lat`, `lng` | `float` | 주변이면 Y | −90~90, −180~180. **저장·로그 금지**(NFR-05) |
| 요청 쿼리 | `radius_km` | `int` | N | `2`·`3`·`5`, 기본 3(C-96: 2 추가 — 홈 큐브는 앱이 2를 보낸다) |
| 요청 쿼리 | `nearest` | `int` | N | C-96 가까운 N곳 방식, 1~10. `lat`·`lng` 필요, `radius_km`·`dtl_region`·`q`와 섞으면 `422` |
| 요청 쿼리 | `dtl_region` | `str` | 시군구면 Y | `^[0-9]{5}$` |
| 요청 쿼리 | `q` | `str` | 이름이면 Y | 앞뒤 공백 제거 뒤 1~30자 |
| 응답 | `mode` | `"nearby" \| "region" \| "search" \| "nearest"` | Y | |
| 응답 | `radius_km` | `int \| null` | Y | 주변일 때만 |
| 응답 | `dtl_region` | `str \| null` | Y | 시군구일 때만 |
| 응답 | `q` | `str \| null` | Y | 이름일 때만(공백 제거한 값) |
| 응답 | `nearest` | `LibrarySummary \| null` | Y | C-96: 주변 방식에서 `items`가 비면 반경 밖 가장 가까운 1곳(`distance_m` 포함), 그 밖에는 `null` |
| 응답 | `items` | `LibrarySummary[]` | Y | 주변은 좌표 있는 도서관만 |

**#11 도서관 하나**: `LibrarySummary`의 모든 필드(`distance_m`은 항상 `null`) + 아래.

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청 경로 | `library_id` | `int` | Y | 1 ~ 2^63−1 |
| 응답 | `tel` | `str \| null` | Y | |
| 응답 | `homepage` | `str \| null` | Y | |
| 응답 | `operating_time_text` | `str \| null` | Y | 제공자 원문 그대로 |
| 응답 | `closed_text` | `str \| null` | Y | 제공자 원문 그대로 |

**#12~#14 소장·대출 가능**

| 구분 | 필드 | 타입 | 필수 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| 요청 경로 | `isbn13` | `str` | Y | 13자리 유효 |
| 요청 쿼리 | `scope` | `"nearby" \| "city"` | `library_id` 없으면 Y | |
| 요청 쿼리 | `lat`, `lng`, `radius_km` | 위 #10과 같음 | `nearby`면 `lat`·`lng` Y | |
| 요청 쿼리 | `dtl_region` | `str` | `city`면 Y | |
| 요청 쿼리 | `library_id` | `int` | 단건이면 Y | `scope`·좌표·`dtl_region`과 같이 쓰면 422 |
| 응답 | `isbn13` | `str` | Y | |
| 응답 | `scope` | `"nearby" \| "city" \| "library"` | Y | |
| 응답 | `radius_km` | `int \| null` | Y | |
| 응답 | `dtl_region` | `str \| null` | Y | |
| 응답 | `checked_at` | `str (ISO, +09:00)` | Y | 이 응답을 만든 시각 |
| 응답 | `items[].library` | `{id, name, address, tel, area_label, distance_m, today}` | Y | K6 |
| 응답 | `items[].holding` | `"yes" \| "no" \| "unknown"` | Y | 소장 |
| 응답 | `items[].loanable` | `"yes" \| "no" \| "unknown"` | Y | 대출 가능(전날 기준) |
| 응답 | `items[].basis` | `"today" \| "stale" \| "none"` | Y | 오늘 관측 / 지난 관측 / 관측 없음 |
| 응답 | `items[].source` | `str \| null` | Y | `"data4library"` |
| 응답 | `items[].observed_at` | `str (ISO, +09:00) \| null` | Y | 조회 시각 |
| 응답 | `items[].data_date` | `str (YYYY-MM-DD) \| null` | Y | 데이터 기준일. 화면은 "어제 기준"처럼 쓴다 |
| 응답 | `items[].data_date_assumed` | `bool` | Y | 기준일을 추정했는지(숨기지 않는다) |
| 응답 | `items[].fallback_reason` | #7과 같은 값 | Y | |
| 응답 | `items[].live_check` | `LiveCheck \| null` | Y | `null`이면 "실시간 확인"을 숨긴다 |

**#15 구매 링크**: 응답 `isbn13: str`, `provider: "yes24"`, `kind: "product" | "search"`, `url: str`. `product`는 K23 검증을 통과한 YES24 상품 상세 URL, `search`는 `https://www.yes24.com/Product/Search?domain=BOOK&query=<isbn13>`(Q-41 ② 해소, C-81).

**#9 `source` 쿼리(K23)**: `auto`(기본) · `yes24_steady` · `yes24_bestseller` · `library_loan`. 응답 키는 그대로이고 YES24 출처면 `basis_label`이 `"YES24 스테디셀러 · 국내도서"`처럼 YES24를 밝힌다.

**화면 문구 규칙(모든 화면 공통, 이 응답을 보여 줄 때)**: `loanable = "yes"`는 `"<data_date를 상대 날짜로> 기준 · 대출 가능"`(예: `"어제 기준 · 대출 가능"`), `"unknown"`은 `"알 수 없음"` + 다시 시도. "실시간"·"지금 바로"·"방금 반납"을 쓰지 않는다(PROJECT §3-2). 외부로 나가는 링크는 "↗" 등으로 밖으로 나감을 보인다.

#### C4. 플랫폼 분기 표

해당 없음: 서버. 앱 쪽 분기는 APP-0 C4.

#### C5. 테이블

모두 공공 데이터(소유자 없음, 05 §4 "로그인 없이 읽는다"). 컬럼은 05 §3.1 그대로이며 아래는 기본값·제약까지 구체화한 것이다. 담당 마이그레이션: **LIB-0-P1에서 `NNNN_public_reference.py` 하나로 다섯 테이블을 만든다**(`libtalk` `0002_m1_core.py`의 해당 정의 발췌, H-GIT-04).

**`libraries`**

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `bigint` | 아니오 | `GENERATED ALWAYS AS IDENTITY` | PK | |
| `provider_lib_code` | `text` | 아니오 | 없음 | UNIQUE | 정보나루 `libCode` |
| `name` | `text` | 아니오 | 없음 | — | |
| `address` | `text` | 예 | 없음 | — | |
| `tel` | `text` | 예 | 없음 | — | |
| `homepage` | `text` | 예 | 없음 | — | |
| `latitude` | `double precision` | 예 | 없음 | CHECK `(latitude IS NULL) = (longitude IS NULL)` | |
| `longitude` | `double precision` | 예 | 없음 | 위와 같음 | |
| `closed_text` | `text` | 예 | 없음 | — | 원문 |
| `operating_time_text` | `text` | 예 | 없음 | — | 원문 |
| `region_code` | `text` | 예 | 없음 | — | 시·도 |
| `dtl_region_code` | `text` | 예 | 없음 | INDEX `ix_libraries_dtl_region_code` | 시군구 |
| `isbn_search_url_template` | `text` | 예 | 없음 | — | `{isbn13}` 자리 표시. Q-48 |
| `content_hash` | `text` | 아니오 | 없음 | — | 갱신 비교 |
| `synced_at` | `timestamptz` | 아니오 | `now()` | — | |

**`books`**

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `bigint` | 아니오 | IDENTITY | PK | |
| `isbn13` | `text` | 예 | 없음 | UNIQUE, CHECK `isbn13 IS NULL OR isbn13 ~ '^[0-9]{13}$'` | |
| `title` | `text` | 아니오 | 없음 | — | |
| `author` | `text` | 예 | 없음 | — | |
| `publisher` | `text` | 예 | 없음 | — | |
| `cover_url` | `text` | 예 | 없음 | — | https 주소만 저장 |
| `description` | `text` | 예 | 없음 | CHECK `description IS NULL OR char_length(description) <= 2000` | 책 소개(K21) |
| `pub_year` | `smallint` | 예 | 없음 | CHECK `pub_year IS NULL OR pub_year BETWEEN 1000 AND 2999` | 출판 연도(K21) |
| `source` | `text` | 아니오 | 없음 | CHECK `source IN ('kakao','naver','data4library','manual')`(0007, C-66) | |
| `fetched_at` | `timestamptz` | 아니오 | `now()` | — | |

**`availability_observations`**

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `library_id` | `bigint` | 아니오 | 없음 | PK①, FK → `libraries.id` | |
| `book_id` | `bigint` | 아니오 | 없음 | PK②, FK → `books.id` | |
| `observed_on` | `date` | 아니오 | 없음 | PK③ | 서울 날짜 |
| `holding` | `text` | 아니오 | 없음 | CHECK `IN ('yes','no','unknown')` | R1 |
| `loanable` | `text` | 아니오 | 없음 | CHECK `IN ('yes','no','unknown')` | R1 |
| `data_date` | `date` | 예 | 없음 | — | |
| `data_date_assumed` | `boolean` | 아니오 | `false` | — | |
| `observed_at` | `timestamptz` | 아니오 | `now()` | — | |
| `source` | `text` | 아니오 | `'data4library'` | — | |

- `unknown` 관측은 저장하지 않는다(다음 요청에서 다시 부른다, 05 §3.1). 지난 날짜 행은 지우지 않고 `basis = "stale"` 근거로 쓴다(`기본값(Claude)`, 05 §3.1 "LIB-2 계약서에서 정한다"를 여기서 정함).

**`popular_books_cache`**

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `bigint` | 아니오 | IDENTITY | PK | 05의 복합 PK 대신 대리 키 + 아래 부분 UNIQUE 2개(NULL `library_id` 처리, 05 §3.1 "부분 UNIQUE 인덱스 두 개") |
| `scope` | `text` | 아니오 | 없음 | CHECK `IN ('national','library')` | |
| `library_id` | `bigint` | 예 | 없음 | FK → `libraries.id`, CHECK `(scope = 'library') = (library_id IS NOT NULL)` | |
| `rank` | `smallint` | 아니오 | 없음 | CHECK `rank >= 1`, UNIQUE `(rank) WHERE scope='national'`, UNIQUE `(library_id, rank) WHERE scope='library'` | |
| `book_id` | `bigint` | 아니오 | 없음 | FK → `books.id` | |
| `period_label` | `text` | 아니오 | 없음 | — | 응답 `basis_label` |
| `fetched_at` | `timestamptz` | 아니오 | `now()` | — | |

**`curated_books_cache`**(K23, `0026_yes24_curated`) — 외부 서점 큐레이션 캐시, 개인 식별자 없음

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `bigint` | 아니오 | IDENTITY | PK | |
| `provider` | `text` | 아니오 | 없음 | CHECK `IN ('yes24')` | |
| `list_kind` | `text` | 아니오 | 없음 | CHECK `IN ('steady','bestseller','new_notable')` | |
| `category_id` | `text` | 아니오 | 없음 | CHECK 공백 제거 1~32자 | 예 `'001'` |
| `rank` | `smallint` | 아니오 | 없음 | CHECK `1~100`, UNIQUE `(provider, list_kind, category_id, rank)` | |
| `book_id` | `bigint` | 아니오 | 없음 | FK → `books.id`, UNIQUE `(provider, list_kind, category_id, book_id)` | |
| `basis_label` | `text` | 아니오 | 없음 | — | 응답 `basis_label` |
| `source_published_at` | `timestamptz` | 예 | 없음 | — | 응답 `data.meta.pubDate` |
| `fetched_at` | `timestamptz` | 아니오 | `now()` | — | 서울 날짜 일 1회 신선도 |

**`book_purchase_links`**(K23, `0026_yes24_curated`)

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `book_id` | `bigint` | 아니오 | 없음 | PK①, FK → `books.id` | |
| `provider` | `text` | 아니오 | 없음 | PK②, CHECK `IN ('yes24')` | |
| `external_item_id` | `text` | 아니오 | 없음 | — | YES24 `itemId` |
| `product_url` | `text` | 아니오 | 없음 | CHECK `~ '^https://www\.yes24\.com/'` | |
| `item_status` | `text` | 예 | 없음 | — | |
| `fetched_at` | `timestamptz` | 아니오 | `now()` | — | TTL 14일 |

- `books.source` CHECK에 `'yes24'` 추가(downgrade는 `'yes24'` 행을 `'data4library'`로 바꾼 뒤 제약 복원). 두 테이블 모두 RLS 활성·정책 0개.

**`provider_daily_usage`**

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `provider` | `text` | 아니오 | 없음 | PK①, CHECK `IN ('data4library','naver','yes24','kakao')` | |
| `usage_date` | `date` | 아니오 | 없음 | PK② | 서울 날짜 |
| `call_count` | `integer` | 아니오 | `0` | CHECK `call_count >= 0` | 원자 증가 |

| 삭제 동작 | 값 |
| :--- | :--- |
| 이 테이블들의 행을 지울 때 | 앱 경로로 지우지 않는다. `libraries`는 매일 동기화가 고치고, 사라진 도서관은 지우지 않는다(게시물·대출이 가리킬 수 있음) |
| 부모가 지워질 때 | 모든 FK `NO ACTION` |
| 허용하지 않는 값 | 좌표 한쪽만·ISBN 형식·세 갈래 밖 값·`scope`와 `library_id` 불일치 → CHECK 거부(시험 `test_public_reference_checks`) |
| 행 수준 보안(RLS) | 다섯 테이블 모두 `ENABLE ROW LEVEL SECURITY`, 정책 없음 + `test_public_reference_rls_enabled` |

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | HTTP / `code` | 화면 문구(기본) | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| L-#1 | 쿼리·경로 형식 오류: `q` 빈 값·길이 초과, `start` 범위 밖, `isbn13` 형식·검사 숫자 오류, `radius_km` ∉ {2,3,5}, `nearest` ∉ 1..10, `dtl_region` 형식, `library_id` ≤ 0·범위 밖, #10 방식 섞임·없음, #12~#14 방식 섞임·필수 누락 | `422` / `VALIDATION_ERROR`, `detail` = 문제 필드 이름 | `"요청 형식이 올바르지 않아요."` | 외부 호출 0, 행 무변경 |
| L-#2 | #8 제공자·캐시 어디에도 그 ISBN이 없음 / #9·#11·#14 없는 `library_id` | `404` / `NOT_FOUND` | `"찾을 수 없어요."` | 무변경 |
| L-#3 | #7·#8·#9: 하루 상한에 걸렸고 캐시에도 없음 / #12~#14: 모든 도서관이 상한에 걸려 캐시도 없음 | `429` / `PROVIDER_LIMIT` | `"지금은 조회가 많아요. 잠시 뒤 다시 시도해 주세요."` | 호출 수 증가 없음 |
| L-#4 | #7·#8·#9: 제공자 실패·키 없음이고 캐시에도 없음 | `503` / `PROVIDER_UNAVAILABLE` | `"정보를 가져오지 못했어요. 다시 시도해 주세요."` | 무변경 |
| L-#5 | #12~#14: 일부 도서관 조회 실패·시간 초과·상한 | **`200`**, 그 항목만 `unknown` + `fallback_reason` | `"알 수 없음"` + 다시 시도 | `unknown`은 저장하지 않음(`no`로 저장 금지) |
| L-#6 | #12 반경 안 도서관 0곳 | `200`, `items: []` | 화면은 "찾지 못했어요" + 도시 전체 재검색(C의 화면) | 외부 호출 0 |
| L-#7 | DB 연결 실패 | `503` / `DB_UNAVAILABLE` | `"데이터베이스에 연결하지 못했어요."` | 롤백 |

- 검증 순서: 쿼리 형식(L-#1) → 도서관 존재(L-#2) → 상한 예약(짧은 트랜잭션) → 트랜잭션 밖 외부 호출 → 결과 저장(짧은 트랜잭션). 이 순서는 바꾸지 않는다(H-ARCH-03).

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

가짜 값은 **이 모양 그대로** 쓰고 `TODO(연결): D`를 단다. 고정 도서관 id: `101`(정독도서관), `102`(종로도서관), `103`(남산도서관 — 휴관 계산 불가 예시).

| 의존하는 기능 | 엔드포인트 | 상대 머지 전 가짜 값 |
| :--- | :--- | :--- |
| A VISIT-1 지도·목록·찾기 | #10 | `{"mode":"nearby","radius_km":3,"dtl_region":null,"q":null,"items":[{"id":101,"name":"정독도서관","address":"서울특별시 종로구 북촌로5길 48 (화동)","latitude":37.5815,"longitude":126.9831,"dtl_region_code":"11010","area_label":"화동","distance_m":420,"today":{"date":"2026-11-16","is_closed":false,"hours_text":"09:00~22:00","holiday_unchecked":false}},{"id":102,"name":"종로도서관","address":"서울특별시 종로구 사직로9길 15-14 (사직동)","latitude":37.5762,"longitude":126.9667,"dtl_region_code":"11010","area_label":"사직동","distance_m":1310,"today":{"date":"2026-11-16","is_closed":true,"hours_text":null,"holiday_unchecked":false}},{"id":103,"name":"남산도서관","address":"서울특별시 용산구 소월로 109","latitude":37.5531,"longitude":126.9817,"dtl_region_code":"11030","area_label":null,"distance_m":2890,"today":{"date":"2026-11-16","is_closed":null,"hours_text":null,"holiday_unchecked":true}}]}` |
| A·B #11 | #11 | 위 101 항목 + `{"tel":"02-2011-5799","homepage":"https://jdlib.sen.go.kr","operating_time_text":"평일 09:00~22:00 / 주말 09:00~17:00","closed_text":"매월 첫째·셋째 수요일","distance_m":null}` |
| A VISIT-1b·C LIB-1 | #9 | `{"kind":"popular","scope":"library","library_id":101,"basis_label":"정독도서관 · 최근 30일 대출","theme":null,"books":[{"isbn13":"9788936434120","title":"소년이 온다","author":"한강","publisher":"창비","cover_url":"https://example.invalid/cover/9788936434120.jpg","source":"data4library","description":"1980년 5월 광주를 겪은 사람들의 이야기.","pub_year":2014},{"isbn13":"9788954682152","title":"불편한 편의점","author":"김호연","publisher":"나무옆의자","cover_url":null,"source":"data4library","description":null,"pub_year":null}],"fetched_at":"2026-11-16T06:00:00+09:00","stale":false,"fallback_reason":null}` |
| C LIB-1·B LOCAL-1 | #7 | `{"items":[위 Book 2개],"next_start":21,"source":"kakao","fallback_reason":null}` |
| A·B·C | #8 | 위 Book 하나 |
| C LIB-2·B LOCAL-2 | #12~#14 | `{"isbn13":"9788936434120","scope":"nearby","radius_km":3,"dtl_region":null,"checked_at":"2026-11-16T10:00:00+09:00","items":[{"library":{"id":101,"name":"정독도서관","address":"서울특별시 종로구 북촌로5길 48 (화동)","tel":"02-2011-5799","area_label":"화동","distance_m":420,"today":{"date":"2026-11-16","is_closed":false,"hours_text":"09:00~22:00","holiday_unchecked":false}},"holding":"yes","loanable":"yes","basis":"today","source":"data4library","observed_at":"2026-11-16T09:58:00+09:00","data_date":"2026-11-15","data_date_assumed":false,"fallback_reason":null,"live_check":{"url":"https://jdlib.sen.go.kr/search?isbn=9788936434120","kind":"isbn_search"}},{"library":{"id":102,"name":"종로도서관","address":"서울특별시 종로구 사직로9길 15-14 (사직동)","tel":null,"area_label":"사직동","distance_m":1310,"today":{"date":"2026-11-16","is_closed":true,"hours_text":null,"holiday_unchecked":false}},"holding":"unknown","loanable":"unknown","basis":"none","source":null,"observed_at":null,"data_date":null,"data_date_assumed":false,"fallback_reason":"provider_error","live_check":null}]}` |
| B LOCAL-2·C LIB-1 | #15 | `{"isbn13":"9788936434120","provider":"yes24","kind":"search","url":"https://www.yes24.com/Product/Search?domain=BOOK&query=9788936434120"}` (직링크 예: `"kind":"product","url":"https://www.yes24.com/product/goods/<itemId>"`) |
| D 외부 설정(코드 밖) | 정보나루 인증키, 카카오 REST API 키(C-66, 지도용 JavaScript 키와 다름) | 서버 설정 `DATA4LIBRARY_API_KEY`, `KAKAO_REST_API_KEY`, `YES24_API_KEY`(K23)(비밀값, `.env`·배포 설정에만). **없으면 시드·캐시로 동작**(L-#3·#4 규칙). 발급 확인은 LIB-0-P1 착수 전 D |

### 구현 계획

#### P1. 확인한 기존 코드 전제

| 참조 대상 | 실제 경로와 줄 | 재사용할 심볼·역할 |
| :--- | :--- | :--- |
| 앱 만들기·상태 | `server/app/main.py:28`, `:47-48` | `create_app`, `app.state.engine`. LIB-0 블록을 `# ── [lib-D] ──`로 더한다 |
| 설정 | `server/app/settings.py` | `Settings`에 `data4library_api_key: str = ""`, `data4library_api_base_url: str = "http://data4library.kr/api"`, `kakao_rest_api_key: str = ""`, `kakao_api_base_url: str = "https://dapi.kakao.com/v3/search"` (C-66, 이전 `naver_*` 3개) |
| DB 헬퍼 | `server/app/db.py:16-28` | `run_db` |
| 날짜 | `server/app/common.py:26-37` | `now_kst`, `today_kst` |
| 이식 원본 | `libtalk` `server/app/policy.py:1-36`, `services/provider_engine.py:1-1150`, `routers/libraries.py:1-215`, `routers/library_privacy.py:1-19`, `routers/books.py:1-252`, `seed.py:1-344`, `tests/provider_fakes.py`, `tests/test_lib_engine.py`, `tests/test_libraries.py`, `tests/test_books.py` | 발췌 이식. **빼는 것**: `books.py:89-125`(`_active_theme`)·`:138-151`(테마 분기)·`kind` 쿼리, `seed.py:27-28,152,157`(`look_preset`·`look_is_manual`)·`:289-335`(서가 테마 시드), `libraries.py`의 `region_options` 분기. **더하는 것**: K2(`q`)·K3·K4·K6 |
| 시험 정리 | `server/tests/conftest.py:30`, `:59-68` | 공공 테이블은 시험마다 지우지 않고 시드를 한 번 넣는다(`provider_fakes.py`). `NO_DB_MODULES`에 새 모듈을 넣지 않는다 |

#### P2. 파트 분할과 담당 파일

| 태스크 | 브랜치 | 수정/생성 허용 파일(전수) | 검증할 행동 |
| :--- | :--- | :--- | :--- |
| `LIB-0-P1` 도서관 목록·상세(#10·#11)와 공공 테이블 | `feat/core-LIB-0-part1` | `server/migrations/versions/NNNN_public_reference.py`, `server/app/policy.py`, `server/app/services/__init__.py`, `server/app/services/provider_engine.py`(도서관·상한 부분), `server/app/seed.py`, `server/app/routers/__init__.py`, `server/app/routers/libraries.py`, `server/app/routers/library_privacy.py`, `server/app/settings.py`, `server/app/main.py`(`[lib-D]` 블록), `server/tests/provider_fakes.py`, `server/tests/test_libraries.py`, `.env.example`, `개발산출물/05_ERD_및_DB설계서.md`(§11 정책 수치 행만) | K2~K5·K7·K12 / C5 / L-#1·#2·#7 / 좌표 로그 제거. 한 동작("도서관을 찾는다")이라 파일 수 참고치를 넘는다(문서_운영 §3) |
| `LIB-0-P2` 도서 검색·상세·추천(#7·#8·#9) | `feat/core-LIB-0-part2` | `server/app/services/provider_engine.py`(도서·인기 부분), `server/app/routers/books.py`(#7~#9), `server/app/main.py`(`[lib-D]` 블록), `server/tests/test_lib_engine.py`(도서 부분), `server/tests/test_books.py`(#7~#9) | K8·K9·K11·K21 / L-#1~#4 / 키 없음·실패·상한 Fallback 3종 |
| `LIB-0-P3` 소장·대출 가능·구매 링크(#12~#15) | `feat/core-LIB-0-part3` | `server/app/services/provider_engine.py`(소장 부분), `server/app/routers/books.py`(#12~#15), `server/tests/test_lib_engine.py`(소장 부분), `server/tests/test_books.py`(#12~#15) | K6·K10·K11 / L-#1~#6 / 하루 한 번·`no` 저장 금지·40곳 상한 |

##### 파트 머리말 — LIB-0-P1

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LIB-0-P1` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `492425ddf3d5985a336c368d5c320d82fd044bc1` (LIB-0·APP-0 보완 본문 커밋, Step 3b) |
| 5. 선행 태스크 | 없음 |
| 6. 수정 허용 파일 | 위 표 14개 |
| 7. 금지된 결정 | M2 컬럼(`look_preset` 등)·`shelf_themes` 참조 금지. `region_options` 경로 금지(06에 없음). 정책 수치는 `policy.py` 밖에 쓰지 않음 |
| 8. 완료 조건 | K2~K5·K7·K12, C5 전 컬럼·제약·RLS, L-#1·#2·#7, P5 LIB-0-P1 시험 |
| 9. 검증 명령 | 루트 `docker compose up -d --wait db` → `server`에서 `APP_ENV=test python -m uv run alembic upgrade head` → `alembic downgrade base && alembic upgrade head` → `APP_ENV=test python -m uv run pytest -W error` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

##### 파트 머리말 — LIB-0-P2

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LIB-0-P2` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `492425ddf3d5985a336c368d5c320d82fd044bc1` (LIB-0·APP-0 보완 본문 커밋, Step 3b) |
| 5. 선행 태스크 | `LIB-0-P1` 머지 |
| 6. 수정 허용 파일 | 위 표 5개 |
| 7. 금지된 결정 | 테마 분기·`kind` 쿼리 금지(K8). 외부 HTTP는 엔진 안에서만 |
| 8. 완료 조건 | K8·K9·K11·K21, L-#1~#4, P5 LIB-0-P2 시험 |
| 9. 검증 명령 | LIB-0-P1과 같음 |
| 10. 보고 형식 | 위와 같음 |

##### 파트 머리말 — LIB-0-P3

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `LIB-0-P3` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `492425ddf3d5985a336c368d5c320d82fd044bc1` (LIB-0·APP-0 보완 본문 커밋, Step 3b) |
| 5. 선행 태스크 | `LIB-0-P2` 머지 |
| 6. 수정 허용 파일 | 위 표 4개 |
| 7. 금지된 결정 | 응답에 "실시간" 낱말 금지. `unknown` 저장 금지 |
| 8. 완료 조건 | K6·K10·K11, L-#1~#6, P5 LIB-0-P3 시험 |
| 9. 검증 명령 | LIB-0-P1과 같음 |
| 10. 보고 형식 | 위와 같음 |

#### P3. 새 라이브러리

| 쪽 | 패키지 | 용도 | 설정 |
| --- | --- | --- | --- |
| 서버 | 없음(외부 HTTP는 표준 `urllib.request`를 엔진 안에서 `asyncio.to_thread`로, `libtalk` `provider_engine.py:185-198`) | — | — |

#### P4. 핵심 흐름 골격

```python
# provider_engine.py — 상한 예약 → 트랜잭션 밖 호출 → 결과 저장 (LIB-0-P1에서 만들고 P2·P3가 쓴다)
async def _guarded_call(self, provider: str, limit: int, fn: Callable[[], T]) -> T:
    ok = await self._db(lambda c: reserve_provider_call(c, provider, today_kst(), limit))  # 짧은 트랜잭션
    if not ok:
        raise ProviderLimitReached(provider)
    try:
        return await asyncio.to_thread(fn)       # DB 트랜잭션 밖 (H-ARCH-03), 5초 시간 초과
    except (TimeoutError, OSError, ValueError) as exc:
        raise ProviderError(provider) from exc

def reserve_provider_call(conn, provider, usage_date, limit) -> bool:
    row = conn.execute(text("""
        INSERT INTO provider_daily_usage (provider, usage_date, call_count) VALUES (:p, :d, 1)
        ON CONFLICT (provider, usage_date) DO UPDATE SET call_count = provider_daily_usage.call_count + 1
        WHERE provider_daily_usage.call_count < :limit
        RETURNING call_count"""), {"p": provider, "d": usage_date, "limit": limit}).first()
    return row is not None                         # 상한이면 행이 안 돌아온다(원자적)

# availability — 도서관마다 세 갈래, 실패는 unknown(저장 안 함)
async def availability(self, isbn13, libraries):
    book = await self.find_book_quietly(isbn13)
    cached = await self._db(lambda c: _latest_observations(c, book.id, [l.id for l in libraries]) if book else {})
    sem = asyncio.Semaphore(policy.AVAILABILITY_MAX_CONCURRENCY)
    async def one(i, lib):
        obs = cached.get(lib.id)
        if obs and obs.observed_on == today_kst():
            return _from_observation(lib, obs, "today", None)
        if i >= policy.AVAILABILITY_MAX_CALLS_PER_REQUEST:
            return _fallback(lib, obs, "limit")     # stale 또는 unknown (K10)
        async with sem:
            try:
                r = await self._guarded_call("data4library", policy.DATA4LIBRARY_DAILY_LIMIT,
                                             lambda: self.p.library.book_exist(lib.provider_lib_code, isbn13))
            except ProviderLimitReached:
                return _fallback(lib, obs, "limit")
            except ProviderError:
                return _fallback(lib, obs, "provider_error")   # 절대 "no"가 아니다 (K11)
        await self._db(lambda c: _save_observation(c, lib.id, book.id, r))  # yes/no만 저장
        return _from_result(lib, r)
    items = await asyncio.gather(*(one(i, l) for i, l in enumerate(libraries)))
    if items and all(x.basis == "none" and x.fallback_reason == "limit" for x in items):
        raise ApiError(429, "PROVIDER_LIMIT", MSG_PROVIDER_LIMIT)   # L-#3
    return items
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| LIB-0-P1 | `test_nearby_default_radius_is_3km_sorted_by_distance` | 시드 도서관(1·2·4km) | `?lat=&lng=` | `radius_km == 3`, 2곳, 거리 오름차순 | 반경 기본값·정렬 |
| LIB-0-P1 | `test_nearby_5km_includes_more` | 같음 | `radius_km=5` | 3곳 | 반경 무시 |
| C-96 | `test_nearby_2km_and_nearest_when_empty` | 같음 | `radius_km=2` / 동쪽 11km에서 `radius_km=2` | 1곳·`nearest` null / `items` 빔·`nearest` = 가장 가까운 곳 | 2km 거부·빈 반경 안내만 |
| C-96 | `test_nearest_mode_ignores_radius` | 같음 | `nearest=2` / 11km 밖 `nearest=3` | 거리순 2곳·`mode="nearest"` / 3곳 | 반경으로 자름 |
| LIB-0-P1 | `test_nearby_excludes_libraries_without_coords` | 좌표 없는 도서관 1곳 | 주변 조회 | 그 도서관 없음 | 좌표 NULL 거리 계산 오류 |
| LIB-0-P1 | `test_region_lists_libraries_without_distance` | 시드 | `?dtl_region=11010` | `distance_m` 모두 `null`, 이름순 | 정렬 |
| LIB-0-P1 | `test_search_by_name_partial_and_limit` | 이름에 "도서관" 25곳 | `?q=도서관` | 20곳, 이름순 | 상한 누락 |
| C-95 | `test_search_by_name_words_address_and_order` (매개변수화) | 이름 "전남광주통합특별시교육청중앙도서관"(주소 광주)·"새벽중앙도서관"(주소 광주)·"중앙도서관"(주소 부산) | `?q=광주 중앙`·`광주 교육청중앙`·`중앙도서관`·`광주 남산` | 단어마다 이름·주소로 맞음, 이름 시작 → 포함 → 짧은 이름 순, 하나라도 안 맞으면 제외 | 공백 그대로 부분 일치·주소 무시·상한에 잘림 |
| LIB-0-P1 | `test_search_by_name_escapes_wildcards` | "a_b" 이름 도서관 | `?q=%` | 0곳(전체가 아님) | LIKE 이스케이프 누락 |
| LIB-0-P1 | `test_list_validation_errors` (매개변수화) | — | 방식 없음·섞임·`radius_km=4`·`nearest=0`·`11`·`nearest`만 있고 `lng` 없음·`nearest`+`radius_km`·`dtl_region=123`·`q=` 공백·31자 | `422`, `detail`이 해당 필드 | 방식 검사 누락 |
| LIB-0-P1 | `test_list_items_have_today_and_area_label` | 휴관 원문 있는 도서관 | 주변 조회 | 각 항목에 `today` 4키, `area_label` 값 | K3 누락 |
| LIB-0-P1 | `test_closed_today_parser` (매개변수화) | 원문 표 | `closed_today` | 휴관/영업/모름(`None`, `holiday_unchecked=True`) | 모를 때 휴관 단정 |
| 홈·피드 TODAY | 공용 Today 응답 | 휴관 true·false·null, 요일 누락·시각 오류, UTC/서울 날짜 경계 | #10·#11 및 공용 요약 사용 응답 | 휴관은 시간 null, 나머지는 서울 오늘 유효 시간만 표시. 휴관 판정과 holiday_unchecked 유지 | 휴관 미확인에서 시간 누락·다른 요일 시간 표시 |
| LIB-0-P1 | `test_area_label_parser` (매개변수화) | 주소 표 | `area_label_of` | `"화동"`, `"사직동"`, 없으면 `None` | K4 |
| LIB-0-P1 | `test_detail_header_fields_and_today` | 시드 | `GET /libraries/101` | C3 #11 필드 전수, `distance_m is None` | 필드 누락 |
| LIB-0-P1 | `test_detail_not_found_and_bad_ids` | — | `/libraries/999999`, `/0`, `/abc` | `404 NOT_FOUND` / `422` | 범위 검사 |
| LIB-0-P1 | `test_nfr05_access_log_never_keeps_coordinates` | 접근 로그 수집 | 주변 조회 | 로그에 `lat=`·`lng=` 없음 | 좌표 로그 |
| LIB-0-P1 | `test_public_reference_checks` | — | CHECK 위반 INSERT 4종 | 모두 `IntegrityError` | 제약 누락 |
| LIB-0-P1 | `test_public_reference_rls_enabled` | — | `pg_class`·`pg_policies` | 5개 모두 `relrowsecurity`, 정책 0 | RLS 누락 |
| LIB-0-P1 | `test_reserve_provider_call_is_atomic` | 상한 2 | 동시 5번 예약 | `True` 2번, `call_count == 2` | 경합 시 상한 초과 |
| LIB-0-P2 | `test_search_without_key_returns_seed_cache` | 키 없음 | `?q=소년` | `200`, `source="cache"`, `fallback_reason="not_configured"` | 키 없음 500 |
| LIB-0-P2 | `test_search_with_provider` | 가짜 카카오(C-66) | `?q=소년` | `source="kakao"`, `cover_url` https | http 표지 |
| LIB-0-P2 | `test_search_provider_down_and_nothing_cached_is_503` | 제공자 실패·캐시 없음 | 검색 | `503 PROVIDER_UNAVAILABLE` | 빈 목록으로 숨김 |
| LIB-0-P2 | `test_search_limit_and_nothing_cached_is_429` | 상한 0 | 검색 | `429 PROVIDER_LIMIT`, 호출 0 | 상한 무시 |
| LIB-0-P2 | `test_search_validation` (매개변수화) | — | `q` 없음·공백·101자, `start=0`·`1001` | `422` + 필드 | 검증 |
| LIB-0-P2 | `test_book_detail_saves_once` | 가짜 카카오 | 같은 ISBN 두 번 | `200`, `books` 1행 | 중복 저장 |
| LIB-0-P2 | `test_book_description_and_pub_year` (매개변수화) | 가짜 카카오 `contents`에 `<b>` 태그·2,500자 / `datetime` `2014-05-19T00:00:00.000+09:00`·`""`·`2014` | `GET /books/{isbn13}`·`?q=` | 태그 없음·2,000자, `pub_year` `2014`·`null`·`2014`, `books` 행 같은 값 | 태그 노출·연도 파싱 오류(K21) |
| LIB-0-P2 | `test_book_detail_bad_isbn_and_unknown` | — | 잘못된 검사 숫자 / 없는 ISBN | `422` / `404` | |
| LIB-0-P2 | `test_recommendations_national_popular` | 전국 캐시 | `GET /recommendations` | `kind="popular"`, `scope="national"`, `theme is None`, 20권 이하 | 테마 분기 잔존 |
| LIB-0-P2 | `test_recommendations_library_falls_back_to_national` | 도서관 101 인기 없음·실패 | `?library_id=101` | `scope="national"`, `basis_label`에 "전국" | K9 |
| LIB-0-P2 | `test_recommendations_unknown_library_is_404` | — | `?library_id=999999` | `404` | |
| LIB-0-P2 | `test_recommendations_nothing_at_all_is_503` | 캐시 없음·실패 | 추천 | `503` | |
| LIB-0-P2 | `test_routers_have_no_http_client_imports` | — | `routers/*.py` 소스 검사 | `httpx`·`requests`·`urllib` 없음 | H-ARCH-07 |
| LIB-0-P3 | `test_availability_nearby_three_states_and_live_check` | 도서관 3곳(있음·없음·실패) | `scope=nearby` | `yes`/`no`/`unknown`, `live_check` 규칙 | 세 갈래 |
| LIB-0-P3 | `test_availability_provider_failure_is_200_unknown_not_saved` | 실패 주입 | 조회 | `200`, `unknown`, `availability_observations`에 그 행 없음 | 실패를 `no`로 저장 |
| LIB-0-P3 | `test_availability_repeat_is_idempotent_and_cached` | — | 같은 요청 두 번 | 두 번째 제공자 호출 0, 같은 값 | 하루 한 번 깨짐 |
| LIB-0-P3 | `test_availability_city_caps_at_40` | 시군구 45곳 | `scope=city` | 41번째부터 `fallback_reason="limit"` | 상한 누락 |
| LIB-0-P3 | `test_availability_all_limited_is_429` | 상한 0, 캐시 없음 | 조회 | `429` | |
| LIB-0-P3 | `test_availability_single_library` | — | `?library_id=101` | 1곳, `scope="library"` | |
| LIB-0-P3 | `test_availability_validation` (매개변수화) | — | 방식 섞임·누락·잘못된 ISBN | `422` + 필드 | |
| LIB-0-P3 | `test_availability_nearby_empty_radius` | 반경 안 0곳 | 조회 | `200`, `items == []`, 호출 0 | |
| LIB-0-P3 | `test_availability_item_library_fields` | — | 조회 | `library`에 `tel`·`area_label`·`today` | K6 |
| LIB-0-P3 | `test_purchase_link` | — | `/purchase-link` | C3 #15 그대로 | |

---

## APP-0 앱 공통 기반 (A·B·C 화면이 기대는 부품·경로·지도)

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| K13 | **하단 탭 틀은 D가 만든다.** 순서는 홈 / (독서 기록) / 대출·반납 / 내 정보. **M1에는 홈(A)·대출·반납(C)·내 정보(D) 3개만 보이고**, 독서 기록 탭은 READ(M2) 착수 때 2번째 자리에 넣는다. 탭 이름 문구: `"홈"`, `"대출·반납"`, `"내 정보"` | 확인(사용자 D, 2026-11-16) | `기능_배정.md` A절 "하단 탭을 누가 만드는지는 D가 계약서에서 정한다", "빈 가짜 화면을 만들지 않는다" |
| K14 | 늦은 응답 폐기(AC-RACE)는 공통 도구 `createLatestRunner()` 하나로 한다. 새 요청이 시작되면 앞 요청은 `AbortController`로 끊고, 끊기지 않은 늦은 결과도 화면에 넣지 않는다 | 기본값(Claude) | 02 AC-RACE, 세 기능 모두 필요(중복 구현 금지, CLAUDE.md 8절 3항) |
| K15 | 화면 경로(expo-router)는 아래 C2 표로 고정한다. **아직 없는 화면은 D가 경로 스텁을 만들고, 담당자가 자기 파트에서 그 파일 내용을 바꾼다**(그 뒤 파일 담당은 그 사람) | 기본값(Claude) | A 명세 "방문 페이지가 아직 없으면 계약서 모양의 빈 화면 + `TODO(연결): B`", 남의 경로 파일을 만들지 않게 함 |
| K16 | 기기 저장 키와 모양은 C3 표로 고정한다. 방문 기록·도서관 기본값은 **계정과 무관하게 기기 하나에 하나**이고 로그아웃해도 지우지 않는다. 최근 본 도서는 계정별 키(`recent_books:<user_id>`, 비로그인 `recent_books:guest`) | 키·방문 단위 기본값(Claude) · 최근 본 도서 키 확정(02 LIB-01, DEF-022) | 05 §6("기기", "도서관마다 하루 한 번"), VISIT_LOCAL_D결정 1.2-1 |
| K17 | 방문은 **서울 날짜 기준 도서관마다 하루 한 번** 센다. 날짜는 기기 시각을 `Asia/Seoul`로 바꾼 날짜다(서버를 부르지 않음 — 로그인 없이 써야 함) | 기본값(Claude) | 05 §6, PROJECT §3-6의 취지 |
| K18 | 위치를 쓸 수 없을 때의 임시 시작 위치: 기본 도서관이 있으면 그 도서관 좌표, 없고 마지막으로 고른 지역(C3 `localone:last_region:v1`, 2026-11-18 D 결정 C-68)이 있으면 그 지역 도서관 좌표 가운데(중앙값, library-visit V7·V12), 둘 다 없으면 `DEFAULT_START` `{ lat: 37.5665, lng: 126.9780, dtlRegion: "11020", label: "서울 중구" }` | **미확인(임시) Q-17** — `dtlRegion` 값은 APP-0-P1에서 정보나루 지역 코드표로 확인해 고친다 | `기능_배정.md` A절, VISIT_LOCAL_D결정 결정 12 |
| K19 | 지도는 카카오맵 JavaScript SDK(지도 + `clusterer` 라이브러리). 네이티브는 `react-native-webview` 안의 HTML, 웹은 같은 SDK를 직접. 데포르메 표현은 Q-30이 풀릴 때까지 **기본 지도 + 지도 종류 `ROADMAP`**. 불러오기 실패·키 없음·5초 안에 준비 안 됨은 `onError`로 알린다(화면은 목록으로 바꿈) | 제공자 확정(Q-12) · 표현 미확인(임시) Q-30 | `기능_배정.md` A절 |
| K20 | 지역 이름 찾기용 시군구 표(`regions.ts`)는 D가 정보나루 지역 코드표에서 만든다(시·도 + 시군구 이름, 5자리 코드). 폐지 코드(23030, 37310)는 넣지 않는다 | 기본값(Claude) | 06 §2.2 아래 줄, 모호점 기록 Q-51 |
| K27 | **화면 머리 공통 모양(2026-11-25 C-92, 사용자 요청 #1 "전 페이지 헤더 `<` 정렬 · 영문 통일")**: 앱 안에서 직접 그리는 머리는 `mobile/src/theme/ScreenHeader.tsx`의 `ScreenHeader({ label, title, onBack, backKind?, right?, topInset?, testID? })` 하나로 그린다 — 한 줄 `alignItems: "center"`, 최소 높이 52, 왼쪽 44×44 단추 안 **그린 꺾쇠 `BackChevron`**(위·왼쪽 테두리 2 사각형 11 −45°, `text`) 또는 그린 `CloseMark`(선 두 개 14), 가운데 영어 표찰(`HeaderLabel`, `type.label` 11/500 자간 3.5 `inkMuted`, 대문자), 오른쪽 자리(없으면 44 빈칸). 꺾쇠를 알약·원으로 감싸지 않는다. 한글 화면 이름은 `title`(접근성 이름, `accessibilityRole="header"`)으로만 둔다. expo-router 머리 띠(`headerOptions`)는 지금처럼 영어 표찰(`HOME`·`SEARCH`·`BOOK`·`SETTINGS`·`OPS` …). 방문 머리·글 상세 이미지 위 `‹`도 같은 그린 꺾쇠를 쓴다(글자 `‹`는 글꼴마다 기준선이 달라 제목과 어긋났다 — C-90 알림함에서 먼저 바꿈) | 기본값(Claude) — 사용자 요청 그대로 | 코드 레포 `개발산출물/명세/오늘의서가_3장체제_및_개선안.md` 개선 1 |

#### C2. 화면 경로와 다른 기능이 가져다 쓰는 앱 함수

**화면 경로 (expo-router, `mobile/app/` 아래)**

| 경로 | 파일 | 담당(내용) | 받는 값 | 스텁을 만드는 파트 |
| :--- | :--- | :--- | :--- | :--- |
| `/` (홈 탭) | `mobile/app/(tabs)/index.tsx` | A | 없음 | APP-0-P2 (A가 VISIT-1-P1에서 내용 교체) |
| `/loans` (대출·반납 탭) | `mobile/app/(tabs)/loans.tsx` | C | 없음 | APP-0-P2 (C가 LIB-3-P2에서 교체) |
| `/me` (내 정보 탭) | `mobile/app/(tabs)/me.tsx` | D | 없음 | APP-0-P2 (지금 `mobile/app/index.tsx`의 로그인 상태 줄을 옮김. AUTH-2에서 확장) |
| 탭 틀 | `mobile/app/(tabs)/_layout.tsx` | D | — | APP-0-P2 |
| `/libraries/[libraryId]` (방문 페이지) | `mobile/app/libraries/[libraryId].tsx` | B | `libraryId`: 양의 안전한 정수 문자열(`libraries.id`), 선택 `distanceM`: 0 이상의 안전한 정수 문자열(미터, 단일 값). 잘못된/배열/없는 거리는 생략 | APP-0-P2 (B가 VISIT-2-P1에서 교체) |
| `/posts/[postId]` (게시물 상세) | `mobile/app/posts/[postId].tsx` | B | `postId`: UUID 문자열 | APP-0-P2 (B가 LOCAL-2-P4에서 교체) |
| `/posts/new` (글쓰기) | `mobile/app/posts/new.tsx` | B | 쿼리 `libraryId`(필수), `isbn13`(선택) | APP-0-P2 (B가 LOCAL-1-P2에서 교체) |
| `/search` (책 검색) | `mobile/app/search.tsx` | C | 쿼리 `q`(선택 — 주면 그 검색어로 바로 결과, B의 카드 메뉴 "책 제목 검색·저자로 검색"), `libraryId`(선택, M1에서는 안 씀 — VISIT_LOCAL_D결정 결정 10 영향) | APP-0-P2 (C가 LIB-1-P1에서 교체) |
| `/books/[isbn13]` (책 상세) | `mobile/app/books/[isbn13].tsx` | C | `isbn13`: 13자리. 선택 `lookup`: `"1"`이면 도서관 확인 창을 바로 연다. 선택 `library`: 양의 정수 도서관 ID — 그 창 맨 위에 그 도서관(#14)을 두고 주변 결과의 같은 ID는 한 번만 보인다. 형식이 틀리면 무시(2026-11-25 C-87, SNS 도서 카드) | APP-0-P2 (C가 LIB-1-P2에서 교체) |
| `/login` | `mobile/app/login.tsx` | D | — | 있음(AUTH-1) |

- 스텁 화면: 받은 값을 한 줄로 보이고 `"준비 중이에요"` 한 줄 + 코드 주석 `// TODO(연결): <담당>`. 이동은 `router.push({ pathname: "/libraries/[libraryId]", params: { libraryId: String(id) } })` 모양으로만 한다(문자열 이어 붙이기 금지).
- 지금 `mobile/app/index.tsx`(스모크 화면)는 APP-0-P2에서 지운다(`/`가 탭과 겹침). 로그인 뒤 `router.replace("/")`(`login.tsx`)는 그대로 홈 탭으로 간다.

**앱 공통 함수 (APP-0-P1에서 만듦, `mobile/src/`)**

| 모듈 | 심볼·시그니처 | 역할 |
| :--- | :--- | :--- |
| `theme/index.ts` | `theme: Theme`, `getTheme(look?: LookPreset): Theme`, `onFill(fillHex: string): string`, `darken(hex: string, ratio: number): string`, `contrastRatio(a: string, b: string): number`; `type Theme = { look: LookPreset; colors: ThemeColors; radii: Radii }` | 색·곡률 한 곳. 화면에 `#RRGGBB` 금지(PROJECT §3-14) |
| `theme/tokens.ts` | `ThemeColors` 키(전수): `bg`, `surface2`, `surface3`, `fill1`, `fill2`, `fill3`, `cream`, `paper`, `inkStrong`, `text`, `textSub`, `divider`, **`pinClosed`**(`#78736C`, 임시), **`inkMuted`**(`#6B6B66`, 임시), **`loanAvailable`**(`#5B8A5B`, 임시), **`loanOut`**(`#B27A3D`, 임시), **`loanUnknown`**(`#9A9A98`, 임시), **`inkSoft`**(`#4D4D4B`, 임시), **`shadowSoft`**(`rgba(0,0,0,.15)`, 임시), **`shadowFloat`**(`rgba(0,0,0,.18)`, 임시) / `Radii` 키(전수): `card`, `clubCardTop`, `clubCardBottom`, `libraryIconTop`, `libraryIconBottom`, `pill`, `bookCover`, `control`, **`inner`**(`12`, 임시), **`infoCard`**(`9`, modern `6` — 정보 카드 곡률, 2026-11-18 C-70) | 값은 디자인_기준 §2·§3(warm 기본). 임시 `pinClosed`·`inkMuted`는 VISIT-1 명세 8절 표, 임시 `loan*`·`inkSoft`·`inner`는 [`book-search.md`](book-search.md) LIB-1 B9(LIB-1 시안의 현재 값을 그대로 옮김, 최종 색은 D가 토큰 정의에서 조정) |
| `lib/platform.ts` | `deviceStorage: { getItem(key: string): Promise<string \| null>; setItem(key: string, value: string): Promise<void>; removeItem(key: string): Promise<void> }` | 기기 저장(네이티브 AsyncStorage, 웹 localStorage) |
| `lib/platform.ts` | `locate(signal: AbortSignal): Promise<LocateResult>`; `type LocateResult = { ok: true; lat: number; lng: number } \| { ok: false; reason: "denied" \| "unavailable" \| "timeout" \| "aborted" }` | 전경 위치 한 번(권한 요청 포함, 10초). 좌표는 저장하지 않는다 |
| `lib/platform.ts` | `requestLocationPermission(): Promise<"granted" \| "denied">` | "위치 허용하기" 버튼 |
| `lib/platform.ts` | `openExternalUrl(url: string): Promise<boolean>` | `http(s)://`만 연다(`apiFetch` 안 씀, DEF-017). 못 열면 `false` |
| `lib/policy.ts` | `RECENT_BOOK_LIMIT = 20`, `SUGGEST_MIN_CHARS = 2`, `SUGGEST_DEBOUNCE_MS = 400`(book-search LIB-1 B7), `BOOK_REQUEST_TIMEOUT_MS = 10_000`, `LOCATE_TIMEOUT_MS = 10_000`, `NEARBY_DEFAULT_RADIUS_KM = 3`, `DEFAULT_START`(K18), `STORAGE_KEYS`(아래 C3) | 앱 정책 수치 한 곳 |
| `lib/latest.ts` | `createLatestRunner(): { run<T>(task: (signal: AbortSignal) => Promise<T>): Promise<LatestResult<T>>; cancel(): void }`; `type LatestResult<T> = { status: "ok"; value: T } \| { status: "stale" } \| { status: "error"; error: unknown }` | K14. `stale`이면 화면을 바꾸지 않는다 |
| `lib/publicApi.ts` | `searchBooks(q: string, start?: number, signal?: AbortSignal): Promise<BookSearchResponse>` · `fetchBook(isbn13: string, signal?): Promise<Book>` · `fetchRecommendations(libraryId?: number, signal?): Promise<RecommendationResponse>` · `fetchLibrariesNearby(lat: number, lng: number, radiusKm?: 3 \| 5, signal?): Promise<LibraryListResponse>` · `fetchLibrariesInRegion(dtlRegion: string, signal?): Promise<LibraryListResponse>` · `searchLibrariesByName(q: string, signal?): Promise<LibraryListResponse>` · `fetchLibrary(libraryId: number, signal?): Promise<LibraryDetail>` · `fetchAvailabilityNearby(isbn13: string, lat: number, lng: number, radiusKm?: 3 \| 5, signal?): Promise<AvailabilityResponse>` · `fetchAvailabilityInCity(isbn13: string, dtlRegion: string, signal?)` · `fetchAvailabilityAt(isbn13: string, libraryId: number, signal?)` · `fetchPurchaseLink(isbn13: string, signal?): Promise<PurchaseLink>` | LIB-0 C3의 응답 모양 그대로(타입 이름: `Book`, `Today`, `LibrarySummary`, `LibraryDetail`, `LiveCheck`, `BookSearchResponse`, `RecommendationResponse`, `LibraryListResponse`, `AvailabilityItem`, `AvailabilityResponse`, `PurchaseLink`). `apiFetch`를 쓴다. 실패는 `ApiCallError { status: number; code: string; message: string; detail: string }`(네트워크 실패는 `status: 0`, `code: "NETWORK"`)로 던진다 |
| `lib/regions.ts` | `REGIONS: readonly Region[]`; `type Region = { code: string; sido: string; sigungu: string; label: string }`; `searchRegions(q: string, limit?: number): Region[]`(기본 10, `label`·`sigungu` 부분 일치, 앞에서 일치가 먼저) | K20 |
| `lib/visits.ts` | `recordVisit(libraryId: number, now?: Date): Promise<VisitResult>`; `type VisitResult = { counted: boolean; record: VisitRecord; isFirst: boolean; previousVisitedOn: string \| null }` | B가 방문 페이지에 들어올 때 부른다. 같은 서울 날짜 두 번째는 `counted: false`(기록 그대로). 저장 실패도 `counted:false`, `isFirst:false`로 반환하여 멘트·질문을 억제한다. 반환 record는 기존 기록이 있으면 그 기록, 없으면 미저장 후보값이며 counted:false인 후보를 저장/성공 표시하지 않는다. 시그니처·저장 형식은 유지 |
| `lib/visits.ts` | `getVisitRecord(libraryId: number): Promise<VisitRecord \| null>` · `getFrequentLibraries(limit?: number): Promise<VisitRecord[]>`(기본 3, 정렬: `count` 내림 → `lastVisitedOn` 내림 → `libraryId` 오름) · `markDefaultAsked(libraryId: number): Promise<void>` | A(단골 도서관), B(멘트·세 번째 방문 질문) |
| `lib/visits.ts` | `getDefaultLibrary(): Promise<number \| null>` · `setDefaultLibrary(libraryId: number \| null): Promise<void>` | B가 켜고 끈다, 앱 시작 분기(B의 `DefaultLibraryGate`)가 읽는다 |
| `lib/visits.ts` | `getLastRegion(): Promise<string \| null>` · `setLastRegion(code: string): Promise<void>` | A 홈이 위치를 못 쓸 때 읽고(K18), 찾기 창에서 고를 때 쓴다. 5자리 숫자가 아니면 읽기는 `null`, 쓰기는 무시(2026-11-18, C-68) |
| `lib/map/KakaoMap.tsx` (APP-0-P3) | `KakaoMap(props: KakaoMapProps)`; `type KakaoMapProps = { center: LatLng; level?: number; markers: MapMarker[]; selectedId?: number \| null; cluster?: boolean; onMarkerPress(id: number): void; onClusterPress?(center: LatLng): void; onRegionChange?(center: LatLng): void; onReady?(): void; onError(reason: "no_key" \| "load_failed" \| "timeout"): void }`; `type LatLng = { lat: number; lng: number }`; `type MapMarker = { id: number; lat: number; lng: number; title: string; subtitle: string \| null; tone: "normal" \| "closed" }` | K19. 묶음은 SDK `MarkerClusterer`(가까울수록 풀림). 핀 아래 가운데 이름·거리 글자(`subtitle`). `tone="closed"`는 `pinClosed` 색 |

- 로그아웃 정화 `registerSignOutCleanup(fn: () => void | Promise<void>): () => void`는 **AUTH-2에서 만든다(아직 없음).** 그 전에는 부르지 않고 `// TODO(연결): D(AUTH-2) registerSignOutCleanup`을 단다.

#### C3. 기기 저장 키와 모양 (`STORAGE_KEYS`, 계약 원문과 한 글자도 다르게 쓰지 않는다 — DEF-022)

| 키 | 값(JSON) | 쓰는 쪽 / 읽는 쪽 | 지우는 때 |
| :--- | :--- | :--- | :--- |
| `recent_books:<user_id>` · `recent_books:guest` | `Array<{ isbn13: string; title: string; author: string \| null; cover_url: string \| null; viewed_at: string (ISO) }>` 최대 20, 최근이 앞 | C / C | 사용자가 개별·전체 삭제. 로그아웃은 지우지 않음(계정 키라 다른 사람에게 안 보임) |
| `localone:visits:v1` | `{ [libraryId: string]: VisitRecord }`; `VisitRecord = { libraryId: number; count: number; firstVisitedOn: "YYYY-MM-DD"; lastVisitedOn: "YYYY-MM-DD"; streakDays: number; defaultAsked: boolean }` | B / A·B | 지우지 않음(K16) |
| `localone:default_library:v1` | `{ libraryId: number; setOn: "YYYY-MM-DD" }` | B / B | B가 끄거나 풀 때 `removeItem` |
| `localone:last_region:v1` | `{ code: string (5자리 숫자, regions.ts 코드); setOn: "YYYY-MM-DD" }` — 좌표는 두지 않는다 | A / A | 지우지 않음(다음 고를 때 덮어씀). 2026-11-18 D 결정(C-68) |

- 읽은 값이 JSON이 아니거나 모양이 다르면 **빈 값으로 보고 덮어쓰지 않는다**(다음 `recordVisit`이 새로 쓴다). 저장 실패는 화면을 막지 않는다.
- `streakDays`: 어제(서울 날짜)가 `lastVisitedOn`이면 +1, 아니면 1.

#### C4. 플랫폼 분기 표 (분기는 이 표의 파일에만. 기능 코드에 `Platform.OS` 금지)

| 분기 지점 | 공통 처리 | iOS | Android | 웹 | 모아 둘 곳 | 확인 (웹·Android: 담당 / iOS: D) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 기기 저장소 | `deviceStorage` | AsyncStorage | AsyncStorage | `localStorage`(없으면 `getItem`은 `null`, `setItem`은 예외) | `mobile/src/lib/platform.ts` (APP-0-P1) | 앱을 껐다 켜도 방문 기록이 남음 |
| 전경 위치 | `locate` | `expo-location` `requestForegroundPermissionsAsync` → `getCurrentPositionAsync({ accuracy: Balanced })` | iOS와 같음 | `navigator.geolocation.getCurrentPosition`(`timeout` 10초, 없으면 `unavailable`) | 같은 파일 | 허용·거부·끔 세 경우 결과 |
| 외부 주소 열기 | `openExternalUrl` | `Linking.openURL` | 같음 | `window.open(url, "_blank", "noopener")` | 같은 파일 | 도서관 사이트가 새 창·브라우저로 열림 |
| 지도 | `KakaoMap` | `react-native-webview`에 SDK HTML, `postMessage`로 핀·묶음·이동 전달 | iOS와 같음 | `<div>`에 SDK 직접 | `mobile/src/lib/map/KakaoMap.tsx`(공통 타입·네이티브) + `mobile/src/lib/map/KakaoMap.web.tsx`(웹) — **이 두 파일만 `.web.tsx` 예외** (APP-0-P3) | 핀 누름·묶음 누름·끌어 옮김·키 없음 시 `onError` |
| 하단 탭 | expo-router `Tabs` | 안전 영역 아래 | 같음 | 같음 | `mobile/app/(tabs)/_layout.tsx` (APP-0-P2) | 세 탭이 보이고 눌러 옮겨짐 |
| 웹 하단 창 폭(2026-11-25 C-92) | `ModalFrame`(아래에서 올라오는 창·가운데 확인 창의 `Modal` 안을 감싼다) | 그대로(화면 폭) | 같음 | 마우스로 쓰는 넓은 웹 화면(`WebFrame`이 폭 480 칼럼을 세우는 조건과 같음)에서만 창 안을 폭 `APP_MAX_WIDTH`(480) 가운데 칼럼으로 — RN 웹 `Modal`은 `document.body`에 붙어 칼럼 밖 100vw로 펼쳐졌다. 누른 자리 바로 아래에 뜨는 작은 메뉴(창 좌표로 잰 것)는 감싸지 않는다 | `mobile/src/theme/WebFrame.tsx` | 넓은 웹에서 `+`·방명록 ⋯·삭제 확인·로그인 안내 창이 앱 칼럼 안에 뜸 |

#### C5. 테이블

해당 없음: 앱 공통 기반은 서버 테이블을 만들지 않는다(기기 저장은 C3).

#### C6. 검증과 에러 처리 (앱 공통 부품의 약속)

| 예외 # | 발생 조건 | 부품의 동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- |
| P-#1 | 위치 권한 거부·끔 | `locate`가 `{ ok: false, reason: "denied" }`(예외 아님) | 좌표 저장 없음 |
| P-#2 | 10초 안에 위치 없음 | `{ ok: false, reason: "timeout" }` | 같음 |
| P-#3 | `KakaoMap` 키 없음·SDK 못 받음·5초 안에 준비 안 됨 | `onError("no_key" \| "load_failed" \| "timeout")` 한 번 | — |
| P-#4 | `publicApi` 응답이 4xx·5xx | `ApiCallError`에 서버 `code`·`message`·`detail` 그대로 | — |
| P-#5 | 네트워크 끊김 | `ApiCallError { status: 0, code: "NETWORK" }` | — |
| P-#6 | `createLatestRunner`의 앞 요청이 늦게 끝남 | `{ status: "stale" }`(화면 무변경) | — |
| P-#7 | 기기 저장 값이 깨짐 | 빈 값으로 읽음, 예외 없음 | 덮어쓰지 않음 |
| P-#8 | `openExternalUrl`에 `http(s)` 아닌 주소 | `false`, 열지 않음 | — |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존하는 기능 | 필요한 것 | APP-0 머지 전 가짜 값 |
| :--- | :--- | :--- |
| A·B·C | `theme` | 머지 전에는 화면 파일 안에 색을 쓰지 말고 `// TODO(연결): D theme` + 디자인_기준 §2 warm 토큰 이름 주석. 머지 뒤 `theme.colors.<키>` |
| A·C | `locate` | `async () => ({ ok: true, lat: 37.5815, lng: 126.9831 })` |
| A·B·C | `publicApi.*` | LIB-0 C7의 JSON을 돌려주는 같은 이름 함수(자기 기능 폴더의 `__fakes__/publicApi.ts`), `TODO(연결): D` |
| A·B | `visits.*` | 메모리 안 객체로 같은 시그니처 |
| A | `KakaoMap` | `onError("no_key")`를 바로 부르는 컴포넌트(= 목록 화면이 먼저 보임) |
| A·B·C | 외부 설정(코드 밖) | 카카오 개발자 앱의 **JavaScript 키**(공개 키, 도메인 제한) → 앱 설정 `EXPO_PUBLIC_KAKAO_JS_KEY`. 플랫폼 도메인에 `http://localhost:8081`과 WebView 기준 주소 `https://map.localone.invalid`를 등록. D가 APP-0-P3 착수 전에 한다 |

### 구현 계획

#### P1. 확인한 기존 코드 전제

| 참조 대상 | 실제 경로와 줄 | 재사용 |
| :--- | :--- | :--- |
| 서버 호출 | `mobile/src/auth/apiFetch.ts:72` | `apiFetch(path, init)` |
| 로그인 상태 | `mobile/src/auth/AuthProvider.tsx:253` | `useAuth()` |
| 루트 레이아웃 | `mobile/app/_layout.tsx:1-7` | `Stack`. 탭 그룹을 그 안에 둔다 |
| 스모크 화면 | `mobile/app/index.tsx:37-74` | 로그인 상태 줄을 `(tabs)/me.tsx`로 옮기고 파일은 지운다 |
| 인증 분기 파일(참고) | `mobile/src/auth/platform.ts:33`(`isWebPlatform`), `:61`(`authStorage`) | 새 분기는 `lib/platform.ts`에, 인증 분기는 그대로 둔다 |
| 이식 원본 | `libtalk` `mobile/src/theme/tokens.ts:1-130`, `theme/index.ts:1-91`, `theme/__tests__/theme.test.ts`, `lib/platform.ts:1-15`, `features/book-search/location.platform.ts:1-30`, `lib/policy.ts:1-4` | 발췌 이식 + `pinClosed`·`inkMuted`·`loanAvailable`·`loanOut`·`loanUnknown`·`inkSoft`·`radii.inner`·`removeItem`·`requestLocationPermission` 추가 |
| 테스트 도구 | `mobile/package.json` devDependencies `jest-expo`, `@testing-library/react-native` | 시험 파일은 `@jest/globals`에서 import(DEF-005) |

#### P2. 파트 분할과 담당 파일

| 태스크 | 브랜치 | 수정/생성 허용 파일(전수) | 검증할 행동 |
| :--- | :--- | :--- | :--- |
| `APP-0-P1` 색·기기·위치·공개 API·늦은 응답 도구 | `feat/core-APP-0-part1` | `mobile/src/theme/tokens.ts`, `mobile/src/theme/index.ts`, `mobile/src/theme/__tests__/theme.test.ts`, `mobile/src/lib/platform.ts`, `mobile/src/lib/policy.ts`, `mobile/src/lib/latest.ts`, `mobile/src/lib/publicApi.ts`, `mobile/src/lib/regions.ts`, `mobile/src/lib/visits.ts`, `mobile/src/lib/__tests__/lib.test.ts`, `mobile/app.json`(위치 권한 문구), `mobile/package.json`, `mobile/package-lock.json` | K14·K16·K17·K18·K20 / C3 / P-#1·#2·#4~#8 |
| `APP-0-P2` 하단 탭과 화면 경로 스텁 | `feat/core-APP-0-part2` | `mobile/app/_layout.tsx`, `mobile/app/(tabs)/_layout.tsx`, `mobile/app/(tabs)/index.tsx`, `mobile/app/(tabs)/loans.tsx`, `mobile/app/(tabs)/me.tsx`, `mobile/app/libraries/[libraryId].tsx`, `mobile/app/posts/[postId].tsx`, `mobile/app/posts/new.tsx`, `mobile/app/search.tsx`, `mobile/app/books/[isbn13].tsx`, `mobile/app/index.tsx`(삭제), `mobile/src/__tests__/routes.test.tsx` | K13·K15 / 탭 3개·순서·스텁 경로 이동 |
| `APP-0-P3` 카카오 지도 어댑터 | `feat/core-APP-0-part3` | `mobile/src/lib/map/KakaoMap.tsx`, `mobile/src/lib/map/KakaoMap.web.tsx`, `mobile/src/lib/map/kakaoHtml.ts`, `mobile/src/lib/map/__tests__/KakaoMap.test.tsx`, `mobile/.env.example`, `mobile/package.json`, `mobile/package-lock.json` | K19 / P-#3 / 핀·묶음·이동 메시지 |

##### 파트 머리말 — APP-0-P1

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `APP-0-P1` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `492425ddf3d5985a336c368d5c320d82fd044bc1` (LIB-0·APP-0 보완 본문 커밋, Step 3b) |
| 5. 선행 태스크 | 없음(서버 LIB-0 미머지면 `publicApi` 시험은 가짜 `fetch`) |
| 6. 수정 허용 파일 | 위 표 13개 |
| 7. 금지된 결정 | 화면 만들기 금지. 저장 키 이름 변경 금지. `expo-location` 외 라이브러리 금지 |
| 8. 완료 조건 | K14·K16~K18·K20, C3, P-#1·#2·#4~#8, P5 APP-0-P1 시험 |
| 9. 검증 명령 | `mobile`에서 `npm ci` → `npx tsc --noEmit` → `npx jest --runInBand` → `npx expo export --platform web` |
| 10. 보고 형식 | `../prompts/3_구현.md` 5단계 |

##### 파트 머리말 — APP-0-P2

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `APP-0-P2` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `492425ddf3d5985a336c368d5c320d82fd044bc1` (LIB-0·APP-0 보완 본문 커밋, Step 3b) |
| 5. 선행 태스크 | 없음 |
| 6. 수정 허용 파일 | 위 표 12개 |
| 7. 금지된 결정 | 스텁에 기능·가짜 데이터 넣기 금지. 독서 기록 탭 금지(K13) |
| 8. 완료 조건 | K13·K15, P5 APP-0-P2 시험, 웹·Android에서 탭 3개 확인 |
| 9. 검증 명령 | APP-0-P1과 같음 |
| 10. 보고 형식 | 위와 같음 |

##### 파트 머리말 — APP-0-P3

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `APP-0-P3` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 준비 |
| 4. 계약서 커밋 | `492425ddf3d5985a336c368d5c320d82fd044bc1` (LIB-0·APP-0 보완 본문 커밋, Step 3b) |
| 5. 선행 태스크 | `APP-0-P1` 머지(`theme`), 카카오 JavaScript 키 발급(C7) |
| 6. 수정 허용 파일 | 위 표 7개 |
| 7. 금지된 결정 | 길 안내·위치 추적 금지(지도는 정적 안내). 지도에 대출 가능 표시 금지 |
| 8. 완료 조건 | K19, P-#3, P5 APP-0-P3 시험, 웹·Android 실제 지도 확인, iOS는 D 기기 확인(`needs-ios`) |
| 9. 검증 명령 | APP-0-P1과 같음 |
| 10. 보고 형식 | 위와 같음 |

#### P3. 새 라이브러리

| 쪽 | 패키지 | 용도 | 설정·플랫폼 대체 동작 |
| --- | --- | --- | --- |
| 앱 | `expo-location` (`npx expo install`이 고르는 SDK 58 버전) | 전경 위치 한 번 | config plugin `expo-location`, 권한 문구 `"가까운 도서관을 찾을 때만 위치를 써요. 위치는 저장하지 않아요."`. 웹은 `navigator.geolocation` |
| 앱 | `react-native-webview` (`npx expo install`) | 네이티브 카카오 지도 | 설정 없음(자동 링크). 웹은 쓰지 않음(`KakaoMap.web.tsx`) |

#### P4. 핵심 흐름 골격

```ts
// mobile/src/lib/latest.ts (APP-0-P1) — 늦은 응답 폐기 (K14)
export function createLatestRunner() {
  let seq = 0;
  let current: AbortController | null = null;
  return {
    async run<T>(task: (signal: AbortSignal) => Promise<T>): Promise<LatestResult<T>> {
      current?.abort();
      const mine = ++seq;
      const ctrl = new AbortController();
      current = ctrl;
      try {
        const value = await task(ctrl.signal);
        return mine === seq ? { status: "ok", value } : { status: "stale" };
      } catch (error) {
        if (mine !== seq || ctrl.signal.aborted) return { status: "stale" };
        return { status: "error", error };
      }
    },
    cancel() { seq += 1; current?.abort(); current = null; },
  };
}

// mobile/src/lib/visits.ts — 하루 한 번 세기 (K17)
export async function recordVisit(libraryId: number, now = new Date()): Promise<VisitResult> {
  const today = seoulDate(now);                       // "YYYY-MM-DD" (Asia/Seoul)
  const all = await readVisits();                     // 깨지면 {}
  const prev = all[String(libraryId)] ?? null;
  if (prev && prev.lastVisitedOn === today) return { counted: false, record: prev, isFirst: false, previousVisitedOn: prev.lastVisitedOn };
  const streak = prev && prev.lastVisitedOn === seoulDate(addDays(now, -1)) ? prev.streakDays + 1 : 1;
  const record = { libraryId, count: (prev?.count ?? 0) + 1, firstVisitedOn: prev?.firstVisitedOn ?? today,
                   lastVisitedOn: today, streakDays: streak, defaultAsked: prev?.defaultAsked ?? false };
  const saved = await tryWriteVisits({ ...all, [String(libraryId)]: record }); // 내부 helper: 쓰기 예외는 false, 외부로 던지지 않음
  if (!saved) return { counted: false, record: prev ?? record, isFirst: false, previousVisitedOn: prev?.lastVisitedOn ?? null };
  return { counted: true, record, isFirst: prev === null, previousVisitedOn: prev?.lastVisitedOn ?? null };
}
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| APP-0-P1 | `theme warm tokens match 디자인_기준` | — | `getTheme()` | §2 warm 9색·임시 6색(`pinClosed`·`inkMuted`·`loanAvailable`·`loanOut`·`loanUnknown`·`inkSoft`)·`radii.inner` 값 | 토큰 오기 |
| APP-0-P1 | `onFill picks higher contrast` | `fill1`·`inkStrong` | `onFill` | 대비 큰 쪽 | |
| APP-0-P1 | `latest runner drops stale result` | deferred 2개 | 1번 시작 → 2번 시작 → 1번 늦게 끝남 | 1번 `stale`, 2번 `ok`, 1번 signal aborted | AC-RACE |
| APP-0-P1 | `latest runner cancel makes running stale` | deferred | `cancel()` 뒤 끝남 | `stale` | 화면 떠난 뒤 덮어쓰기 |
| APP-0-P1 | `recordVisit counts once per Seoul day` | 2026-11-16 23:30 KST 두 번 | `recordVisit` ×2 | 두 번째 `counted:false`, `count 1` | 하루 중복 |
| APP-0-P1 | `recordVisit uses Seoul date across UTC midnight` | UTC 15:10(=KST 00:10) | 전날 기록 뒤 방문 | `streakDays 2` | 날짜 기준 오류 |
| APP-0-P1 | `getFrequentLibraries order and limit` | 4곳 기록 | 기본 호출 | 3곳, count→최근→id 순 | 정렬 |
| APP-0-P1 | `broken storage json reads as empty and is not overwritten` | 깨진 문자열 | `getFrequentLibraries` | `[]`, 저장값 그대로 | 데이터 지움 |
| APP-0-P1 | `storage keys are exact` | — | `STORAGE_KEYS` | C3 문자열과 같음 | DEF-022 |
| APP-0-P1 | `publicApi maps server error to ApiCallError` | 가짜 fetch 422 | `fetchLibrariesNearby` | `code`·`detail` 그대로 | 오류 삼킴 |
| APP-0-P1 | `publicApi network failure is NETWORK` | fetch reject | 호출 | `status 0`, `code "NETWORK"` | |
| APP-0-P1 | `locate denied returns reason without throwing` | 권한 거부 목 | `locate` | `{ok:false, reason:"denied"}` | 예외로 화면 깨짐 |
| APP-0-P1 | `openExternalUrl rejects non-http` | `javascript:` | 호출 | `false`, Linking 미호출 | |
| APP-0-P1 | `searchRegions partial and prefix first` | — | `"종로"` | 종로구가 먼저 | |
| APP-0-P2 | `tabs show home loans me in order` | — | 탭 틀 렌더 | 이름 3개 순서, "독서 기록" 없음 | K13 |
| APP-0-P2 | `stub routes render params` | — | 각 스텁 경로 | 받은 값·"준비 중이에요" | 경로 오기 |
| APP-0-P3 | `kakao map without key calls onError(no_key)` | 키 없음 | 렌더 | `onError` 1번, `no_key` | 빈 지도 |
| APP-0-P3 | `kakao map marker press message calls onMarkerPress` | WebView 메시지 흉내 | `{type:"marker", id:101}` | `onMarkerPress(101)` | 브리지 오류 |
| APP-0-P3 | `kakao map timeout calls onError(timeout)` | 준비 메시지 없음, 가짜 타이머 5초 | 렌더 | `onError("timeout")` | 무한 로딩 |

### APP-0-P1 보완 — M1 VISIT-2 선행 제공 (D 확정, 2026-11-17)

이 절은 기존 APP-0-P1의 호환 보완이다. 새 사용자 Step이 아니다. 현재 코드에는 아직 없는 약속이며 계약 확정을 구현 완료로 세지 않는다.

| 머리말 | 값 |
| --- | --- |
| 태스크 ID | APP-0-P1 보완(VISIT-2 선행) |
| 담당 | D |
| 기준선 | B2 + M1 VISIT-2 보완 |
| 계약 본문 | b0a1523899fe33e798af39227db273b8dfdde02a |
| 선행 | 기존 APP-0-P1 main 반영 |
| 허용 파일 전수 | `mobile/src/lib/visits.ts`, `mobile/src/lib/__tests__/lib.test.ts`, `mobile/src/theme/tokens.ts`, `mobile/src/theme/__tests__/theme.test.ts` |
| 금지 | 새 public 함수/VisitResult 필드·저장 키/형식·서버 스키마 변경, B 화면 수정 |
| 완료 조건 | 실제 저장 실패 counted:false·isFirst:false, 기존 record 보존, 새 shadowSoft/shadowFloat 두 색 키, 아래 시험 및 타입/웹 검사 |
| 검증 명령 | mobile에서 `npx tsc --noEmit`, `npx jest --runInBand src/lib/__tests__/lib.test.ts src/theme/__tests__/theme.test.ts`, `npx expo export --platform web` |
| 보고 | 실제 revision·명령·결과·실패 가드 제거 시 깨지는 단언·미검증 플랫폼 기록 |

- 기기 저장 실패는 호출자에게 예외로 전파하지 않되 `recordVisit`의 `counted`를 성공으로 꾸미지 않는다. 직렬화 큐는 실패 뒤 다음 작업도 계속 처리한다. 같은 날 재방문 반환은 종전 그대로다.
- `ThemeColors`는 두 그림자 키를 포함한다. 모든 룩에서 값은 위 임시값을 사용하며, D가 마지막에 정의 한 곳에서 색을 조정한다. `shadowSoft`는 접힌 머리/‹, `shadowFloat`는 방문 멘트 카드에 쓴다. 새 플랫폼 분기는 없다.
- core K15의 경로 옵션 `distanceM`은 A/B의 계약 공통 값이다. 이동은 객체 `{ pathname, params }`를 쓴다. 기존 libraryId만 넘기던 호출도 유효하다.

| 파트 | 테스트 이름 | 준비 | 실행 | 기대 단언 | 잡아야 할 버그 |
| --- | --- | --- | --- | --- | --- |
| APP-0-P1 보완 | `failed first visit is not counted` | 기록 없음, 실제 deviceStorage.setItem reject | recordVisit(101) | counted:false, isFirst:false, 저장된 방문 없음 | 실패를 첫 방문 성공으로 반환 |
| APP-0-P1 보완 | `failed later visit returns prior record and queue recovers` | 전날 count 2, 저장 실패 뒤 복구 | 방문 실패→재시도 | 실패 결과 기존 count 2, 재시도 한 번만 3, 큐 진행 | 실패 증가/큐 정지 |
| APP-0-P1 보완 | `all themes expose visit shadow tokens` | 모든 룩 | getTheme(look) | shadowSoft/Float 값과 키 타입, 기존 토큰 불변 | 특정 룩만 토큰 누락 |

## M2-0 M2 공통 기반 (D가 만들고 A·B가 쓴다: 알림함·운영자·도서관 룩·서가 테마·책장 데이터·반납 집계·탈퇴 연결)

- **담당 역할**: D · **대상 브랜치**: `main` (D 공통 파트는 파트마다 PR)
- **기준**: D 담당이라 주니어 명세서 없음. 02 VISIT-04·VISIT-07·LOCAL-08·CLUB-02·AC-MOD, 04 "알림함 항목"·"신고"·R12·R15·R19, C-46 C5·B1~B6·E1, C-47 G1, `기능_배정.md` D "(M2) 도서관 룩 배정·운영 화면, 책장 테마 입력, 인기 도서 조회", 모호점 Q-42·Q-47·Q-49
- **판**: 1차 D 기준선(M2 밑그림, 2026-11-19)
- **작성자**: D (시니어)
- **상태**: **`M2-0-P1` 알림함(PR #212 머지)·`M2-0-P2` 운영자·운영 처리(PR #213 머지)·`M2-0-P3` 룩·서가 테마·책장(PR #214 머지)·`M2-0-P4` 반납 집계 동의·쓰기 발행 — D 구현(`feat/core-M2-0-part4`, 집계 쓰기는 `RETURN_STATS_WRITE_ENABLED = False`로 꺼 둠, 켜기는 Q-49 뒤)·`M2-0-P5` 탈퇴 연결 발행(현재 `main`에 있는 M2 표만 — D 구현 `feat/core-M2-0-part5`, 남은 표는 그 Step 머지 뒤 P5 후속).** 소비자 Step(VISIT-3·VISIT-4·LOCAL-4·CLUB-1·CLUB-2·MY-2·READ-1)은 해당 파트 머지 전 이 절의 C7 가짜 값을 쓴다(P1 머지 뒤 CLUB-1·CLUB-2·MY-2는 실제 `add_inbox_items`·`#47`~`#49`를 쓴다)
- **발행 본문 SHA**: (P1·P2·P3·P4·P5) 이 줄을 넣은 team 커밋 — `git log -1 --format=%H -- contracts/core.md`

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### Pre-flight 5대 관문 (코드 레포 `main` `761b4a1` · `team` `b4220e9`)

| 관문 | 확인한 것 (`file:line`) | 이 계약서의 처리 (잠금 조건) | 미해결 / 후속 |
| :--- | :--- | :--- | :--- |
| ① 격리·권한·호환 | `server/app/auth.py:180`, `server/app/routers/me.py:69`(`withdraw_user_account`) | 알림함은 수신자 본인만. 운영 경로는 `operators`에 있는 사용자만(아니면 `404 NOT_FOUND` — 운영 경로의 존재를 알리지 않음, 운영자 지정은 DB 직접 INSERT로 2026-11-19 D 확정). 운영 화면에 타인 비공개 데이터(독서 기록·대출·비공개 스탬프·북마크·좋아요)를 내지 않는다 | 없음 |
| ② 동시성·트랜잭션·외부 I/O | `server/app/db.py:16`, `server/app/services/provider_engine.py`(LIB-0) | 서버 작업자 없음(C-11). 시각이 지나서 생기는 알림은 **수신자가 알림함을 읽을 때** 만든다(`UNIQUE`로 한 번). 인기 도서 외부 조회는 LIB-0 엔진·트랜잭션 밖 | 없음 |
| ③ 전제 실재성 | `0009_library_return_stats.py:16-24`(표 있음, 쓰기 꺼 둠), `0002_public_reference.py:135-187`(`popular_books_cache` `scope='library'`), `mobile/src/theme/tokens.ts:10`(`LookPreset`) | 새로: `inbox_items`, `operators`, `moderation_actions`, `libraries.look`·`look_assigned_by`, `shelf_themes`·`shelf_theme_books`, `user_settings` | 없음 |
| ④ 담당·공유 파일 | `server/app/main.py:50-61`(`[auth-D]`)·`:102-113`(`[lib-D]`), `server/app/routers/loans.py:273`(C 파일) | 새 `# ── [m2-core-D] ──` 블록. B·A 파일은 고치지 않는다(탈퇴 연결은 D 파일 `me.py`). C 파일 `loans.py`는 `#22` `return_loan_tx` 안 반납 집계 D 블록 하나만 추가(2026-11-19 D 확정) | 없음 |
| ⑤ 승인·확장 | 05 §10, 06 M1 동결 | 새 경로 `#31`·`#47`~`#49`·`/ops/*`, `#11` 응답 `look` 추가 확정해 05·06 반영(2026-11-19 D 확정). `#22` 반납 집계 쓰기 켜기는 Q-49 결정 뒤 | Q-49 |

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| Z1 | **알림함**: 서버에 저장하는 안내 목록. 종류는 `club_confirmed`·`club_changed`·`club_canceled`·`club_ended`·`club_next`·`moderation`. 본인만 본다. 서버 푸시·기기 구독 없음 | 확정 | C-46 C5, C-47 G1, 04 R19 |
| Z2 | 기능이 안내를 쓰는 함수는 `add_inbox_items(conn, recipients, kind, target) -> int` 하나(같은 수신자·종류·대상은 한 번). 시각이 지나서 생기는 안내는 `register_inbox_source(kind, fn)`로 등록하고 `GET /me/inbox` 때 `fn(conn, user_id, now)`이 만든다 | 기본값(Claude) | C-11(작업자 없음) |
| Z3 | 읽지 않음은 점 하나로만 쓰도록 `has_unread: bool`만 준다(개수 없음) | 기본값(Claude) | MY-2 Y2-7 |
| Z4 | **운영자**: `operators` 표에 있는 사용자(운영자 지정은 DB에 직접 INSERT). 운영 화면(앱 안 `/ops`, 운영자 외에는 경로가 없는 것처럼 `404`)에서 신고 목록·숨김·복구·기각, 모임 댓글 운영 요청 승인(삭제만 / 삭제와 참가 제한), 제한 해제·재검토 처리, 도서관 룩 재배정, 서가 테마 입력을 한다. 모든 처리는 `moderation_actions`에 사유와 함께 남는다 | 확정 (2026-11-19 D) | 02 LOCAL-08, C-46 B1·B5, 04 "신고" |
| Z5 | 숨기면 작성자에게 `moderation` 안내(LOCAL-4 L4-7). 신고자에게는 결과를 알리지 않는다 | 기본값(Claude) | 04 "신고자 비공개" |
| Z6 | **도서관 룩 배정**: 운영자는 `modern`만 지정. 나머지는 `warm`·`toffee`·`oxford` 중 자동 — 새 도서관은 반경 5km 안 도서관들이 쓰는 팔레트 중 가장 적게 쓰인 것, 주변 도서관이 2곳 이하면 서로 다르게. 한 번 정하면 저장하고 새 도서관 때문에 바뀌지 않는다. 운영자가 재배정할 수 있다. `#11` 응답에 `look`을 더한다 | 확정 | 02 VISIT-07 |
| Z7 | **서가 테마**: 운영자가 공통(`library_id IS NULL`, 1~20권) 또는 도서관 전용(1~3권) 테마를 기간·우선순위(`priority` 1~3, 1 최우선)와 함께 등록한다. 같은 범위·같은 우선순위에서 서울 날짜 기준 기간이 겹치는 테마는 등록할 수 없다(`409 THEME_OVERLAP`). 서로 다른 우선순위·범위는 공존한다 **테마 이름 규칙(2026-11-25 C-94 사용자 확정):** 외부 목록(YES24 등)을 책 후보로 쓰는 테마는 `title`을 그 목록의 이름 그대로(예 「스테디셀러」, 번역·의역 금지) 쓰고 `basis_label`에 출처(예 「YES24 스테디셀러」)를 반드시 적는다. 운영자가 직접 고른 책(주제·계절 등)의 테마는 운영자가 이름을 짓고 `basis_label`은 비워도 된다. | 확정 (2026-11-23 D) | Q-47, C-46 E1 |
| Z8 | **책장 데이터 `#31`(2026-11-25 C-92 3장 체제)**: 페이지당 최대 4권, 순서 ① `popular`「화제의 책」(YES24 베스트셀러, `basis_label` 「YES24 베스트셀러」) → ② `theme`(전용→공통, `priority ASC, id ASC` 순으로 배치 소장 스냅샷 72시간 내 확인 책이 전용 1권↑·공통 2권↑인 첫 테마의 최대 4권) → ③ `recent_reads`「요즘 사람들이 읽고 간 책」(LIB-0 도서관별 인기대출 최근 30일 상위 20개에서 만화·시리즈 제외 후 최대 4권, `basis_label` = `period_label`). 빈 페이지는 빼고 준다. 반납 집계는 읽지 않는다. 자세한 규칙은 SRV-0 C2 `#31` 줄 | 확정 (사용자 2026-11-25 "인기 도서 → 테마 → 최근 대출 도서", 코드 레포 `개발산출물/명세/오늘의서가_3장체제_및_개선안.md` §2) / 이전 판: `theme`·4권·인기 필터 확정(2026-11-23 D), `recent_reads` 반납 집계 Q-49 임시 | 02 VISIT-04, Q-47, C-92 |
| Z9 | **반납 집계 쓰기**: 동의한 이용자의 `"반납했어요"`(`#22`)가 도서관이 있는 대출이면 `library_return_stats`에 +1(도서관-책-서울 날짜, `loans.py` 안 D 블록 하나). `user_id`·`loan_id`는 남기지 않는다. 동의는 `user_settings.return_stats_consent`. **Q-49(동의 문구·철회·재식별 방지·법적 검토) 결정 전에는 쓰기를 켜지 않는다**(정책 상수 `RETURN_STATS_WRITE_ENABLED = False`) | 확정 (2026-11-19 D) / 켜는 시점은 Q-49 | 02 VISIT-04, 05 R15, Q-49 |
| Z10 | **탈퇴 연결**: M2 표를 `withdraw_user_account` 순서에 더한다 — 방명록 `withdrawn`, 스탬프 북마크·스탬프·독서 기록·후기·알림함 삭제(게시물 `reading_log_id`는 먼저 `NULL`), 모임 참가 `left`·댓글 `deleted`·시작 전 만든 모임 `canceled`, 신고·운영 기록·제한은 남김, `user_settings` 삭제 | 확정(04 R12 범위, 2026-11-19 D) / 순서 기본값(Claude) | 04 R12, AUTH-3 W8 |

#### C2. 엔드포인트 / 주요 함수

| 메서드·경로 (`/api/v1`) | 인증 | 성공 상태 | 목록 | 연타 |
| :--- | :--- | :--- | :--- | :--- |
| `GET /me/inbox/unread` (#47) | 필수 | `200` `{ "has_unread": bool }` | — | N/A |
| `GET /me/inbox?cursor=&limit=` (#48) | 필수 | `200` | `created_at DESC, id DESC`, `limit` 기본 30(1~50) | N/A |
| `POST /me/inbox/read` (#49) | 필수 | `200` | 본문 `{ "ids": [str] }` 또는 `{ "all": true }` | 멱등 |
| `GET /libraries/{library_id}/shelf` (#31) | 없음 | `200` | Z8 | N/A |
| `GET /libraries/{library_id}` (#11, 기존) | 없음 | `200` | `look` 추가 | N/A |
| `GET /ops/reports?status=open` · `POST /ops/reports/{id}/resolve` | 운영자 | `200` | — | 멱등 |
| `POST /ops/targets/{kind}/{id}/hide` · `…/restore` | 운영자 | `200` | — | 멱등 |
| `POST /ops/club-comment-requests/{id}/decide` | 운영자 | `200` | — | 멱등 |
| `POST /ops/restrictions` · `POST /ops/restrictions/{id}/lift` | 운영자 | `201` / `200` | — | 멱등 |
| `PUT /ops/libraries/{id}/look` | 운영자 | `200` | — | 멱등 |
| `PUT /ops/shelf-themes/{id}` · `POST /ops/shelf-themes` | 운영자 | `200` / `201` | — | 멱등 |
| `PUT /me/settings/return-stats` | 필수 | `200` | — | 멱등 |

서버 함수 (`server/app/services/inbox.py`):

- `add_inbox_items(conn: Connection, recipients: list[UUID], kind: InboxKind, target: dict[str, str]) -> int`
- `register_inbox_source(kind: InboxKind, fn: Callable[[Connection, UUID, datetime], list[InboxDraft]]) -> None`
- `materialize_due(conn: Connection, user_id: UUID, now: datetime) -> int`

서버 함수 (`server/app/services/looks.py`): `assign_look(conn: Connection, library_id: int) -> LookPreset`

**P1 세부 (구현 때 정함, 기본값(Claude), 2026-11-19 D 발행)** — 시그니처·표는 그대로, 비어 있던 칸만 채움:

- `InboxKind`는 Z1 여섯 값의 `Literal`, `InboxDraft`는 `target: dict[str, str]` 한 칸(수신자는 읽는 사람). 모르는 종류·이동 키(`club_id`·`post_id`·`guestbook_id`·`stamp_id`)가 하나도 없는 `target`은 `ValueError`(프로그램 오류).
- `dedupe_key` = 종류 + `target` 전체(키 정렬 JSON). **이동 키 밖의 키(예: 변경 안내의 `changed_at`)는 `dedupe_key`에만 쓰고 저장·응답 `target`에서는 뺀다** — C5 "변경이면 변경 시각"을 시그니처를 바꾸지 않고 넣는 방법. CLUB-1 `club_changed`는 `{"club_id": …, "changed_at": <변경 시각 ISO>}`로 부른다.
- `add_inbox_items`는 부른 쪽 트랜잭션 안에서 실행되고(기능 쓰기가 실패하면 함께 되돌려짐), 반환값은 새로 넣은 행 수(이미 있던 안내는 0).
- `title`은 종류별 서버 상수 `TITLES`(임시: 「모임 일정이 확정됐어요」·「모임 일정이 바뀌었어요」·「모임이 취소됐어요」·「모임이 끝났어요」·「다음 모임이 열렸어요」·「운영 기준에 따라 글이 숨겨졌어요」). 모임 이름을 넣으려면 시그니처 변경이 필요하므로 CLUB-2 문구 결정 때 D가 정한다(CLUB-2 C7 가짜 값의 「정독 북클럽이 끝났어요」는 예시).
- `materialize_due`는 `#48`뿐 아니라 **`#47`에서도** 같은 트랜잭션에서 먼저 돈다(내 정보 점이 종료 안내를 놓치지 않게).
- `#49` 본문은 `ids`(UUID 1~100개) 또는 `all: true` **하나만**(둘 다·둘 다 없음·`all: false`·다른 키 → `422 VALIDATION_ERROR`). 응답은 `{ "has_unread": bool }`(#47과 같은 모양). 이미 읽은 행의 `read_at`은 바꾸지 않는다(멱등).
- `#48` 응답은 `{ "items": [InboxItem], "next_cursor": str | null }`, 커서는 MY-1과 같은 (`created_at`, `id`) base64url JSON, 깨진 커서·`limit` 범위 밖은 `422`.

**P2 세부 (구현 때 정함, 기본값(Claude), 2026-11-19 D 발행)** — C2 표의 경로·상태 코드는 그대로, 비어 있던 칸만 채움:

- **B 표 선행(D 결정 2026-11-19):** 운영 대상 표가 없어서 `0012_m2_targets.py`가 `guestbook_entries`(VISIT-3)·`clubs`·`club_participations`·`club_comments`(CLUB-1)·`reports`(LOCAL-4)·`club_comment_requests`·`participation_restrictions`(CLUB-2)를 **각 B 계약 C5 SQL 그대로** 만든다. 열린 제약(길이·사유 코드 CHECK, K2-O1~O5)은 넣지 않았다 — B가 자기 마이그레이션에서 ALTER로 더한다(`local-feed.md`·`book-club.md` P2 허용 파일 개정). `club_reviews`는 B CLUB-2.
- **가드:** `/ops/*` 전부 의존성 `get_operator` 하나. 비로그인·탈퇴·운영자 아님 모두 `404 NOT_FOUND`, 본문·경로 검증(`422`)보다 먼저 돈다.
- **사유:** 모든 쓰기 본문에 `reason`(앞뒤 공백 제거 뒤 1~500자). 없거나 비면 `422 VALIDATION_ERROR` / `reason`. 모르는 키도 `422`.
- **숨김 `POST /ops/targets/{kind}/{id}/hide`** (`kind` = `post`·`guestbook`·`club`·`club_comment`·`stamp` — `stamp`은 2026-11-25 C-92 후속, local-feed V4-13: 공개 스탬프만, 상태 = 숨김이면 `hidden`·공개면 `published`·비공개면 `private`): 대상 `FOR UPDATE` → `status = 'hidden'` → 그 대상의 열린 신고를 `actioned` → `moderation_actions`(`hide`) → 작성자(모임은 `host_id`)에게 `add_inbox_items(kind="moderation")`. 안내 `target`은 `post_id`/`guestbook_id`/`club_id`/`stamp_id`(댓글은 그 모임 `club_id`), `dedupe_key`에만 처리 id(`action_id`)를 넣어 **복구 뒤 다시 숨기면 다시 알린다**. 이미 숨김이면 무변경 `200`. 없는 대상·작성자가 철회·삭제한 대상은 `404`. 응답 `{target_kind, target_id, status}`.
- **복구 `…/restore`:** 숨김 → `published`. 모임은 숨기기 전 상태를 저장하지 않아 `cancel_reason`이 있으면 `canceled`, 없으면 `closed`(새 참가가 갑자기 열리지 않게). 숨김이 아니면 무변경 `200`. 안내 없음.
- **신고 `GET /ops/reports?status=open|actioned|dismissed`**(기본 `open`): 오래된 순 최대 100, 커서 없음. 항목 `{id, target_kind, target_id, reason, text, status, created_at, target_status, target_preview(80자)}`. 신고자는 넣지 않는다. **`POST /ops/reports/{id}/resolve` = 기각**(`open` → `dismissed`, 대상 그대로, 기록 `dismiss`/`report`). 이미 처리된 신고는 무변경 `200`.
- **운영 화면용 읽기 2개(C2에 없던 것, 이번에 더함):** `GET /ops/club-comment-requests?status=pending|…`(기본 `pending`, 항목 `{id, comment_id, club_id, comment_body, comment_status, reason, status, created_at, decided_at}`), `GET /ops/restrictions?state=review|active`(기본 `review` = 재검토 요청 온 해제 전 제한, `active` = 해제 전 전부). 둘 다 오래된 순 최대 100.
- **댓글 요청 결정 `…/decide`** 본문 `{decision: delete_only|delete_and_restrict|rejected, reason, restriction_days?}`. `delete_and_restrict`에는 `restriction_days: 1 | 3 | 7 | null` 필수(K2-O5, 서버 현재 시각부터 계산, `null`은 영구). 기존 호출의 미래 `restriction_ends_at`은 두 필드를 함께 보내지 않는 경우에 호환한다. 다른 결정에는 기간 필드를 보내지 않는다. 삭제는 `club_comments.status = 'deleted'`(기록 `comment_delete`), 제한은 `participation_restrictions`(`reason_kind='comment'`, `source_id` = 요청 id, 기록 `restrict`), 거절은 기록 `dismiss`/`club_comment_request`. 이미 결정된 요청은 다른 결정이 와도 무변경 `200`. 응답 `{id, status, restriction_id}`. 댓글 승인으로 제한을 만들 때 본인이 진행 중이거나 예정된 공개 모임에 참가 중이면 `removed`로 바꾼다. 종료·취소·숨김 모임과 모임을 만든 사람의 자격은 그대로 둔다. 제한 중에는 전체 모임 참가·댓글 작성이 차단된다. 제한 해제·만료 뒤에는 일반 참가 조건을 충족할 때 직접 다시 참가할 수 있다. 댓글 삭제·명단 변경·제한 생성·로그인 가능한 본인에게만 안내 발행은 같은 트랜잭션이다.
- **제한 만들기 `POST /ops/restrictions`** 본문 `{user_id, reason_kind, source_id, reason, ends_at}`(`ends_at` 키 필수, `null` = 기간 없음, 값은 미래). 사용자·원천(`comment` → `club_comment_requests`, `no_show` → `clubs`)이 없으면 `404`. 같은 사람·원인의 해제 전 제한이 있으면 그것을 `200`(연타 멱등), 새로 만들면 `201`. **해제 `…/lift`**: `lifted_at`·`lifted_by` 기록(`lift`), 이미 해제면 무변경 `200`. 응답은 제한 한 건 `{id, user_id, reason_kind, source_id, reason_text, starts_at, ends_at, review_requested_at, lifted_at}`. 운영자 재검토 목록(`state=review`)의 항목에는 #67 최초 요청에서 저장한 선택 글 `review_text`(`str | null`)가 추가된다.
- **운영 화면** `mobile/app/ops/index.tsx` → `OpsScreen`: 사유 칸 하나 + 탭(신고 / 댓글 요청 / 재검토 / 직접 처리(종류 + id로 숨김·복구)). 앱 안에 들어가는 버튼은 없다(운영자가 주소로 연다), `404`면 「찾을 수 없어요」만.

**P4 세부 (구현 때 정함, 기본값(Claude), 2026-11-19 D 발행)** — C2 표의 경로·상태 코드, C5 표는 그대로, 비어 있던 칸만 채움. Q-49 미결정이라 쓰기는 꺼 둠(D 2026-11-19):

- **마이그레이션:** `0015_user_settings.py`(down `0014`)가 C5 `user_settings`를 그대로 만든다. RLS 켬·정책 0개. `nearby_radius_km`은 **칸만** 둔다 — 읽고 쓰는 06 #4·#5는 별도 "내 설정" Step(auth.md 2026-11-18 범위 결정).
- **`PUT /me/settings/return-stats`** 본문 `{consent: bool}`(엄격 bool — `"true"`·`1`·`null`·빠짐·모르는 키 `422 VALIDATION_ERROR`). 응답 `{consent: bool}`. 트랜잭션 첫 SQL `lock_active_user`(탈퇴 `403`), 그다음 upsert. 행이 없으면 만든다(`false`로 처음 보내도 행이 생김). **같은 값이면 무변경**(`consented_at`·`updated_at` 그대로, 멱등). 동의로 바뀌면 `consented_at = now()`, 철회하면 `consented_at = NULL`.
- **철회(Q-49 임시):** 이미 쌓인 집계는 사용자와 이어지지 않아 되돌리지 않는다. 철회 뒤 반납부터 쌓지 않는다.
- **집계 쓰기 `record_return_stat(conn, uid, loan_id, returned_on) -> bool`**(`routers/settings.py`): `#22` `return_loan_tx`가 `on_loan → returned`로 바꾼 **같은 트랜잭션·그 분기 안에서만** 부른다(`loans.py` `[m2-core-D]` 블록 하나 — 다시 눌러도 +0). `RETURN_STATS_WRITE_ENABLED`가 `False`면 아무것도 하지 않는다. 켜져 있으면 대출 주인의 `user_settings.return_stats_consent = true`이고 `loans.library_id`가 있을 때만 `library_return_stats`(도서관-책-`returned_on` 서울 날짜)에 `INSERT … ON CONFLICT DO UPDATE return_count + 1`. 행이 없으면 동의 안 함.
- 켜기는 `policy.py` 한 줄(Q-49 결정 뒤). 그 전 `#22` 동작은 C6 "반납 집계 쓰기 꺼짐" 그대로.

**P5 세부 (구현 때 정함, 기본값(Claude), 2026-11-19 D 발행)** — Z10 범위·C5 표는 그대로, 순서와 고르는 조건만 채움. Z10 상태값은 `0012_m2_targets.py` CHECK와 대조해 모두 허용값임을 확인(방명록 `withdrawn`, 참가 `left`, 댓글 `deleted`, 모임 `canceled` — `clubs_cancel_reason` 제약 때문에 사유 필수):

- **지금 `main`에 있는 표만 연결한다.** `WITHDRAWAL_STEPS` 순서(⓪ `users`는 맨 앞 그대로): ① 공개 철회 — `posts` → `guestbook_entries` → `club_participations` → `club_comments` → `clubs` ② 개인 삭제 — `post_reactions`·`post_bookmarks` → `loans` → `loan_plans` → `inbox_items` → `user_settings` ③ `user_profiles` 익명화.

| 표 (소유) | 고르는 조건 | 처리 |
| :--- | :--- | :--- |
| `guestbook_entries` (B VISIT-3, `0012`) | `user_id = :uid AND status = 'published'` | `status = 'withdrawn'`, `updated_at = now`. `hidden`은 운영 기록이라 그대로(posts와 같음) |
| `club_participations` (C CLUB-1, `0012`) | `user_id = :uid AND state = 'joined'` | `state = 'left'`, `updated_at = now`. `removed`는 그대로. 시작 뒤 모임도 나감(K1-4 시작 뒤 취소 금지는 탈퇴에 적용 안 함) |
| `club_comments` (C CLUB-1, `0012`) | `user_id = :uid AND status = 'published'` | `status = 'deleted'`. `hidden`은 그대로 |
| `clubs` (C CLUB-1, `0012`) | `host_id = :uid AND status IN ('open','closed') AND (starts_at IS NULL OR starts_at > now)` | `status = 'canceled'`, `cancel_reason = '만든 사람이 탈퇴했어요'`(book-club.md CLUB-1 C5), `updated_at = now`. 시작한 모임·`hidden`·이미 `canceled`는 그대로. **남아 있는 참가자(`joined`, 본인 제외)에게 `club_canceled` 안내**(K1-8과 같음, `target = {club_id}`) |
| `inbox_items` (D P1, `0011`) | `recipient_id = :uid` | 삭제 |
| `user_settings` (D P4, `0015`) | `user_id = :uid` | 삭제 |
| `reports` (B LOCAL-4, `0012`)·`club_comment_requests`·`participation_restrictions` (C CLUB-2, `0012`), `moderation_actions`·`operators` (D P2, `0013`) | — | **남김**(운영 기록, local-feed.md LOCAL-4·book-club.md CLUB-2 C5). 탈퇴한 운영자는 `get_operator`가 인증 단계 `403`을 `404`로 바꿔 막는다 |

- **아직 `main`에 없는 표 — 그 Step 머지 뒤 D가 P5 후속으로 `me.py`·`test_me_withdraw.py`에 더한다**(`me.py`에 대기 목록 주석): `posts.reading_log_id` `NULL`(B LOCAL-3, `reading_logs` 삭제보다 먼저) → `reading_logs` 삭제(A READ-1), `stamp_bookmarks` → `visit_stamps` 삭제(B VISIT-4, 북마크 먼저). `club_reviews`는 CLUB-2를 통합하는 PR #284의 P5 연결에서 본인 행을 삭제한다(공유 게시물은 `posts` 규칙대로 먼저 철회). Z10의 "스탬프"는 `visit_stamps`다(local-feed.md VISIT-4 C5).
- H-GIT-06: 연결하는 표가 모두 이미 `main`에 있어(`0011`·`0012`·`0015`) 커밋 하나로 둔다. `me.py` 블록 표식으로 소유를 나눈다 — `[m2-core-D]`(`inbox_items`·`user_settings`), `[m2-core-D+B]`(`guestbook_entries`), `[m2-core-D+C]`(`clubs`·`club_participations`·`club_comments`, book-club 2026-11-19 B→C 재배분).

#### C3. 요청·응답 필드

| 구분 | 필드/키 | 타입 | 필수 | null 허용 | 설명 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `InboxItem` | `id` | `str (UUID)` | Y | N | |
| `InboxItem` | `kind` | `InboxKind` | Y | N | Z1 |
| `InboxItem` | `title` | `str` | Y | N | 서버가 만든 한 줄(문구는 CLUB-2·LOCAL-4 열린 칸 값을 서버 상수로) |
| `InboxItem` | `target` | `{ club_id?: str; post_id?: str; guestbook_id?: str; stamp_id?: str }` | Y | N | 누르면 갈 곳. `stamp_id`(C-92 후속 운영 숨김 안내)는 `guestbook_id`처럼 이동 화면 없음 |
| `InboxItem` | `created_at` | `str` | Y | N | ISO 8601 `+09:00` |
| `InboxItem` | `read` | `bool` | Y | N | |
| 응답(#31) | `pages[]` | `local-feed.md` VISIT-3 C3 `ShelfPage` | Y | N | |
| 응답(#11) | `look` | `"modern" \| "warm" \| "toffee" \| "oxford"` | Y | Y | 배정 전 `null`(앱은 `warm`) |
| 요청(`PUT /me/settings/return-stats`) | `consent` | `bool` | Y | N | |

#### C4. 플랫폼 분기 표

`N/A: 서버 작업과 운영 화면(공통 View). 분기 없음.`

#### C5. 테이블

```sql
-- NNNN_inbox_items.py
CREATE TABLE inbox_items (
  id           uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  recipient_id uuid        NOT NULL REFERENCES users(id),
  kind         text        NOT NULL CHECK (kind IN ('club_confirmed','club_changed','club_canceled','club_ended','club_next','moderation')),
  target       jsonb       NOT NULL,
  dedupe_key   text        NOT NULL,                      -- kind + target + (변경이면 변경 시각) — 같은 안내 한 번
  title        text        NOT NULL,
  read_at      timestamptz NULL,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT inbox_once UNIQUE (recipient_id, dedupe_key)
);
CREATE INDEX ix_inbox_recipient ON inbox_items (recipient_id, created_at DESC, id DESC);

-- NNNN_ops.py
CREATE TABLE operators (user_id uuid PRIMARY KEY REFERENCES users(id), created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE moderation_actions (
  id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  actor_id    uuid        NOT NULL REFERENCES users(id),
  action      text        NOT NULL CHECK (action IN ('hide','restore','dismiss','comment_delete','restrict','lift','look_assign','theme_edit')),
  target_kind text        NOT NULL,
  target_id   text        NOT NULL,
  reason      text        NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);

-- NNNN_looks_themes_settings.py
ALTER TABLE libraries ADD COLUMN look text NULL CHECK (look IS NULL OR look IN ('modern','warm','toffee','oxford'));
ALTER TABLE libraries ADD COLUMN look_assigned_by text NULL CHECK (look_assigned_by IS NULL OR look_assigned_by IN ('auto','operator'));
CREATE TABLE shelf_themes (
  id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  library_id  bigint      NULL REFERENCES libraries(id),  -- NULL = 전체 공통 (Z7 임시)
  title       text        NOT NULL,
  starts_on   date        NOT NULL,
  ends_on     date        NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT shelf_themes_period CHECK (ends_on >= starts_on)
);
CREATE TABLE shelf_theme_books (
  theme_id uuid   NOT NULL REFERENCES shelf_themes(id),
  book_id  bigint NOT NULL REFERENCES books(id),
  position smallint NOT NULL CHECK (position BETWEEN 1 AND 3),
  PRIMARY KEY (theme_id, position)
);
CREATE TABLE user_settings (
  user_id              uuid        PRIMARY KEY REFERENCES users(id),
  nearby_radius_km     smallint    NOT NULL DEFAULT 3 CHECK (nearby_radius_km IN (3, 5)),
  return_stats_consent boolean     NOT NULL DEFAULT false,
  consented_at         timestamptz NULL,
  updated_at           timestamptz NOT NULL DEFAULT now()
);
-- 0020_shelf_holdings.py (2026-11-23 D Q-47 확정 후속)
ALTER TABLE shelf_themes ADD COLUMN priority smallint NOT NULL DEFAULT 1 CHECK (priority BETWEEN 1 AND 3);
ALTER TABLE shelf_themes ADD COLUMN basis_label text NULL CHECK (basis_label IS NULL OR char_length(basis_label) BETWEEN 1 AND 40); -- 0031 C-94
-- shelf_theme_books.position CHECK를 1..20으로 확장
ALTER TABLE popular_books_cache ADD COLUMN provider_class_name text NULL;
CREATE TABLE library_holdings_snapshots (
  book_id     bigint      NOT NULL REFERENCES books(id),
  region_code text        NOT NULL CHECK (region_code ~ '^[0-9]{2}$'),
  fetched_at  timestamptz NOT NULL,
  PRIMARY KEY (book_id, region_code)
);
CREATE TABLE library_holdings_cache (
  book_id     bigint NOT NULL,
  region_code text   NOT NULL,
  library_id  bigint NOT NULL REFERENCES libraries(id),
  PRIMARY KEY (book_id, region_code, library_id),
  FOREIGN KEY (book_id, region_code) REFERENCES library_holdings_snapshots (book_id, region_code) ON DELETE CASCADE
);
CREATE INDEX ix_library_holdings_cache_library ON library_holdings_cache (library_id, book_id, region_code);
-- 모든 새 표 ENABLE ROW LEVEL SECURITY, 정책 0개
```

- "같은 범위·같은 우선순위에서 기간 중첩 금지"(Z7)는 서버 쓰기 잠금(`shelf_themes` advisory xact lock)으로 보장한다. 소장 배치 CLI는 `server/`에서 `uv run python -m app.services.provider_engine sync-theme-holdings`로 실행한다.

#### C6. 검증과 에러 처리

| 조건 | HTTP / `code` | 기록 보장 |
| :--- | :--- | :--- |
| 운영자 아님 | `404 NOT_FOUND` (모든 `/ops/*`) | 무변경 |
| 사유 없이 운영 처리 | `422 VALIDATION_ERROR` / `reason` | 무변경 |
| 테마 기간 겹침 | `409 THEME_OVERLAP` | 무변경 |
| 남의 알림 읽음 처리 | 무시(본인 것만 바뀜), `200` | 남의 행 무변경 |
| 반납 집계 쓰기 꺼짐 | `#22`는 지금과 같음(집계 쓰기 없음) | 집계 무변경 |
| 비로그인 | `401` | — |

#### C7. 다른 기능과 닿는 곳과 가짜 값

| 소비자 | 쓰는 것 | 이 파트 머지 전 가짜 값 |
| :--- | :--- | :--- |
| B VISIT-3 | `#31` | `local-feed.md` VISIT-3 C7 |
| B VISIT-4 | `#11` `look` | `local-feed.md` VISIT-4 C7 |
| B LOCAL-4 | 운영 처리·작성자 안내 | N/A |
| B CLUB-1·CLUB-2 | `add_inbox_items`, `register_inbox_source`, `#47`~`#49`, 운영 승인·제한 | `book-club.md` CLUB-2 C7 |
| A MY-2 | `#47` | `my-collection.md` MY-2 C7 |
| C `loan-assistant` LOAN-2 | `#22` 집계 쓰기(Z9) | N/A: D가 `loans.py` 반납 경로에 붙인다(C 파일이지만 D 공통 블록 하나만, 켜는 것은 Q-49 뒤) |

### 구현 계획

#### P1. 확인한 기존 코드 전제

| 참조 대상 | 실제 경로와 줄 | 재사용 |
| :--- | :--- | :--- |
| 탈퇴 순서 | `server/app/routers/me.py:28-89` | M2 표를 순서에 더함(Z10) |
| 반납 집계 표 | `server/migrations/versions/0009_library_return_stats.py:16-24` | 쓰기만 더함 |
| 인기 캐시 | `0002_public_reference.py:135-187`, `server/app/services/provider_engine.py` | `scope='library'` 읽기 |
| 룩 토큰 | `mobile/src/theme/tokens.ts:10,31` | 서버 값 이름을 같게 |

#### P2. 파트 분할과 담당 파일

| 파트 | 수정/생성 허용 파일 | 먼저 필요한 소비자 |
| :--- | :--- | :--- |
| `M2-0-P1` 알림함 | `server/migrations/versions/NNNN_inbox_items.py`, `server/app/services/inbox.py`, `server/app/routers/inbox.py`, `server/app/main.py`(`[m2-core-D]`), `server/tests/test_inbox.py` | CLUB-1, MY-2 |
| `M2-0-P2` 운영자·운영 처리 | `server/migrations/versions/0012_m2_targets.py`(B 표 선행, 2026-11-19 D 결정), `server/migrations/versions/0013_ops.py`, `server/app/routers/ops.py`, `server/app/main.py`(`[m2-core-D]`), `mobile/app/ops/index.tsx`, `mobile/src/features/ops/OpsScreen.tsx`, `server/tests/test_ops.py` | LOCAL-4, CLUB-2 |
| `M2-0-P3` 룩·서가 테마·책장 | `server/migrations/versions/0014_looks_themes_settings.py`, `server/migrations/versions/0020_shelf_holdings.py`(2026-11-23 Q-47 후속), `server/app/services/looks.py`, `server/app/services/theme_holdings.py`, `server/app/services/provider_engine.py`(`holdings_page`·`sync-theme-holdings`·인기 `class_nm`), `server/app/policy.py`, `server/app/routers/libraries.py`(`#11` `look`, `#31`), `server/app/routers/ops.py`(룩·테마 운영 경로), `mobile/src/features/local-feed/Bookshelf.tsx`·`bookshelf.test.tsx`(4권 가변 폭, D 보완), `server/tests/test_looks_shelf.py`, `server/tests/test_lib_engine.py`, `server/tests/test_libraries.py` | VISIT-3, VISIT-4 |
| `M2-0-P4` 반납 집계 동의·쓰기 | 새 마이그레이션 `NNNN_user_settings.py`(C5 `user_settings`, P3가 0014를 룩·테마만으로 머지해서), `server/app/routers/settings.py`, `server/app/routers/loans.py`(`#22` 안 D 블록 하나), `server/app/policy.py`(`RETURN_STATS_WRITE_ENABLED`), `server/tests/test_return_stats.py` | VISIT-3 ① |
| `M2-0-P5` 탈퇴 연결 | `server/app/routers/me.py`, `server/tests/test_me_withdraw.py` | 각 M2 표가 머지된 뒤 차례로(1차: `0011`·`0012`·`0015` 표, 2026-11-19. 남은 표는 P5 세부 대기 목록) |

#### P3. 새 라이브러리

| 쪽 | 패키지 | 용도 |
| --- | --- | --- |
| 서버·앱 | 없음 | — |

#### P4. 핵심 흐름 골격

```python
# services/inbox.py
_SOURCES: dict[str, Callable] = {}
def register_inbox_source(kind, fn): _SOURCES[kind] = fn
def add_inbox_items(conn, recipients, kind, target) -> int:
    key = dedupe_key(kind, target)
    return sum(conn.execute(INSERT_ON_CONFLICT_DO_NOTHING, {...}).rowcount for uid in set(recipients))
def materialize_due(conn, user_id, now) -> int:
    n = 0
    for kind, fn in _SOURCES.items():
        for d in fn(conn, user_id, now): n += add_inbox_items(conn, [user_id], kind, d.target)
    return n
# GET /me/inbox: run_db 안에서 materialize_due → 목록 읽기 (같은 트랜잭션, 외부 I/O 없음)

# services/looks.py — Z6
def assign_look(conn, library_id):
    row = select_library(conn, library_id)
    if row.look: return row.look                                   # 한 번 정하면 그대로
    near = libraries_within_km(conn, row, 5.0)                     # 직선거리, 자기 제외
    used = Counter(l.look for l in near if l.look in ("warm","toffee","oxford"))
    pick = min(("warm","toffee","oxford"), key=lambda p: (used[p], p))
    save_look(conn, library_id, pick, by="auto")
    return pick
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 기대 단언 |
| :--- | :--- | :--- |
| M2-0-P1 | `inbox items are recipient only` | 남의 알림 안 보임, 남의 id 읽음 처리해도 남의 행 무변경 |
| M2-0-P1 | `same notice is stored once` | 같은 `dedupe_key` 두 번 → 행 1 |
| M2-0-P1 | `due sources materialize on read only once` | 두 번 읽어도 한 번 |
| M2-0-P2 | `ops routes are 404 for non operators` | 모든 `/ops/*` `404` |
| M2-0-P2 | `hide removes target everywhere and records reason` | 목록·직접 조회에서 사라짐, `moderation_actions` 1행, 작성자 `moderation` 안내 1 |
| M2-0-P2 | `ops never exposes private data` | 운영 응답에 독서 기록·대출·비공개 스탬프·북마크 키 없음 |
| M2-0-P3 | `look stays once assigned and differs when two or fewer nearby` | 새 도서관이 생겨도 기존 값 그대로, 주변 2곳 이하면 서로 다름 |
| M2-0-P3 | `operator can only set modern or reassign` | 재배정 기록 남음 |
| M2-0-P3 | `shelf omits empty pages` | 테마 없음·집계 부족 → 그 페이지 없음 |
| M2-0-P4 | `return stats write stays off until enabled` | 상수 `False`면 동의해도 집계 무변경 |
| M2-0-P4 | `return stats rows have no user or loan id` | 표 컬럼에 `user_id`·`loan_id` 없음 |
| M2-0-P5 | `withdraw cleans m2 tables in order` | Z10 표마다 기대 상태(1차는 `main`에 있는 표), 게시물 `reading_log_id` `NULL`(LOCAL-3·READ-1 머지 뒤 P5 후속에서 단언 추가) |

## P8 대략 위치 계약 (2026-11-25)

사용자 채택 A. 홈과 책 상세가 공유할 수동 시작점이다. 기존 K18은 수동 시작점이 없는 홈에 계속 적용한다. API·저장 키는 이번 공동 설계에서 확정한 값이다.

| 경계 | 요청과 결과 |
| --- | --- |
| 장소 검색 | #73 `POST /api/v1/places/search`, 비로그인 가능. JSON `{"query":"충장로 우체국"}`. 앞뒤 공백 제거 후 2~100자. 잘못된 입력은 422 `VALIDATION_ERROR`, detail `query`. 검색어가 서버 접근 로그의 URL에 남지 않도록 본문으로 보낸다. |
| 200 응답 | `{"items":[{"id":"123","name":"광주충장로우체국","area_label":"광주광역시 동구","lat":35.15,"lng":126.91}]}` (예시 좌표). 모든 필드 필수. 공급자 순서대로 최대 5개. 이름과 ID는 비어 있지 않은 문자열, 위·경도는 각각 −90~90·−180~180 안의 유한수. 지역명은 시·도와 존재하는 시·군·구까지만 표시(세종 등 단층 지역 허용). 전체 주소·전화번호는 응답에서 제외. |
| 조회 엔진 | 기존 서버 설정 `kakao_rest_api_key` 사용. DB 트랜잭션 밖에서 Kakao Local `/v2/local/search/keyword.json`에 query·size=5 전달. x는 lng, y는 lat. 키워드 검색 1회, 전체 주소 지오코딩은 이번 채택 범위 밖. 검색어·주소·좌표·인증 헤더는 저장하거나 로그에 남기지 않는다. [카카오 로컬 공식 문서](https://developers.kakao.com/docs/ko/local/dev-guide) |
| 실패와 빈 결과 | 정상 0건만 200 빈 배열. 키 미설정·권한 부재·시간 초과·잘못된 공급자 응답은 503 `PROVIDER_UNAVAILABLE`, 한도 초과는 429 `PROVIDER_LIMIT`. 공통 오류 포맷. 앱은 재시도와 지역 선택을 제공한다. |
| 기기 데이터 | `localone:rough_start:v1`에 선택한 후보의 `{lat,lng,area_label}`만 저장한다. 기기 공통 설정이며 선택 전에는 쓰지 않는다. 기존 설치의 키 부재와 손상값은 기존 흐름으로 복구한다. 저장·삭제 실패는 사용자에게 알리고 완료로 표시하지 않는다. 설정의 ‘대략적인 위치 지우기’는 이 키만 삭제한다. |
| 위치 출처 | `locate(signal)`은 계속 기기 위치만 반환한다. 홈·주변 소장 조회가 기기 위치를 못 받으면 유효한 수동 시작점을 사용한다. 기기 위치를 다시 받으면 우선한다. 수동 시작점도 없으면 홈은 K18, 책 상세는 기존 지역 선택. 좌표를 쓰는 기존 주변 조회 외에 계정 프로필·서버 DB 저장은 없다. |
| 동시성 | 입력 변경·검색 닫기·두 글자 미만은 이전 요청 무효화. 이전 응답은 후보, 현재 위치, 저장값을 바꾸지 않는다. 선택·삭제 후에는 홈과 다시 연 조회 창이 최신 값을 읽는다. 권한 허용하기는 기존 권한 요청 동선을 유지한다. |

**검증 조건** — 정상 0건과 공급자 오류 분리, x/y 매핑, 지역 표시 정규화, 검색어 길이 경계, 이전 검색의 늦은 응답, 검색 취소 전후 저장 0회, 선택 후 재실행, 삭제 후 기존 흐름, GPS 회복 시 우선, 비로그인 홈·조회 창에서 같은 시작점. 실제 Kakao 권한·한도 및 Android·iOS 저장소 확인은 구현 검증 단계에 남긴다.
