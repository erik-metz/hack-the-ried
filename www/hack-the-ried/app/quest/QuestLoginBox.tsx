"use client";

import { Loader2, LogIn, Mail } from "lucide-react";
import { forgetReferral, readReferral } from "@/lib/questReferral";
import Link from "next/link";
import { useId, useState } from "react";

export default function QuestLoginBox({ onLoggedIn, intro }: { onLoggedIn: (email: string, preview: boolean) => void; intro?: string }) {
  const id = useId();
  const [email, setEmail] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/quest/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, age_confirmed: confirmed, ref: readReferral() ?? undefined }),
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || "Die Anmeldung ist fehlgeschlagen.");
      forgetReferral();
      onLoggedIn(result.email || email.trim().toLowerCase(), result.preview === true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Die Anmeldung ist fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="space-y-4" aria-describedby={error ? `${id}-error` : undefined}>
      <div>
        <h2 className="text-lg font-semibold">Mitmachen</h2>
        <p className="mt-1 text-sm leading-relaxed text-slate-400">{intro ?? "Melde dich mit deiner E-Mail-Adresse an, damit wir deine gelösten Quests speichern können. Ein Passwort brauchst du nicht."}</p>
      </div>
      <div className="flex flex-col gap-3 sm:flex-row">
        <label className="sr-only" htmlFor={`${id}-email`}>E-Mail-Adresse</label>
        <div className="relative min-w-0 flex-1">
          <Mail className="pointer-events-none absolute left-3.5 top-3.5 size-4 text-slate-500" aria-hidden="true" />
          <input
            id={`${id}-email`}
            type="email"
            autoComplete="email"
            inputMode="email"
            required
            maxLength={254}
            value={email}
            onChange={event => setEmail(event.target.value)}
            placeholder="deine@email.de"
            className="w-full rounded-xl border border-slate-700 bg-slate-950 py-3 pl-10 pr-4 text-base text-slate-100 placeholder:text-slate-500 focus-visible:outline-2 focus-visible:outline-emerald-400 sm:text-sm"
          />
        </div>
        <button type="submit" disabled={busy || !confirmed} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-emerald-500 px-5 py-3 text-sm font-bold text-slate-950 transition-colors hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-50">
          {busy ? <Loader2 className="size-4 animate-spin" aria-hidden="true" /> : <LogIn className="size-4" aria-hidden="true" />}
          {busy ? "Wird angemeldet …" : "Anmelden"}
        </button>
      </div>
      <label className="flex items-start gap-3 text-sm leading-relaxed text-slate-300">
        <input type="checkbox" required checked={confirmed} onChange={event => setConfirmed(event.target.checked)} className="mt-0.5 size-5 shrink-0 accent-emerald-500" />
        <span>Ich bin mindestens 16 Jahre alt oder meine Eltern sind einverstanden.</span>
      </label>
      <p className="text-xs leading-relaxed text-slate-400">
        Mit der Anmeldung nehmen wir dich in den HackTheRied-Newsletter auf (Abmeldung jederzeit). Details stehen in der{" "}
        <Link href="/datenschutz" className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200">Datenschutzerklärung</Link>.
      </p>
      {error && <p id={`${id}-error`} role="alert" className="text-sm font-semibold text-rose-300">{error}</p>}
    </form>
  );
}
