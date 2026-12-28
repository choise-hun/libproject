import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { abortInFlightRequests, apiFetch, onAccountWithdrawn, rawRegisterSession, revokeSession } from "./apiFetch";
import { SignInResult, startGoogleSignIn, webReturn } from "./platform";
import { accessToken, logout, removeLegacySession, watchSession } from "./session";
export type AuthStatus = "loading" | "signedOut" | "signedIn";

export interface AuthContextValue {
  status: AuthStatus;
  userId: string | null;
  signInWithGoogle: () => Promise<SignInResult>;
  signInWithApple: () => Promise<SignInResult>;
}

/** AUTH-2 G9: useAuth() 모양은 그대로 두고, 로그아웃·탈퇴는 별도 컨텍스트로 낸다. */
export interface AccountActionsValue {
  signOut: () => Promise<void>;
  /** AUTH-3: DELETE /api/v1/me → 성공(또는 이미 탈퇴)이면 이 기기 로그아웃 */
  withdrawAccount: () => Promise<WithdrawResult>;
}

export type WithdrawResult = { ok: true } | { ok: false; errorMessage: string };

export type SignOutCleanup = () => void | Promise<void>;

export interface SignInErrorContextValue {
  error: string | null;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);
const AccountActionsContext = createContext<AccountActionsValue | null>(null);
const SignInErrorContext = createContext<SignInErrorContextValue | null>(null);

// AUTH-2 G5: 기기 예약 알림 취소·화면 밖 캐시 비우기. 모듈 단위라 화면이 언마운트될 때 해제한다.
const signOutCleanups = new Set<SignOutCleanup>();

export function registerSignOutCleanup(fn: SignOutCleanup): () => void {
  signOutCleanups.add(fn);
  return () => {
    signOutCleanups.delete(fn);
  };
}

async function runSignOutCleanups(): Promise<void> {
  const results = await Promise.allSettled(
    Array.from(signOutCleanups).map(async (fn) => fn())
  );
  for (const result of results) {
    // C6 #16: 하나가 실패해도 나머지는 돌고, 실패는 숨기지 않고 남긴다
    if (result.status === "rejected") console.warn("[signOut cleanup]");
  }
}

async function parseErrorCode(res: Response): Promise<string | undefined> {
  try {
    const body: unknown = await res.clone().json();
    const error = (body as { error?: { code?: unknown } } | null)?.error;
    return typeof error?.code === "string" ? error.code : undefined;
  } catch {
    return undefined; // 본문이 JSON이 아니면 코드 없음으로 본다
  }
}

async function parseErrorMessage(res: Response): Promise<string | undefined> {
  try {
    const body: unknown = await res.clone().json();
    if (
      typeof body === "object" &&
      body !== null &&
      "error" in body &&
      typeof (body as { error: unknown }).error === "object" &&
      (body as { error: unknown }).error !== null
    ) {
      const msg = (body as { error: { message?: unknown } }).error.message;
      if (typeof msg === "string" && msg) return msg;
    }
  } catch {
    // ignore JSON parse failure
  }
  return undefined;
}

export function AuthProvider({
  children,
}: {
  children: React.ReactNode;
}): React.JSX.Element {
  const [status, setStatus] = useState<AuthStatus>("loading");
  const [userId, setUserId] = useState<string | null>(null);
  const [signInError, setSignInError] = useState<string | null>(null);
  const clearSignInError = useCallback(() => setSignInError(null), []);
  const mountedRef = useRef(true);
  const generationRef = useRef(0);
  const syncWithServer = useCallback(
    async (
      accessToken: string | null | undefined,
      gen: number
    ): Promise<SignInResult> => {
      if (!accessToken) {
        if (mountedRef.current && generationRef.current === gen) {
          setUserId(null);
          setStatus("signedOut");
        }
        return { ok: false, reason: "failed" };
      }

      try {
        const res = await rawRegisterSession(accessToken);
        if (!mountedRef.current || generationRef.current !== gen) {
          return { ok: false, reason: "cancelled" };
        }
        if (res.ok) {
          const body = (await res.json()) as { user_id?: string };
          if (!mountedRef.current || generationRef.current !== gen) {
            return { ok: false, reason: "cancelled" };
          }
          const resolvedId =
            typeof body.user_id === "string" && body.user_id
              ? body.user_id
              : null;
          if (resolvedId) {
            setSignInError(null);
            setUserId(resolvedId);
            setStatus("signedIn");
            return { ok: true };
          }
        }
        const errorCode = await parseErrorCode(res);
        if (!mountedRef.current || generationRef.current !== gen) {
          return { ok: false, reason: "cancelled" };
        }
        setUserId(null);
        setStatus("signedOut");
        if (errorCode === "ACCOUNT_WITHDRAWN") {
          const withdrawnMessage = "탈퇴한 계정이에요.";
          setSignInError(withdrawnMessage);
          try {
            await logout(revokeSession);
          } catch {
            console.warn("[signOut withdrawn]");
          }
          return {
            ok: false,
            reason: "failed",
            errorMessage: withdrawnMessage,
          };
        }
        return {
          ok: false,
          reason: "failed",
          errorMessage: "로그인하지 못했어요. 다시 시도해 주세요.",
        };
      } catch {
        if (mountedRef.current && generationRef.current === gen) {
          setUserId(null);
          setStatus("signedOut");
        }
        return {
          ok: false,
          reason: "network",
          errorMessage: "서버에 연결하지 못했어요.",
        };
      }
    },
    []
  );

  useEffect(() => {
    mountedRef.current = true;
    const restore = async (initial: boolean) => {
      const gen = ++generationRef.current;
      try {
        if (initial) {
          const callback = webReturn();
          const result = await callback;
          if (result && !result.ok && result.reason !== "cancelled" && generationRef.current === gen) {
            setSignInError("로그인하지 못했어요. 다시 시도해 주세요.");
          }
          await removeLegacySession();
        }
        const token = await accessToken();
        if (mountedRef.current && generationRef.current === gen) await syncWithServer(token, gen);
      } catch {
        if (mountedRef.current && generationRef.current === gen) {
          setUserId(null);
          setStatus("signedOut");
          setSignInError("서버에 연결하지 못했어요.");
        }
      }
    };
    const unsubscribe = watchSession(id => {
      abortInFlightRequests();
      generationRef.current++;
      setUserId(null);
      setStatus(id ? "loading" : "signedOut");
      void runSignOutCleanups();
      if (id) void restore(false);
    });
    void restore(true);
    return () => {
      mountedRef.current = false;
      generationRef.current++;
      unsubscribe();
    };
  }, [syncWithServer]);

  const signInWithGoogle = useCallback(async (): Promise<SignInResult> => {
    const gen = ++generationRef.current;
    const result = await startGoogleSignIn();
    if (!result.ok) return result;
    try {
      const token = await accessToken();
      if (!mountedRef.current || generationRef.current !== gen) return { ok: false, reason: "cancelled" };
      return token ? syncWithServer(token, gen) : result;
    } catch {
      return { ok: false, reason: "network" };
    }
  }, [syncWithServer]);

  const signOutRef = useRef<Promise<void> | null>(null);

  // AUTH-2 G1 순서(계약 P4 골격): ① 진행 요청 중단 ② 세대·상태 비움 ③ 이 기기 세션 삭제 ④ 정화
  const signOut = useCallback((): Promise<void> => {
    if (signOutRef.current) return signOutRef.current; // #17 연타 1회
    const run = (async () => {
      abortInFlightRequests();
      generationRef.current += 1;
      if (mountedRef.current) {
        setUserId(null);
        setStatus("signedOut");
      }
      try {
        await logout(revokeSession);
      } catch {
        console.warn("[signOut]");
      }
      await runSignOutCleanups();
    })().finally(() => {
      signOutRef.current = null;
    });
    signOutRef.current = run;
    return run;
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      status,
      userId,
      signInWithGoogle,
      // 기존 useAuth 계약만 유지한다.
      signInWithApple: async (): Promise<SignInResult> => ({ ok: false, reason: "failed" }),
    }),
    [status, userId, signInWithGoogle]
  );

  // AUTH-3 W2: 다른 기기에서 탈퇴한 계정의 응답(403 ACCOUNT_WITHDRAWN)이 오면 이 기기도 로그아웃
  useEffect(() => onAccountWithdrawn(() => void signOut()), [signOut]);

  const withdrawRef = useRef<Promise<WithdrawResult> | null>(null);

  // AUTH-3 계약 P4 골격
  const withdrawAccount = useCallback((): Promise<WithdrawResult> => {
    if (withdrawRef.current) return withdrawRef.current; // #22 연타 1회
    const run = (async (): Promise<WithdrawResult> => {
      try {
        const res = await apiFetch("/api/v1/me", { method: "DELETE" });
        if (res.ok || (res.status === 403 && (await parseErrorCode(res)) === "ACCOUNT_WITHDRAWN")) {
          await signOut(); // W5
          return { ok: true };
        }
        return {
          ok: false,
          errorMessage: (await parseErrorMessage(res)) ?? "탈퇴하지 못했어요. 다시 시도해 주세요.",
        };
      } catch {
        return { ok: false, errorMessage: "서버에 연결하지 못했어요." };
      }
    })().finally(() => {
      withdrawRef.current = null;
    });
    withdrawRef.current = run;
    return run;
  }, [signOut]);

  const actions = useMemo<AccountActionsValue>(
    () => ({ signOut, withdrawAccount }),
    [signOut, withdrawAccount]
  );

  const signInErrorValue = useMemo<SignInErrorContextValue>(
    () => ({ error: signInError, clearError: clearSignInError }),
    [signInError, clearSignInError]
  );

  return (
    <AuthContext.Provider value={value}>
      <AccountActionsContext.Provider value={actions}>
        <SignInErrorContext.Provider value={signInErrorValue}>{children}</SignInErrorContext.Provider>
      </AccountActionsContext.Provider>
    </AuthContext.Provider>
  );
}

const NOOP_SIGN_IN_ERROR: SignInErrorContextValue = { error: null, clearError: () => {} };

export function useSignInError(): SignInErrorContextValue {
  return useContext(SignInErrorContext) ?? NOOP_SIGN_IN_ERROR;
}

export function useAccountActions(): AccountActionsValue {
  const ctx = useContext(AccountActionsContext);
  if (!ctx) {
    throw new Error("useAccountActions는 AuthProvider 안에서만 쓸 수 있어요.");
  }
  return ctx;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth는 AuthProvider 안에서만 쓸 수 있어요.");
  }
  return ctx;
}
