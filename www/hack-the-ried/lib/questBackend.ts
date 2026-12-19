import { env } from "@/env";
import { isSessionToken, normalizeReferralCode } from "@/lib/questInput";
import { NextRequest, NextResponse } from "next/server";

export const QUEST_COOKIE = "htr_quest";
const QUEST_COOKIE_MAX_AGE = 180 * 24 * 60 * 60;

export const QUEST_COOKIE_CONFIG = {
  name: QUEST_COOKIE,
  maxAge: QUEST_COOKIE_MAX_AGE,
  httpOnly: true,
  // Local `next dev` runs on plain http; production is always https.
  secure: process.env.NODE_ENV === "production",
  sameSite: "lax" as const,
  path: "/",
};

export const NO_STORE = { "Cache-Control": "private, no-store" };
export const UNAVAILABLE = "Die Quest ist gerade nicht erreichbar. Bitte versuche es später erneut.";

/** Remembers the `?von=` invitation code in the browser (see app/components/ReferralCapture). */
export const REFERRAL_COOKIE = "htr_ref";

/** Invitation fields of POST /quest/login and GET /quest/me, normalised for the browser. */
export function referralFields(body: Record<string, unknown>) {
  const count = Number(body.referred_count);
  return {
    referral_code: normalizeReferralCode(body.referral_code),
    referred_count: Number.isInteger(count) && count > 0 ? count : 0,
  };
}

export function questToken(request: NextRequest): string | null {
  const value = request.cookies.get(QUEST_COOKIE)?.value;
  return isSessionToken(value) ? value : null;
}

export function json(body: unknown, status = 200, extraHeaders: Record<string, string> = {}) {
  return NextResponse.json(body, { status, headers: { ...NO_STORE, ...extraHeaders } });
}

export function clearQuestCookie(response: NextResponse): NextResponse {
  response.cookies.set({ ...QUEST_COOKIE_CONFIG, value: "", maxAge: 0 });
  return response;
}

export async function questFetch(path: string, init: { method?: string; token?: string | null; body?: unknown } = {}) {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (init.body !== undefined) headers["Content-Type"] = "application/json";
  if (init.token) headers["X-Quest-Session"] = init.token;
  return fetch(new URL(`/api/v1${path}`, env.BACKEND_API_URL), {
    method: init.method ?? "GET",
    headers,
    body: init.body === undefined ? undefined : JSON.stringify(init.body),
    cache: "no-store",
    signal: AbortSignal.timeout(6000),
  });
}

export async function readJson(response: Response): Promise<Record<string, unknown>> {
  try {
    const value = await response.json();
    return value && typeof value === "object" && !Array.isArray(value) ? value : {};
  } catch {
    return {};
  }
}

/** FastAPI may put extra fields at the top level or inside `detail`. */
export function pickField(body: Record<string, unknown>, field: string): unknown {
  if (field in body) return body[field];
  const detail = body.detail;
  return detail && typeof detail === "object" && !Array.isArray(detail) ? (detail as Record<string, unknown>)[field] : undefined;
}

/** Friendly text for a backend 429 on login or registration (too many attempts per e-mail or hour). */
export function tooManyAttemptsMessage(retryAfter: number): string {
  const wait = retryAfter < 90
    ? `${retryAfter} ${retryAfter === 1 ? "Sekunde" : "Sekunden"}`
    : `etwa ${Math.ceil(retryAfter / 60)} Minuten`;
  return `Gerade gibt es sehr viele Anmeldungen. Bitte warte ${wait} und versuche es dann noch einmal.`;
}

/** 429 reply with the wait time as body field and Retry-After header. */
export function tooManyAttempts(response: Response, body: Record<string, unknown>) {
  const retryAfter = retryAfterSeconds(response, body);
  return json({ error: tooManyAttemptsMessage(retryAfter), retry_after: retryAfter }, 429, { "Retry-After": String(retryAfter) });
}

export function retryAfterSeconds(response: Response, body: Record<string, unknown>): number {
  const value = Number(pickField(body, "retry_after") ?? response.headers.get("Retry-After"));
  return Number.isFinite(value) && value > 0 ? Math.ceil(value) : 60;
}
