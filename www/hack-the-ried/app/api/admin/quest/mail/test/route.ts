import { isAuthenticated } from "@/lib/adminAuth";
import { AdminBackendError, adminBackend } from "@/lib/adminQuest";
import { validateTestMail } from "@/lib/questInput";
import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";
const headers = { "Cache-Control": "private, no-store" };

export async function POST(request: Request) {
  if (!(await isAuthenticated())) return NextResponse.json({ error: "Nicht autorisiert." }, { status: 401, headers });
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Ungültige Anfrage." }, { status: 400, headers });
  }
  const validated = validateTestMail(body);
  if (!validated.ok) return NextResponse.json({ error: validated.error }, { status: 400, headers });
  try {
    const result = await adminBackend<Record<string, unknown> | undefined>("/admin/quest/mail/test", { method: "POST", body: validated.data });
    return NextResponse.json({ success: true, resend_id: typeof result?.resend_id === "string" ? result.resend_id : null }, { headers });
  } catch (error) {
    if (error instanceof AdminBackendError && error.status < 500) {
      // Backend messages here are operator-facing (e.g. missing RESEND_API_KEY, unknown campaign).
      return NextResponse.json({ error: error.detail ? `Testmail abgelehnt: ${error.detail}` : "Die Testmail wurde abgelehnt." }, { status: 400, headers });
    }
    if (error instanceof AdminBackendError && error.status === 503) {
      return NextResponse.json({ error: error.detail ? `Testmail nicht möglich: ${error.detail}` : "Der Mailversand ist nicht konfiguriert." }, { status: 503, headers });
    }
    return NextResponse.json({ error: "Die Testmail konnte nicht gesendet werden." }, { status: 503, headers });
  }
}
