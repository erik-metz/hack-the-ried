import { clearQuestCookie, json, questFetch, questToken } from "@/lib/questBackend";
import type { NextRequest } from "next/server";

export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  const token = questToken(request);
  if (token) {
    try {
      await questFetch("/quest/logout", { method: "POST", token });
    } catch {
      // The cookie is removed regardless; an orphaned backend session cannot be used without it.
    }
  }
  return clearQuestCookie(json({ success: true }));
}
