# 로그인 (`auth`) 기술 계약서

> 이 파일은 AUTH Feature의 계약서다. Step마다 절을 하나씩 둔다: **AUTH-1**, **AUTH-2 로그아웃·철회 세션 거부**, **AUTH-3 탈퇴·데이터 처리**(2026-11-18 D 기준선, C-71). AUTH-2·AUTH-3은 맨 아래 두 절이다.
> 상태: **D 계약 검토 반영·B1 확정(2026-11-13).** 2026-11-16 C-61: A2 개정(Apple 켜기 설정, 기본 꺼짐)·C3·C4·C7·P2·P3, 태스크 AUTH-1-P7 추가. 2026-11-18 C-67: C4 Google 행에 네이티브 복귀 주소 처리(`+native-intent.tsx`) 추가, 태스크 AUTH-1-P8 추가. 계약 C1~C7의 기술 검토를 반영했다. A5~A8은 D 추가 답(C-59)으로 확인했다. 구현 계획은 6파트로 재분할했으며 A9는 B 배치 확정(C-60)이다. 이번 작업은 문서·시안까지이며 구현은 시작하지 않는다.
> **2026-11-13 재배치**: `### 계약`(C1~C7)과 `### 구현 계획`(P1~P5) 두 덩어리로 자리만 옮겼다(내용은 그대로). 옛 번호 → 새 번호: §0→C1, §3.1→C2, §3.2→C3, §3.3→C4, §3.4→C5, §4→C6, §6→C7 / §1→P1, §2→P2, §3.5→P3, §5→P4, §7→P5. 템플릿·`prompts/3_구현.md`·`skills/pr-review`도 C/P 번호로 맞췄다(C-59). 남은 옛 문서 참조는 이 대응표로 읽는다.
> **2026-11-18 페이지 디자인 1차(코드 레포 C-73, 병렬 작업 L1·L3c, `DESIGN.md` "페이지 적용 레시피" 기본값):** AUTH-2 C3·AUTH-3 C3 화면 버튼 줄의 `/settings` **화면 모양**만 바꿨다(확인 칸 곡률 9999 → 무광 면 곡률 9, 확인 칸이 열리면 주 버튼은 `"탈퇴하기"` 하나). 문구·흐름(W4·W5)·API·시험 이름은 바뀌지 않는다. 반영 코드는 L4(`진행_L4_설정.md`). 이전 줄은 git 이력에 있다.

---

## AUTH-1 가입·로그인

- **담당 역할**: D · **대상 브랜치**: `main`
- **기준 명세서**: 주니어 세부 명세서 없음(D 담당 Step). 대신 아래를 기준으로 쓴다.
  - 코드 레포 `개발산출물/02_요구사항_정의서.md` AUTH-01·USR-01·USR-02, AC-AUTH·AC-ISOLATION (커밋 `9ad84f7`)
  - 코드 레포 `개발산출물/모호점_해소_기록.md` "2026-11-13 계약 전 확인 답변" AUTH-1 + **Q-52**(같은 날 D가 다시 결정한 내용으로 대체됨)
  - 이 절의 "결정" 번호(A1~A9)를 명세서 결정 번호 대신 쓴다
- **기준선**: 코드 레포 `개발산출물/기준선.md`의 `B1` (2026-11-13, 계약 C1~C7·조건부 구현 계획. 구현 착수 허가와는 별개)
- **선행 설계**: 코드 레포 `개발산출물/05_ERD_및_DB설계서.md` §3.1 users·§4, `개발산출물/06_기능_API_정의서.md` §2.1 1~3행·§3
- **작성자**: D (시니어)

> **구현 Claude 필수 지침**:
> 1. 이 계약서의 파일 목록, 시그니처, 에러 코드, 핵심 흐름 골격(의사코드)을 생략하거나 바꾸지 말 것.
> 2. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### 계약

> 다른 기능이 기대는 약속이다. 주니어 Claude는 이 덩어리만 읽어도 된다. 고치는 커밋은 머리말 `contract:`.

#### C1. 결정 (명세서 결정 대신)

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| A1 | 로그인은 **Supabase Auth**가 맡는다. 앱이 Supabase로 로그인하고, 서버는 자체 토큰을 만들지 않고 **Supabase가 발급한 access JWT만 검증**한다 | 확인 | D 2026-11-13 (Q-52 ①). 11/13 앞선 답변의 "자체 HS256 발급·`token_type` 검사"를 대체 |
| A2 | 제공자는 Google·Apple. **Apple 버튼은 iOS에서만** 보이고, Android·웹은 Google만 보인다. **단, 앱 설정 `EXPO_PUBLIC_APPLE_SIGNIN_ENABLED`가 정확히 `"true"`가 아니면(기본 꺼짐) iOS에서도 Apple 버튼을 그리지 않고 Sign in with Apple 권한도 앱에 넣지 않는다.** Apple 로그인 코드는 그대로 둔다. 유료 Apple Developer 계정이 생기면 값만 켠다 | 확인(2026-11-16 개정, C-61) | Q-15 해소, D 2026-11-13 (Q-52 ②). 개정: D 2026-11-16 — 유료 Apple Developer 계정 없음·스토어 출시 안 함(교육 기관 제출용). [Apple 지원 기능 표](https://developer.apple.com/help/account/reference/supported-capabilities-ios)에서 Sign in with Apple은 유료(ADP)만 표시, 무료 칸 비어 있음 |
| A3 | 서버의 JWT 검증은 Supabase **JWKS 공개키**(`<SUPABASE_URL>/auth/v1/.well-known/jwks.json`)로 한다. 허용 알고리즘 `ES256`·`RS256`만(그 밖의 `HS256`·`none`은 거부). 필수 검사: 서명, `iss` = `<SUPABASE_URL>/auth/v1`, `aud` = `authenticated`, `exp`, `sub`(UUID), `role` = `authenticated`. 키 회전은 Supabase가 하고 서버는 공개키를 다시 받아 따라간다 | 확인 | D 2026-11-13 (Q-52 ③), Supabase 문서 "JWT Signing Keys" |
| A4 | 리프레시 토큰은 Supabase가 발급·저장한다. **이 레포는 세션 테이블을 만들지 않는다.** 철회된 세션 거부(AUTH-02)는 AUTH-2에서 JWT의 `session_id`로 Supabase 세션이 살아 있는지 보는 방식으로 정한다 | 확인 | D 2026-11-13 (Q-52 ④) |
| A5 | 서버 DB에는 `users` 한 테이블만 만든다. 기본 키는 Supabase 사용자 id(`sub`)이고, 이메일·이름·제공자 정보는 저장하지 않는다(Supabase `auth` 스키마에만 있다) | 확인 | 02 §3 "이메일·인증 수단은 공개 프로필에서 제외", 개인정보 최소화  · D 2026-11-13 추가 답: "이번에 네 기본값 검토·확정" (C-59) |
| A6 | `users` 행은 앱이 로그인 직후 부르는 `POST /api/v1/auth/session`이 만든다(처음이면 생성, 있으면 그대로). 다른 모든 기능은 `get_current_user`를 쓰고, 행이 없으면 `401 AUTH_NOT_REGISTERED`로 거부한다 | 확인 | 읽기 요청이 행을 만들지 않게 쓰기 지점을 하나로 둠  · D 2026-11-13 추가 답: "이번에 네 기본값 검토·확정" (C-59) |
| A7 | 같은 이메일의 Google·Apple 계정은 Supabase 기본 "자동 연결"을 그대로 둔다(한 사용자로 합쳐짐). Apple의 "이메일 가리기"를 쓰면 다른 이메일이라 별도 사용자가 된다 | 확인 | [Supabase Identity Linking](https://supabase.com/docs/guides/auth/auth-identity-linking)(검증된 이메일 등 Supabase 연결 조건을 그대로 따름, 앱이 이메일로 사용자를 합치지 않음)  · D 2026-11-13 추가 답: "이번에 네 기본값 검토·확정" (C-59) |
| A8 | 앱의 세션 저장은 Supabase React Native 가이드의 방식으로 기기 저장소(네이티브 `AsyncStorage`, 웹 `localStorage`)에 둔다. 암호화 저장(`LargeSecureStore`)은 쓰지 않는다 | 확인 | [Supabase React Native 가이드](https://supabase.com/docs/guides/auth/quickstarts/react-native)의 AsyncStorage 예시. 암호화 저장은 아니며 출시(RELEASE) 전에 다시 본다  · D 2026-11-13 추가 답: "이번에 네 기본값 검토·확정" (C-59) |
| A9 | **후보 B 확정:** 상단 소개·주요 컬러의 현재 책 모양을 로고로 발전시키는 방향, 하단 제공자 버튼. 코드 레포 `개발산출물/시안/AUTH-1_로그인_시안.html`의 B가 기본 선택이며 A·C도 보존 | 확인(확정, C-60) | D 2026-11-13: 미관·앱의 색감·시연에서 텍스트보다 기억에 남는 로고가 이유. 원문은 코드 레포 정리안 §5. 별도 최종 로고 자산은 미제작. 문구·인증 동작은 C3·C6 유지 |

#### C2. 엔드포인트 / 다른 기능이 가져다 쓰는 함수

| 메서드·경로 (`/api/v1` 접두어) | 인증 필요 | 성공 상태 | 날짜 형식 | 목록이면 페이지·정렬 | 같은 요청을 연타·재시도하면 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `POST /api/v1/auth/session` | 예 (Supabase access JWT, `Authorization: Bearer <jwt>`. `users` 행이 아직 없어도 된다 — `verify_access_token`만 거침) | `200` (처음·두 번째 모두 200, 처음이면 `is_new: true`) | `created_at`: ISO 8601 초 단위, `+09:00`(KST) | N/A (목록 아님) | `200` / `is_new: false`, `users` 행 1개 그대로(동시에 두 번 와도 `ON CONFLICT DO NOTHING`으로 1개) |
| `GET /api/v1/me` | 예 (`get_current_user`) | `200` | `created_at`: 위와 같음 | N/A (목록 아님) | N/A (읽기만, 몇 번 해도 같음) |

주요 함수(엔드포인트가 아닌 것, AUTH-1-P1 `server/app/auth.py`(JWT), AUTH-1-P3(개인 사용자 조회)):

- `@dataclass(frozen=True) class CurrentUser: id: uuid.UUID; session_id: str | None` — 다른 기능이 받는 "로그인한 사용자". `session_id`는 AUTH-2가 쓴다.
- `async def verify_access_token(request: Request) -> CurrentUser` — 헤더 확인·JWT 검증만 한다(DB를 보지 않음). 실패는 `ApiError`(예외 #1~#4).
- `async def get_current_user(request: Request) -> CurrentUser` — **모든 기능의 개인 데이터 엔드포인트가 `Depends(get_current_user)`로 쓴다.** `verify_access_token` 뒤 `users` 행이 있고 `status = 'active'`인지 본다(예외 #5·#6).
- `server/app/db.py`: `async def run_db(engine: Engine, fn: Callable[[Connection], T]) -> T` — `with engine.begin() as conn: return fn(conn)`를 `asyncio.to_thread`로 돌린다(트랜잭션 하나). 연결 실패는 `ApiError(503, "DB_UNAVAILABLE", "데이터베이스에 연결하지 못했어요.")`. 이후 기능도 이 함수를 쓴다.

앱 쪽 함수(AUTH-1-P5):

- `mobile/src/auth/AuthProvider.tsx`: `useAuth(): { status: "loading" | "signedOut" | "signedIn"; userId: string | null; signInWithGoogle(): Promise<SignInResult>; signInWithApple(): Promise<SignInResult> }`, `type SignInResult = { ok: true } | { ok: false; reason: "cancelled" | "failed" | "network" }`
- `mobile/src/auth/apiFetch.ts`: `apiFetch(path: string, init?: RequestInit): Promise<Response>` — `Authorization: Bearer <access_token>`을 붙인다. 응답이 `401 AUTH_EXPIRED`면 `supabase.auth.refreshSession()` 뒤 **한 번만** 다시 보낸다. `401 AUTH_NOT_REGISTERED`면 `POST /api/v1/auth/session` 뒤 **한 번만** 다시 보낸다. 복구 요청이 실패하면 원 요청을 다시 보내지 않고 그 실패를 반환한다. 최초 요청의 복구·재전송은 전체 합계 한 번뿐이다(갱신 후 미등록 등 오류가 바뀌어도 다시 복구하지 않음). 로그인 등록 요청은 raw 전송으로 보내 자기 자신을 재호출하지 않는다. 다시 보내도 실패하면 그 응답을 그대로 돌려준다. **다른 기능의 화면은 서버를 부를 때 이 함수를 쓴다.**

- **서비스 함수 안에서 오류를 올리는 방식(이 계약서에서 처음 정함, 모든 기능 공통)**: `server/app/common.py`에 `class ApiError(Exception)`(`status_code: int, code: str, message: str, detail: str = ""`)를 두고, `main.py`의 처리기가 `error_response(...)`로 바꾼다. 서비스·의존성 함수는 `raise ApiError(401, "AUTH_INVALID", "...")`처럼 올린다. 이후 계약서의 골격도 이 이름을 쓴다.

#### C3. 요청·응답 필드와 화면 문구

| 구분 | 필드/키 | 타입 | 필수 | 설명·고정 문구 (결정 대응) |
| :--- | :--- | :--- | :--- | :--- |
| 요청 헤더 | `Authorization` | `str` | Y | `Bearer <Supabase access JWT>` (A1·A3) |
| 요청 본문 (`POST /auth/session`) | 없음 | — | — | 본문은 읽지 않는다. `user_id` 등을 보내도 무시하고 토큰의 `sub`만 쓴다(불변 조건 4) |
| 응답 (`POST /auth/session`) | `user_id` | `str (UUID)` | Y | 토큰의 `sub` (A5) |
| 응답 (`POST /auth/session`) | `status` | `str` | Y | `"active"` 고정(이 Step에서 다른 값은 응답하지 않음 — 탈퇴는 예외 #6) |
| 응답 (`POST /auth/session`) | `is_new` | `bool` | Y | 이번 요청이 행을 만들었으면 `true` (A6) |
| 응답 (`POST /auth/session`) | `created_at` | `str (ISO 8601, +09:00)` | Y | 행이 처음 만들어진 시각 |
| 응답 (`GET /me`) | `user_id`, `status`, `created_at` | 위와 같음 | Y | `is_new` 없음 |
| 서버 설정 | `SUPABASE_URL` | `str` | `production`에서 Y | 예: `https://<project-ref>.supabase.co`(끝 `/` 없음). 비밀값 아님. `local`·`test`는 빈 값 허용, 비어 있으면 인증 엔드포인트가 예외 #4 |
| 앱 설정 | `EXPO_PUBLIC_SUPABASE_URL`, `EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | `str` | Y | publishable 키는 앱에 넣어도 되는 공개 키다(NFR-04의 "비밀값"이 아님). `service_role`·secret 키는 앱·Git에 넣지 않는다 |
| 앱 설정 | `EXPO_PUBLIC_APPLE_SIGNIN_ENABLED` | `str` | N | Apple 로그인 켜기(A2). 정확히 `"true"`일 때만 켜짐, 없음·빈 값·`false`·그 밖의 값은 꺼짐(기본 꺼짐). `mobile/src/auth/platform.ts`와 `mobile/app.config.js`가 같은 값을 본다. 바꾸면 네이티브 앱은 `prebuild`부터 다시 빌드한다 (C-61) |
| 화면 문구 | 로그인 화면 제목 | — | — | `"동네한권에 로그인"` — 기본값(Claude) |
| 화면 문구 | Google 버튼 | — | — | `"Google로 계속하기"` — 기본값(Claude) |
| 화면 문구 | Apple 버튼 | — | — | `expo-apple-authentication`의 `AppleAuthenticationButton`(유형 `CONTINUE`) — Apple 지침상 공식 버튼을 쓴다 |
| 화면 문구 | 진행 중 | — | — | 버튼 자리에 진행 표시, `accessibilityLabel` `"로그인하는 중"` |
| 화면 문구 | 스모크 화면 상태 줄 | — | — | `"로그인함"` / `"로그인 안 함"` + `"로그인"` 버튼(→ `/login`) |

#### C4. 플랫폼 분기 표 (분기는 모두 `mobile/src/auth/platform.ts` 한 곳)

| 분기 지점 | 공통 처리(기본) | iOS | Android | 웹 | 분기를 모아 둘 곳 | 확인 (웹·Android: 담당 / iOS: D) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Apple 버튼 보이기 | `isAppleSignInAvailable()`이 `false`면 그리지 않는다. **`EXPO_PUBLIC_APPLE_SIGNIN_ENABLED`가 `"true"`가 아니면 모든 플랫폼에서 `false`**(C-61) | 켜짐: `AppleAuthentication.isAvailableAsync()` 결과 / 꺼짐(기본): `false` | 항상 `false` | 항상 `false` | `mobile/src/auth/platform.ts` (AUTH-1-P4에서 만듦) | Android·웹에서 Apple 버튼 없음 / iOS(꺼짐): 버튼 없음·Google만 / iOS(켜짐, 계정 생긴 뒤): 버튼 보이고 로그인됨 |
| Apple 권한(빌드 설정) | 꺼짐(기본): `com.apple.developer.applesignin` 권한을 넣지 않는다 — `expo-apple-authentication`이 설치만 돼 있어도 Expo 자동 플러그인이 넣으므로 마지막에 지운다 / 켜짐: 플러그인 `expo-apple-authentication`과 `ios.usesAppleSignIn: true`를 넣는다 | 무료(개인 팀) 서명이 이 권한 때문에 막히지 않게 함 | 해당 없음 | 해당 없음 | `mobile/app.config.js` (AUTH-1-P7에서 만듦, `app.json`을 읽어 이 두 가지만 바꾼다) | `npx expo config --type introspect`의 `ios.entitlements`: 꺼짐 `{}` / 켜짐 `applesignin` 있음 |
| Apple 로그인 | — | 원본 nonce를 만들고 SHA-256 값을 Apple에 넘긴 뒤 `supabase.auth.signInWithIdToken({ provider: "apple", token, nonce: 원본 })` | N/A (버튼 없음) | N/A (버튼 없음) | 같은 파일 | iOS만 (D) |
| Google 로그인 | `supabase.auth.signInWithOAuth({ provider: "google" })` (PKCE) | `redirectTo: localone://auth-callback`, `skipBrowserRedirect: true` → `WebBrowser.openAuthSessionAsync` → 돌아온 `code`로 `exchangeCodeForSession` | iOS와 같음 | 전체 페이지 이동 → 돌아오면 `detectSessionInUrl: true`가 세션을 잡는다 | 같은 파일. **네이티브 복귀 주소 처리(C-67):** 돌아온 `localone://auth-callback…`을 화면 경로로 열지 않는다. 판정 `authCallbackSystemPath({ path, initial })`은 이 파일에 두고, Expo Router가 정한 파일 `mobile/app/+native-intent.tsx`의 `redirectSystemPath`는 이 함수를 부르기만 한다 — 앱이 켜져 있으면 `null`(화면 그대로, 교환은 `openAuthSessionAsync`가 함), 꺼진 상태에서 이 주소로 열리면 `/`, 그 밖의 주소는 그대로. 웹은 이 파일을 실행하지 않는다([Expo Router native intent](https://docs.expo.dev/router/advanced/native-intent/)) | 웹(좁은 창·넓은 창)·Android에서 로그인 뒤 스모크 화면이 "로그인함". Android는 로그인 직후 "Unmatched Route" 화면이 뜨지 않음 |
| 세션 저장소 | `persistSession: true`, `autoRefreshToken: true` | `AsyncStorage` | `AsyncStorage` | `localStorage`(Supabase 기본) | 같은 파일 | 앱을 껐다 켜도 "로그인함" |
| 앱이 앞으로 올 때 토큰 갱신 | — | `AppState` 변화에 맞춰 `startAutoRefresh()`/`stopAutoRefresh()` | iOS와 같음 | 하지 않음(브라우저가 처리) | 같은 파일 | 백그라운드 1시간 뒤 돌아와도 요청이 `AUTH_EXPIRED`로 끝나지 않음 |

- 표에 없는 분기는 만들지 않는다.

#### C5. 테이블

**`users`** — 역할: `이 서비스의 사용자 한 명(Supabase 사용자와 1:1)` · 소유자 컬럼: `id`(자기 자신) · 담당 마이그레이션: `server/migrations/versions/0001_users.py`(AUTH-1-P2에서 만듦, Alembic 의존성은 P1에서 추가)

| 컬럼 | 타입 | NULL | 기본값 | 키·제약 (PK/FK/UNIQUE/CHECK) | 설명 (결정 대응) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `uuid` | 아니오 | 없음(토큰의 `sub`를 넣는다) | PK | Supabase 사용자 id (A5) |
| `status` | `text` | 아니오 | `'active'` | CHECK `status IN ('active', 'withdrawn')` | 계정 상태(02 §3 "계정 상태"). `withdrawn`은 AUTH-3이 쓴다. 이 Step에서 쓰는 코드는 없고 시험만 직접 넣는다 (예외 #6) |
| `created_at` | `timestamptz` | 아니오 | `now()` | — | 처음 `POST /auth/session` 시각 |

| 삭제 동작 | 값 |
| :--- | :--- |
| 이 테이블의 행을 지울 때 | 이 Step에서는 지우지 않는다. 탈퇴 때 지울지 `withdrawn`으로 둘지는 AUTH-3 계약서에서 정한다 |
| 부모가 지워질 때 | 부모 FK 없음. Supabase `auth.users`에 FK를 걸지 않는다 — 이유: 시험 DB(postgres:17 컨테이너)에는 `auth` 스키마가 없고, Supabase 쪽 사용자 삭제가 이 레포 데이터를 몰래 지우지 않게 한다. Supabase에서 사용자를 지우는 경로는 AUTH-3에서 함께 정한다 |
| 허용하지 않는 값 | `id` 중복 → `ON CONFLICT (id) DO NOTHING`으로 흡수(예외 아님, C2 연타 칸). `status`가 두 값 밖 → CHECK가 거부(앱 경로 없음, 시험 `test_users_status_check`) |
| 행 수준 보안(RLS) | **`ALTER TABLE users ENABLE ROW LEVEL SECURITY`, 정책 없음.** Supabase는 `public` 스키마를 publishable 키로 REST에 열어 두므로, 정책이 없어야 앱이 서버를 거치지 않고 표를 읽지 못한다. 서버는 테이블 소유자 계정으로 붙어 RLS의 영향을 받지 않는다(05 §4 "RLS가 자동 적용된다고 가정하지 않음"). **이후 모든 기능 테이블에 같은 줄을 넣는다** |

- 다른 기능의 개인 데이터 테이블은 소유자 컬럼을 `user_id uuid NOT NULL REFERENCES users(id)`로 둔다(템플릿 예시의 `bigint`가 아님). `ON DELETE` 동작은 AUTH-3 계약서가 정하기 전까지 기본값(`NO ACTION`)으로 둔다.
- 마이그레이션 규칙(이 계약서에서 처음 정함): 파일 이름 `NNNN_<무엇>.py`(4자리 순번), `revision`은 같은 `NNNN`, `downgrade()`를 반드시 쓴다. `env.py`는 `app.settings.get_settings().database_url`을 쓴다(따로 주소를 두지 않음). CI 서버 job은 `pytest` 앞에 `uv run alembic upgrade head`를 돈다.

#### C6. 검증과 에러 처리

예외 번호는 이 계약서의 번호다(주니어 명세서가 없어 02 AC-AUTH·AC-ISOLATION에서 뽑았다).

| 예외 # | 발생 조건 | HTTP 상태 / 에러 `code` | 화면 문구·동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| #1 | `Authorization` 헤더가 없거나 `Bearer `로 시작하지 않음 | `401` / `AUTH_REQUIRED` | `"로그인이 필요해요."` → 앱은 `/login`으로 | `users` 행 수 그대로 |
| #2 | 서명 불일치, 알고리즘이 `ES256`·`RS256`이 아님(`HS256`·`none` 포함), `iss`·`aud` 불일치, `role` ≠ `authenticated`, `sub`가 UUID가 아님, 형식이 깨짐, 유효한 JWKS에 `kid`가 없음(아래 재조회·cooldown 규칙 적용) | `401` / `AUTH_INVALID` | `"로그인 정보를 확인하지 못했어요. 다시 로그인해 주세요."` → `/login` | `users` 행 수 그대로 |
| #3 | `exp`가 지남(허용 오차 10초 — 기본값(Claude)) | `401` / `AUTH_EXPIRED` | 앱은 문구 없이 갱신 뒤 한 번 재시도(`apiFetch`). 재시도도 실패하면 #2 문구 | `users` 행 수 그대로 |
| #4 | JWKS HTTP 조회의 timeout(각 조회 3초), 연결 실패, JSON·키 집합 응답이 깨짐, `SUPABASE_URL`이 비어 있음 | `503` / `AUTH_UNAVAILABLE` | `"로그인 확인이 잠시 안 돼요. 잠시 뒤 다시 시도해 주세요."` + 다시 시도 버튼. **로그인 성공으로 표시하지 않는다** | `users` 행 수 그대로 |
| #5 | 토큰은 맞지만 `users` 행이 없음(`get_current_user`) | `401` / `AUTH_NOT_REGISTERED` | 앱은 문구 없이 `POST /auth/session` 뒤 한 번 재시도(`apiFetch`) | `users` 행 수 그대로(`get_current_user`는 행을 만들지 않음) |
| #6 | `users.status = 'withdrawn'` (`POST /auth/session`·`get_current_user` 모두) | `403` / `ACCOUNT_WITHDRAWN` | `"탈퇴한 계정이에요."` — 기본값(Claude), AUTH-3이 다시 볼 수 있음 | 그 행의 `status`·`created_at` 그대로, 행 수 그대로 |
| #7 | DB 연결 실패 | `503` / `DB_UNAVAILABLE` | `"데이터베이스에 연결하지 못했어요."`(기존 `ready`와 같은 문구) | 트랜잭션 안에서 실패 → 쓰인 것 없음 |
| #8 | 다른 사람의 id를 본문·쿼리로 보냄 | (거부하지 않음) `200` | — | 토큰의 `sub` 행만 생기거나 읽힌다. 보낸 id의 행은 생기지 않음 |
| #9 | (앱) 사용자가 Google·Apple 창을 닫음 | — | 문구 없이 로그인 화면에 그대로. 버튼 다시 누를 수 있음 | 저장된 세션 없음 |
| #10 | (앱) 제공자·Supabase 오류 | — | `"로그인하지 못했어요. 다시 시도해 주세요."` | 저장된 세션 없음 |
| #11 | (앱) 네트워크 없음·서버 연결 실패 | — | `"서버에 연결하지 못했어요."`(기존 스모크 화면과 같은 문구) | Supabase 로그인이 됐어도 `POST /auth/session`이 실패하면 "로그인함"으로 바꾸지 않고, 다음 요청 때 `apiFetch`가 #5 경로로 다시 만든다 |
| #12 | (앱) 로그인 버튼 연타 | — | 진행 중에는 두 버튼 모두 누를 수 없음 | `signIn…`은 한 번만 불림 |

- **JWKS 오류 경계**: 토큰 형식·누락/비문자열/빈 `kid`는 #2, JWKS 전송·JSON 파싱·키 집합 형식 오류는 #4다. 유효한 서명 키 집합에서 해당 `kid`를 찾지 못한 경우만 #2로 분류한다. 예외 메시지 문자열로 분류하지 않는다. JWKS 어댑터는 전송·파싱 단계에서 오류를 구분해 올린다.
- **키 캐시·재조회**: `cache_keys=False`, `cache_jwk_set=True`, `lifespan=600`, `timeout=3`, `cooldown_duration=30`. 모르는 `kid`는 마지막 성공 조회로부터 30초가 지났을 때 요청당 최대 한 번 강제 재조회한다. 최초 조회·TTL 만료 조회도 cooldown을 시작한다. cooldown 중에는 추가 조회 없이 #2로 거부하고, 이후 요청에서 다시 확인한다. 강제 재조회 wrapper로 cooldown을 우회하지 않는다. 캐시는 프로세스마다 하나를 재사용하며 네트워크는 DB 트랜잭션 밖이다.
- **검증 순서(보안 가드)**: 헤더 → 설정 → JWKS → decode → role → sub → DB. 이 순서와 위 표의 예외→코드 대응은 바꾸지 않는다(골격은 구현 계획 P4).

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

- `user_profiles` 생성·자동 닉네임(Q-55)은 이번 AUTH-1에 넣지 않는다. 05 §9의 AUTH-1 대조 추천과 정리안 §4대로 LOCAL-1 전 별도 계약에서 결정한다(05의 기본값을 확정하거나 바꾼 것으로 보지 않음).

| 의존 대상 역할·기능 | 필요한 함수/데이터 | 상대 머지 전 쓸 가짜 값 모양 |
| :--- | :--- | :--- |
| 모든 기능(A·B·C) → D `auth` 서버 | `from app.auth import CurrentUser, get_current_user` 후 `user: CurrentUser = Depends(get_current_user)`. 소유자 조건은 `user.id`로만 | AUTH-1-P3 머지 전: 시험에서 `app.dependency_overrides[get_current_user] = lambda: CurrentUser(id=UUID("00000000-0000-4000-8000-00000000000a"), session_id=None)`. 사용자 B는 끝자리 `…0000b`. 머지 뒤에는 같은 override를 그대로 쓴다(진짜 JWT를 시험에서 만들 필요 없음) |
| 모든 기능(A·B·C) → D `auth` 앱 | `useAuth()`의 `status`·`userId`, 서버 호출은 `apiFetch(path, init)` | AUTH-1-P5 머지 전: `{ status: "signedIn", userId: "00000000-0000-4000-8000-00000000000a" }`, `apiFetch`는 `fetch`에 `EXPO_PUBLIC_API_URL`만 붙인 것 |
| AUTH-1-P6 → AUTH-1-P3 | `POST /api/v1/auth/session` 응답 | `{"user_id": "00000000-0000-4000-8000-00000000000a", "status": "active", "is_new": true, "created_at": "2026-11-13T09:00:00+09:00"}` |
| D 외부 설정(코드 밖, AUTH-1-P6 실로그인 확인 전) | **지금 할 것:** ① Supabase 프로젝트 서명 키 ES256(또는 RS256) 활성·JWKS 공개 확인 ② Google Cloud OAuth 클라이언트 **웹 애플리케이션** 유형 1개(승인된 리디렉션 URI = Supabase Google 제공자 화면의 Callback URL `https://<project-ref>.supabase.co/auth/v1/callback`, JavaScript 원본 `http://localhost:8081`)를 Supabase Google 제공자에 등록 ③ Supabase URL Configuration의 Redirect URLs에 `http://localhost:8081/login`·`localone://auth-callback`(배포 웹은 같은 `/login` 경로를 그때 추가). 네이티브도 브라우저 PKCE라 Android·iOS 유형 OAuth 클라이언트는 만들지 않는다(Supabase 문서의 Expo 예시는 네이티브 Google 로그인 방식이라 다름). **계정 생기면(지금 안 함):** Apple 제공자에 번들 ID `kr.localone.app` 등록 + 앱 값 `EXPO_PUBLIC_APPLE_SIGNIN_ENABLED=true`(A2). 절차·확인 결과는 코드 레포 `개발산출물/결과/AUTH-1_C7_외부설정.md` (C-61) | 시험은 외부 설정 없이 돈다(가짜 JWKS). 실제 로그인 확인만 이 설정이 필요하다 |

### 구현 계획

> 누가 어느 파일을 어느 브랜치에서 고치나(태스크). 여기만 고치면 약속은 바뀌지 않는다. 고치는 커밋은 머리말 `plan:`.

#### P1. 확인한 기존 코드 전제 (`file:line` 근거, 코드 레포 `main` `1353eb4`)

| 참조 대상 | 실제 경로와 줄 (`file:line`) | 재사용할 심볼·시그니처·역할 |
| :--- | :--- | :--- |
| 에러 응답 헬퍼 | `server/app/common.py:L11-L16` | `error_response(status_code, code, message, detail="") -> JSONResponse` |
| KST 현재 시각 | `server/app/common.py:L19-L25` | `now_kst(now=None) -> datetime` — 응답의 시각을 서울 시간대로 바꿀 때 쓴다 |
| 앱 만들기 | `server/app/main.py:L27-L85` | `create_app(settings: Settings \| None = None) -> FastAPI`. 파트 1에서 인자 `jwks_client`를 더한다(P4) |
| DB 엔진 | `server/app/main.py:L31-L35`, `L45` | 동기 엔진 `app.state.engine`. psycopg 비동기는 Windows에서 안 돼 **동기 엔진 + `asyncio.to_thread`**로 쓴다(`L56-L69` `_ping`·`ready` 방식) |
| 오류 처리기 | `server/app/main.py:L71-L83` | 404·405·422·500을 공통 형식으로 바꾼다. 파트 1에서 `ApiError` 처리기를 하나 더한다 |
| 설정 | `server/app/settings.py:L18-L36` | `Settings(app_env, database_url)`. `APP_ENV=test`는 로컬 DB만 허용(`L33-L35`). 파트 1에서 `supabase_url`을 더한다 |
| 시험 DB | `docker-compose.yml`(postgres:17, 포트 5433), `server/tests/test_ready.py:L13-L15` | `DATABASE_URL` 환경 변수, 없으면 `postgresql+psycopg://localone:localone@localhost:5433/localone_test` |
| 시험 클라이언트 | `server/tests/test_ready.py:L40` 이하 | `TestClient(create_app(Settings(...)))` 방식 |
| 앱 라우팅 | `mobile/app/_layout.tsx:L1-L5` | expo-router `Stack`. AUTH-1-P5에서 인증 상태 공급자로 감싼다 |
| 앱 API 주소 | `mobile/app/index.tsx:L6` | `process.env.EXPO_PUBLIC_API_URL ?? "http://localhost:8000"` |
| 앱 딥링크 이름 | `mobile/app.json` `expo.scheme` = `"localone"` | 로그인 복귀 주소 `localone://auth-callback` |
| 웹 출력 | `mobile/app.json` `expo.web.output` = `"single"` | 서버 렌더링 없음 → 저장소 어댑터에 SSR 분기를 두지 않는다 |

#### P2. 파트 분할과 담당 파일

> **2026-11-13 D 추가 승인(C-59):** 기존 2파트를 아래 6파트로 대체했다. 태스크 ID는 미착수 상태에서 재정의하며 옛 AUTH-1-P1(전체 서버)·P2(전체 앱)는 더 이상 실행 단위가 아니다. 각 파트는 7파일 이하·핵심 로직 5파일 이하이며 빈 골격만 만드는 파트는 없다. 표의 줄 수는 수동 작성 부분의 추정이다. P1·P4의 생성 잠금 파일을 포함한 전체 변경량은 아직 측정하지 않았으므로, 의존성 해석 후 제품 구현 전에 전체 diff가 700줄 이내인지 확인하고 넘으면 계획부터 다시 나눈다. 상한 예외를 승인한 것은 아니다. 실제 diff가 상한을 넘으면 구현 전에 이 계획부터 다시 나눈다. 이번 작업은 문서·시안이며 구현 미착수다.
>
> **2026-11-16 D 결정:** 파트 크기는 기능 단위로 판단한다(`docs/문서_운영.md` §3 개정). P4의 `mobile/package-lock.json` 생성분은 줄 수에서 뺀다(직접 작성 465줄). P5는 DEF-017·018 수정을 포함한 782줄을 한 PR로 머지한다(같은 동작의 결함 수정). 스택 PR #57~#60이 실수로 앞 브랜치로 머지되어 main에는 들어가지 않았으므로, 같은 커밋을 main 대상 새 PR로 다시 올려 머지했다(아래 파트 머리말 SHA 칸).

| 태스크 | 브랜치 | 수정/생성 허용 파일(전수) | 검증할 행동·예상 변경량 |
| --- | --- | --- | --- |
| `AUTH-1-P1` JWT 검증·공통 오류 | `feat/auth-1-part1` | `server/app/auth.py`, `server/app/common.py`, `server/app/main.py`, `server/app/settings.py`, `server/tests/test_auth_jwt.py`, `server/pyproject.toml`, `server/uv.lock` | A1·A3 / C6 #1~#4 / JWT·kid·JWKS 오류·회전·cooldown·캐시 시험. 실제 보호 API 대신 시험 전용 보호 경로로 verify_access_token을 실행하며 DB 호출 0회 / 7파일, 450~650줄(추정) |
| `AUTH-1-P2` users 저장·격리 DB 마이그레이션 | `feat/auth-1-part2` | `server/app/db.py`, `server/alembic.ini`, `server/migrations/env.py`, `server/migrations/script.py.mako`, `server/migrations/versions/0001_users.py`, `server/tests/conftest.py`, `server/tests/test_auth_storage.py` | A5 / C5 전 컬럼·제약·RLS / run_db의 commit·rollback·연결 실패 / migration round-trip. 로컬 격리 DB에 실제 SQL을 실행해 쓰기·실패 후 무변경 검증 / 7파일, 300~500줄(추정) |
| `AUTH-1-P3` 로그인 등록·내 사용자 API 연결 | `feat/auth-1-part3` | `server/app/auth.py`, `server/app/main.py`, `server/tests/test_auth_session.py`, `.env.example`, `.github/workflows/ci.yml` | A1·A3·A5·A6 / C2 두 경로·C3 응답·C6 #1~#8 / 중복·동시 등록·다른 사용자 id 무시·탈퇴 거부·DB 실패 후 무변경 / 5파일, 300~550줄(추정) |
| `AUTH-1-P4` 앱 OAuth·저장소·플랫폼 어댑터 | `feat/auth-1-part4` | `mobile/src/auth/supabase.ts`, `mobile/src/auth/platform.ts`, `mobile/src/auth/__tests__/platform.test.ts`, `mobile/jest.config.js`, `mobile/.env.example`, `mobile/package.json`, `mobile/package-lock.json` | A2·A7·A8 / C4 분기 / 제공자 취소·오류·nonce 전달·저장소·AppState 구독 정리 시험. Supabase 클라이언트는 한 인스턴스, 테스트는 외부 제공자 미호출 / 7파일, 400~650줄(추정) |
| `AUTH-1-P5` 앱 인증 상태·서버 통신 연결 | `feat/auth-1-part5` | `mobile/src/auth/AuthProvider.tsx`, `mobile/src/auth/apiFetch.ts`, `mobile/src/auth/__tests__/AuthProvider.test.tsx`, `mobile/src/auth/__tests__/apiFetch.test.ts`, `mobile/app/_layout.tsx` | C2 useAuth·apiFetch / C6 #3·#5·#9~#11 / 복구 실패·전체 1회 재전송·등록 실패 시 signedIn 금지 / 구독 해제·오래된 완료 무시 / 5파일, 350~600줄(추정) |
| `AUTH-1-P6` 선택한 로그인 화면·실제 여정 확인 | `feat/auth-1-part6` | `mobile/app/login.tsx`, `mobile/app/index.tsx`, `mobile/app.json`, `mobile/src/auth/__tests__/login.test.tsx` | A2·A7·A8·A9 / C6 #9~#12 / C4 웹·Android·iOS 각 확인. 로그인 시작→제공자→등록 성공→스모크 로그인함, 실패·취소는 거짓 성공 없음 / 4파일, 250~450줄(추정) |
| `AUTH-1-P7` Apple 로그인 켜기 설정(C-61, 2026-11-16 추가) | `feat/auth-1-apple-toggle` | `mobile/src/auth/platform.ts`, `mobile/src/auth/__tests__/platform.test.ts`, `mobile/.env.example`, `mobile/app.json`, `mobile/app.config.js`(새 파일) | A2 개정 / C3 앱 설정·C4 Apple 두 행 / 값 없음·`false`·오타는 iOS에서도 버튼 없음·Apple 미호출, 켜면 기기 확인, 꺼짐이면 권한 없음 / 5파일, 직접 작성 74줄 |
| `AUTH-1-P8` Android 로그인 복귀 경로(C-67, 2026-11-18 추가) | `fix/demo-blockers`(시연 전 개선 S1과 같은 PR) | `mobile/app/+native-intent.tsx`(새 파일), `mobile/src/auth/platform.ts`, `mobile/src/auth/__tests__/platform.test.ts` | C4 Google 행 네이티브 복귀 주소 처리 / 켜진 앱의 `auth-callback` → `null`, 꺼진 앱 → `/`, 다른 주소 그대로, 쿼리·`///` 표기 모두 판정. Android 에뮬레이터 Google 로그인 뒤 Unmatched Route 없음 / 3파일 |

- main.py는 `# ── [auth-D] ──` 블록을 사용한다. 각 파트 브랜치는 이전 파트가 아닌 최신 origin/main에서 만든다. 서버 회귀 명령 전에는 루트에서 `docker compose up -d --wait db`로 기존 ready 시험용 로컬 격리 DB를 띄운다. Windows의 APP_ENV 표기는 `$env:APP_ENV="test"` 후 명령을 실행한다. 예측 줄 수는 구현 전 추정이며 통과 증거가 아니다.

**파트별 머지 기록** (코드 레포 `axteamc/localone` `main` 머지 커밋)

| 태스크 | PR | main 머지 SHA | 비고 |
| --- | --- | --- | --- |
| `AUTH-1-P1` | #53 | `1f304b6` | |
| `AUTH-1-P2` | #56 | `a013df6` | |
| `AUTH-1-P3` | #63 (원래 #57) | `366d6e6` | #57은 앞 브랜치로 머지되어 main 미반영 → 같은 커밋 `55dd048` 다시 올림 |
| `AUTH-1-P4` | #64 (원래 #58) | `6e54afc` | 같은 커밋 `dd6211b`. 잠금 파일은 줄 수 제외(D 결정) |
| `AUTH-1-P5` | #67 (원래 #59) | `cd3cb6a` | DEF-017·018 포함 + 리뷰 수정 `e04f82f`(제공자 로그인 성공이 cancelled로 끝남, 코드 표기 DEF-019 = libtalk DEF-021) |
| `AUTH-1-P6` | #68 (원래 #60) | `7bf6d59` | 리뷰 수정 `33840b1`(signedIn이면 `/`로 이동). 실로그인·실기기는 C7 외부 설정 뒤 |
| `AUTH-1-P7` | #80 | (머지 후 기입) | C-61. 코드 커밋 `9fb4a0c` |
| `AUTH-1-P8` | #159 | (머지 후 기입) | C-67. Android 실기기(에뮬레이터)에서 결함 A-1 발견 → 수정 |

##### 파트 머리말 — AUTH-1-P1

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-1-P1` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B1(C-59 갱신) |
| 4. 계약서 커밋 | `adc60726d7a9eb1f90964c85d73df1d7ea65d615` (C-60 확정 본문 커밋) |
| 5. 선행 태스크 | 없음(최신 main·B1 계약 SHA 확인) |
| 6. 수정 허용 파일 | 위 AUTH-1-P1 행의 7개 실제 경로만 |
| 7. 금지된 결정·수정 경계 | auth.py는 CurrentUser·JWT 검증·JWKS 어댑터만, common.py는 ApiError 추가, main.py는 주입·ApiError 처리기만, settings.py는 supabase_url만. Alembic·PyJWT 의존성 2개 추가. DB·제품 auth 경로 등록 금지 |
| 8. 완료 조건 | A1·A3 / C6 #1~#4 / JWT·kid·JWKS 오류·회전·cooldown·캐시 시험. 실제 보호 API 대신 시험 전용 보호 경로로 verify_access_token을 실행하며 DB 호출 0회 및 P5의 해당 태스크 시험 통과 |
| 9. 검증 명령 | server에서 python -m uv sync --locked → APP_ENV=test python -m uv run pytest -W error tests/test_auth_jwt.py tests/test_ready.py tests/test_cors.py |
| 10. 보고 형식 | prompts/3_구현.md 5단계와 코드 레포 PR 템플릿. 주니어 이해 확인은 N/A(D 담당), 실행 명령·대상 revision·실제 출력·미실행 플랫폼 별도 기록 |

##### 파트 머리말 — AUTH-1-P2

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-1-P2` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B1(C-59 갱신) |
| 4. 계약서 커밋 | `adc60726d7a9eb1f90964c85d73df1d7ea65d615` (C-60 확정 본문 커밋) |
| 5. 선행 태스크 | AUTH-1-P1 머지 |
| 6. 수정 허용 파일 | 위 AUTH-1-P2 행의 7개 실제 경로만 |
| 7. 금지된 결정·수정 경계 | 동기 SQLAlchemy·스레드 경계와 users 테이블만. auth.users FK·user_profiles·제품 엔드포인트 없음. 시험 세션 migration·시험별 users 정리는 conftest.py에 한 번 |
| 8. 완료 조건 | A5 / C5 전 컬럼·제약·RLS / run_db의 commit·rollback·연결 실패 / migration round-trip. 로컬 격리 DB에 실제 SQL을 실행해 쓰기·실패 후 무변경 검증 및 P5의 해당 태스크 시험 통과 |
| 9. 검증 명령 | 루트에서 docker compose up -d --wait db → server에서 APP_ENV=test python -m uv run alembic upgrade head → APP_ENV=test python -m uv run pytest -W error tests/test_auth_storage.py tests/test_ready.py tests/test_cors.py |
| 10. 보고 형식 | prompts/3_구현.md 5단계와 코드 레포 PR 템플릿. 주니어 이해 확인은 N/A(D 담당), 실행 명령·대상 revision·실제 출력·미실행 플랫폼 별도 기록 |

##### 파트 머리말 — AUTH-1-P3

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-1-P3` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B1(C-59 갱신) |
| 4. 계약서 커밋 | `adc60726d7a9eb1f90964c85d73df1d7ea65d615` (C-60 확정 본문 커밋) |
| 5. 선행 태스크 | AUTH-1-P2 머지 |
| 6. 수정 허용 파일 | 위 AUTH-1-P3 행의 5개 실제 경로만 |
| 7. 금지된 결정·수정 경계 | auth.py에 get_current_user·라우터만, main.py auth 블록에 라우터 등록만. .env.example SUPABASE_URL·CI migration 단계 추가. P1 JWT 검증 재작성·다른 API·세션 발급 금지 |
| 8. 완료 조건 | A1·A3·A5·A6 / C2 두 경로·C3 응답·C6 #1~#8 / 중복·동시 등록·다른 사용자 id 무시·탈퇴 거부·DB 실패 후 무변경 및 P5의 해당 태스크 시험 통과 |
| 9. 검증 명령 | 격리 DB 실행 후 server에서 APP_ENV=test python -m uv run alembic upgrade head → APP_ENV=test python -m uv run pytest -W error |
| 10. 보고 형식 | prompts/3_구현.md 5단계와 코드 레포 PR 템플릿. 주니어 이해 확인은 N/A(D 담당), 실행 명령·대상 revision·실제 출력·미실행 플랫폼 별도 기록 |

##### 파트 머리말 — AUTH-1-P4

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-1-P4` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B1(C-59 갱신) |
| 4. 계약서 커밋 | `adc60726d7a9eb1f90964c85d73df1d7ea65d615` (C-60 확정 본문 커밋) |
| 5. 선행 태스크 | B1(C-59) 계약 SHA 확정 후 독립 진행 가능; 서버 구현 미머지이면 C7 가짜 값만 사용 |
| 6. 수정 허용 파일 | 위 AUTH-1-P4 행의 7개 실제 경로만 |
| 7. 금지된 결정·수정 경계 | P3 승인 앱 라이브러리와 jest만 도입. Platform.OS는 platform.ts 한 곳. 로그인 화면·AuthProvider·app.json 설정 변경은 아직 하지 않음 |
| 8. 완료 조건 | A2·A7·A8 / C4 분기 / 제공자 취소·오류·nonce 전달·저장소·AppState 구독 정리 시험. Supabase 클라이언트는 한 인스턴스, 테스트는 외부 제공자 미호출 및 P5의 해당 태스크 시험 통과 |
| 9. 검증 명령 | mobile에서 npm ci → npx tsc --noEmit → npx jest --runInBand src/auth/__tests__/platform.test.ts → npx expo export --platform web |
| 10. 보고 형식 | prompts/3_구현.md 5단계와 코드 레포 PR 템플릿. 주니어 이해 확인은 N/A(D 담당), 실행 명령·대상 revision·실제 출력·미실행 플랫폼 별도 기록 |

##### 파트 머리말 — AUTH-1-P5

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-1-P5` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B1(C-59 갱신) |
| 4. 계약서 커밋 | `adc60726d7a9eb1f90964c85d73df1d7ea65d615` (C-60 확정 본문 커밋) |
| 5. 선행 태스크 | AUTH-1-P4 머지. AUTH-1-P3 미머지이면 C7 응답으로 진행·TODO(연결), 실제 연결 완료 판정은 P3 뒤 |
| 6. 수정 허용 파일 | 위 AUTH-1-P5 행의 5개 실제 경로만 |
| 7. 금지된 결정·수정 경계 | _layout.tsx는 공급자로 감싸기만. 사용자 전환·로그아웃 기능은 AUTH-2에 남기되 unmount·요청 세대가 지난 완료를 무시하는 내부 수명 가드는 필수. 제품 화면 배치·하단 탭 없음 |
| 8. 완료 조건 | C2 useAuth·apiFetch / C6 #3·#5·#9~#11 / 복구 실패·전체 1회 재전송·등록 실패 시 signedIn 금지 / 구독 해제·오래된 완료 무시 및 P5의 해당 태스크 시험 통과 |
| 9. 검증 명령 | mobile에서 npx tsc --noEmit → npx jest --runInBand src/auth/__tests__/AuthProvider.test.tsx src/auth/__tests__/apiFetch.test.ts → npx expo export --platform web |
| 10. 보고 형식 | prompts/3_구현.md 5단계와 코드 레포 PR 템플릿. 주니어 이해 확인은 N/A(D 담당), 실행 명령·대상 revision·실제 출력·미실행 플랫폼 별도 기록 |

##### 파트 머리말 — AUTH-1-P6

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-1-P6` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B1(C-59 갱신) |
| 4. 계약서 커밋 | `adc60726d7a9eb1f90964c85d73df1d7ea65d615` (C-60 확정 본문 커밋) |
| 5. 선행 태스크 | AUTH-1-P3·P5 머지 + C7 외부 설정 (A9 확정 완료) |
| 6. 수정 허용 파일 | 위 AUTH-1-P6 행의 4개 실제 경로만 |
| 7. 금지된 결정·수정 경계 | login.tsx는 채택 A9 배치만, index.tsx 로그인 상태 한 줄·로그인 버튼만, app.json plugins·ios.usesAppleSignIn만. 웹 복귀 주소는 기존 /login 경로로 고정·detectSessionInUrl로 PKCE code 처리, 네이티브는 localone://auth-callback 브라우저 세션 복귀. 새 탭·프로필·로그아웃 없음 |
| 8. 완료 조건 | A2·A7·A8·A9 / C6 #9~#12 / C4 웹·Android·iOS 각 확인. 로그인 시작→제공자→등록 성공→스모크 로그인함, 실패·취소는 거짓 성공 없음 및 P5의 해당 태스크 시험 통과 |
| 9. 검증 명령 | mobile에서 npx tsc --noEmit → npx jest --runInBand → npx expo export --platform web; 웹·Android 실로그인 및 D의 iOS 확인을 별도 기록 |
| 10. 보고 형식 | prompts/3_구현.md 5단계와 코드 레포 PR 템플릿. 주니어 이해 확인은 N/A(D 담당), 실행 명령·대상 revision·실제 출력·미실행 플랫폼 별도 기록 |

**AUTH-1-P6 확인 기록** (플랫폼별. 확인하지 않은 플랫폼을 완료로 적지 않는다)

| 플랫폼 | 상태 | 날짜·환경 | 근거 |
| --- | --- | --- | --- |
| 웹 | 확인 | 2026-11-18 mac Chrome, 로컬 서버·Metro | D가 `http://localhost:8081/login` → "Google로 계속하기" → `/login` 복귀 → 홈 → 내 정보 "로그인함". 서버 `POST /auth/session` 200, 401·`AUTH_EXPIRED` 0건. 코드 레포 `개발산출물/결과/웹시연_검토_2026-11-18.md` §4 |
| Android | 확인(에뮬레이터) · 실기기 미확인 | 2026-11-18 mac, `UXN_Native_API_35` 에뮬레이터, `npx expo run:android` 개발 빌드 | Google 버튼만 보임·로그인·취소·재시작 유지·백그라운드 65분 복귀(401 0건). 로그인 직후 "Unmatched Route" 결함은 AUTH-1-P8(C-67, PR #159)로 고친 뒤 같은 에뮬레이터에서 다시 확인. Android 실기기는 없음. 코드 레포 `개발산출물/부록/실기기_확인_목록.md` §2 AUTH-1 |
| iOS | 확인 | 2026-11-18 mac, iPhone 17 / iOS 27.2.1, 무료 서명 개발 빌드 | Google 버튼만(Apple 꺼짐, A2)·Google 로그인 → `localone://auth-callback` 복귀 → 등록 200 → "로그인함"·창 닫기 취소(#9)·완전 종료 뒤 재실행 유지·백그라운드 1시간 복귀. 같은 목록 §2. iOS 빌드 점검(시뮬레이터) run 43785068209 `33840b1`·43785525329 `7bf6d59` success(2026-11-16)는 별도 |

##### 파트 머리말 — AUTH-1-P7

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-1-P7` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B1(C-59 갱신) + C-61 |
| 4. 계약서 커밋 | `39a33b390358f738311b4677f4443bcc7f312a0c` (C-61 개정 본문 커밋) |
| 5. 선행 태스크 | AUTH-1-P4·P6 머지(완료) |
| 6. 수정 허용 파일 | 위 AUTH-1-P7 행의 5개 실제 경로만 |
| 7. 금지된 결정·수정 경계 | Apple 로그인 코드(`startAppleSignIn`·login.tsx 버튼)는 지우지 않는다. 설정 값은 하나만. app.config.js는 app.json을 읽어 Apple 플러그인·`usesAppleSignIn`·권한 키만 바꾼다. 다른 앱 설정·Google 경로 변경 없음 |
| 8. 완료 조건 | C4 Apple 두 행 / 시험 `apple_disabled_by_setting_on_ios` 통과, 가드를 빼면 실패 / `expo config --type introspect`에서 꺼짐 `entitlements {}`·켜짐 `applesignin` |
| 9. 검증 명령 | mobile에서 npx tsc --noEmit → npx jest --runInBand → npx expo export --platform web → 값 없음·false·true 각각 npx expo config --type introspect --json |
| 10. 보고 형식 | prompts/3_구현.md 5단계와 코드 레포 PR 템플릿. 주니어 이해 확인은 N/A(D 담당). 실기기 iOS 무료 서명은 미확인(D, 집/맥) |

- **선행 미머지 범위**: AUTH-1-P4는 외부 제공자 가짜로 OAuth 어댑터 시험까지, P5는 P4가 머지된 뒤 C7 서버 가짜 응답으로 상태·재시도 시험까지 진행할 수 있다. P3 전의 연결을 실로그인 성공으로 보고하지 않는다.

#### P3. 새 라이브러리 (이 목록 밖은 추가하지 않는다)

| 쪽 | 패키지 | 용도 | 설정 / 웹에서 |
| :--- | :--- | :--- | :--- |
| 서버 | `alembic` | 마이그레이션(Q-28) | — |
| 서버 | `pyjwt[crypto]>=2.15.1,<3` | JWT 검증·JWKS(`PyJWKClient`). 시험의 키 만들기는 함께 들어오는 `cryptography`로 | — |
| 앱 | `@supabase/supabase-js` | Supabase Auth 클라이언트 | 세 플랫폼 공통 |
| 앱 | `@react-native-async-storage/async-storage` | 세션 저장(A8) | 웹은 쓰지 않음(`localStorage`) |
| 앱 | `react-native-url-polyfill` | supabase-js가 쓰는 URL API(Supabase Expo 문서) | 웹은 불필요하지만 넣어도 동작 같음 |
| 앱 | `expo-web-browser`, `expo-auth-session` | Google 로그인 창·복귀 주소 | 웹은 전체 페이지 이동(C4) |
| 앱 | `expo-apple-authentication` | Apple 로그인 | config plugin `"expo-apple-authentication"` + `ios.usesAppleSignIn: true`는 **`EXPO_PUBLIC_APPLE_SIGNIN_ENABLED=true`일 때만** `mobile/app.config.js`가 넣는다(C-61, 기본은 권한 없음). 웹·Android 미사용 |
| 앱 | `expo-crypto` | Apple nonce의 SHA-256 | 세 플랫폼 공통 |
| 앱(개발) | `jest-expo`, `@testing-library/react-native` | 화면 자동 테스트 첫 도입(Q-27) | — |

- 버전은 `npx expo install`·`uv add`가 고른 값을 쓰고 PR 본문에 적는다.

#### P4. 핵심 흐름 골격 (구조 변경 금지)

```python
# [보존 골격] 헤더 → JWKS 키(외부 I/O, DB 밖) → 클레임 검사 → (필요할 때만) DB
ALLOWED_ALGS = ["ES256", "RS256"]

async def verify_access_token(request: Request) -> CurrentUser:
    s = request.app.state.settings
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise ApiError(401, "AUTH_REQUIRED", "로그인이 필요해요.")
    token = header.removeprefix("Bearer ")
    if not s.supabase_url:
        raise ApiError(503, "AUTH_UNAVAILABLE", MSG_UNAVAILABLE)
    try:   # JWKS 조회는 네트워크라 스레드에서, DB 트랜잭션 밖에서
        key = await asyncio.to_thread(resolve_signing_key, request.app.state.jwks_client, token)
    except JwksUnavailableError:                  # 전송·JSON·키 집합 오류(#4)
        raise ApiError(503, "AUTH_UNAVAILABLE", MSG_UNAVAILABLE)
    except (UnknownSigningKeyError, jwt.InvalidTokenError):  # #2
        raise ApiError(401, "AUTH_INVALID", MSG_INVALID)
    try:
        claims = jwt.decode(token, key.key, algorithms=ALLOWED_ALGS, audience="authenticated",
                            issuer=f"{s.supabase_url}/auth/v1", leeway=10,
                            options={"require": ["exp", "iss", "aud", "sub"]})
    except jwt.ExpiredSignatureError:
        raise ApiError(401, "AUTH_EXPIRED", MSG_EXPIRED)
    except jwt.PyJWTError:
        raise ApiError(401, "AUTH_INVALID", MSG_INVALID)
    if claims.get("role") != "authenticated":
        raise ApiError(401, "AUTH_INVALID", MSG_INVALID)
    user_id = parse_uuid_or_raise_invalid(claims["sub"])
    return CurrentUser(id=user_id, session_id=claims.get("session_id"))

async def get_current_user(request: Request) -> CurrentUser:
    user = await verify_access_token(request)
    row = await run_db(request.app.state.engine, lambda c: select_user(c, user.id))
    if row is None:
        raise ApiError(401, "AUTH_NOT_REGISTERED", "다시 로그인해 주세요.")
    if row.status != "active":
        raise ApiError(403, "ACCOUNT_WITHDRAWN", "탈퇴한 계정이에요.")
    return user

@router.post("/api/v1/auth/session")
async def create_session(request: Request, user: CurrentUser = Depends(verify_access_token)):
    def tx(c):   # INSERT … ON CONFLICT (id) DO NOTHING RETURNING id → 없으면 기존 행 SELECT
        inserted = insert_user_if_absent(c, user.id)
        return select_user(c, user.id), inserted
    row, is_new = await run_db(request.app.state.engine, tx)
    if row.status != "active":
        raise ApiError(403, "ACCOUNT_WITHDRAWN", "탈퇴한 계정이에요.")
    return {"user_id": str(row.id), "status": row.status, "is_new": is_new,
            "created_at": now_kst(row.created_at).isoformat(timespec="seconds")}
```

- **2026-11-13 공식 재확인**: [Supabase JWT Signing Keys](https://supabase.com/docs/guides/auth/signing-keys)의 공개키 경로는 A3와 같고 비대칭 알고리즘은 ES256·RS256이다. 프로젝트는 이 중 하나를 활성화해야 한다(HS256 프로젝트는 이 계약으로 로그인 불가). [PyJWT 2.15.1 소스](https://github.com/jpadilla/pyjwt/blob/2.15.1/jwt/jwks_client.py)의 `get_signing_key`는 C6의 30초 cooldown 뒤 모르는 `kid`를 한 번 재조회한다. `cache_keys=True`는 키를 TTL 없이 보관하므로 쓰지 않는다. **실행 검증은 아직 안 했으며**, AUTH-1-P1 구현 시 잠금 버전으로 구현 계획 P5의 JWT 시험을 검증한다. 다른 버전을 선택하면 C6 동작과의 일치를 먼저 확인한다.
- 위 이름 중 `select_user`·`insert_user_if_absent`·`parse_uuid_or_raise_invalid`·`resolve_signing_key`·`JwksUnavailableError`·`UnknownSigningKeyError`·`MSG_*`는 `auth.py` 안의 이름이고 모양은 구현이 정한다. 순서와 예외→코드 대응은 계약 C6에 있다.

AUTH 안에서만 쓰는 함수(바꿔도 다른 기능이 모른다):

- `def build_jwks_client(settings: Settings) -> JwksClient` — `jwt.PyJWKClient(<SUPABASE_URL>/auth/v1/.well-known/jwks.json, cache_keys=False, cache_jwk_set=True, lifespan=600, timeout=3, cooldown_duration=30)`. `JwksClient`는 `get_signing_key_from_jwt(token: str) -> PyJWK`를 가진 Protocol이고, 시험은 같은 Protocol의 가짜를 넣는다.
- `create_app(settings: Settings | None = None, jwks_client: JwksClient | None = None) -> FastAPI` — 없으면 `build_jwks_client(settings)`. 결과를 `app.state.jwks_client`에 둔다.
- `mobile/src/auth/platform.ts`: `isAppleSignInAvailable(): Promise<boolean>`, `startGoogleSignIn(): Promise<SignInResult>`, `authStorage`(Supabase `auth.storage`에 넘길 저장소), `watchAppForeground(supabase): () => void`. **`Platform.OS`는 이 파일에서만 쓴다**(C4).

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 (Given) | 실행 (When) | 기대 단언 (Then) | 잡아야 할 버그 (가드를 빼면 실패할 것) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AUTH-1-P3 | `test_session_creates_user_once` | 빈 `users`, 사용자 A의 유효 토큰 | `POST /auth/session` 두 번 | 첫 응답 `is_new: true`, 둘째 `false`, 두 `created_at` 같음, 행 1개 | `ON CONFLICT` 누락(두 번째가 500 또는 행 2개) |
| AUTH-1-P3 | `test_session_concurrent_same_user_one_row` | 빈 `users`, A 토큰 | 스레드 두 개로 동시에 `POST /auth/session` | 둘 다 `200`, 행 1개, `is_new: true`는 정확히 하나 | 먼저 SELECT 후 INSERT하는 경합 |
| AUTH-1-P3 | `test_session_ignores_body_user_id` | 빈 `users`, A 토큰 | 본문 `{"user_id": "<B의 id>"}`로 `POST` | 응답 `user_id`가 A, B의 행 없음 | 본문 id 사용(불변 조건 4) |
| AUTH-1-P1 | `test_missing_header_is_auth_required` | DB 미사용 | 헤더 없이 시험 전용 보호 경로, `Basic xxx` 헤더로도 | `401 AUTH_REQUIRED`, 오류 키 `code·message·detail`, DB 호출 0회 | 헤더 검사 누락 |
| AUTH-1-P1 | `test_expired_token_is_auth_expired` | `exp` = 지금 − 60초 | 시험 전용 보호 경로 | `401 AUTH_EXPIRED`, DB 호출 0회 | 만료 검사 누락·`leeway` 과대 |
| AUTH-1-P1 | `test_wrong_issuer_rejected` | `iss` = 다른 프로젝트 주소 | 시험 전용 보호 경로 | `401 AUTH_INVALID`, DB 호출 0회 | `issuer` 인자 누락 |
| AUTH-1-P1 | `test_wrong_audience_rejected` | `aud` = `"anon"` | 시험 전용 보호 경로 | `401 AUTH_INVALID`, DB 호출 0회 | `audience` 누락 |
| AUTH-1-P1 | `test_anon_role_rejected` | `role` = `"anon"`, 나머지 유효 | 시험 전용 보호 경로 | `401 AUTH_INVALID`, DB 호출 0회 | `role` 검사 누락(publishable 키 JWT로 가입) |
| AUTH-1-P1 | `test_hs256_and_none_rejected` | 같은 클레임을 `HS256`(아무 비밀값)·`alg: none`으로 서명 | 시험 전용 보호 경로 | 둘 다 `401 AUTH_INVALID`, DB 호출 0회 | `algorithms` 목록 누락(알고리즘 바꿔치기) |
| AUTH-1-P1 | `test_bad_signature_rejected` | 다른 EC 키로 서명, `kid`는 JWKS에 있는 값 | 시험 전용 보호 경로 | `401 AUTH_INVALID`, DB 호출 0회 | 서명 검증 끄기 |
| AUTH-1-P1 | `test_unknown_kid_refetches_once` | 실제 `PyJWKClient` + HTTP 응답만 가짜. 키 1로 캐시 예열, 단조 시계를 30초 이상 진행시킨 뒤 키 2 공개 | 키 2 토큰으로 시험 전용 보호 경로 | `200`, 예열 1회 + 강제 재조회 1회 = HTTP 총 2회 | 키 회전을 못 따라감 / 재조회 wrapper 중복 |
| AUTH-1-P1 | `test_unknown_kid_cooldown` | 위 클라이언트, 키 1 예열 직후 | 모르는 kid로 여러 번 시험 전용 보호 경로, 30초 뒤 키 2 공개 후 재요청 | cooldown 중 `401 AUTH_INVALID`·HTTP 추가 0회·DB 호출 0회, 이후 `200`·추가 1회 | 모르는 kid마다 외부 조회 / cooldown 영구 고착 |
| AUTH-1-P1 | `test_revoked_key_leaves_cache_after_ttl` | 실제 클라이언트로 키 1 예열, 이후 JWKS에서 키 1 제거 | 단조 시계 600초 후 키 1 토큰 요청 | `401 AUTH_INVALID`, 키 1로 성공하지 않음 | 무기한 개별 키 캐시 |
| AUTH-1-P1 | `test_jwks_unavailable_is_503` | 가짜 JWKS가 `PyJWKClientConnectionError`를 던짐 | 시험 전용 보호 경로 | `503 AUTH_UNAVAILABLE`, DB 호출 0회 | 연결 실패를 성공이나 `401`로 삼킴 |
| AUTH-1-P1 | `test_malformed_jwks_is_503` | HTTP는 성공하되 깨진 JSON·JSON 배열·keys 누락·빈/손상 키 집합을 각각 응답 | 실제 클라이언트·어댑터로 시험 전용 보호 경로 | 전부 `503 AUTH_UNAVAILABLE`, DB 호출 0회 | JWKS 장애를 401·500으로 오분류 |
| AUTH-1-P1 | `test_invalid_claims_and_kid_rejected` | 필수 클레임 누락·잘못된 UUID sub·role 누락·kid 누락/비문자열/빈 값 각각 | 시험 전용 보호 경로 | `401 AUTH_INVALID`, DB 호출 0회; kid 형식 오류는 HTTP 조회 0회 | 누락 클레임 허용·토큰 오류를 503으로 오분류 |
| AUTH-1-P3 | `test_auth_db_failure_is_503` | 유효 JWT, DB 연결 실패 | `POST /auth/session`·`GET /me` | `503 DB_UNAVAILABLE`, 행 무변경 | DB 실패를 성공·401로 삼킴 |
| AUTH-1-P1 | `test_empty_supabase_url_is_503` | `Settings(supabase_url="")` | 시험 전용 보호 경로 | `503 AUTH_UNAVAILABLE` | 빈 설정으로 `iss` 검사가 느슨해짐 |
| AUTH-1-P3 | `test_me_returns_own_user` | A·B 행, A 토큰 | `GET /me` | `200`, `user_id` = A | 토큰이 아닌 다른 경로로 사용자 고름 |
| AUTH-1-P3 | `test_me_not_registered` | 빈 `users`, A 토큰 | `GET /me` | `401 AUTH_NOT_REGISTERED`, 행 0개 | `get_current_user`가 행을 몰래 만듦 |
| AUTH-1-P3 | `test_withdrawn_user_forbidden` | A 행 `status='withdrawn'` | `POST /auth/session`, `GET /me` | 둘 다 `403 ACCOUNT_WITHDRAWN`, A 행 `status`·`created_at` 그대로 | 탈퇴 계정 되살리기(`ON CONFLICT DO UPDATE`) |
| AUTH-1-P2 | `test_users_status_check` | — | SQL로 `status='x'` 넣기 | `IntegrityError`, 행 0개 | CHECK 누락 |
| AUTH-1-P2 | `test_users_rls_enabled` | 마이그레이션 적용 | `SELECT relrowsecurity FROM pg_class WHERE relname='users'` | `true`, `pg_policies`에 `users` 정책 0개 | RLS 줄 누락 |
| AUTH-1-P2 | `test_migration_round_trip` | 빈 DB | `alembic upgrade head` → `downgrade base` → `upgrade head` | 오류 없음, 마지막에 `users` 있음 | `downgrade` 누락 |
| AUTH-1-P6 | `login_button_double_tap_calls_once` | `signInWithGoogle`가 끝나지 않는 가짜 | Google 버튼 두 번 누름 | 가짜가 1번 불림, 진행 표시가 보임 | 진행 중 버튼 막기 누락(예외 #12) |
| AUTH-1-P6 | `login_cancel_shows_no_error` | 가짜가 `{ok:false, reason:"cancelled"}` | 버튼 누름 | 오류 문구 없음, 버튼 다시 누를 수 있음 | 취소를 오류로 표시(예외 #9) |
| AUTH-1-P6 | `login_failure_shows_copy` | 가짜가 `failed` / `network` | 버튼 누름 | 각각 예외 #10·#11 문구 그대로 | 개발자 오류 원문 노출 |
| AUTH-1-P6 | `apple_button_hidden_when_unavailable` | `isAppleSignInAvailable`이 `false`인 가짜 | 로그인 화면 그림 | Apple 버튼 없음, Google 버튼 있음 | 플랫폼 분기 누락(A2) |
| AUTH-1-P5 | `apiFetch_retries_once_on_expired` | 첫 응답 `401 AUTH_EXPIRED`, 둘째 `200` / 둘 다 `401 AUTH_EXPIRED` | `apiFetch` | 앞은 `200`·갱신 1번, 뒤는 `401`·요청 정확히 2번 | 무한 재시도 / 재시도 없음 |
| AUTH-1-P5 | `apiFetch_recovery_failure_and_changed_code` | 갱신/등록 실패 또는 재전송이 다른 401 코드를 반환 | `apiFetch` | 복구 실패 응답 반환·원 요청 재전송 0회, 코드 변경 시에도 총 재전송 1회 이하, 자기 재귀 없음 | 오류별 재시도 누적으로 무한 복구 |
| AUTH-1-P5 | `apiFetch_registers_once_on_not_registered` | 첫 응답 `401 AUTH_NOT_REGISTERED`, `POST /auth/session` `200`, 다시 `200` | `apiFetch` | `200`, `/auth/session` 1번 | #5 경로 누락 |
| AUTH-1-P2 | `test_run_db_commit_rollback` | 격리 DB·동기 함수·쓰기 후 ApiError 함수 | run_db 호출 | 성공 commit·실패 rollback·연결 실패 503 / 이벤트 루프 밖 실행 | 트랜잭션/스레드 경계 누락 |
| AUTH-1-P3 | `test_invalid_token_does_not_create_user` | C6 #1~#4별 토큰·가짜 HTTP 장애·빈 users | 실제 POST /auth/session·GET /me | 계약 HTTP/code, 행 0개, get_current_user의 쓰기 없음 | 단위 검증을 실제 경로에 연결하지 않음 |
| AUTH-1-P4 | `oauth_adapter_lifecycle` | 실제 어댑터+SDK/저장소/AppState 가짜 | Google PKCE code·취소·Apple nonce·저장/재시작·foreground/cleanup | 계약 인자·결과·저장소 재사용·구독 정리·Apple 미지원 시 false | 잘못된 nonce·취소 오분류·중복 구독 |
| AUTH-1-P7 | `apple_disabled_by_setting_on_ios` | `Platform.OS = "ios"`, `AppleAuthentication.isAvailableAsync = true` 가짜 | `EXPO_PUBLIC_APPLE_SIGNIN_ENABLED`를 값 없음·`""`·`"false"`·`"TRUE"`·`"1"`로 두고 `isAppleSignInAvailable`·`startAppleSignIn` 호출, `"true"`로 두고 다시 호출 | 앞 5가지는 `false`·`{ok:false, reason:"failed"}`·Apple SDK/Supabase 미호출, `"true"`는 `true`·`isAvailableAsync` 1회 호출 | 설정이 꺼졌는데 iOS에서 Apple 버튼 노출·권한/호출 실행(A2 개정, C4) |
| AUTH-1-P5 | `provider_registration_gate` | Supabase 세션 있음·등록 200/503/403 각각 | 초기 복원·로그인 완료 | 200만 signedIn/userId; 실패는 signedIn 아님, unmount/세대 지난 완료 무시 | Supabase만 성공하면 로그인함 표시·늦은 완료 |

- JWKS 재조회·cooldown·키 폐기·깨진 응답 시험은 `JwksClient` 결과를 미리 정하는 가짜로 대신하지 않는다. 잠금 버전의 실제 `PyJWKClient`와 어댑터를 실행하고 HTTP·시계만 격리한다(대기 sleep 없음).
- 시험용 JWT는 `cryptography`로 만든 EC P-256 키로 서명하고, `conftest.py`의 가짜 `JwksClient`가 그 공개키를 돌려준다. 실제 Supabase·Google·Apple은 부르지 않는다(`3_구현.md` 1단계 4번).
- AUTH-1-P1 JWT 시험은 DB를 쓰지 않는다. P2 이후 `users`는 시험마다 `TRUNCATE`한다. 마이그레이션은 시험 세션 시작 때 한 번 `upgrade head`.

### 템플릿을 처음 써 보며 막힌 칸 (T1~T12)

코드 레포 `개발산출물/결과/AUTH-1_계약서_템플릿_점검.md`로 옮겼다(D용 기록, 구현 Claude는 읽지 않아도 됨).

---

## AUTH-2 로그아웃·철회 세션 거부

- **담당 역할**: D · **대상 브랜치**: `main` (구현 브랜치 `feat/auth-AUTH-2`)
- **기준 명세서**: 주니어 세부 명세서 없음(D 담당). 코드 레포 `개발산출물/02_요구사항_정의서.md` AUTH-02·§6 7항·AC-AUTH, `개발산출물/06_기능_API_정의서.md` §2.1 "로그아웃은 서버 엔드포인트가 없다", 이 계약서 AUTH-1 A4. 결정 번호는 G1~G9
- **범위 결정(D 2026-11-18)**: 내 설정(06 #4·#5, `user_settings`, 반경)은 **AUTH-2에 넣지 않고 별도 Step**으로 한다. 그 전까지 `useAvailability.ts`·`useHomeLibraries.ts`의 `TODO(연결): D(AUTH-2) nearby_radius_km`은 반경 3 그대로 두고, 표시만 "내 설정 Step"으로 읽는다(그 Step 계약서가 TODO 이름을 바꾼다)
- **기준선**: B2 + 이 절(C-71) · **작성자**: D (시니어)

> **구현 Claude 필수 지침**: 이 절의 파일 목록, 시그니처, 에러 코드, 골격(P4)을 생략하거나 바꾸지 말 것. 표에 없는 필드·파라미터·외부 라이브러리를 추가하지 말 것.

### Pre-flight 5대 관문 (코드 레포 `main` `e54da73` · `libtalk` `6944ce1`)

| 관문 | 확인한 것 (`file:line`) | 이 절의 처리 |
| :--- | :--- | :--- |
| ① 격리·권한·호환 | `server/app/auth.py:92-119`(`verify_access_token`, `CurrentUser.session_id = claims.get("session_id")`), `:170-178`(`get_current_user`, users 조회 1트랜잭션), `:187-209`(`POST /auth/session`은 `verify_access_token`만). `libtalk` `server/app/auth.py:176-213`(`session_is_alive`·세션 확인), `server/app/settings.py:27-29,48-49`(`auth_session_check`) | 세션 확인은 `get_current_user` 한 곳에 넣고 users 조회와 **같은 트랜잭션**. `POST /auth/session`은 바꾸지 않는다(G4). 오류는 기존 #2 `AUTH_INVALID` 재사용, 새 코드 없음 |
| ② 동시성·트랜잭션·외부 I/O | `server/app/db.py:16-28`(`run_db`). 앱 세대 카운터 `mobile/src/auth/AuthProvider.tsx:57`, 구독 `:149-178`, `apiFetch` `mobile/src/auth/apiFetch.ts:72-116`(진행 중 요청을 끊는 수단 없음). supabase-js `2.119.0` `GoTrueClient.js:3452-3480`(`scope: "local"`은 네트워크 요청 **전에** 기기 세션을 지움) | 세션 확인은 DB 조회라 외부 HTTP 없음. 앱은 로그아웃 순간 진행 중 `apiFetch`를 모두 중단(G1) → 세대 증가 → 상태 비움 → `signOut({scope:"local"})` → 정화 함수(G5) |
| ③ 전제 실재성 | 없는 것: `registerSignOutCleanup`(core C2 `:689`이 AUTH-2 몫으로 지정), `signOut`, `/settings` 화면, `auth_session_check`. 있는 것: `useAuth` `AuthProvider.tsx:253-259`, `(tabs)/me.tsx:1` `TODO(연결): D(AUTH-2)`, `lib/visits.ts:122` TODO, `@react-native-async-storage/async-storage` `2.2.0` | 없는 심볼은 이 절에서 만든다. `useAuth()` 반환 모양은 **바꾸지 않는다**(다른 기능 시험 6개 파일이 그 모양을 흉내 냄) → 새 동작은 `useAccountActions()`(G9) |
| ④ 담당 파일 충돌 | 열린 PR #167·#169(A MY-1: `me.tsx`를 MY-1-P2에서 교체, ⚙ → "설정·로그아웃 자리 AUTH-2"), #168(C LOAN-1: `loans.tsx`·`loan-assistant/*`·`0008_loans.py`, 알림 없음). `me.tsx`·`_layout.tsx`·`lib/`·`auth/`는 D 소유 | 고치는 공유 파일은 D 소유뿐. `me.tsx`는 지금 스텁에 버튼 하나만 더하고, MY-1-P2가 바꾸면 ⚙가 `/settings`로 간다(C7) |
| ⑤ 승인 게이트 | 06 §2.1 로그아웃 줄은 `기본값(Claude)`. 새 엔드포인트·테이블·라이브러리 없음. 설정 이름 `AUTH_SESSION_CHECK` 1개 추가 | D 2026-11-18 범위·화면 기본값 승인. 06 §2.1·05는 구현 커밋에서 같은 내용으로 맞춘다(H-DOC-01) |

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| G1 | 로그아웃은 **서버 엔드포인트 없이 앱이 한다.** 순서: ① 진행 중인 `apiFetch` 요청을 모두 중단 ② 세대 카운터 +1, `status = "signedOut"`·`userId = null` ③ `supabase.auth.signOut({ scope: "local" })` ④ 등록된 정화 함수(G5)를 모두 실행. ②까지는 같은 동기 구간에서 끝나 화면이 이전 사용자 값을 다시 그리지 않는다 | 기본값(Claude) | 02 AUTH-02·§6 7항("A의 캐시·진행 요청·기기 예약 알림이 남지 않아야"), 06 §2.1 |
| G2 | 로그아웃 범위는 **이 기기만**(`scope: "local"`). 다른 기기의 로그인은 유지된다. supabase-js 2.119.0은 `local`에서 기기 세션을 먼저 지우므로 **네트워크가 없어도 이 기기는 로그아웃된다**(서버의 리프레시 토큰 철회는 시도만) | 기본값(Claude) | Pre-flight ② |
| G3 | **철회 세션 거부**: 설정 `AUTH_SESSION_CHECK`(bool, 기본 `false`)가 켜지면 `get_current_user`가 `users` 조회와 같은 트랜잭션에서 `auth.sessions`에 `(id = 토큰 session_id, user_id = 토큰 sub)` 행이 있는지 본다. 없으면 `401 AUTH_INVALID`(#13). 켜졌는데 토큰에 `session_id`가 없거나 UUID가 아니면 DB를 보기 전에 `401 AUTH_INVALID`. **`APP_ENV=production`은 값을 주지 않으면 켜지고, 명시적으로 `false`면 서버가 시작하지 않는다.** `local`·`test`는 기본 꺼짐(시험 DB에 `auth` 스키마 없음). (구현 중 변경 2026-11-18: "production에서 값 필수" → "production 기본 켜짐". 기존 B 시험 `test_posts_create.py`가 값 없이 production 설정을 만들어, 필수로 두면 남의 시험이 깨지고 안전성은 같다) | 확정 | A4 구체화, `libtalk` `83b5540`(DEF-008, H-ARCH-12). Supabase는 로그아웃한 세션의 `auth.sessions` 행을 지운다 |
| G4 | `POST /api/v1/auth/session`은 세션 확인을 하지 않는다(AUTH-1 그대로, `verify_access_token`만). 개인 데이터를 읽거나 쓰지 않는 등록 지점이라서다 | 기본값(Claude) | AUTH-1 A6 |
| G5 | 정화 등록 `registerSignOutCleanup(fn)`: 기능이 **기기 예약 알림 취소**와 화면 밖 캐시 비우기를 등록한다. 로그아웃·탈퇴 때 모두 실행하며 하나가 실패해도 나머지는 돈다(실패는 `console.warn`으로 남긴다, 삼키지 않는다). 기기 예약 알림 자체는 LOAN Step이 만들고 그 Step이 등록한다(loan-assistant T6). **AUTH-2는 알림 라이브러리를 넣지 않는다** | 확정 | core APP-0 C2 `:689`, loan-assistant T6 |
| G6 | 로그아웃(와 AUTH-3 탈퇴)의 진입은 새 화면 **`/settings`**(D, `mobile/app/settings.tsx`). 지금 `(tabs)/me.tsx` 스텁에 로그인했을 때만 `"설정"` 버튼(→ `/settings`)을 둔다. MY-1-P2가 `me.tsx`를 바꾸면 머리줄 ⚙ 버튼이 `router.push("/settings")`를 부른다 | 기본값(Claude) · D 2026-11-18 "기본값으로 구현" | my-collection Y-O1(⚙ 자리 = AUTH-2) |
| G6a | **설정 화면 구성(2026-11-25 개정 C-90, 시안 #el-settings 후보 A)**: 회색 소제목(12 `textSub`) + 묶음 목록(줄 높이 48, 곡률 9). **계정**: `"로그아웃"` 줄, `"회원 탈퇴"` 줄(누르면 아래 확인 칸 — W4 문구·동작 그대로). **화면**: `"홈을 열면 처음 크게 보일 도서관"` 줄(오른쪽 지금 값 + `›`) → 다음 화면 `/settings-first-library`(가장 가까운 곳(기본)·최근 방문한 곳, 고르면 저장하고 돌아옴, 기기 저장 `localone:home_hero_rule:v1`), `"다크 모드"` 줄 `"준비 중"`(자리만, 사용자 2026-11-25). **알림**: `"반납 알림"` 스위치(기기 설정 `localone:loan_reminders:v1`, loan-assistant T11), `"모임 안내"` 스위치(`#71`, core K25). 알림 두 줄은 알림함 머리 오른쪽 설정 아이콘 → 머리 바로 아래로 내려오는 작은 창(폭 280, 곡률 9)에도 같은 부품 | 확인(사용자 "전부 추천대로", 2026-11-25) | 코드 레포 `개발산출물/시안/실기기개선_P2-P4_시안.html` #el-settings |
| G7 | 로그아웃은 확인 창 없이 바로 하고, 끝나면 `router.replace("/")`(홈) | 기본값(Claude) | — |
| G8 | 계정과 무관한 기기 기록(방문 기록 `localone:visits:v1`·기본 도서관 `localone:default_library:v1`·마지막 지역 `localone:last_region:v1`)은 **지우지 않는다**(core C3). 최근 본 도서 `recent_books:<user_id>`는 계정별 키라 지우지 않는다(다음 사용자는 자기 키를 읽음) | 확정 | core APP-0 C3, 02 §9, `lib/visits.ts:122` |
| G9 | `useAuth()` 모양은 AUTH-1 C2 그대로. 새 동작은 **`useAccountActions()`**(같은 공급자 안 별도 컨텍스트)로 낸다 | 기본값(Claude) | Pre-flight ③ |

#### C2. 다른 기능이 가져다 쓰는 함수

서버(엔드포인트 추가 없음):

- `Settings.auth_session_check: bool | None = None` — 환경 변수 `AUTH_SESSION_CHECK`. 검사 뒤 값이 정해진다: 없으면 production `True`, 그 밖 `False`. production에서 `False`면 `ValueError("production에서는 AUTH_SESSION_CHECK=true가 필요해요")`.
- `def session_is_alive(conn: Connection, session_id: UUID, user_id: UUID) -> bool` (`server/app/auth.py`) — `SELECT EXISTS (SELECT 1 FROM auth.sessions WHERE id = :sid AND user_id = :uid)`.
- `get_current_user`의 시그니처는 그대로. 다른 기능은 바꿀 것이 없다(`Depends(get_current_user)`만으로 G3이 적용된다).

앱(`mobile/src/auth/`):

- `AuthProvider.tsx`: `export function registerSignOutCleanup(fn: () => void | Promise<void>): () => void` — 반환 함수를 부르면 등록 해제. 모듈 단위 목록이라 화면이 언마운트될 때 해제한다.
- `AuthProvider.tsx`: `export function useAccountActions(): { signOut(): Promise<void>; withdrawAccount(): Promise<WithdrawResult> }` — `withdrawAccount`는 AUTH-3. `signOut`은 진행 중에 다시 부르면 **같은 Promise**를 돌려준다(연타 1회).
- `apiFetch.ts`: `export function abortInFlightRequests(): void` — 지금 진행 중인 `apiFetch` 호출을 모두 `AbortError`로 끝낸다(호출자가 준 `init.signal`도 그대로 존중). 로그아웃 전용, 다른 기능은 부르지 않는다.
- `apiFetch(path, init)`의 시그니처·복구 규칙(AUTH-1 C2)은 그대로. 추가: 진행 중 요청이 로그아웃으로 끊기면 `AbortError`를 던진다(`fetch` 거부와 같은 모양). 다른 기능의 기존 `catch`가 "연결 실패"로 처리해도 이때 `status`는 이미 `signedOut`이라 로그인 안내가 보인다.

#### C3. 화면 문구 (`/settings`, 모두 기본값(Claude))

| 구분 | 키 | 문구·동작 |
| :--- | :--- | :--- |
| 머리줄 제목 | `Stack.Screen name="settings"` | `"설정"` |
| 로그인 안 함 | 안내 + 버튼 | `"로그인하면 설정을 볼 수 있어요"`(2026-11-18: `type.title` 22/400 `inkSoft`) + `"로그인"`(→ `/login`, 주 버튼) |
| 로그아웃 버튼 | `accessibilityRole="button"` | `"로그아웃"`. 진행 중에는 버튼 자리에 진행 표시, `accessibilityLabel` `"로그아웃하는 중"`, 다시 누를 수 없음. 모양(2026-11-18): 평소 주 버튼(무광 판 `actionColors().primary`), AUTH-3 탈퇴 확인 칸이 열려 있는 동안은 보조 버튼(`secondary`)으로 내려 화면의 주 버튼을 하나로 둔다 |
| 화면 모양 | (2026-11-18, 기본값(Claude) — 레시피) | 바탕 유리판 `panelFrosted`, 머리 띠 `headerOptions` 영어 표찰, 버튼 높이 48·곡률 필(`radii.control`). 카드·확인 칸은 버튼이 아니므로 곡률 9999를 쓰지 않는다 |
| `me.tsx` 스텁 | 로그인했을 때만 | `"설정"` 버튼(→ `/settings`). 기존 `"로그인함"`·`"로그인"` 줄은 그대로 |

#### C4. 플랫폼 분기 표

분기 없음. 로그아웃·설정 화면은 웹·Android·iOS가 같은 코드다(확인 창을 쓰지 않으므로 `Alert` 차이도 없음). 기기 저장소 차이는 AUTH-1 C4 `authStorage`가 이미 감싼다.

| 분기 지점 | 공통 처리 | 확인 (웹·Android: D / iOS: D) |
| :--- | :--- | :--- |
| 로그아웃 | G1 순서 | 웹·Android 에뮬레이터: 로그아웃 → 홈 → 앱 다시 열어도 "로그인 안 함". iOS 실기기: 같은 것(미확인 시 `미확인(D 실기기, 집/맥)`) |

#### C5. 테이블

새 테이블·컬럼 없음. 읽기만: Supabase `auth.sessions(id uuid PK, user_id uuid)` — Supabase가 소유, 이 레포 마이그레이션 대상 아님. 서버 DB 계정이 이 표를 읽을 수 있어야 한다(production C7).

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | HTTP 상태 / 에러 `code` | 화면 문구·동작 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| #13 | `AUTH_SESSION_CHECK=true`이고 토큰의 세션이 `auth.sessions`에 없음(로그아웃·철회) 또는 `session_id`가 없음·UUID 아님 | `401` / `AUTH_INVALID` (AUTH-1 #2와 같은 문구) | `"로그인 정보를 확인하지 못했어요. 다시 로그인해 주세요."`. `apiFetch`는 갱신·재시도하지 않는다(`AUTH_EXPIRED`가 아니므로) | 그 요청의 쓰기 0(`get_current_user`에서 막혀 라우터 함수가 돌지 않음) |
| #14 | (앱) 로그아웃 중 진행 중이던 `apiFetch` | — (`AbortError`) | 화면은 이미 로그인 안 함 상태 | 끊긴 요청의 응답은 화면에 쓰이지 않음 |
| #15 | (앱) `supabase.auth.signOut`이 오류를 돌려주거나 던짐(네트워크 등) | — | 문구 없음. 이 기기는 로그아웃된 상태로 홈 이동(G2) | 기기 세션은 이미 지워짐, 정화 함수는 그래도 실행 |
| #16 | (앱) 정화 함수 하나가 실패 | — | 문구 없음, 나머지 정화 계속 | `console.warn("[signOut cleanup]", 오류)` |
| #17 | (앱) 로그아웃 버튼 연타 | — | 진행 중 버튼 막음 | `supabase.auth.signOut` 1번 |

#### C7. 다른 기능과 닿는 곳과 `TODO(연결)` 가짜 값

| 의존 대상 | 필요한 것 | 머지 전 쓸 가짜 값 / 머지 뒤 할 일 |
| :--- | :--- | :--- |
| C LOAN(기기 예약 알림을 만드는 Step) → D AUTH-2 | `registerSignOutCleanup(() => <예약 알림 모두 취소>)` | AUTH-2 머지 뒤에는 `TODO(연결): D(AUTH-2)`를 지우고 실제로 등록. 머지 전에는 지금처럼 TODO |
| A MY-1 → D AUTH-2 | ⚙ 버튼 → `router.push("/settings")`, 로그아웃 뒤 화면 비우기는 `useAuth().userId` 변화(Y7) | AUTH-2 머지 전: ⚙는 아무 화면도 열지 않음(Y-O1 그대로). 머지 뒤: `/settings`로 이동 |
| A·B·C 화면 캐시 → D AUTH-2 | 이전 사용자 값 비우기 | 기본은 `useAuth().userId` 변화로 비운다(AC-RACE). 화면 밖(모듈 변수 등)에 계정 데이터를 두는 기능만 `registerSignOutCleanup`을 쓴다 |
| D 외부 설정(production) | `AUTH_SESSION_CHECK=true`, 서버 DB 계정이 Supabase `auth.sessions`를 읽을 수 있는 연결(Supabase Postgres) | 로컬 시연 DB(docker postgres)에는 `auth` 스키마가 없어 꺼 둔다 → **로컬 시연에서는 철회 세션 거부(#13)가 동작하지 않는다.** 로그아웃 자체(G1·G2)는 동작 |

### 구현 계획

#### P1. 확인한 기존 코드 전제

Pre-flight 표의 `file:line`이 전부다. 추가: `server/tests/conftest.py:105-128`(`make_token`, 기본 `session_id="session-a"` — UUID 아님, 세션 확인 시험은 UUID를 넘긴다), `mobile/src/__tests__/routes.test.tsx:207-221`(`MeTabScreen` 단언), `mobile/app/_layout.tsx:9-12`(루트 `Stack`).

#### P2. 파트 분할과 담당 파일

| 파트 | 무엇 | 수정 허용 파일 (전부) |
| :--- | :--- | :--- |
| AUTH-2-P1 | 서버 철회 세션 거부 | `server/app/settings.py`, `server/app/auth.py`, `server/tests/test_auth_revoked_session.py`(새), `.env.example`, `개발산출물/06_기능_API_정의서.md`(§2.1 로그아웃 줄만) |
| AUTH-2-P2 | 앱 로그아웃·정화·설정 화면 | `mobile/src/auth/AuthProvider.tsx`, `mobile/src/auth/apiFetch.ts`, `mobile/app/settings.tsx`(새), `mobile/app/_layout.tsx`(`Stack.Screen name="settings"` 한 줄), `mobile/app/(tabs)/me.tsx`(버튼 하나), `mobile/src/lib/visits.ts`(TODO 주석 한 줄만), `mobile/src/auth/__tests__/AuthProvider.test.tsx`, `mobile/src/auth/__tests__/apiFetch.test.ts`, `mobile/src/auth/__tests__/settings.test.tsx`(새), `mobile/src/__tests__/routes.test.tsx`(me 단언·루트 `Stack` 화면 목록 단언에 `settings` 한 줄) |

##### 파트 머리말 — AUTH-2-P1

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-2-P1` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 + C-71 |
| 4. 계약서 커밋 | `ab4faebb5818c1461e1d5dc529c4a01710a310c8` (C-71 기준선 본문 커밋) |
| 5. 선행 태스크 | AUTH-1 전부 머지(`main` `e54da73`에 있음) |
| 6. 수정 허용 파일 | 위 표 AUTH-2-P1 행만 |
| 7. 금지된 결정·수정 경계 | `POST /auth/session`·`verify_access_token` 수정 금지(G4). 새 오류 코드 금지(#13은 `AUTH_INVALID`). 세션 확인을 별도 트랜잭션으로 빼지 않는다 |
| 8. 완료 조건 | G3·G4 / C6 #13 / P5의 AUTH-2-P1 시험 통과, 기존 시험 전부 통과 |
| 9. 검증 명령 | `server`에서 `uv run alembic upgrade head` → `uv run pytest -W error` (격리 DB, H-ENV-06) |
| 10. 보고 형식 | `prompts/3_구현.md` 5단계. 실행 명령·대상 revision·출력·미실행(실제 Supabase `auth.sessions`) 분리 |

##### 파트 머리말 — AUTH-2-P2

| 칸 | 값 |
| --- | --- |
| 1. 태스크 ID | `AUTH-2-P2` |
| 2. 담당 역할 | D |
| 3. 기준선 버전 | B2 + C-71 |
| 4. 계약서 커밋 | `ab4faebb5818c1461e1d5dc529c4a01710a310c8` (C-71 기준선 본문 커밋) |
| 5. 선행 태스크 | AUTH-2-P1(같은 브랜치) |
| 6. 수정 허용 파일 | 위 표 AUTH-2-P2 행만 |
| 7. 금지된 결정·수정 경계 | `useAuth()` 반환 모양 변경 금지(G9). 다른 기능 화면·시험 수정 금지. 알림 라이브러리 추가 금지(G5). `Platform.OS` 직접 사용 금지 |
| 8. 완료 조건 | G1·G2·G5~G9 / C6 #14~#17 / C3 문구 / P5의 AUTH-2-P2 시험 통과 + 웹 로그아웃 확인 |
| 9. 검증 명령 | `mobile`에서 `npx tsc --noEmit` → `npx jest --runInBand` → `npx expo export --platform web` |
| 10. 보고 형식 | 위와 같음. Android·iOS 실기기는 따로 적는다 |

#### P3. 새 라이브러리

없음.

#### P4. 핵심 흐름 골격 (구조 변경 금지)

```python
# [보존 골격] server/app/auth.py get_current_user — 세션 확인은 users 조회와 같은 트랜잭션
async def get_current_user(request):
    user = await verify_access_token(request)
    session_id = None
    if request.app.state.settings.auth_session_check:
        if not isinstance(user.session_id, str):
            raise ApiError(401, "AUTH_INVALID", MSG_INVALID)        # DB 보기 전
        session_id = parse_uuid_or_raise_invalid(user.session_id)

    def tx(c):
        row = select_user(c, user.id)
        if row is None or session_id is None:
            return row, True
        return row, session_is_alive(c, session_id, user.id)

    row, alive = await run_db(engine, tx)
    if row is None: raise ApiError(401, "AUTH_NOT_REGISTERED", ...)
    if row.status != "active": raise ApiError(403, "ACCOUNT_WITHDRAWN", ...)
    if not alive: raise ApiError(401, "AUTH_INVALID", MSG_INVALID)   # 갱신으로 못 살림 → #2와 같게
    request.state.user_row = row
    return user
```

```ts
// [보존 골격] mobile/src/auth/AuthProvider.tsx signOut — G1 순서
const signOut = () => {
  if (signOutRef.current) return signOutRef.current;          // #17 연타 1회
  const run = (async () => {
    abortInFlightRequests();                                  // ① #14
    generationRef.current += 1;                               // ②
    if (mountedRef.current) { setUserId(null); setStatus("signedOut"); }
    try {
      const { error } = await supabase.auth.signOut({ scope: "local" }); // ③ G2
      if (error) console.warn("[signOut]", error);            // #15
    } catch (e) { console.warn("[signOut]", e); }
    await runSignOutCleanups();                               // ④ allSettled + warn (#16)
  })().finally(() => { signOutRef.current = null; });
  signOutRef.current = run;
  return run;
};
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 (Given) | 실행 (When) | 기대 단언 (Then) | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AUTH-2-P1 | `test_signed_out_session_rejected_for_reads_and_writes` | 시험용 `auth.sessions` 대역 표, A 행·A 세션, 시험 전용 쓰기 경로(`Depends(get_current_user)` 뒤 INSERT) | 세션 있을 때 `GET /me`·쓰기 → 세션 행 삭제 → 다시 | 앞은 `200`, 뒤는 둘 다 `401 AUTH_INVALID`, 뒤 쓰기의 행 0 | 세션 확인 누락(로그아웃한 기기의 토큰으로 계속 씀) |
| AUTH-2-P1 | `test_session_of_other_user_rejected` | 세션 행의 `user_id`가 B | A 토큰(그 `session_id`)으로 `GET /me` | `401 AUTH_INVALID` | `user_id` 조건 누락 |
| AUTH-2-P1 | `test_missing_or_bad_session_id_rejected_before_db` | 확인 켜짐, `session_id` 없음 / `"session-a"` | `GET /me` | 둘 다 `401 AUTH_INVALID`, DB 연결 0회 | 형식 검사 누락·DB부터 봄 |
| AUTH-2-P1 | `test_session_check_off_ignores_sessions` | 확인 꺼짐, `auth` 스키마 없음 | `GET /me` | `200` | 꺼졌는데 `auth.sessions`를 읽어 500 |
| AUTH-2-P1 | `test_production_requires_session_check` | — | `Settings(app_env="production", …, auth_session_check=False)` / `True` / 값 없음, `local` 값 없음 | `False`는 `ValidationError`, `True`·값 없음은 `True`, `local`은 `False` | production 설정 검사·기본 켜짐 누락 |
| AUTH-2-P1 | `test_auth_session_endpoint_skips_session_check` | 확인 켜짐, 세션 행 없음 | `POST /auth/session` | `200`(G4) | 등록 지점까지 막아 로그인 직후 실패 |
| AUTH-2-P2 | `signOut_clears_state_before_network` | 로그인됨, `supabase.auth.signOut`이 끝나지 않는 가짜 | `signOut()` 호출 직후 | `status = "signedOut"`·`userId = null`, `signOut`이 `{scope:"local"}`로 1번 불림 | 네트워크 뒤에 상태를 비움(이전 사용자 화면 잔존) |
| AUTH-2-P2 | `signOut_runs_cleanups_isolated` | 정화 함수 3개(가운데 하나가 throw), 하나는 등록 해제 | `signOut()` | 해제 안 된 2개 실행, 실패 1개가 나머지를 막지 않음, `console.warn` 1번, 해제한 함수 0번 | 실패 하나로 알림 취소가 멈춤 / 해제 무시 |
| AUTH-2-P2 | `signOut_twice_signs_out_once` | 끝나지 않는 `supabase.auth.signOut` | `signOut()` 두 번 | 같은 Promise, `supabase.auth.signOut` 1번 | 연타 중복(#17) |
| AUTH-2-P2 | `signOut_error_still_signed_out` | `supabase.auth.signOut`이 `{error}` / throw | `signOut()` | 상태 `signedOut`, 정화 실행됨 | 네트워크 오류 때 로그인 상태로 되돌림(#15) |
| AUTH-2-P2 | `apiFetch_aborts_in_flight_on_signout` | 끝나지 않는 `fetch` 가짜(신호를 보면 거부) | `apiFetch` 시작 → `abortInFlightRequests()` | `AbortError`로 거부, 재시도·갱신 0회, 이후 새 `apiFetch`는 정상 | 로그아웃 뒤 이전 사용자 응답이 도착해 화면에 쓰임(02 §6 7항) |
| AUTH-2-P2 | `apiFetch_respects_caller_signal` | 호출자가 준 `AbortController` | 호출자가 abort | `AbortError`, 다른 진행 요청은 그대로 | 신호 합치기 누락 |
| AUTH-2-P2 | `settings_logout_flow` | 로그인됨, `signOut` 가짜 | `/settings`에서 `"로그아웃"` 누름 | `signOut` 1번, 진행 중 `"로그아웃하는 중"`·버튼 막힘, 끝나면 `router.replace("/")` | 이동 누락·연타 |
| AUTH-2-P2 | `settings_signed_out_shows_login` | 로그인 안 함 | `/settings` 그림 | C3 안내 문구·`"로그인"` → `/login`, 로그아웃 버튼 없음 | 로그인 안 한 사람에게 로그아웃 노출 |
| AUTH-2-P2 | `me_stub_settings_button_only_when_signed_in` | 로그인함 / 안 함 | `me.tsx` 그림 | 로그인함에서만 `"설정"` → `/settings` | — |

**AUTH-2 구현 기록 (2026-11-18 win, D)** — 브랜치 `feat/auth-AUTH-2`: P1 `7076e2a`, P2 `9cf58a7`, `origin/main`(`ae1c50c`) 합침 `e626cee` → **Draft PR #175, CI ok**(2026-11-18, 서버 시험·앱 점검 pass). 시험 이름은 위 표 그대로이고, `me_stub_settings_button_only_when_signed_in`은 `routes.test.tsx` "stub routes render params" 안의 단언으로, `apiFetch_drops_response_that_arrived_after_signout`(갱신 중 로그아웃)은 추가했다. 격리 DB(`127.0.0.1:55433`) 서버 365 passed, 앱 tsc·Jest 373·웹 export 통과. 실제 변이: 서버 4곳(철회 거부·`user_id` 조건·production 검사·production 기본 켜짐), 앱 4곳(요청 중단·연타·정화 격리·갱신 뒤 중단 확인) 모두 실패 확인 후 원복.

| 플랫폼 | 상태 | 날짜·환경 | 근거 |
| --- | --- | --- | --- |
| 웹 | **확인(통과)** | 2026-11-18 win, Chrome(`localhost:8081`) | D 직접 확인: 로그인 → 내 정보 "설정" → "로그아웃" → 홈, 새로고침해도 비로그인 유지 |
| Android | 미확인(D, 에뮬레이터) | — | 같은 순서 |
| iOS | 미확인(D 실기기, 집/맥) | — | 같은 순서 |
| 철회 세션 거부(#13) 실제 Supabase | 미확인 — 로컬 DB에 `auth` 스키마 없음, production 배포 전 | — | 시험은 `auth.sessions` 대역 표로만 확인 |

---

## AUTH-3 탈퇴·데이터 처리

- **담당 역할**: D (데이터 정리 줄은 `Owner: D+B`·`Owner: D+C` 커밋, H-GIT-06) · **대상 브랜치**: `main` (구현 브랜치 `feat/auth-AUTH-3`, AUTH-2 위)
- **기준 명세서**: 주니어 세부 명세서 없음. 02 AUTH-03·§5 "탈퇴 시 …를 제안"·AC-DELETE, 05 §0·R12·§11 Q-23, 06 #6, H-ARCH-08·11. 결정 번호는 W1~W8
- **기준선**: B2 + 이 절(C-71) · **작성자**: D (시니어)

### Pre-flight 5대 관문 (코드 레포 `main` `e54da73` · `libtalk` `6944ce1`)

| 관문 | 확인한 것 (`file:line`) | 이 절의 처리 |
| :--- | :--- | :--- |
| ① 격리·권한·호환 | `users`를 가리키는 FK: `0003_user_profiles.py:16`, `0004_posts.py:24`, `0005_loan_plans.py:18`, `0006_post_reactions_bookmarks.py:18,23`(모두 `NO ACTION`). 게시물 상태 CHECK `0004_posts.py:44`(`published/withdrawn/hidden`), 피드는 `published`만 `routers/feed.py:97`. 반응 수는 `count(*)` `routers/feed.py:187`(저장 컬럼 없음) | 행은 `user_id = CurrentUser.id`로만 고른다. `users` 행은 지우지 않으므로 FK `ON DELETE`는 `NO ACTION` 그대로(W1) |
| ② 동시성·트랜잭션·외부 I/O | `lock_active_user` `auth.py:132-140`(`FOR SHARE`), 경합 시험 모양 `server/tests/test_auth_guards.py:60-95`. `libtalk` `routers/me.py` `withdraw_user_account`(상태 변경 맨 앞) | 탈퇴는 한 `run_db` 트랜잭션, **첫 SQL이 `UPDATE users … WHERE status='active' RETURNING`**(쓰기들의 `FOR SHARE`와 직렬화). 외부 호출 없음(Supabase 사용자 삭제 안 함, W3) |
| ③ 전제 실재성 | 없는 것: `DELETE /api/v1/me`, `server/app/routers/me.py`, `withdrawAccount`. 있는 것: `posts.updated_at` `0004_posts.py:35`, `user_profiles.updated_at` `0003_user_profiles.py:19`, `now_kst` `common.py` | 새 라우터 파일 `routers/me.py`(D). 나중의 내 설정 Step도 이 파일에 더한다 |
| ④ 담당 파일 충돌 | 열린 PR #168(C LOAN-1, `0008_loans.py`의 `loans`가 `users`를 가리킴), #167·#169(A MY-1, 읽기 전용 `/me/*`) | `loans`는 아직 `main`에 없다 → **나중에 머지되는 쪽이 `loans` 줄을 더한다**(C7). `main.py`는 `[auth-D]` 블록 안에서만 |
| ⑤ 승인 게이트 | 06 #6 `기본값(Claude)`·Q-23 `미확인(임시)`. 재로그인 처리는 D 2026-11-18 결정 | 처리 범위는 02 §5 제안대로 `기본값(Claude)`. 보관·백업 기간·삭제 완료 기한은 출시 관문으로 남긴다(확정 아님) |

### 계약

#### C1. 결정

| # | 결정 | 상태 | 근거 |
| :--- | :--- | :--- | :--- |
| W1 | `DELETE /api/v1/me` 한 트랜잭션: ⓪ `users.status` `active → withdrawn`(맨 앞, 이 행이 잠김) ① 내 `posts`의 `published → withdrawn`(`hidden`은 운영 숨김 기록이라 그대로) ② 내 `post_reactions`·`post_bookmarks`·`loan_plans` 삭제 ③ `user_profiles.nickname = '탈퇴한 이웃'`. **`users` 행은 지우지 않는다**(탈퇴 상태로 남겨 같은 토큰·계정을 막는다) | 기본값(Claude) · Q-23 처리 범위 | 02 §5, 06 #6, `libtalk` `withdraw_user_account` |
| W2 | **잔여 토큰 차단**: 탈퇴 뒤에는 그 계정의 어느 토큰이든 `get_current_user`·`POST /auth/session`·`lock_active_user`에서 `403 ACCOUNT_WITHDRAWN`(AUTH-1 #6, core S-#2 — 이미 있음). 앱은 **어떤 `apiFetch` 응답이든 `403 ACCOUNT_WITHDRAWN`이면 이 기기를 로그아웃**한다(AUTH-2 G1 순서) — 다른 기기에 남은 세션도 다음 요청 때 로그아웃된다 | 확정 | 02 AUTH-03·AC-DELETE "개인 접근 차단" |
| W3 | 같은 Google 계정으로 다시 로그인하면 **탈퇴 계정으로 막는다**(`"탈퇴한 계정이에요."`, AUTH-1 #6). Supabase 사용자는 지우지 않는다(서버 밖 호출 없음). Supabase 사용자 삭제·재가입 허용은 출시(RELEASE)·Q-23에서 다시 본다 | 확인 | D 2026-11-18 |
| W4 | 탈퇴 확인은 `/settings` 화면 **안의 확인 칸**(창이 아님: 웹 `Alert`에 버튼이 없어 플랫폼 분기가 생기므로). `"회원 탈퇴"` → 확인 칸(설명 + `"탈퇴하기"`·`"취소"`) → `"탈퇴하기"` | 기본값(Claude) · D 2026-11-18 "기본값으로 구현" | AUTH-2 C4 |
| W5 | 탈퇴 성공(또는 이미 탈퇴 `403 ACCOUNT_WITHDRAWN`) → 이 기기 로그아웃(AUTH-2 `signOut`) → `router.replace("/")`. 실패하면 로그인 그대로, 확인 칸에 오류 문구 | 기본값(Claude) | — |
| W6 | 게시물 사진 파일(저장소 `post-images`)은 지우지 않는다(게시물이 `withdrawn`이라 보이지 않음). 보관·삭제 기한은 출시 관문 | 기본값(Claude) | 02 §5 "백업 잔존 기간 … 미확정" |
| W7 | 다른 사람이 내 게시물에 남긴 ♡·북마크 행은 남긴다(게시물이 철회되어 그들의 모음에서 숨겨짐, C-32). 내가 남긴 것만 지운다 | 기본값(Claude) | C-32 |
| W8 | **새로 `users`를 가리키는 테이블을 만드는 Step은 같은 PR에서 C5 표에 처리(삭제·상태 전환·보존)를 더하고 `routers/me.py`·`test_me_withdraw.py`에 줄을 더한다**(H-ARCH-08). 방명록(02 AUTH-03)은 테이블이 생기는 Step에서 더한다 | 확정 | H-ARCH-08 |

#### C2. 엔드포인트 / 함수

| 메서드·경로 | 인증 | 성공 | 날짜 | 목록 | 연타·재시도 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DELETE /api/v1/me` | 예 (`get_current_user`) | `200` | `withdrawn_at`: ISO 8601 초, `+09:00` | N/A | 두 번째부터 `403 ACCOUNT_WITHDRAWN`(데이터 그대로). 동시에 두 번이면 하나만 `200`(행 잠금) |

- 서버 `server/app/routers/me.py`: `def withdraw_user_account(conn: Connection, user_id: UUID) -> dict[str, Any]`, 라우터 `router`(`main.py` `[auth-D]` 블록에서 include).
- 앱 `useAccountActions().withdrawAccount(): Promise<WithdrawResult>`, `type WithdrawResult = { ok: true } | { ok: false; errorMessage: string }`.
- 앱 `apiFetch.ts`: `export function onAccountWithdrawn(listener: () => void): () => void` — `apiFetch`의 마지막 응답이 `403 ACCOUNT_WITHDRAWN`이면 알린다(W2). `AuthProvider`만 구독한다.

#### C3. 요청·응답 필드와 화면 문구

| 구분 | 필드/키 | 타입 | 필수 | 설명·문구 |
| :--- | :--- | :--- | :--- | :--- |
| 요청 본문 | 없음 | — | — | 읽지 않는다. 본문·쿼리의 `user_id`는 무시 |
| 응답 | `user_id` | `str (UUID)` | Y | 토큰의 `sub` |
| 응답 | `status` | `str` | Y | `"withdrawn"` |
| 응답 | `withdrawn_at` | `str (ISO 8601, +09:00)` | Y | 처리 시각(`now_kst()`). 저장 컬럼은 없다(추적 정책 승인 전) |
| 화면 | 탈퇴 버튼 | — | — | `"회원 탈퇴"`(로그아웃 아래, 보조 버튼 모양) — 기본값(Claude) |
| 화면 | 확인 칸 제목 | — | — | `"정말 탈퇴할까요?"` — 기본값(Claude) |
| 화면 | 확인 칸 설명 | — | — | `"빌릴 예정, 좋아요, 북마크가 지워지고 내가 올린 글은 더 이상 보이지 않아요. 같은 계정으로 다시 가입할 수 없고 되돌릴 수 없어요."` — 기본값(Claude) |
| 화면 | 확인 칸 버튼 | — | — | `"탈퇴하기"`(주 버튼 `actionColors(theme.colors).primary` — 위험 색 토큰이 아직 없어 새 색을 만들지 않는다) · `"취소"`(보조 버튼 `secondary`) — 기본값(Claude). 확인 칸이 열려 있는 동안 위 `"로그아웃"`은 보조 버튼(AUTH-2 C3, 2026-11-18) |
| 화면 | 확인 칸 모양 | — | — | (2026-11-18 개정, 이전: 코드가 `cream` + `surface3` 테두리 + 곡률 `radii.control` 9999라 타원이 됨) `cardSurface(theme, { onPanel: true })` — `panelLit` + 1px `seamHairline` + 아래 2px `reliefBottomMid`, 곡률 9(`radii.infoCard`), 그림자 없음. 제목은 `type.title` — 기본값(Claude, 레시피) |
| 화면 | 진행 중 | — | — | `accessibilityLabel` `"탈퇴하는 중"`, 두 버튼 막힘 |
| 화면 | 실패 | — | — | 서버 `error.message`가 있으면 그것, 없으면 `"탈퇴하지 못했어요. 다시 시도해 주세요."`. 연결 실패 `"서버에 연결하지 못했어요."` |

#### C4. 플랫폼 분기 표

분기 없음(W4). 확인: 웹·Android 에뮬레이터에서 탈퇴 → 홈 → 다시 Google 로그인 → `"탈퇴한 계정이에요."`. iOS 실기기는 D(집/맥).

#### C5. 테이블 — 탈퇴 처리 표 (H-ARCH-08, 새 테이블은 W8대로 행 추가)

| 테이블 (소유 Step) | 고르는 조건 | 처리 | 이유 |
| :--- | :--- | :--- | :--- |
| `users` (AUTH-1) | `id = :uid AND status = 'active'` | `status = 'withdrawn'`(맨 앞, 0행이면 `403`) | 잔여 토큰·재로그인 차단(W2·W3) |
| `user_profiles` (SRV-0) | `user_id = :uid` | `nickname = '탈퇴한 이웃'`, `updated_at = now` | 다른 사람 화면의 작성자 이름 비공개 |
| `posts` (LOCAL-1, B) | `user_id = :uid AND status = 'published'` | `status = 'withdrawn'`, `updated_at = now` | 공개 게시물 철회(AUTH-03) |
| `post_reactions` (LOCAL-2, B) | `user_id = :uid` | 삭제 | 개인 반응 |
| `post_bookmarks` (LOCAL-2, B) | `user_id = :uid` | 삭제 | 개인 모음 |
| `loan_plans` (LIB-3, C) | `user_id = :uid` | 삭제 | 개인 예정 |
| `loans` (LOAN-1, C — 머지 전) | `user_id = :uid` | 삭제(`loan_plans`보다 먼저, `plan_id` FK) | 개인 대출. **AUTH-3과 LOAN-1 중 나중에 머지되는 PR이 이 줄을 코드·시험에 넣는다** |

- `ON DELETE`: 모든 `users` FK는 `NO ACTION` 그대로(행을 지우지 않음). 05 §0의 "AUTH-3 전까지"는 이 표로 닫는다.

#### C6. 검증과 에러 처리

| 예외 # | 발생 조건 | HTTP / `code` | 화면 | 기록 무변경 보장 |
| :--- | :--- | :--- | :--- | :--- |
| #18 | 토큰 없음·잘못됨·미등록 (AUTH-1 #1~#5) | 그대로 | AUTH-1 그대로 | 모든 표 무변경 |
| #19 | 이미 탈퇴(먼저 온 탈퇴가 커밋된 뒤 들어온 두 번째 포함) | `403` / `ACCOUNT_WITHDRAWN` | 앱은 성공처럼 로그아웃(W5) | 무변경(⓪이 0행) |
| #20 | 탈퇴 트랜잭션 도중 실패(DB 오류) | `503` / `DB_UNAVAILABLE` 또는 `500` | 실패 문구, 로그인 유지 | 전부 롤백(`users.status`도 `active`) |
| #21 | 탈퇴 진행 중 다른 쓰기(`lock_active_user`) | `403` / `ACCOUNT_WITHDRAWN` | 그 기능 문구 | 쓰려던 행 0. 탈퇴보다 먼저 커밋된 쓰기는 탈퇴가 지운다 |
| #22 | (앱) `withdrawAccount` 연타 | — | 진행 중 막힘 | `DELETE` 1번 |
| #23 | (앱) 다른 기기에서 탈퇴한 뒤 이 기기의 아무 요청 | `403 ACCOUNT_WITHDRAWN` | 이 기기 로그아웃(W2), 문구 없음 | — |

#### C7. 다른 기능과 닿는 곳

| 의존 대상 | 필요한 것 | 처리 |
| :--- | :--- | :--- |
| C LOAN-1 (#168) | `loans` 탈퇴 처리 | C5 마지막 행. AUTH-3이 먼저 머지되면 LOAN-1 PR이 `routers/me.py`·`test_me_withdraw.py`에 줄을 더한다(D 리뷰 때 확인). LOAN-1이 먼저면 AUTH-3이 더한다 |
| A MY-1 | 탈퇴한 사용자의 게시물이 남의 좋아요·북마크 모음에서 보이지 않음 | MY-1 목록은 `posts.status = 'published'`만(C-32). AUTH-3은 행을 남긴다(W7) |
| B LOCAL-* | 탈퇴한 사용자의 게시물·이름 | 피드는 `published`만(이미 `routers/feed.py:97`). 이름은 `user_profiles`에서 `'탈퇴한 이웃'` |

### 구현 계획

#### P2. 파트 분할과 담당 파일

| 파트 | 무엇 | 수정 허용 파일 (전부) | 커밋 소유 |
| :--- | :--- | :--- | :--- |
| AUTH-3-P1 | 서버 `DELETE /me` | `server/app/routers/me.py`(새), `server/app/main.py`(`[auth-D]` 블록 include 한 줄), `server/tests/test_me_withdraw.py`(새), `개발산출물/06_기능_API_정의서.md`(#6 행), `개발산출물/05_ERD_및_DB설계서.md`(§0 `ON DELETE` 줄·R12 행) | `Owner: D`(users·user_profiles) → `Owner: D+B`(posts·반응·북마크) → `Owner: D+C`(loan_plans) 커밋 셋으로 나눈다 |
| AUTH-3-P2 | 앱 탈퇴 | `mobile/src/auth/AuthProvider.tsx`, `mobile/src/auth/apiFetch.ts`, `mobile/app/settings.tsx`, `mobile/src/auth/__tests__/AuthProvider.test.tsx`, `mobile/src/auth/__tests__/apiFetch.test.ts`, `mobile/src/auth/__tests__/settings.test.tsx` | `Owner: D` |

##### 파트 머리말 — AUTH-3-P1 / AUTH-3-P2

| 칸 | AUTH-3-P1 | AUTH-3-P2 |
| --- | --- | --- |
| 1. 태스크 ID | `AUTH-3-P1` | `AUTH-3-P2` |
| 2. 담당 역할 | D | D |
| 3. 기준선 버전 | B2 + C-71 | 같음 |
| 4. 계약서 커밋 | `ab4faebb5818c1461e1d5dc529c4a01710a310c8` (C-71 기준선 본문 커밋) | 같음 |
| 5. 선행 태스크 | AUTH-2-P1·P2(브랜치 `feat/auth-AUTH-2` 위에 쌓음, AUTH-2 머지 뒤 `origin/main` 합침) | AUTH-3-P1 |
| 6. 수정 허용 파일 | P2 표 AUTH-3-P1 행만 | P2 표 AUTH-3-P2 행만 |
| 7. 금지된 결정·수정 경계 | `users` 행 삭제 금지. Supabase Admin API 호출 금지(W3). 다른 기능 라우터 수정 금지 | `useAuth()` 모양 변경 금지. 확인 창(`Alert`) 금지(W4) |
| 8. 완료 조건 | W1·W2·W7 / C5 표 / C6 #18~#21 / P5 AUTH-3-P1 시험 | W2·W4·W5 / C3 문구 / C6 #22·#23 / P5 AUTH-3-P2 시험 + 웹 탈퇴→재로그인 차단 확인 |
| 9. 검증 명령 | AUTH-2-P1과 같음 | AUTH-2-P2와 같음 |
| 10. 보고 형식 | 같음 | 같음 |

#### P4. 핵심 흐름 골격 (구조 변경 금지)

```python
# [보존 골격] server/app/routers/me.py
def withdraw_user_account(conn, user_id):
    now = now_kst()
    # ⓪ 맨 앞: 상태 변경으로 users 행을 잠근다. 동시 쓰기(lock_active_user FOR SHARE)는
    #    이 커밋을 기다린 뒤 withdrawn을 보고 403, 두 번째 탈퇴도 여기서 0행 → 403.
    if conn.execute("UPDATE users SET status='withdrawn' WHERE id=:uid AND status='active' RETURNING id").one_or_none() is None:
        raise ApiError(403, "ACCOUNT_WITHDRAWN", MSG_WITHDRAWN)
    # ① 공개 철회 → ② 개인 삭제(C5 표 순서) → ③ 프로필 익명화
    for step in WITHDRAWAL_STEPS:      # 테이블마다 한 함수, 소유자별 커밋으로 더한다
        step(conn, user_id, now)
    return {"user_id": str(user_id), "status": "withdrawn", "withdrawn_at": now.isoformat(timespec="seconds")}

@router.delete("/api/v1/me")
async def delete_me(request, user = Depends(get_current_user)):
    return await run_db(request.app.state.engine, lambda c: withdraw_user_account(c, user.id))
```

```ts
// [보존 골격] withdrawAccount
const withdrawAccount = () => {
  if (withdrawRef.current) return withdrawRef.current;               // #22
  const run = (async () => {
    try {
      const res = await apiFetch("/api/v1/me", { method: "DELETE" });
      if (res.ok || (res.status === 403 && (await code(res)) === "ACCOUNT_WITHDRAWN")) {
        await signOut();                                              // W5
        return { ok: true };
      }
      return { ok: false, errorMessage: (await message(res)) ?? "탈퇴하지 못했어요. 다시 시도해 주세요." };
    } catch { return { ok: false, errorMessage: "서버에 연결하지 못했어요." }; }
  })().finally(() => { withdrawRef.current = null; });
  withdrawRef.current = run;
  return run;
};
```

#### P5. 필수 테스트

| 파트 | 테스트 이름 | 준비 (Given) | 실행 (When) | 기대 단언 (Then) | 잡아야 할 버그 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AUTH-3-P1 | `test_withdraw_marks_user_and_returns_kst` | A 행·프로필 | `DELETE /me` | `200`, `status="withdrawn"`, `withdrawn_at` `+09:00`, `users.status='withdrawn'`, `users` 행 수 그대로 | 행 삭제·상태 미변경 |
| AUTH-3-P1 | `test_withdraw_blocks_remaining_tokens` | 탈퇴 뒤 같은 A 토큰 | `GET /me`, `POST /auth/session`, `DELETE /me` | 셋 다 `403 ACCOUNT_WITHDRAWN`, 상태·프로필 그대로 | 탈퇴 계정 되살리기 |
| AUTH-3-P1 | `test_withdraw_anonymizes_only_own_profile` | A·B 프로필 | A가 탈퇴 | A `'탈퇴한 이웃'`, B 그대로 | 익명화 누락·남의 행 변경 |
| AUTH-3-P1 | `test_withdraw_withdraws_published_posts_only_mine` | A의 `published`·`hidden` 글, B의 글 | A 탈퇴 | A `published → withdrawn`, A `hidden` 그대로, B 그대로 | 철회 누락·숨김 기록 덮어쓰기·남의 글 |
| AUTH-3-P1 | `test_withdraw_deletes_own_reactions_and_bookmarks` | A가 B 글에 ♡·북마크, B가 A 글에 ♡·북마크 | A 탈퇴 | A가 남긴 것 0, B가 남긴 것 그대로(W7) | 개인 데이터 잔존·남의 행 삭제 |
| AUTH-3-P1 | `test_withdraw_deletes_own_loan_plans` | A·B의 `loan_plans` | A 탈퇴 | A 0, B 그대로 | 예정 잔존 |
| AUTH-3-P1 | `test_withdraw_twice_second_is_403_unchanged` | A 탈퇴 완료 | 다른 유효 토큰으로 다시 `DELETE`(get_current_user를 우회하는 직접 호출 포함) | `403`, 데이터 그대로 | ⓪의 `status='active'` 조건 누락(두 번 처리) |
| AUTH-3-P1 | `test_write_committed_before_withdraw_is_cleaned` | 별도 연결이 `lock_active_user` 뒤 `loan_plans` INSERT를 열어 둔 상태 | `withdraw_user_account`를 다른 스레드에서 시작 → 막혔는지 `pg_blocking_pids` 확인 → 쓰기 커밋 | 탈퇴 끝난 뒤 A의 `loan_plans` 0 | 상태 변경이 맨 앞이 아님·다른 트랜잭션 |
| AUTH-3-P1 | `test_write_during_withdraw_is_403_no_row` | 탈퇴 트랜잭션이 ⓪까지 하고 열려 있음 | 다른 스레드에서 `lock_active_user` 뒤 쓰기(D 소유 `user_profiles` 갱신으로 관측) | `403 ACCOUNT_WITHDRAWN`, 쓰기 반영 0 | 잠금 누락 |
| AUTH-3-P1 | `test_withdraw_failure_rolls_back` | ②에서 예외를 내는 단계 주입 | `DELETE /me` | `500`, `users.status='active'`, 글·예정 그대로 | 부분 탈퇴 |
| AUTH-3-P1 | `test_withdraw_requires_auth_and_ignores_body` | 헤더 없음 / 본문 `{"user_id": B}` | `DELETE /me` | `401 AUTH_REQUIRED`·무변경 / A만 탈퇴, B 그대로 | 본문 id 사용 |
| AUTH-3-P2 | `withdraw_success_signs_out` | `DELETE` 200 가짜 | `withdrawAccount()` | `{ok:true}`, `signOut` 순서(G1) 실행·`status = "signedOut"` | 탈퇴 뒤 로그인 유지 |
| AUTH-3-P2 | `withdraw_already_withdrawn_counts_as_success` | `403 ACCOUNT_WITHDRAWN` | `withdrawAccount()` | `{ok:true}`, 로그아웃 | 이미 탈퇴를 실패로 표시 |
| AUTH-3-P2 | `withdraw_failure_keeps_session` | `503` 메시지 있음 / 네트워크 오류 | `withdrawAccount()` | `{ok:false}` + 서버 문구 / `"서버에 연결하지 못했어요."`, `signedIn` 유지, `supabase.auth.signOut` 0번 | 실패인데 로그아웃 |
| AUTH-3-P2 | `withdraw_twice_sends_once` | 끝나지 않는 `DELETE` | 두 번 호출 | `DELETE` 1번 | 연타(#22) |
| AUTH-3-P2 | `apiFetch_account_withdrawn_signs_out` | 아무 경로 응답 `403 ACCOUNT_WITHDRAWN` | `apiFetch` | 구독자 1번 호출 → `AuthProvider`가 `signedOut` | 다른 기기 세션 잔존(#23) |
| AUTH-3-P2 | `settings_withdraw_confirm_flow` | 로그인됨 | `"회원 탈퇴"` → 확인 칸 → `"취소"` / `"탈퇴하기"`(성공·실패 가짜) | 취소: 호출 0·칸 닫힘 / 성공: 1번·`router.replace("/")` / 실패: C3 문구·로그인 유지 | 확인 없이 탈퇴·실패 문구 누락 |

**AUTH-3 구현 기록 (2026-11-18 win, D)** — 브랜치 `feat/auth-AUTH-3`(AUTH-2 위): P1 `26c8ee3`(Owner: D)·`4849544`(Owner: D+B)·`9ee9f3f`(Owner: D+C), P2 `9ba9654`(Owner: D), 문서 `95cdf61`, AUTH-2 합침 `6907ed2`, **`loans` 탈퇴 `4460187`(Owner: D+C)**, 웹 복귀 탈퇴 문구 수정 `86763d8`(Owner: D) → **PR #176**. 격리 DB 서버 376 passed·`alembic downgrade base → upgrade head` 통과, 앱 tsc·Jest 380·웹 export 통과. 실제 변이: 서버 5곳(두 번째 탈퇴 조건·`hidden` 보존·내 반응만 삭제·예정 삭제·상태 변경 순서), 앱 5곳(이미 탈퇴=성공·탈퇴 뒤 로그아웃·탈퇴 신호 알림·구독·연타) 모두 실패 확인 후 원복. LOAN-1(#168)이 먼저 머지돼(`ae1c50c`) C7대로 AUTH-3이 `loans` 삭제(`loan_plans` 앞)와 `test_withdraw_deletes_own_loans_before_plans`를 더했다 — 변이 2곳(순서 뒤집기·삭제 누락) 실패 확인 후 원복, 격리 DB 서버 404 passed·마이그레이션 왕복, 앱 tsc·Jest 388·웹 export 통과(Jest 첫 실행 1회 3건 실패 뒤 3회 연속 통과, 실패 이름 미확보). 웹 확인 중 OAuth 리다이렉트 복귀 시 `403 ACCOUNT_WITHDRAWN` 문구가 표시되지 않고 로컬 세션이 남던 결함을 `86763d8`로 수정 후 `tsc`·Jest 389 통과 및 **웹(2026-11-18 win, Chrome `localhost:8081`) D 직접 확인 통과**(탈퇴 → 같은 Google 계정 재로그인 → `"탈퇴한 계정이에요."` 표시 확인). Android·iOS는 미확인. C5 표 전 행 반영.
