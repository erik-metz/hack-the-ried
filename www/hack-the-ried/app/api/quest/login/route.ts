import { QUEST_COOKIE_CONFIG, REFERRAL_COOKIE, UNAVAILABLE, json, questFetch, readJson, referralFields, tooManyAttempts } from "@/lib/questBackend";
import { isSessionToken, normalizeReferralCode, validateQuestLogin } from "@/lib/questInput";

export const dynamic = "force-dynamic";

export async function POST(request: Request) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return json({ error: "Ungültige Anfrage." }, 400);
  }
  const validated = validateQuestLogin(body);
  if (!validated.ok) return json({ error: validated.error }, 400);
  // Fall back to the invitation cookie when the browser could not send the code itself.
  if (!validated.data.ref) {
    const ref = normalizeReferralCode(cookieValue(request, REFERRAL_COOKIE));
    if (ref) validated.data.ref = ref;
  }
  try {
    const response = await questFetch("/quest/login", { method: "POST", body: validated.data });
    if (response.status === 400 || response.status === 422) {
      return json({ error: "Bitte prüfe deine E-Mail-Adresse und bestätige das Häkchen." }, 400);
    }
    if (response.status === 429) return tooManyAttempts(response, await readJson(response));
    if (!response.ok) return json({ error: "Die Anmeldung ist gerade nicht möglich. Bitte versuche es später erneut." }, 503);
    const result = await readJson(response);
    if (!isSessionToken(result.token)) return json({ error: UNAVAILABLE }, 503);
    const email = typeof result.email === "string" ? result.email : validated.data.email;
    // Preview keys open every quest before its unlock date; the backend decides.
    const reply = json({ email, preview: result.preview === true, ...referralFields(result) }, 201);
    reply.cookies.set({ ...QUEST_COOKIE_CONFIG, value: result.token });
    return reply;
  } catch {
    return json({ error: "Die Anmeldung ist gerade nicht möglich. Bitte versuche es später erneut." }, 503);
  }
}

function cookieValue(request: Request, name: string): string | null {
  const header = request.headers?.get?.("cookie");
  if (!header) return null;
  for (const part of header.split(";")) {
    const [key, ...rest] = part.trim().split("=");
    if (key === name) {
      try {
        return decodeURIComponent(rest.join("="));
      } catch {
        return null;
      }
    }
  }
  return null;
}
