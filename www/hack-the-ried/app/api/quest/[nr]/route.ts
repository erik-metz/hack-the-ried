import { UNAVAILABLE, clearQuestCookie, json, pickField, questFetch, questToken, readJson } from "@/lib/questBackend";
import { parseQuestNumber, questUnlockAt } from "@/lib/questSchedule";
import type { NextRequest } from "next/server";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest, { params }: { params: Promise<{ nr: string }> }) {
  const number = parseQuestNumber((await params).nr);
  if (!number) return json({ error: "Diese Quest gibt es nicht." }, 404);
  const token = questToken(request);
  try {
    let response = await questFetch(`/quest/${number}`, { token });
    let expired = false;
    if (response.status === 401 && token) {
      expired = true;
      response = await questFetch(`/quest/${number}`);
    }
    const body = await readJson(response);
    let reply;
    if (response.status === 403) {
      const unlockAt = pickField(body, "unlock_at");
      reply = json({
        error: "Diese Quest ist noch gesperrt.",
        unlock_at: typeof unlockAt === "string" ? unlockAt : questUnlockAt(number).toISOString(),
      }, 403);
    } else if (response.status === 404) {
      reply = json({ error: "Diese Quest ist noch nicht verfügbar." }, 404);
    } else if (!response.ok) {
      reply = json({ error: UNAVAILABLE }, 503);
    } else {
      reply = json({
        number,
        title: typeof body.title === "string" ? body.title : `Quest ${number}`,
        unlock_at: typeof body.unlock_at === "string" ? body.unlock_at : questUnlockAt(number).toISOString(),
        body_md: typeof body.body_md === "string" ? body.body_md : "",
        hint_md: typeof body.hint_md === "string" ? body.hint_md : null,
        answer_label: typeof body.answer_label === "string" ? body.answer_label : null,
        solved: body.solved === true,
        success_md: typeof body.success_md === "string" ? body.success_md : null,
      });
    }
    return expired ? clearQuestCookie(reply) : reply;
  } catch {
    return json({ error: UNAVAILABLE }, 503);
  }
}
