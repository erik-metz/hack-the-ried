import { QUEST_COUNT, formatUnlockShort, questBannerState } from "@/lib/questSchedule";
import { ArrowRight, Snowflake } from "lucide-react";
import Link from "next/link";

/** Server-rendered quest teaser; the page revalidates so the open-quest count stays current. */
export default function QuestBanner({ now }: { now: number }) {
  const state = questBannerState(now);
  return (
    <section aria-label="HackTheRied Quest" className="relative overflow-hidden rounded-3xl border border-emerald-400/30 bg-gradient-to-r from-emerald-500/15 via-slate-900 to-sky-500/10 p-5 sm:p-6">
      <Snowflake className="pointer-events-none absolute -right-4 -top-6 size-28 text-sky-200/10" aria-hidden="true" />
      <div className="relative flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="space-y-1.5">
          <p className="text-xs font-semibold uppercase tracking-wider text-emerald-300">HackTheRied Quest</p>
          <p className="text-lg font-bold leading-snug text-slate-50 sm:text-xl">
            {state.phase === "upcoming"
              ? `Start am ${formatUnlockShort(state.firstUnlock)} um 14 Uhr: ${QUEST_COUNT} Rätsel rund um Daten, Sensoren und Code – melde dich jetzt schon an`
              : `Quest ${state.openCount} von ${state.total} ist offen – alle zwei Tage um 14 Uhr kommt eine neue dazu`}
          </p>
          <Link href="/hackathon" className="inline-block text-sm text-slate-300 underline decoration-slate-600 underline-offset-2 hover:text-emerald-300">Hackathon 18.–19.02.2027 – jetzt anmelden</Link>
        </div>
        <Link href="/quest" className="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-xl bg-emerald-500 px-5 py-3 text-sm font-bold text-slate-950 transition-colors hover:bg-emerald-400 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-emerald-400">
          Zur Quest <ArrowRight className="size-4" aria-hidden="true" />
        </Link>
      </div>
    </section>
  );
}
