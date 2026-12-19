"use client";

import { CheckCircle2, Loader2, MailX } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

const mailLink = <a href="mailto:info@kamue.me?subject=Abmelden" className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200">info@kamue.me</a>;

/** Explicit button instead of an automatic GET unsubscribe: mail link scanners must not unsubscribe anyone. */
export default function UnsubscribeForm({ token }: { token: string | null }) {
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/quest/mail/unsubscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token }),
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || "Die Abmeldung ist fehlgeschlagen.");
      setDone(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Die Abmeldung ist fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  if (!token) {
    return (
      <div className="space-y-3 text-sm leading-relaxed text-slate-300">
        <p role="alert" className="rounded-2xl border border-amber-500/30 bg-amber-500/10 p-4 text-amber-200">Dieser Abmeldelink ist unvollständig. Bitte öffne den Link direkt aus der E-Mail – manche Programme schneiden lange Links ab.</p>
        <p>Du kannst dich auch abmelden, indem du an {mailLink} schreibst.</p>
      </div>
    );
  }

  if (done) {
    return (
      <div role="status" className="flex items-start gap-3 rounded-2xl border border-emerald-500/40 bg-emerald-500/10 p-5 text-emerald-200">
        <CheckCircle2 className="mt-0.5 size-6 shrink-0 text-emerald-400" aria-hidden="true" />
        <div className="space-y-2 text-sm leading-relaxed">
          <p className="text-base font-bold">Erledigt – du bekommst keine Quest-Mails mehr.</p>
          <p className="text-emerald-100/90">Die Quest kannst du ganz normal weiterspielen. Der HackTheRied-Newsletter ist davon getrennt; ihn bestellst du über den Link in einer Newsletter-Mail oder per Mail an {mailLink} ab.</p>
          <p className="pt-1"><Link href="/quest" className="font-semibold text-emerald-300 underline underline-offset-2">Zur Quest →</Link></p>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="space-y-4" aria-describedby={error ? "unsubscribe-error" : undefined}>
      <p className="text-sm leading-relaxed text-slate-300">Du möchtest keine E-Mails mehr zur HackTheRied Quest bekommen? Ein Klick genügt. Die Quest kannst du danach weiterspielen, und am Newsletter ändert sich nichts.</p>
      <button type="submit" disabled={busy} className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-xl bg-emerald-500 px-6 py-3 text-sm font-bold text-slate-950 transition-colors hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto">
        {busy ? <Loader2 className="size-4 animate-spin" aria-hidden="true" /> : <MailX className="size-4" aria-hidden="true" />}
        {busy ? "Wird abbestellt …" : "Quest-Mails abbestellen"}
      </button>
      {error && <p id="unsubscribe-error" role="alert" className="text-sm font-semibold text-rose-300">{error}</p>}
      <p className="text-xs leading-relaxed text-slate-400">Probleme? Schreib an {mailLink}.</p>
    </form>
  );
}
