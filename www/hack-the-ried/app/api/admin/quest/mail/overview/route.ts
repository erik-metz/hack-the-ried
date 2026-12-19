import { isAuthenticated } from "@/lib/adminAuth";
import { adminBackend, type QuestMailOverview } from "@/lib/adminQuest";
import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };

export async function GET() {
  if (!(await isAuthenticated())) return NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
  try {
    const data = await adminBackend<QuestMailOverview>("/admin/quest/mail/overview");
    return NextResponse.json({ ...data, fetched_at: new Date().toISOString() }, { headers });
  } catch {
    return NextResponse.json({ error: "Die E-Mail-Übersicht konnte nicht geladen werden." }, { status: 503, headers });
  }
}
