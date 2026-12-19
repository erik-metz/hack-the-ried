"use client";

import { CheckCircle2, Loader2, Send } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

const inputClass = "w-full rounded-xl border border-slate-700 bg-slate-950/80 px-4 py-3 text-base text-slate-100 placeholder:text-slate-500 focus-visible:outline-2 focus-visible:outline-emerald-400 sm:text-sm";
const labelClass = "mb-1.5 block text-sm font-semibold text-slate-300";
const required = <span className="text-emerald-400" aria-hidden="true"> *</span>;

const DAY_OPTIONS = [
  { value: "18", label: "Do., 18. Februar" },
  { value: "19", label: "Fr., 19. Februar" },
  { value: "both", label: "Beide Tage" },
] as const;

const TEAM_OPTIONS = [
  { value: "has_team", label: "Ich habe schon ein Team" },
  { value: "looking", label: "Ich suche noch ein Team" },
  { value: "solo", label: "Ich mache allein mit" },
] as const;

export default function HackathonRegistrationForm() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [age, setAge] = useState("");
  const [school, setSchool] = useState("");
  const [diet, setDiet] = useState("");
  const [days, setDays] = useState("");
  const [teamStatus, setTeamStatus] = useState("");
  const [teamName, setTeamName] = useState("");
  const [parentConsent, setParentConsent] = useState(false);
  const [consent, setConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);
  const ageNumber = /^\d{1,2}$/.test(age) ? Number(age) : null;
  const minor = ageNumber !== null && ageNumber < 18;

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/hackathon-registration", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name,
          email,
          age: ageNumber,
          school: school || null,
          diet: diet || null,
          days,
          team_status: teamStatus || null,
          team_name: teamStatus === "has_team" ? teamName || null : null,
          parent_consent: minor ? parentConsent : false,
          consent,
          website: new FormData(event.currentTarget).get("website"),
        }),
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || "Die Anmeldung ist fehlgeschlagen.");
      setDone(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Die Anmeldung ist fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  if (done) {
    return (
      <div role="status" className="flex items-start gap-3 rounded-2xl border border-emerald-500/40 bg-emerald-500/10 p-5 text-emerald-200">
        <CheckCircle2 className="mt-0.5 size-6 shrink-0 text-emerald-400" aria-hidden="true" />
        <div className="space-y-1">
          <p className="font-bold">Danke, du bist angemeldet!</p>
          <p className="text-sm leading-relaxed text-emerald-100/90">Wir melden uns per E-Mail, sobald Uhrzeit und weitere Details feststehen. Wenn du dich mit derselben Adresse noch einmal anmeldest, aktualisieren wir deine Angaben.</p>
          <p className="pt-2 text-sm"><Link href="/quest" className="font-semibold text-emerald-300 underline underline-offset-2">Zur Vorbereitung: die HackTheRied Quest →</Link></p>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="space-y-5" aria-describedby={error ? "hackathon-error" : undefined}>
      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor="hackathon-name" className={labelClass}>Name{required}</label>
          <input id="hackathon-name" required maxLength={100} autoComplete="name" value={name} onChange={event => setName(event.target.value)} className={inputClass} />
        </div>
        <div>
          <label htmlFor="hackathon-email" className={labelClass}>E-Mail-Adresse{required}</label>
          <input id="hackathon-email" type="email" required maxLength={254} autoComplete="email" inputMode="email" value={email} onChange={event => setEmail(event.target.value)} placeholder="deine@email.de" className={inputClass} />
        </div>
        <div>
          <label htmlFor="hackathon-age" className={labelClass}>Alter{required}</label>
          <input id="hackathon-age" type="number" inputMode="numeric" required min={8} max={99} step={1} value={age} onChange={event => setAge(event.target.value)} className={inputClass} />
        </div>
        <div>
          <label htmlFor="hackathon-school" className={labelClass}>Schule / Organisation</label>
          <input id="hackathon-school" maxLength={150} autoComplete="organization" value={school} onChange={event => setSchool(event.target.value)} placeholder="optional" className={inputClass} />
        </div>
      </div>
      <div>
        <label htmlFor="hackathon-diet" className={labelClass}>Essenswünsche / Allergien</label>
        <textarea id="hackathon-diet" maxLength={300} rows={2} value={diet} onChange={event => setDiet(event.target.value)} placeholder="z. B. vegetarisch, keine Nüsse (optional)" className={inputClass} />
      </div>
      <fieldset>
        <legend className={labelClass}>An welchen Tagen bist du dabei?{required}</legend>
        <div className="grid gap-2 sm:grid-cols-3">
          {DAY_OPTIONS.map(option => (
            <label key={option.value} className={`flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border px-4 py-2 text-sm transition-colors ${days === option.value ? "border-emerald-400 bg-emerald-500/10 text-emerald-200" : "border-slate-700 bg-slate-950/60 text-slate-300 hover:border-slate-500"}`}>
              <input type="radio" name="days" value={option.value} required checked={days === option.value} onChange={() => setDays(option.value)} className="size-4 accent-emerald-500" />
              {option.label}
            </label>
          ))}
        </div>
      </fieldset>
      <fieldset>
        <legend className={labelClass}>Team</legend>
        <p className="-mt-0.5 mb-2 text-xs leading-relaxed text-slate-400">Optional. Jedes Teammitglied meldet sich einzeln an. Wer noch kein Team hat, findet beim Hackathon eins – wir helfen dabei.</p>
        <div className="grid gap-2 sm:grid-cols-3">
          {TEAM_OPTIONS.map(option => (
            <label key={option.value} className={`flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border px-4 py-2 text-sm transition-colors ${teamStatus === option.value ? "border-emerald-400 bg-emerald-500/10 text-emerald-200" : "border-slate-700 bg-slate-950/60 text-slate-300 hover:border-slate-500"}`}>
              <input type="radio" name="team_status" value={option.value} checked={teamStatus === option.value} onChange={() => setTeamStatus(option.value)} className="size-4 shrink-0 accent-emerald-500" />
              {option.label}
            </label>
          ))}
        </div>
        {teamStatus === "has_team" && (
          <div className="mt-3">
            <label htmlFor="hackathon-team-name" className={labelClass}>Teamname</label>
            <input id="hackathon-team-name" maxLength={100} value={teamName} onChange={event => setTeamName(event.target.value)} placeholder="optional, damit wir euch zusammen einplanen" className={inputClass} />
          </div>
        )}
        {teamStatus && <button type="button" onClick={() => { setTeamStatus(""); setTeamName(""); }} className="mt-2 text-xs text-slate-400 underline underline-offset-2 hover:text-slate-200">Keine Angabe</button>}
      </fieldset>
      {minor && (
        <label className="flex items-start gap-3 rounded-xl border border-amber-500/30 bg-amber-500/5 p-4 text-sm leading-relaxed text-slate-200">
          <input type="checkbox" required checked={parentConsent} onChange={event => setParentConsent(event.target.checked)} className="mt-0.5 size-5 shrink-0 accent-emerald-500" />
          <span>Meine Eltern sind mit der Teilnahme einverstanden.{required}</span>
        </label>
      )}
      <label className="flex items-start gap-3 text-sm leading-relaxed text-slate-300">
        <input type="checkbox" required checked={consent} onChange={event => setConsent(event.target.checked)} className="mt-0.5 size-5 shrink-0 accent-emerald-500" />
        <span>Ich bin einverstanden, dass meine Angaben für die Organisation des Hackathons und die Verpflegung gespeichert werden.{required}</span>
      </label>
      <p className="text-xs leading-relaxed text-slate-400">
        Mit der Anmeldung nehmen wir dich in den HackTheRied-Newsletter auf (Abmeldung jederzeit). Details stehen in der{" "}
        <Link href="/datenschutz" className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200">Datenschutzerklärung</Link>.
      </p>
      <label htmlFor="hackathon-website" className="hidden" aria-hidden="true">Website
        <input id="hackathon-website" name="website" tabIndex={-1} autoComplete="off" />
      </label>
      <button type="submit" disabled={busy || !consent} className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-xl bg-emerald-500 px-6 py-3 text-sm font-bold text-slate-950 hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto">
        {busy ? <Loader2 className="size-4 animate-spin" aria-hidden="true" /> : <Send className="size-4" aria-hidden="true" />}
        {busy ? "Wird gesendet …" : "Zum Hackathon anmelden"}
      </button>
      <p className="text-xs text-slate-500"><span className="text-emerald-400">*</span> Pflichtfeld</p>
      {error && <p id="hackathon-error" role="alert" className="text-sm font-semibold text-rose-300">{error}</p>}
    </form>
  );
}
