import { serverRenderTime } from "@/lib/questSchedule";
import { BookOpen, CalendarHeart } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import SiteFooter from "../components/SiteFooter";
import SiteHeader from "../components/SiteHeader";
import QuestOverview from "./QuestOverview";

export const revalidate = 300;

export const metadata: Metadata = {
  title: "HackTheRied Quest | HackTheRied",
  description: "Alle zwei Tage um 14 Uhr eine neue Rätsel-Quest rund um Daten, Sensoren und Code – vom 24. Dezember bis zum Hackathon am 18. Februar 2027.",
};

export default function QuestPage() {
  // Static render time; the client switches to its own clock after hydration.
  const renderedAt = serverRenderTime();
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <SiteHeader />
      <main className="mx-auto w-full max-w-6xl flex-1 space-y-8 px-4 py-8 sm:px-6 sm:py-12 lg:px-8">
        <QuestOverview
          renderedAt={renderedAt}
          intro={
            <header className="max-w-3xl space-y-4">
              <p className="inline-flex items-center gap-2 text-sm font-medium text-emerald-400"><CalendarHeart className="size-4" aria-hidden="true" /> 24. Dezember 2026 bis 18. Februar 2027</p>
              <h1 className="text-3xl font-extrabold tracking-tight sm:text-5xl">HackTheRied Quest</h1>
              <p className="text-base leading-relaxed text-slate-300 sm:text-lg">
                Alle zwei Tage um 14 Uhr öffnet eine neue Quest: ein kleines Rätsel rund um Daten, Sensoren und Code aus dem Ried – mit genau einer Antwort, die du eintippst.
              </p>
              <Link href="/quest/anleitung" className="inline-flex items-center gap-2 text-sm font-semibold text-emerald-300 hover:text-emerald-200">
                <BookOpen className="size-4" aria-hidden="true" /> So funktioniert die Quest <span aria-hidden="true">→</span>
              </Link>
            </header>
          }
        />
        <p className="text-sm text-slate-400">
          Die Quest endet am Tag des <Link href="/hackathon" className="text-emerald-300 underline underline-offset-2 hover:text-emerald-200">HackTheRied-Hackathons am 18. und 19. Februar 2027</Link>. Melde dich gleich mit an!
        </p>
      </main>
      <SiteFooter />
    </div>
  );
}
