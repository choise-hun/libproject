import { describe, expect, jest, test } from "@jest/globals";
import * as WebBrowser from "expo-web-browser";
import { authCallbackSystemPath, startGoogleSignIn, NATIVE_REDIRECT_URI } from "../platform";
import { beginLogin, cancelLogin, completeLogin } from "../session";

jest.mock("expo-web-browser", () => ({
  openAuthSessionAsync: jest.fn(),
  WebBrowserResultType: { CANCEL: "cancel" },
}));
jest.mock("../session", () => ({
  beginLogin: jest.fn(),
  completeLogin: jest.fn(),
  cancelLogin: jest.fn(),
}));

test("native browser round trip and cancellation", async () => {
  jest.mocked(beginLogin).mockResolvedValue("https://example.org/authorize");
  const url = NATIVE_REDIRECT_URI + "?code=test&state=one";
  const open = jest.mocked(WebBrowser.openAuthSessionAsync);
  open
    .mockResolvedValueOnce({ type: "success", url })
    .mockResolvedValueOnce({ type: WebBrowser.WebBrowserResultType.CANCEL });
  jest.mocked(completeLogin).mockResolvedValue({ ok: true });
  expect(await startGoogleSignIn()).toEqual({ ok: true });
  expect(open).toHaveBeenCalledWith("https://example.org/authorize", NATIVE_REDIRECT_URI);
  expect(completeLogin).toHaveBeenCalledWith(url, NATIVE_REDIRECT_URI);
  expect(await startGoogleSignIn()).toEqual({ ok: false, reason: "cancelled" });
  expect(cancelLogin).toHaveBeenCalledTimes(1);
  expect(completeLogin).toHaveBeenCalledTimes(1);
});

// C4 Google 행 네이티브 복귀 주소 처리(AUTH-1-P8, C-67): Android "Unmatched Route" 방지
describe("native auth-callback system path (AUTH-1-P8)", () => {
  test.each([
    "localone:///auth-callback?code=abc",
    "localone://auth-callback?code=abc",
    "localone://auth-callback",
    "localone:///auth-callback#code=abc",
    "/auth-callback?code=abc",
  ])("running app keeps the current screen for %s", (path) => {
    expect(authCallbackSystemPath({ path, initial: false })).toBeNull();
  });

  test("cold start from the callback opens home", () => {
    expect(
      authCallbackSystemPath({ path: "localone:///auth-callback?code=abc", initial: true }),
    ).toBe("/");
  });

  test.each([
    "localone:///books/9788936434120",
    "/libraries/30",
    "localone:///auth-callbackx",
    "/login",
  ])("other paths pass through unchanged: %s", (path) => {
    expect(authCallbackSystemPath({ path, initial: false })).toBe(path);
    expect(authCallbackSystemPath({ path, initial: true })).toBe(path);
  });

  test("+native-intent delegates to the platform helper", () => {
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    const intent =
      require("../../../app/+native-intent") as typeof import("../../../app/+native-intent");
    expect(
      intent.redirectSystemPath({ path: "localone:///auth-callback?code=x", initial: false }),
    ).toBeNull();
    expect(intent.redirectSystemPath({ path: "/libraries/30", initial: false })).toBe(
      "/libraries/30",
    );
  });
});
