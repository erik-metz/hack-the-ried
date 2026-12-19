import { QUEST_COOKIE, UNAVAILABLE, clearQuestCookie, json, questFetch, questToken, readJson, referralFields } from "@/lib/questBackend";
import type { NextRequest } from "next/server";

export const dynamic = "force-dynamic";

const NOT_LOGGED_IN = "Du bist nicht angemeldet.";

export async function GET(request: NextRequest) {
  const token = questToken(request);
  if (!token) {
    const response = json({ error: NOT_LOGGED_IN }, 401);
    return request.cookies.has(QUEST_COOKIE) ? clearQuestCookie(response) : response;
  }
  try {
    const response = await questFetch("/quest/me", { token });
    if (response.status === 401) return clearQuestCookie(json({ error: NOT_LOGGED_IN }, 401));
    if (!response.ok) return json({ error: UNAVAILABLE }, 503);
    const body = await readJson(response);
    return json({
      email: typeof body.email === "string" ? body.email : "",
      solved: Array.isArray(body.solved) ? body.solved : [],
      preview: body.preview === true,
      ...referralFields(body),
    });
  } catch {
    return json({ error: UNAVAILABLE }, 503);
  }
}
