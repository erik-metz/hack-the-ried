import { UNAVAILABLE, clearQuestCookie, json, pickField, questFetch, questToken, readJson, retryAfterSeconds } from "@/lib/questBackend";
import { validateQuestAnswer } from "@/lib/questInput";
import { parseQuestNumber, questUnlockAt } from "@/lib/questSchedule";
import type { NextRequest } from "next/server";

export const dynamic = "force-dynamic";

const LOGIN_REQUIRED = "Bitte melde dich an, um eine Antwort abzugeben.";

export async function POST(request: NextRequest, { params }: { params: Promise<{ nr: string }> }) {
  const number = parseQuestNumber((await params).nr);
  if (!number) return json({ error: "Diese Quest gibt es nicht." }, 404);
  const token = questToken(request);
  if (!token) return json({ error: LOGIN_REQUIRED }, 401);
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return json({ error: "Ungültige Anfrage." }, 400);
  }
  const validated = validateQuestAnswer(body);
  if (!validated.ok) return json({ error: validated.error }, 400);
  try {
    const response = await questFetch(`/quest/${number}/answer`, { method: "POST", token, body: validated.data });
    const result = await readJson(response);
    if (response.status === 401) return clearQuestCookie(json({ error: LOGIN_REQUIRED }, 401));
    if (response.status === 429) {
      const retryAfter = retryAfterSeconds(response, result);
      return json({ error: "Kurze Pause, bitte.", retry_after: retryAfter }, 429, { "Retry-After": String(retryAfter) });
    }
    if (response.status === 403) {
      const unlockAt = pickField(result, "unlock_at");
      return json({ error: "Diese Quest ist noch gesperrt.", unlock_at: typeof unlockAt === "string" ? unlockAt : questUnlockAt(number).toISOString() }, 403);
    }
    if (response.status === 404) return json({ error: "Diese Quest ist noch nicht verfügbar." }, 404);
    if (response.status === 400 || response.status === 422) return json({ error: "Diese Antwort konnte nicht geprüft werden." }, 400);
    if (!response.ok) return json({ error: UNAVAILABLE }, 503);
    const retryAfter = Number(result.retry_after);
    return json({
      correct: result.correct === true,
      already_solved: result.already_solved === true,
      success_md: typeof result.success_md === "string" ? result.success_md : null,
      retry_after: Number.isFinite(retryAfter) && retryAfter > 0 ? Math.ceil(retryAfter) : null,
    });
  } catch {
    return json({ error: UNAVAILABLE }, 503);
  }
}
