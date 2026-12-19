import { env } from "@/env";
import { readJson, tooManyAttempts } from "@/lib/questBackend";
import { validateHackathonRegistration } from "@/lib/questInput";
import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";

const headers = { "Cache-Control": "private, no-store" };
const UNAVAILABLE = "Die Anmeldung ist gerade nicht möglich. Bitte versuche es später erneut.";

export async function POST(request: Request) {
  let body: Record<string, unknown>;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Ungültige Anfrage." }, { status: 400, headers });
  }
  // Honeypot: bots fill the hidden field; pretend success without storing anything.
  if (typeof body?.website === "string" && body.website.length > 0) {
    return NextResponse.json({ success: true }, { status: 201, headers });
  }
  const validated = validateHackathonRegistration(body);
  if (!validated.ok) return NextResponse.json({ error: validated.error }, { status: 400, headers });
  try {
    const response = await fetch(new URL("/api/v1/hackathon/registrations", env.BACKEND_API_URL), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(validated.data),
      cache: "no-store",
      signal: AbortSignal.timeout(6000),
    });
    if (response.status === 400 || response.status === 422) {
      return NextResponse.json({ error: "Bitte prüfe deine Angaben." }, { status: 400, headers });
    }
    if (response.status === 429) return tooManyAttempts(response, await readJson(response));
    if (!response.ok) return NextResponse.json({ error: UNAVAILABLE }, { status: 503, headers });
    return NextResponse.json({ success: true }, { status: 201, headers });
  } catch {
    return NextResponse.json({ error: UNAVAILABLE }, { status: 503, headers });
  }
}
