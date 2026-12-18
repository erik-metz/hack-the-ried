import { isAuthenticated } from "@/lib/adminAuth";
import { adminBackend, type WrongAnswer } from "@/lib/adminQuest";
import { parseQuestNumber } from "@/lib/questSchedule";
import { NextRequest, NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };

export async function GET(request: NextRequest) {
  if (!(await isAuthenticated())) return NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
  const number = parseQuestNumber(request.nextUrl.searchParams.get("number"));
  if (!number) return NextResponse.json({ error: "Ungültige Quest-Nummer." }, { status: 400, headers });
  try {
    const items = await adminBackend<WrongAnswer[]>(`/admin/quest/wrong-answers?number=${number}`);
    return NextResponse.json({ number, items }, { headers });
  } catch {
    return NextResponse.json({ error: "Die falschen Antworten konnten nicht geladen werden." }, { status: 503, headers });
  }
}
