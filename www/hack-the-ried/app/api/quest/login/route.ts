import { QUEST_COOKIE_CONFIG, UNAVAILABLE, json, questFetch, readJson, tooManyAttempts } from "@/lib/questBackend";
import { isSessionToken, validateQuestLogin } from "@/lib/questInput";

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
    const reply = json({ email, preview: result.preview === true }, 201);
    reply.cookies.set({ ...QUEST_COOKIE_CONFIG, value: result.token });
    return reply;
  } catch {
    return json({ error: "Die Anmeldung ist gerade nicht möglich. Bitte versuche es später erneut." }, 503);
  }
}
