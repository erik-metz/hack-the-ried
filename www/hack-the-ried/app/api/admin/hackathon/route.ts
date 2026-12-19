import { isAuthenticated } from "@/lib/adminAuth";
import { adminBackend, type HackathonRegistrationItem } from "@/lib/adminQuest";
import { HACKATHON_DAY_LABELS, HACKATHON_TEAM_LABELS, csvDocument, normalizeEmail } from "@/lib/questInput";
import { NextRequest, NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };
const unauthorized = () => NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });

export async function GET(request: NextRequest) {
  if (!(await isAuthenticated())) return unauthorized();
  try {
    const items = await adminBackend<HackathonRegistrationItem[]>("/admin/hackathon/registrations");
    if (request.nextUrl.searchParams.get("format") !== "csv") {
      return NextResponse.json({ items, fetched_at: new Date().toISOString() }, { headers });
    }
    const csv = csvDocument(
      ["Name", "E-Mail", "Alter", "Schule/Organisation", "Essenswünsche/Allergien", "Teilnahme", "Team", "Teamname", "Einverständnis der Eltern", "Angemeldet am", "Geändert am"],
      items.map(item => [
        item.name,
        item.email,
        item.age,
        item.school ?? "",
        item.diet ?? "",
        HACKATHON_DAY_LABELS[item.days] ?? item.days,
        item.team_status ? HACKATHON_TEAM_LABELS[item.team_status] ?? item.team_status : "keine Angabe",
        item.team_name ?? "",
        item.age < 18 ? (item.parent_consent ? "ja" : "nein") : "nicht nötig",
        item.created_at ? new Date(item.created_at).toISOString() : "",
        item.updated_at ? new Date(item.updated_at).toISOString() : "",
      ]),
    );
    return new NextResponse(csv, {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": 'attachment; filename="hacktheried-hackathon-anmeldungen.csv"',
        "Cache-Control": "no-store",
      },
    });
  } catch {
    return NextResponse.json({ error: "Die Hackathon-Anmeldungen konnten nicht geladen werden." }, { status: 503, headers });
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
    await adminBackend("/admin/hackathon/registrations", { method: "DELETE", body: { email } });
    return NextResponse.json({ success: true }, { headers });
  } catch {
    return NextResponse.json({ error: "Die Anmeldung konnte nicht gelöscht werden." }, { status: 503, headers });
  }
}
