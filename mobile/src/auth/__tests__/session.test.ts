import { afterAll, beforeEach, expect, jest, test } from "@jest/globals";
import AsyncStorage from "@react-native-async-storage/async-storage";
const { createHash, randomUUID } = require("node:crypto");

jest.mock("expo-crypto", () => ({
  randomUUID: () => require("node:crypto").randomUUID(),
  CryptoDigestAlgorithm: { SHA256: "sha256" },
  CryptoEncoding: { BASE64: "base64" },
  digestStringAsync: async (alg: string, data: string, opts: { encoding: string }) =>
    require("node:crypto").createHash(alg).update(data).digest(opts.encoding),
}));

process.env.EXPO_PUBLIC_SUPABASE_URL = "https://test.invalid";
process.env.EXPO_PUBLIC_SUPABASE_CLIENT_ID = "public";
process.env.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY = "test";
const { accessToken, beginLogin, completeLogin, logout, removeLegacySession, watchSession } =
  require("../session") as typeof import("../session");
const redirect = "localone://auth-callback";
const original = globalThis.fetch;
const send = jest.fn<typeof fetch>();
const reply = (data: object, status = 200) => new Response(JSON.stringify(data), { status });
const tokens = (name: string, expires_in = 3600) =>
  reply({ access_token: name, refresh_token: name + "-refresh", expires_in });
const params = (index: number) => new URLSearchParams(String(send.mock.calls[index]?.[1]?.body));
const callback = (q: URLSearchParams) => redirect + "?code=test&state=" + q.get("state");
const request = async () => new URL(await beginLogin(redirect)).searchParams;
async function login(name = "old", seconds = 60) {
  send.mockResolvedValueOnce(tokens(name, seconds));
  expect(await completeLogin(callback(await request()), redirect)).toEqual({ ok: true });
}

beforeEach(async () => {
  await AsyncStorage.clear();
  send.mockReset();
  globalThis.fetch = send as unknown as typeof fetch;
});
afterAll(() => {
  globalThis.fetch = original;
});

test("T10 S256, unique state, exact callback, single consumption", async () => {
  const first = await request();
  const q = await request();
  expect(first.get("state")).not.toBe(q.get("state"));
  expect(q.get("code_challenge_method")).toBe("S256");
  expect(q.get("redirect_uri")).toBe(redirect);
  expect(q.get("client_id")).toBe("public");
  expect((await completeLogin(callback(first), redirect)).ok).toBe(false);
  expect((await completeLogin(callback(q).replace("callback", "callback.evil"), redirect)).ok).toBe(
    false,
  );
  expect(send).not.toHaveBeenCalled();
  send.mockResolvedValueOnce(tokens("access"));
  const results = await Promise.all([1, 2].map(() => completeLogin(callback(q), redirect)));
  expect(results.filter((r) => r.ok)).toHaveLength(1);
  expect(send).toHaveBeenCalledTimes(1);
  expect(send.mock.calls[0]?.[0]).toBe("https://test.invalid/auth/v1/oauth/token");
  const verifier = params(0).get("code_verifier")!;
  expect(verifier).toMatch(/^[a-zA-Z0-9._~-]{43,128}$/);
  expect(createHash("sha256").update(verifier).digest("base64url")).toBe(q.get("code_challenge"));
  expect(params(0).has("client_secret")).toBe(false);
});

test.each(["access_denied", "server_error"])("T10 %s hides original error", async (error) => {
  const q = await request();
  const url = callback(q).replace("code=test", "error=" + error + "&error_description=private");
  expect(await completeLogin(url, redirect)).toEqual({
    ok: false,
    reason: error === "access_denied" ? "cancelled" : "failed",
  });
  expect((await completeLogin(callback(q), redirect)).ok).toBe(false);
  expect(send).not.toHaveBeenCalled();
});

test("T11 ten callers share one refresh, no registration event", async () => {
  await login();
  const listener = jest.fn();
  const off = watchSession(listener);
  send.mockResolvedValueOnce(tokens("new"));
  expect(await Promise.all(Array.from({ length: 10 }, () => accessToken()))).toEqual(
    Array(10).fill("new"),
  );
  expect(await accessToken()).toBe("new");
  expect(send).toHaveBeenCalledTimes(2);
  expect(params(1).get("refresh_token")).toBe("old-refresh");
  expect(params(1).get("client_id")).toBe("public");
  expect(listener).not.toHaveBeenCalled();
  off();
});

test.each([0, 429, 500, 400])("T11 retry after %i retains session", async (status) => {
  await login();
  if (!status) send.mockRejectedValueOnce(new Error("secret"));
  else
    send.mockResolvedValueOnce(
      reply({ error: status === 400 ? "invalid_client" : "invalid_grant" }, status),
    );
  await expect(accessToken()).rejects.toThrow("로그인하지 못했어요. 다시 시도해 주세요.");
  send.mockResolvedValueOnce(tokens("retry"));
  expect(await accessToken()).toBe("retry");
  expect(params(2).get("refresh_token")).toBe("old-refresh");
});

test("T11 invalid_grant clears session", async () => {
  await login();
  const listener = jest.fn();
  const off = watchSession(listener);
  send.mockResolvedValueOnce(reply({ error: "invalid_grant" }, 400));
  expect(await accessToken()).toBeNull();
  expect(listener).toHaveBeenCalledWith(null);
  expect(await accessToken()).toBeNull();
  expect(send).toHaveBeenCalledTimes(2);
  off();
});

test.each(["logout", "switch"])("T11 late refresh after %s", async (event) => {
  await login();
  let finish!: (r: Response) => void;
  let started!: () => void;
  const ready = new Promise<void>((r) => {
    started = r;
  });
  send.mockImplementationOnce(
    () =>
      new Promise<Response>((r) => {
        finish = r;
        started();
      }),
  );
  const pending = accessToken();
  await ready;
  if (event === "logout")
    await logout(async (access) => {
      expect(access).toBe("old");
      expect(await accessToken()).toBeNull();
    });
  else await login("other", 3600);
  finish(tokens("late"));
  await expect(pending).rejects.toThrow();
  expect(await accessToken()).toBe(event === "logout" ? null : "other");
});

test("S7 expired logout renews once without persisting, even when R1 fails", async () => {
  const now = jest.spyOn(Date, "now");
  try {
    await login("old", 1);
    now.mockReturnValue(Date.now() + 2000);
    send.mockResolvedValueOnce(tokens("renewed"));
    await expect(
      logout(async (access) => {
        expect(access).toBe("renewed");
        expect(await accessToken()).toBeNull();
        throw Error("offline");
      }),
    ).rejects.toThrow("offline");
    expect(send).toHaveBeenCalledTimes(2);
    expect(await accessToken()).toBeNull();
  } finally {
    now.mockRestore();
  }
});

test("S9 remove old SDK keys without reading their contents", async () => {
  await AsyncStorage.setItem("sb-test-auth-token", randomUUID());
  await AsyncStorage.setItem("sb-other-auth-token", "keep");
  jest.mocked(AsyncStorage.getItem).mockClear();
  await removeLegacySession();
  expect(AsyncStorage.getItem).not.toHaveBeenCalled();
  expect(await AsyncStorage.getAllKeys()).toEqual(["sb-other-auth-token"]);
});

test("S5 S7 expired logout shares the active renewal without restoring the session", async () => {
  const now = jest.spyOn(Date, "now");
  try {
    await login("old", 1);
    now.mockReturnValue(Date.now() + 2000);
    let finish!: (response: Response) => void;
    let started!: () => void;
    const ready = new Promise<void>((resolve) => {
      started = resolve;
    });
    send.mockImplementationOnce(
      () =>
        new Promise<Response>((resolve) => {
          finish = resolve;
          started();
        }),
    );
    const pending = accessToken();
    await ready;
    const revoke = jest.fn<(access: string) => Promise<void>>().mockResolvedValue(undefined);
    send.mockResolvedValueOnce(tokens("duplicate"));
    const out = logout(revoke);
    await new Promise<void>((resolve) => setImmediate(resolve));
    expect(await accessToken()).toBeNull();
    finish(tokens("shared"));
    await expect(pending).rejects.toThrow();
    await out;
    expect(send).toHaveBeenCalledTimes(2);
    expect(revoke).toHaveBeenCalledWith("shared");
    expect(await accessToken()).toBeNull();
  } finally {
    now.mockRestore();
  }
});

test("T10 Android accepts both exact callbacks through Expo and exchanges only once", async () => {
  const { Platform } = require("react-native") as typeof import("react-native");
  const browser = require("expo-web-browser") as typeof import("expo-web-browser");
  const { startGoogleSignIn } = require("../platform") as typeof import("../platform");
  const os = jest.replaceProperty(Platform, "OS", "android");
  const open = jest.spyOn(browser, "openAuthSessionAsync");
  let returned = "";
  try {
    for (const path of [
      "localone:///auth-callbackx",
      "localone:////auth-callback",
      "localone:///auth-callback/extra",
      "localone://other",
      "localone:///auth-callback?state=wrong&code=test",
      "localone:///auth-callback#fragment",
      "localone:///auth-callback",
      redirect,
    ]) {
      const valid = path === redirect || path === "localone:///auth-callback";
      const count = send.mock.calls.length;
      open.mockImplementationOnce(async (url, prefix) => {
        const q = new URL(url).searchParams;
        returned = path.includes("?") ? path : callback(q).replace(redirect, path);
        if (!prefix || !returned.startsWith(prefix)) throw new Error("Expo ignored redirect");
        return { type: "success" as const, url: returned };
      });
      if (valid) send.mockResolvedValueOnce(tokens("android"));
      expect((await startGoogleSignIn()).ok).toBe(valid);
      expect(send).toHaveBeenCalledTimes(count + Number(valid));
      if (valid) {
        expect(params(count).get("redirect_uri")).toBe(redirect);
        expect((await completeLogin(returned.replace(path, redirect), redirect)).ok).toBe(false);
        expect(send).toHaveBeenCalledTimes(count + 1);
      }
    }
  } finally {
    open.mockRestore();
    os.restore();
  }
});
