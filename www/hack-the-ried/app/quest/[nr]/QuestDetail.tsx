"use client";

import { useNow } from "@/lib/hooks/useNow";
import { formatUnlockLong, formatWait, questUnlockMs } from "@/lib/questSchedule";
import { ArrowLeft, CheckCircle2, ChevronDown, CloudOff, Lightbulb, Loader2, Lock, LogOut, PartyPopper, Send } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import QuestLoginBox from "../QuestLoginBox";
import QuestMarkdown from "../QuestMarkdown";
import QuestPreviewNotice from "../QuestPreviewNotice";
import { useQuestSession } from "../useQuestSession";

interface Quest {
  number: number;
  title: string;
  unlock_at: string;
  body_md: string;
  hint_md: string | null;
  answer_label: string | null;
  solved: boolean;
  success_md: string | null;
}

type LoadState =
  | { status: "loading" }
  | { status: "ok"; quest: Quest }
  | { status: "locked"; unlockAt: number }
  | { status: "unavailable" };

type Feedback =
  | { kind: "correct"; successMd: string | null; alreadySolved: boolean }
  | { kind: "wrong"; retryUntil: number | null }
  | { kind: "wait"; retryUntil: number }
  | { kind: "error"; text: string };

export default function QuestDetail({ number }: { number: number }) {
  const now = useNow();
  const { session, loggedIn, logout } = useQuestSession();
  const [load, setLoad] = useState<LoadState>({ status: "loading" });
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [revision, setRevision] = useState(0);
  const scheduledUnlock = questUnlockMs(number);
  const sessionKey = session.status === "loggedIn" ? session.email : session.status;
  // Preview sessions may read quests before their unlock date; only the backend knows that.
  const preview = session.status === "loggedIn" && session.preview;

  useEffect(() => {
    if (sessionKey === "loading") return;
    const controller = new AbortController();
    fetch(`/api/quest/${number}`, { cache: "no-store", signal: controller.signal })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (response.ok) return setLoad({ status: "ok", quest: body });
        if (response.status === 403) {
          const unlockAt = Date.parse(body.unlock_at);
          return setLoad({ status: "locked", unlockAt: Number.isFinite(unlockAt) ? unlockAt : scheduledUnlock });
        }
        throw new Error("unavailable");
      })
      .catch(() => {
        if (controller.signal.aborted) return;
        // Without the backend the schedule still tells whether the quest is meant to be open,
        // except for preview sessions, which must not be shown a lock the backend would lift.
        setLoad(!preview && Date.now() < scheduledUnlock ? { status: "locked", unlockAt: scheduledUnlock } : { status: "unavailable" });
      });
    return () => controller.abort();
  }, [number, scheduledUnlock, sessionKey, preview, revision]);

  // Reload automatically once a locked quest opens while the page is visible.
  const lockedUntil = load.status === "locked" ? load.unlockAt : null;
  const unlockedNow = lockedUntil !== null && now !== null && now >= lockedUntil;
  useEffect(() => {
    if (!unlockedNow) return;
    const timer = setTimeout(() => setRevision(value => value + 1), 1500);
    return () => clearTimeout(timer);
  }, [unlockedNow]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setFeedback(null);
    try {
      const response = await fetch(`/api/quest/${number}/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer }),
      });
      const result = await response.json().catch(() => ({}));
      if (response.status === 401) {
        await logout();
        setFeedback({ kind: "error", text: "Deine Anmeldung ist abgelaufen. Bitte melde dich erneut an." });
        return;
      }
      if (response.status === 429) {
        setFeedback({ kind: "wait", retryUntil: Date.now() + (Number(result.retry_after) || 60) * 1000 });
        return;
      }
      if (response.status === 403) {
        const unlockAt = Date.parse(result.unlock_at);
        setLoad({ status: "locked", unlockAt: Number.isFinite(unlockAt) ? unlockAt : scheduledUnlock });
        return;
      }
      if (!response.ok) throw new Error(result.error || "Die Antwort konnte nicht geprüft werden.");
      if (result.correct) {
        setFeedback({ kind: "correct", successMd: result.success_md ?? null, alreadySolved: result.already_solved === true });
        if (load.status === "ok") setLoad({ status: "ok", quest: { ...load.quest, solved: true, success_md: result.success_md ?? load.quest.success_md } });
      } else {
        setFeedback({ kind: "wrong", retryUntil: result.retry_after ? Date.now() + Number(result.retry_after) * 1000 : null });
      }
    } catch (error) {
      setFeedback({ kind: "error", text: error instanceof Error ? error.message : "Die Antwort konnte nicht geprüft werden." });
    } finally {
      setBusy(false);
    }
  }

  const waitUntil = feedback && (feedback.kind === "wait" || feedback.kind === "wrong") ? feedback.retryUntil : null;
  const waitSeconds = waitUntil && now !== null ? Math.max(0, Math.ceil((waitUntil - now) / 1000)) : 0;
  const waiting = waitSeconds > 0;

  const backLink = <>
    {session.status === "loggedIn" && session.preview && <QuestPreviewNotice email={session.email} onLogout={logout} />}
    <Link href="/quest" className="inline-flex items-center gap-2 text-sm text-slate-400 hover:text-emerald-300"><ArrowLeft className="size-4" aria-hidden="true" /> Zur Übersicht</Link>
  </>;

  if (load.status === "loading") {
    return <div className="space-y-6">{backLink}<p role="status" className="flex items-center gap-2 text-slate-400"><Loader2 className="size-4 animate-spin" aria-hidden="true" /> Quest {number} wird geladen …</p></div>;
  }

  if (load.status === "locked") {
    return (
      <div className="space-y-6">
        {backLink}
        <div className="rounded-3xl border border-slate-800 bg-slate-900/60 p-6 sm:p-8">
          <Lock className="size-8 text-slate-500" aria-hidden="true" />
          <h1 className="mt-4 text-2xl font-bold sm:text-3xl">Quest {number}</h1>
          <p className="mt-3 text-slate-300">Diese Quest öffnet am {formatUnlockLong(load.unlockAt)} um 14:00 Uhr.</p>
          {unlockedNow && <p role="status" className="mt-3 text-sm text-emerald-300">Sie ist jetzt offen und wird geladen …</p>}
        </div>
      </div>
    );
  }

  if (load.status === "unavailable") {
    return (
      <div className="space-y-6">
        {backLink}
        <div className="rounded-3xl border border-amber-500/30 bg-amber-500/10 p-6 sm:p-8">
          <CloudOff className="size-8 text-amber-300" aria-hidden="true" />
          <h1 className="mt-4 text-2xl font-bold sm:text-3xl">Quest {number}</h1>
          <p className="mt-3 text-amber-100">Die Quest ist gerade nicht erreichbar. Bitte versuche es in ein paar Minuten noch einmal.</p>
          <button type="button" onClick={() => { setLoad({ status: "loading" }); setRevision(value => value + 1); }} className="mt-5 inline-flex min-h-11 items-center rounded-xl border border-amber-500/40 px-4 py-2 text-sm font-semibold text-amber-100 hover:bg-amber-500/10">Erneut versuchen</button>
        </div>
      </div>
    );
  }

  const quest = load.quest;
  const solved = quest.solved || feedback?.kind === "correct";
  const successMd = feedback?.kind === "correct" ? feedback.successMd ?? quest.success_md : quest.success_md;

  return (
    <div className="space-y-8">
      {backLink}
      <header className="space-y-3">
        <p className="text-sm font-medium text-emerald-400">Quest {quest.number} von 29 · seit {formatUnlockLong(Date.parse(quest.unlock_at) || questUnlockMs(number))}, 14:00 Uhr</p>
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">{quest.title}</h1>
        {solved && <p className="inline-flex items-center gap-2 rounded-full border border-emerald-500/40 bg-emerald-500/10 px-3 py-1 text-sm font-semibold text-emerald-300"><CheckCircle2 className="size-4" aria-hidden="true" /> Gelöst</p>}
      </header>

      <article className="rounded-3xl border border-slate-800 bg-slate-900/40 p-5 sm:p-8">
        <QuestMarkdown>{quest.body_md}</QuestMarkdown>
      </article>

      {quest.hint_md && (
        <details className="group rounded-2xl border border-slate-800 bg-slate-900/60">
          <summary className="flex min-h-12 cursor-pointer list-none items-center justify-between gap-3 px-5 py-3 font-semibold text-slate-200 [&::-webkit-details-marker]:hidden">
            <span className="flex items-center gap-2"><Lightbulb className="size-5 text-amber-300" aria-hidden="true" /> Tipp anzeigen</span>
            <ChevronDown className="size-4 text-slate-400 transition-transform group-open:rotate-180" aria-hidden="true" />
          </summary>
          <div className="border-t border-slate-800 px-5 pb-4"><QuestMarkdown>{quest.hint_md}</QuestMarkdown></div>
        </details>
      )}

      <section aria-labelledby="answer-title" className="rounded-3xl border border-emerald-500/25 bg-emerald-500/5 p-5 sm:p-8">
        {solved ? (
          <div className="space-y-4" role="status">
            <h2 id="answer-title" className="flex items-center gap-2 text-xl font-bold text-emerald-300"><PartyPopper className="size-6" aria-hidden="true" /> {feedback?.kind === "correct" && feedback.alreadySolved ? "Richtig – die hattest du schon!" : "Richtig gelöst!"}</h2>
            {successMd && <QuestMarkdown>{successMd}</QuestMarkdown>}
            <Link href="/quest" className="inline-flex min-h-11 items-center gap-2 rounded-xl bg-emerald-500 px-5 py-3 text-sm font-bold text-slate-950 hover:bg-emerald-400">Weiter zur Übersicht <span aria-hidden="true">→</span></Link>
          </div>
        ) : session.status === "loggedIn" ? (
          <form onSubmit={submit} className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 id="answer-title" className="text-xl font-bold">Deine Antwort</h2>
              <span className="flex items-center gap-2 text-xs text-slate-400">
                <span className="break-all">{session.email}</span>
                <button type="button" onClick={logout} aria-label="Abmelden" className="inline-flex items-center gap-1 rounded-lg px-2 py-1 hover:text-rose-300"><LogOut className="size-3.5" aria-hidden="true" /> Abmelden</button>
              </span>
            </div>
            <label htmlFor="quest-answer" className="block text-sm text-slate-300">
              {quest.answer_label ? <>Format: <strong className="text-slate-100">{quest.answer_label}</strong></> : "Tippe deine Antwort ein."}
            </label>
            <div className="flex flex-col gap-3 sm:flex-row">
              <input
                id="quest-answer"
                value={answer}
                onChange={event => setAnswer(event.target.value)}
                maxLength={200}
                required
                autoComplete="off"
                autoCapitalize="off"
                spellCheck={false}
                placeholder={quest.answer_label ?? "Antwort"}
                className="min-w-0 flex-1 rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 font-mono text-base text-slate-100 placeholder:text-slate-500 focus-visible:outline-2 focus-visible:outline-emerald-400"
              />
              <button type="submit" disabled={busy || waiting || !answer.trim()} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-emerald-500 px-5 py-3 text-sm font-bold text-slate-950 hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-50">
                {busy ? <Loader2 className="size-4 animate-spin" aria-hidden="true" /> : <Send className="size-4" aria-hidden="true" />} Antwort prüfen
              </button>
            </div>
            {feedback?.kind === "wrong" && <p role="alert" className="text-sm text-amber-200">Das ist leider noch nicht richtig. Lies den Auftrag noch einmal genau, schau dir den Tipp an – du schaffst das!{waiting && <> Du kannst es in {formatWait(waitSeconds)} wieder versuchen.</>}</p>}
            {feedback?.kind === "wait" && <p role="alert" className="text-sm text-amber-200">{waiting ? <>Kurze Pause: Nach mehreren Versuchen kannst du in {formatWait(waitSeconds)} wieder antworten.</> : "Du kannst es jetzt wieder versuchen."}</p>}
            {feedback?.kind === "error" && <p role="alert" className="text-sm text-rose-300">{feedback.text}</p>}
          </form>
        ) : session.status === "loading" ? (
          <p role="status" className="text-sm text-slate-400">Anmeldung wird geprüft …</p>
        ) : (
          <div id="answer-title">
            {feedback?.kind === "error" && <p role="alert" className="mb-4 text-sm text-rose-300">{feedback.text}</p>}
            <QuestLoginBox onLoggedIn={(email, previewSession) => { setFeedback(null); loggedIn(email, previewSession); }} intro="Zum Antworten melde dich mit deiner E-Mail-Adresse an. Lesen kannst du die Quest auch ohne Anmeldung." />
          </div>
        )}
      </section>
    </div>
  );
}
