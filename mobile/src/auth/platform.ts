import "react-native-url-polyfill/auto";
import * as WebBrowser from "expo-web-browser";
import { Platform } from "react-native";
import { beginLogin, completeLogin, cancelLogin } from "./session";

export type SignInFailureReason = "cancelled" | "failed" | "network";
export type SignInResult =
  | { ok: true; errorMessage?: undefined }
  | { ok: false; reason: SignInFailureReason; errorMessage?: string };

export const NATIVE_REDIRECT_URI = "localone://auth-callback";

// 네이티브 복귀 주소 처리(C4 Google 행, C-67). Android는 Chrome 탭이 `localone:///auth-callback?code=…`로
// 앱을 다시 열 때 Expo Router가 이 주소를 화면 경로로 열어 "Unmatched Route"를 띄운다.
// 세션 교환은 `openAuthSessionAsync`가 돌려준 주소로 `startGoogleSignIn`이 하므로, 이 주소로는 화면을 바꾸지 않는다.
// `mobile/app/+native-intent.tsx`의 `redirectSystemPath`가 이 함수를 부른다(웹에서는 그 파일이 실행되지 않음).
const AUTH_CALLBACK_PATH = /^(?:[a-z][a-z0-9+.-]*:\/\/\/?|\/)?auth-callback(?:[/?#]|$)/i;

export function isAuthCallbackPath(path: string): boolean {
  return AUTH_CALLBACK_PATH.test(path.trim());
}

/** 켜진 앱: `null`(이동 없음) / 꺼진 앱이 이 주소로 열림: `/`(홈) / 그 밖의 주소: 그대로 */
export function authCallbackSystemPath(event: { path: string; initial: boolean }): string | null {
  if (!isAuthCallbackPath(event.path)) return event.path;
  return event.initial ? "/" : null;
}

export async function startGoogleSignIn(): Promise<SignInResult> {
  try {
    const web = Platform.OS === "web";
    const redirect = web ? location.origin + "/login" : NATIVE_REDIRECT_URI;
    const url = await beginLogin(redirect);
    if (web) {
      location.assign(url);
      return { ok: true };
    }
    // Android Expo는 startsWith로 복귀 이벤트를 받는다. 등록 URI는 유지하고 수신 후 정확한 경로를 검사한다.
    const android = Platform.OS === "android";
    const result = await WebBrowser.openAuthSessionAsync(url, android ? "localone://" : redirect);
    if (result.type !== "success") {
      await cancelLogin();
      return { ok: false, reason: "cancelled" };
    }
    const callback = android
      ? result.url.replace(/^localone:\/\/\/auth-callback\?/, NATIVE_REDIRECT_URI + "?")
      : result.url;
    return await completeLogin(callback, redirect);
  } catch {
    return { ok: false, reason: "network" };
  }
}

let returning: Promise<SignInResult> | undefined;

export function webReturn(): Promise<SignInResult> | undefined {
  if (Platform.OS !== "web" || location.pathname !== "/login") return;
  const url = new URL(location.href);
  if (
    !["code", "state", "error", "error_description", "error_code", "error_uri"].some((key) =>
      url.searchParams.has(key),
    ) &&
    !url.hash
  )
    return returning;
  history.replaceState(history.state, "", "/login");
  returning = completeLogin(url.href, location.origin + "/login").finally(() => {
    returning = undefined;
  });
  return returning;
}
