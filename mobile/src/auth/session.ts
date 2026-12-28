import "react-native-url-polyfill/auto";
import AsyncStorage from "@react-native-async-storage/async-storage";
import * as Crypto from "expo-crypto";
import { Platform } from "react-native";
import type { SignInResult } from "./platform";

const issuer = process.env.EXPO_PUBLIC_SUPABASE_URL?.replace(/\/+$/, "");
const client = process.env.EXPO_PUBLIC_SUPABASE_CLIENT_ID;
const key = process.env.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
const storageKey = `localone.oauth.v1:${issuer}:${client}`;
const pendingKey = storageKey + ".pending";
// 복제된 탭은 sessionStorage도 복사한다. 공유 저장소에서 요청을 한 번만 소비한다.
const requestKey = storageKey + ".request";
const web = Platform.OS === "web";
type Session = { id: string; access: string; refresh: string; expires: number };
type Pending = { state: string; verifier: string; redirect: string; previous?: string };
const failure = () => new Error("로그인하지 못했어요. 다시 시도해 주세요.");

function config() {
  if (!issuer || !client || !key) throw failure();
  return { base: issuer + "/auth/v1/oauth", client, key };
}

// 저장소 변경 잠금과 갱신 네트워크 잠금을 분리해 로그아웃이 응답을 기다리지 않게 한다.
let writes = Promise.resolve();
function mutate<T>(fn: () => Promise<T>): Promise<T> {
  if (web) return navigator.locks.request(storageKey, fn);
  const result = writes.then(fn);
  writes = result.then(
    () => undefined,
    () => undefined,
  );
  return result;
}

async function read(): Promise<Session | null> {
  const raw = await AsyncStorage.getItem(storageKey);
  if (!raw) return null;
  const value = JSON.parse(raw);
  if (!value?.id || !value.access || !value.refresh || !Number.isFinite(value.expires))
    throw failure();
  return value;
}

export async function removeLegacySession() {
  const keys = await AsyncStorage.getAllKeys();
  const projects = new Set([
    "blsdnibkgukoksmwnuxu",
    "unconfigured",
    issuer && new URL(issuer).hostname.split(".")[0],
  ]);
  const legacy = keys.filter((k) => {
    const match = /^sb-([\w-]+)-auth-token(?:-code-verifier|-user)?$/.exec(k);
    return match && projects.has(match[1]);
  });
  if (legacy.length) await AsyncStorage.multiRemove(legacy);
}

const random = () => Crypto.randomUUID().replace(/-/g, "") + Crypto.randomUUID().replace(/-/g, "");

export async function beginLogin(redirect: string) {
  const { base, client } = config();
  const verifier = random();
  const state = random();
  const digest = await Crypto.digestStringAsync(Crypto.CryptoDigestAlgorithm.SHA256, verifier, {
    encoding: Crypto.CryptoEncoding.BASE64,
  });
  const query = new URLSearchParams({
    response_type: "code",
    scope: "email",
    client_id: client,
    redirect_uri: redirect,
    state,
    code_challenge_method: "S256",
    code_challenge: digest.replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""),
  });
  await mutate(async () => {
    const value = JSON.stringify({ state, verifier, redirect, previous: (await read())?.id });
    if (web) {
      sessionStorage.setItem(pendingKey, value);
      localStorage.setItem(requestKey, state);
    } else await AsyncStorage.setItem(pendingKey, value);
  });
  return base + "/authorize?" + query;
}

export async function cancelLogin() {
  if (web) {
    sessionStorage.removeItem(pendingKey);
    localStorage.removeItem(requestKey);
  } else await AsyncStorage.removeItem(pendingKey);
}

async function token(fields: Record<string, string>, id: string): Promise<Session | null> {
  const { base, client, key } = config();
  const response = await fetch(base + "/token", {
    method: "POST",
    redirect: "error",
    headers: { apikey: key, "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ ...fields, client_id: client }).toString(),
  }).catch(() => {
    throw failure();
  });
  const data = await response.json().catch(() => null);
  if (response.status === 400 && data?.error === "invalid_grant") return null;
  if (
    !response.ok ||
    typeof data?.access_token !== "string" ||
    !data.access_token ||
    typeof data.refresh_token !== "string" ||
    !data.refresh_token ||
    !Number.isFinite(data.expires_in) ||
    data.expires_in <= 0
  )
    throw failure();
  return {
    id,
    access: data.access_token,
    refresh: data.refresh_token,
    expires: Date.now() + data.expires_in * 1000,
  };
}

let generation = 0;
export async function completeLogin(url: string, redirect: string): Promise<SignInResult> {
  const failed = { ok: false, reason: "failed" } as const;
  const start = generation;
  if (!url.startsWith(redirect + "?") || url.includes("#")) return failed;
  const params = new URL(url).searchParams;
  const pending = await mutate(async () => {
    const raw = web ? sessionStorage.getItem(pendingKey) : await AsyncStorage.getItem(pendingKey);
    if (!raw) return;
    const value: Pending = JSON.parse(raw);
    if (
      (web && localStorage.getItem(requestKey) !== value.state) ||
      value.redirect !== redirect ||
      params.getAll("state").length !== 1 ||
      value.state !== params.get("state")
    )
      return;
    await cancelLogin();
    return value;
  });
  if (!pending) return failed;
  if (params.has("error"))
    return params.get("error") === "access_denied" ? { ok: false, reason: "cancelled" } : failed;
  const code = params.get("code");
  if (!code || params.getAll("code").length !== 1 || generation !== start) return failed;
  const next = await token(
    {
      grant_type: "authorization_code",
      code,
      redirect_uri: redirect,
      code_verifier: pending.verifier,
    },
    Crypto.randomUUID(),
  );
  if (!next) return failed;
  return mutate(async (): Promise<SignInResult> => {
    if ((await read())?.id !== pending.previous || generation !== start) return failed;
    generation++;
    await AsyncStorage.setItem(storageKey, JSON.stringify(next));
    return { ok: true };
  });
}

const listeners = new Set<(id: string | null) => void>();
export function watchSession(listener: (id: string | null) => void) {
  listeners.add(listener);
  function changed(event: StorageEvent) {
    if (event.key !== storageKey && event.key !== null) return;
    const id = event.newValue ? JSON.parse(event.newValue).id : null;
    if (id && event.oldValue && JSON.parse(event.oldValue).id === id) return;
    generation++;
    listener(id);
  }
  if (web) window.addEventListener("storage", changed);
  return () => {
    listeners.delete(listener);
    if (web) window.removeEventListener("storage", changed);
  };
}

function renew(session: Session) {
  return token({ grant_type: "refresh_token", refresh_token: session.refresh }, session.id);
}

type Flight = {
  id: string;
  result: Promise<string | null>;
  renewal?: Promise<Session | null>;
};
let flight: Flight | undefined;
function withRefreshLock<T>(run: () => Promise<T>) {
  return web ? navigator.locks.request(storageKey + ".refresh", run) : run();
}

export async function accessToken(expired?: string): Promise<string | null> {
  const start = generation;
  const current = await read();
  if (!current) return null;
  if (start !== generation) throw failure();
  if (current.expires > Date.now() + 60000 && current.access !== expired) return current.access;
  if (flight?.id === current.id) return flight.result;
  const refresh = async () => {
    const saved = await read();
    if (start !== generation || saved?.id !== current.id) throw failure();
    if (saved.refresh !== current.refresh || saved.access !== current.access) return saved.access;
    // 로그아웃은 저장 허가와 별개로 이미 전송한 갱신 응답만 R1에 쓸 수 있다.
    const renewal = renew(saved);
    if (flight?.id === saved.id) flight.renewal = renewal;
    const next = await renewal;
    return mutate(async () => {
      const latest = await read();
      if (start !== generation || latest?.id !== saved.id || latest.refresh !== saved.refresh)
        throw failure();
      if (next) {
        await AsyncStorage.setItem(storageKey, JSON.stringify(next));
        return next.access;
      }
      generation++;
      await AsyncStorage.removeItem(storageKey);
      for (const listener of listeners) listener(null);
      return null;
    });
  };
  const result = withRefreshLock(refresh);
  flight = { id: current.id, result };
  try {
    return await result;
  } finally {
    if (flight?.result === result) flight = undefined;
  }
}

export async function logout(revoke: (access: string) => Promise<void>) {
  const active = flight;
  generation++;
  const session = await mutate(async () => {
    try {
      return await read();
    } finally {
      await AsyncStorage.removeItem(storageKey);
      await cancelLogin();
    }
  });
  if (!session) return;
  const pending = active?.id === session.id ? active.renewal : undefined;
  const usable =
    session.expires <= Date.now()
      ? await (pending ?? withRefreshLock(() => renew(session)))
      : session;
  if (!usable) throw failure();
  await revoke(usable.access);
}
