"use client";

import { useNow } from "@/lib/hooks/useNow";
import {
  QUEST_COUNT,
  formatCountdown,
  formatUnlockLong,
  formatUnlockShort,
  nextQuestUnlock,
  questUnlockMs,
} from "@/lib/questSchedule";
import { CheckCircle2, Hourglass, Lock, LogOut, Snowflake } from "lucide-react";
import Link from "next/link";
import { useEffect, useState, type ReactNode } from "react";
import QuestInviteBox from "./QuestInviteBox";
import QuestLoginBox from "./QuestLoginBox";
import QuestPreviewNotice from "./QuestPreviewNotice";
import { useQuestSession } from "./useQuestSession";

interface CalendarEntry {
  number: number;
  unlock_at: string;
  unlocked: boolean;
  title: string | null;
  solved: boolean;
}

export default function QuestOverview({ renderedAt, intro }: { renderedAt: number; intro?: ReactNode }) {
  const now = useNow() ?? renderedAt;
  const { session, loggedIn, logout } = useQuestSession();
  const [calendar, setCalendar] = useState<{ entries: Map<number, CalendarEntry>; error: boolean } | null>(null);
  const sessionKey = session.status === "loggedIn" ? session.email : session.status;
  const next = nextQuestUnlock(now);
  // Refetch the calendar when the login changes or when the next quest opens.
  const openedCount = next ? next.number - 1 : QUEST_COUNT;

  useEffect(() => {
    if (sessionKey === "loading") return;
    const controller = new AbortController();
    fetch("/api/quest/calendar", { cache: "no-store", signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw new Error("unavailable");
        const body = await response.json();
        const entries = new Map<number, CalendarEntry>();
        for (const entry of body.quests ?? []) if (typeof entry?.number === "number") entries.set(entry.number, entry);
        setCalendar({ entries, error: false });
      })
      .catch(() => { if (!controller.signal.aborted) setCalendar(previous => ({ entries: previous?.entries ?? new Map(), error: true })); });
    return () => controller.abort();
  }, [sessionKey, openedCount]);

  const solvedFromSession = new Set(session.status === "loggedIn" ? session.solved.map(item => item.number) : []);
  const tiles = Array.from({ length: QUEST_COUNT }, (_, index) => {
    const number = index + 1;
    const entry = calendar?.entries.get(number);
    const unlockMs = questUnlockMs(number);
    // The schedule decides for everyone; preview sessions also get `unlocked: true` from the backend early.
    const unlocked = now >= unlockMs || entry?.unlocked === true;
    return {
      number,
      unlockMs,
      unlocked,
      title: unlocked ? entry?.title ?? null : null,
      solved: unlocked && (entry?.solved === true || solvedFromSession.has(number)),
    };
  });
  const solvedCount = tiles.filter(tile => tile.solved).length;

  return (
    <>
    {session.status === "loggedIn" && session.preview && <QuestPreviewNotice email={session.email} onLogout={logout} />}
    {intro}
    <div className="space-y-8">
      <div className="grid gap-4 lg:grid-cols-[1fr_minmax(0,26rem)]">
        <section aria-labelledby="countdown-title" className="relative overflow-hidden rounded-3xl border border-emerald-500/20 bg-gradient-to-br from-slate-900 via-slate-900 to-emerald-950/40 p-5 sm:p-7">
          <Snowflake className="pointer-events-none absolute -right-6 -top-6 size-32 text-emerald-300/5" aria-hidden="true" />
          <h2 id="countdown-title" className="flex items-center gap-2 text-sm font-medium text-emerald-400"><Hourglass className="size-4" aria-hidden="true" /> {next ? `Quest ${next.number} öffnet in` : "Alle Quests sind offen"}</h2>
          {next ? <>
            <p className="mt-2 font-mono text-3xl font-bold tabular-nums tracking-tight text-slate-100 sm:text-4xl" aria-live="off">{formatCountdown(next.at - now)}</p>
            <p className="mt-2 text-sm text-slate-400">{formatUnlockLong(next.at)} um 14:00 Uhr</p>
          </> : <p className="mt-2 text-lg text-slate-200">Wir sehen uns beim Hackathon am 18. und 19. Februar 2027!</p>}
          {session.status === "loggedIn" && <p className="mt-4 text-sm text-slate-300"><CheckCircle2 className="mr-1.5 inline size-4 text-emerald-400" aria-hidden="true" />Du hast {solvedCount} von {QUEST_COUNT} Quests gelöst.</p>}
        </section>

        <section aria-label="Anmeldung" className="rounded-3xl border border-slate-800 bg-slate-900/60 p-5 sm:p-7">
          {session.status === "loading" && <p role="status" className="text-sm text-slate-400">Anmeldung wird geprüft …</p>}
          {(session.status === "anonymous" || session.status === "unavailable") && <QuestLoginBox onLoggedIn={loggedIn} />}
          {session.status === "loggedIn" && <div className="space-y-4">
            <p className="text-sm text-slate-400">Angemeldet als</p>
            <p className="break-all text-lg font-semibold text-slate-100">{session.email}</p>
            <button type="button" onClick={logout} className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-slate-700 px-4 py-2 text-sm text-slate-200 hover:border-rose-500/40 hover:text-rose-300">
              <LogOut className="size-4" aria-hidden="true" /> Abmelden
            </button>
          </div>}
        </section>
      </div>

      {session.status === "loggedIn" && !session.preview && session.referralCode && <QuestInviteBox code={session.referralCode} referredCount={session.referredCount} />}

      {calendar?.error && <p role="status" className="rounded-2xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-200">Die Quest ist gerade nicht erreichbar. Der Kalender zeigt die geplanten Freischaltungen; Titel und gelöste Quests erscheinen, sobald die Verbindung wieder steht.</p>}

      <section aria-labelledby="calendar-title">
        <h2 id="calendar-title" className="sr-only">Quest-Kalender</h2>
        <ol className="grid grid-cols-2 gap-3 min-[420px]:grid-cols-3 sm:grid-cols-4 lg:grid-cols-6">
          {tiles.map(tile => {
            const date = formatUnlockShort(tile.unlockMs);
            const content = <>
              <span className="flex items-start justify-between gap-2">
                <span className={`text-2xl font-extrabold tabular-nums ${tile.unlocked ? "text-slate-100" : "text-slate-500"}`}>{tile.number}</span>
                {tile.solved
                  ? <CheckCircle2 className="size-5 shrink-0 text-emerald-400" aria-label="gelöst" />
                  : !tile.unlocked && <Lock className="size-4 shrink-0 text-slate-600" aria-label="gesperrt" />}
              </span>
              <span className="mt-1 block text-xs text-slate-400">{date}</span>
              <span className={`mt-2 line-clamp-2 block text-sm ${tile.unlocked ? "text-slate-200" : "text-slate-500"}`}>
                {tile.unlocked ? (tile.title ?? "Jetzt offen") : "Gesperrt"}
              </span>
            </>;
            return (
              <li key={tile.number}>
                {tile.unlocked ? (
                  <Link
                    href={`/quest/${tile.number}`}
                    aria-label={`Quest ${tile.number}${tile.title ? `: ${tile.title}` : ""}, ${tile.solved ? "gelöst" : "offen"}`}
                    className={`block h-full min-h-28 rounded-2xl border p-3.5 transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-400 ${tile.solved ? "border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/15" : "border-emerald-500/30 bg-slate-900 hover:border-emerald-400 hover:bg-slate-800/80"}`}
                  >
                    {content}
                  </Link>
                ) : (
                  <div aria-label={`Quest ${tile.number}, gesperrt bis ${date} 14:00 Uhr`} className="h-full min-h-28 rounded-2xl border border-dashed border-slate-800 bg-slate-950/60 p-3.5">
                    {content}
                  </div>
                )}
              </li>
            );
          })}
        </ol>
        <p className="mt-4 text-xs text-slate-500">Jede Quest öffnet um 14:00 Uhr (deutsche Zeit). Gelöste Quests erkennst du am Häkchen.</p>
      </section>
    </div>
    </>
  );
}
