import { CalendarDays, Clock, Code2, MapPin, Sparkles } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import SiteFooter from "../components/SiteFooter";
import SiteHeader from "../components/SiteHeader";
import HackathonRegistrationForm from "./HackathonRegistrationForm";

export const metadata: Metadata = {
  title: "Hackathon 18.–19. Februar 2027 | HackTheRied",
  description: "Der HackTheRied-Hackathon am 18. und 19. Februar 2027 im KAMÜ in Bürstadt: für alle, die Lust auf Daten, Sensoren und Code haben. Keine Vorkenntnisse nötig.",
};

const FACTS = [
  { icon: CalendarDays, label: "Wann", value: "Donnerstag, 18., und Freitag, 19. Februar 2027" },
  { icon: MapPin, label: "Wo", value: "KAMÜ – Kultur am Übergang, Industriestraße 11, 68642 Bürstadt" },
  { icon: Clock, label: "Uhrzeit", value: "Uhrzeit und weitere Details folgen" },
];

export default function HackathonPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <SiteHeader />
      <main className="mx-auto w-full max-w-5xl flex-1 space-y-10 px-4 py-8 sm:px-6 sm:py-12 lg:px-8">
        <header className="max-w-3xl space-y-4">
          <p className="inline-flex items-center gap-2 text-sm font-medium text-emerald-400"><Sparkles className="size-4" aria-hidden="true" /> HackTheRied-Hackathon</p>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-5xl">Zwei Tage Daten, Sensoren und Code im Ried</h1>
          <p className="text-base leading-relaxed text-slate-300 sm:text-lg">
            Für alle, die Lust auf Daten, Sensoren und Code haben – Schülerinnen und Schüler, Lehrkräfte, Eltern und alle aus der Region. Vorkenntnisse brauchst du keine: Wir bauen, programmieren und entdecken gemeinsam.
          </p>
        </header>

        <dl className="grid gap-3 sm:grid-cols-3">
          {FACTS.map(({ icon: Icon, label, value }) => (
            <div key={label} className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5">
              <dt className="flex items-center gap-2 text-sm text-slate-400"><Icon className="size-4 text-emerald-400" aria-hidden="true" />{label}</dt>
              <dd className="mt-2 font-semibold leading-snug text-slate-100">{value}</dd>
            </div>
          ))}
        </dl>

        <section className="flex flex-col gap-4 rounded-3xl border border-emerald-500/20 bg-emerald-500/5 p-5 sm:flex-row sm:items-center sm:justify-between sm:p-7">
          <div className="flex items-start gap-3">
            <Code2 className="mt-0.5 size-6 shrink-0 text-emerald-400" aria-hidden="true" />
            <p className="leading-relaxed text-slate-300"><strong className="text-slate-100">Die perfekte Vorbereitung:</strong> Bis zum Hackathon öffnet alle zwei Tage eine neue Quest. So lernst du die Daten und Werkzeuge schon vorher kennen.</p>
          </div>
          <Link href="/quest" className="inline-flex min-h-11 shrink-0 items-center justify-center rounded-xl border border-emerald-500/40 px-5 py-2.5 text-sm font-semibold text-emerald-200 hover:bg-emerald-500/10">Zur Quest <span aria-hidden="true" className="ml-1">→</span></Link>
        </section>

        <section id="anmeldung" aria-labelledby="registration-title" className="scroll-mt-24 rounded-3xl border border-slate-800 bg-slate-900/60 p-5 sm:p-8">
          <h2 id="registration-title" className="text-2xl font-bold tracking-tight">Jetzt anmelden</h2>
          <p className="mb-6 mt-2 text-sm leading-relaxed text-slate-400">Die Anmeldung hilft uns bei der Planung von Räumen und Verpflegung. Du kannst sie jederzeit per E-Mail an <a href="mailto:info@kamue.me" className="text-emerald-300 underline underline-offset-2">info@kamue.me</a> zurückziehen.</p>
          <HackathonRegistrationForm />
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
