import { json, questFetch, readJson, tooManyAttempts } from "@/lib/questBackend";
import { isMailToken } from "@/lib/questInput";

export const dynamic = "force-dynamic";

const UNAVAILABLE = "Die Abmeldung ist gerade nicht möglich. Bitte versuche es später erneut oder schreib an info@kamue.me.";

/** Unsubscribes from quest mails only; the newsletter is unaffected. Only POST, so link scanners cannot trigger it. */
export async function POST(request: Request) {
  let token: unknown;
  try {
    token = (await request.json())?.token;
  } catch {
    return json({ error: "Ungültige Anfrage." }, 400);
  }
  if (!isMailToken(token)) return json({ error: "Der Abmeldelink ist unvollständig. Bitte öffne ihn direkt aus der E-Mail." }, 400);
  try {
    // The backend answers 200 for unknown tokens as well, so nothing is revealed here.
    const response = await questFetch("/quest/mail/unsubscribe", { method: "POST", body: { token } });
    if (response.status === 429) return tooManyAttempts(response, await readJson(response));
    if (!response.ok) return json({ error: UNAVAILABLE }, 503);
    return json({ success: true });
  } catch {
    return json({ error: UNAVAILABLE }, 503);
  }
}
