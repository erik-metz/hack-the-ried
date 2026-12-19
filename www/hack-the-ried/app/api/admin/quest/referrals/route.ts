import { isAuthenticated } from "@/lib/adminAuth";
import { adminBackend, type QuestReferralItem } from "@/lib/adminQuest";
import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };

export async function GET() {
  if (!(await isAuthenticated())) return NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
  try {
    const items = await adminBackend<QuestReferralItem[]>("/admin/quest/referrals");
    const sorted = [...(Array.isArray(items) ? items : [])].sort((a, b) => (b.referred_count ?? 0) - (a.referred_count ?? 0));
    return NextResponse.json({ items: sorted, fetched_at: new Date().toISOString() }, { headers });
  } catch {
    return NextResponse.json({ error: "Die Einladungen konnten nicht geladen werden." }, { status: 503, headers });
  }
}
