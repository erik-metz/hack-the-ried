import { isAuthenticated } from "@/lib/adminAuth";
import { adminBackend, type QuestParticipant } from "@/lib/adminQuest";
import { csvDocument, normalizeEmail } from "@/lib/questInput";
import { QUEST_COUNT } from "@/lib/questSchedule";
import { NextRequest, NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };
const unauthorized = () => NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
const iso = (value: string | null | undefined) => (value ? new Date(value).toISOString() : "");

export async function GET(request: NextRequest) {
  if (!(await isAuthenticated())) return unauthorized();
  try {
    const items = await adminBackend<QuestParticipant[]>("/admin/quest/participants");
    if (request.nextUrl.searchParams.get("format") !== "csv") {
      return NextResponse.json({ items, fetched_at: new Date().toISOString() }, { headers });
    }
    const questColumns = Array.from({ length: QUEST_COUNT }, (_, index) => index + 1);
    const csv = csvDocument(
      ["E-Mail", "Angemeldet am", "Zuletzt aktiv", "Anzahl gelöst", "Zuletzt gelöst", "Versuche (gelöste Quests)", ...questColumns.map(number => `Quest ${number} gelöst am`)],
      items.map(item => {
        const solves = new Map(item.solves.map(solve => [solve.number, solve]));
        return [
          item.email,
          iso(item.created_at),
          iso(item.last_seen_at),
          item.solved_count,
          iso(item.last_solved_at),
          item.solves.reduce((sum, solve) => sum + (solve.attempts ?? 0), 0),
          ...questColumns.map(number => iso(solves.get(number)?.solved_at)),
        ];
      }),
    );
    return new NextResponse(csv, {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": 'attachment; filename="hacktheried-quest-teilnehmende.csv"',
        "Cache-Control": "no-store",
      },
    });
  } catch {
    return NextResponse.json({ error: "Die Teilnehmenden konnten nicht geladen werden." }, { status: 503, headers });
  }
}

export async function DELETE(request: NextRequest) {
  if (!(await isAuthenticated())) return unauthorized();
  let email: string | null = null;
  try {
    email = normalizeEmail((await request.json())?.email);
  } catch {
    // handled below
  }
  if (!email) return NextResponse.json({ error: "Ungültige E-Mail-Adresse." }, { status: 400, headers });
  try {
    await adminBackend("/admin/quest/participants", { method: "DELETE", body: { email } });
    return NextResponse.json({ success: true }, { headers });
  } catch {
    return NextResponse.json({ error: "Teilnehmende Person konnte nicht gelöscht werden." }, { status: 503, headers });
  }
}
