import { isAuthenticated } from "@/lib/adminAuth";
import { AdminBackendError, adminBackend, type QuestMailPreview } from "@/lib/adminQuest";
import { isMailKey, isMailSegment } from "@/lib/questInput";
import { NextRequest, NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };

export async function GET(request: NextRequest) {
  if (!(await isAuthenticated())) return NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
  const key = request.nextUrl.searchParams.get("key");
  const segment = request.nextUrl.searchParams.get("segment") || null;
  if (!isMailKey(key) || (segment !== null && !isMailSegment(segment))) {
    return NextResponse.json({ error: "Ungültige Kampagne oder ungültiges Segment." }, { status: 400, headers });
  }
  const query = new URLSearchParams({ key });
  if (segment) query.set("segment", segment);
  try {
    const data = await adminBackend<QuestMailPreview>(`/admin/quest/mail/preview?${query}`);
    return NextResponse.json({
      subject: typeof data?.subject === "string" ? data.subject : "",
      html: typeof data?.html === "string" ? data.html : "",
      text: typeof data?.text === "string" ? data.text : "",
    }, { headers });
  } catch (error) {
    if (error instanceof AdminBackendError && (error.status === 400 || error.status === 404 || error.status === 422)) {
      return NextResponse.json({ error: "Für diese Kampagne und dieses Segment gibt es keine Vorschau." }, { status: 404, headers });
    }
    return NextResponse.json({ error: "Die Vorschau konnte nicht geladen werden." }, { status: 503, headers });
  }
}
