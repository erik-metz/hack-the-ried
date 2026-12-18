import { QUEST_COUNT, parseQuestNumber } from "@/lib/questSchedule";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import SiteFooter from "../../components/SiteFooter";
import SiteHeader from "../../components/SiteHeader";
import QuestDetail from "./QuestDetail";

// Quest content is loaded in the browser only after it is unlocked; this shell is static.
export const dynamicParams = false;

export function generateStaticParams() {
  return Array.from({ length: QUEST_COUNT }, (_, index) => ({ nr: String(index + 1) }));
}

export async function generateMetadata({ params }: { params: Promise<{ nr: string }> }): Promise<Metadata> {
  const number = parseQuestNumber((await params).nr);
  return {
    title: number ? `Quest ${number} | HackTheRied Quest` : "HackTheRied Quest",
    description: "Eine Rätsel-Quest rund um Daten, Sensoren und Code aus dem Hessischen Ried.",
  };
}

export default async function QuestNumberPage({ params }: { params: Promise<{ nr: string }> }) {
  const number = parseQuestNumber((await params).nr);
  if (!number) notFound();
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <SiteHeader />
      <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-8 sm:px-6 sm:py-12">
        <QuestDetail key={number} number={number} />
      </main>
      <SiteFooter />
    </div>
  );
}
