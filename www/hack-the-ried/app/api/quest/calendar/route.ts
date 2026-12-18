import { UNAVAILABLE, clearQuestCookie, json, questFetch, questToken, readJson } from "@/lib/questBackend";
import type { NextRequest } from "next/server";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const token = questToken(request);
  try {
    let response = await questFetch("/quest/calendar", { token });
    let expired = false;
    if (response.status === 401 && token) {
      // An expired session must not hide the public calendar.
      expired = true;
      response = await questFetch("/quest/calendar");
    }
    if (!response.ok) return json({ error: UNAVAILABLE }, 503);
    const body = await readJson(response);
    const reply = json({
      server_time: body.server_time ?? null,
      quests: Array.isArray(body.quests) ? body.quests : [],
    });
    return expired ? clearQuestCookie(reply) : reply;
  } catch {
    return json({ error: UNAVAILABLE }, 503);
  }
}
