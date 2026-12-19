import { isAuthenticated } from "@/lib/adminAuth";
import { adminBackend } from "@/lib/adminQuest";
import { isQuestMailMode } from "@/lib/questInput";
import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };

export async function PUT(request: Request) {
  if (!(await isAuthenticated())) return NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
  let mode: unknown;
  try {
    mode = (await request.json())?.mode;
  } catch {
    // handled below
  }
  if (!isQuestMailMode(mode)) return NextResponse.json({ error: "Ungültiger Versandmodus." }, { status: 400, headers });
  try {
    await adminBackend("/admin/quest/mail/mode", { method: "PUT", body: { mode } });
    return NextResponse.json({ success: true, mode }, { headers });
  } catch {
    return NextResponse.json({ error: "Der Versandmodus konnte nicht geändert werden." }, { status: 503, headers });
  }
}
