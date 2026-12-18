import { env } from "@/env";
import { isSessionToken } from "@/lib/questInput";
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

export function retryAfterSeconds(response: Response, body: Record<string, unknown>): number {
  const value = Number(pickField(body, "retry_after") ?? response.headers.get("Retry-After"));
  return Number.isFinite(value) && value > 0 ? Math.ceil(value) : 60;
}
