"use client";

import type { QuestOverview, QuestParticipant, QuestReferralItem, WrongAnswer } from "@/lib/adminQuest";
import { ChevronDown, Download, RefreshCw, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { downloadCsv, formatBerlin } from "./adminDownload";

function useAdminJson<T>(url: string | null, revision: number) {
  const [state, setState] = useState<{ url: string; data: T | null; error: string } | null>(null);
  useEffect(() => {
    if (!url) return;
    const controller = new AbortController();
    fetch(url, { cache: "no-store", signal: controller.signal })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.error || "Daten konnten nicht geladen werden.");
        setState({ url, data: body, error: "" });
      })
      .catch(error => { if (!controller.signal.aborted) setState({ url, data: null, error: error.message }); });
    return () => controller.abort();
  }, [url, revision]);
  return state?.url === url ? state : null;
}

export default function QuestAdminPanel() {
  const [revision, setRevision] = useState(0);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [wrongNumber, setWrongNumber] = useState("1");
  const overview = useAdminJson<QuestOverview & { fetched_at: string }>("/api/admin/quest/overview", revision);
  const participants = useAdminJson<{ items: QuestParticipant[]; fetched_at: string }>("/api/admin/quest/participants", revision);
  const wrong = useAdminJson<{ number: number; items: WrongAnswer[] }>(`/api/admin/quest/wrong-answers?number=${wrongNumber}`, revision);
  const referrals = useAdminJson<{ items: QuestReferralItem[]; fetched_at: string }>("/api/admin/quest/referrals", revision);
  const participantCount = overview?.data?.participants ?? participants?.data?.items.length ?? 0;
  const now = overview?.data ? Date.parse(overview.data.fetched_at) : 0;

  async function exportCsv() {
    setBusy(true);
    setMessage("");
    try {
      await downloadCsv("/api/admin/quest/participants?format=csv", "hacktheried-quest-teilnehmende.csv");
      setMessage("Die Teilnehmenden wurden heruntergeladen.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Download fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  async function remove(email: string) {
    if (!window.confirm(`${email} mit allen gelösten Quests und Versuchen endgültig löschen? Die Newsletter-Anmeldung bleibt bestehen.`)) return;
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch("/api/admin/quest/participants", {
        method: "DELETE",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });
      if (!response.ok) throw new Error("Die teilnehmende Person konnte nicht gelöscht werden.");
      setMessage(`${email} wurde gelöscht.`);
      setRevision(value => value + 1);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Löschen fehlgeschlagen.");
    } finally {
      setBusy(false);
    }
  }

  const quests = overview?.data?.quests ?? [];
  const maxSolves = Math.max(1, participantCount);

  return (
    <section aria-labelledby="quest-admin-title" className="min-w-0 space-y-6">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 id="quest-admin-title" className="font-semibold text-slate-100">HackTheRied Quest</h2>
            <p className="mt-1 text-sm text-slate-400">Teilnahme, Lösungen und falsche Antworten je Quest.</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={() => setRevision(value => value + 1)} className="inline-flex items-center gap-2 rounded-xl border border-slate-700 px-3 py-2.5 text-sm text-slate-200"><RefreshCw className="size-4" aria-hidden="true" /> Neu laden</button>
            <button type="button" onClick={exportCsv} disabled={busy} className="inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"><Download className="size-4" aria-hidden="true" /> CSV herunterladen</button>
          </div>
        </div>
        {message && <p role="status" className="mt-3 text-sm text-emerald-300">{message}</p>}
        {overview?.error && <p role="alert" className="mt-4 text-sm text-rose-300">{overview.error}</p>}
        {!overview && <p role="status" className="mt-4 text-sm text-slate-400">Übersicht wird geladen …</p>}
        {overview?.data && <>
          <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              ["Teilnehmende", overview.data.participants],
              ["Freigeschaltet", quests.filter(quest => Date.parse(quest.unlock_at) <= now).length],
              ["Lösungen gesamt", quests.reduce((sum, quest) => sum + quest.solves, 0)],
              ["Versuche gesamt", quests.reduce((sum, quest) => sum + quest.attempts, 0)],
            ].map(([label, value]) => <div key={label} className="min-w-0 rounded-xl bg-slate-950/60 p-3 sm:p-4"><p className="text-xs text-slate-400">{label}</p><p className="mt-1 text-2xl font-bold text-slate-100 sm:text-3xl">{value}</p></div>)}
          </div>
          <div className="mt-5 overflow-x-auto rounded-xl border border-slate-800">
            <table className="w-full text-left text-sm">
              <caption className="sr-only">Lösungen je Quest</caption>
              <thead className="bg-slate-950 text-slate-400"><tr>{["Nr.", "Titel", "Freigeschaltet", "Gelöst", "Versuche", "Erste Lösung"].map(title => <th key={title} scope="col" className="p-3 whitespace-nowrap">{title}</th>)}</tr></thead>
              <tbody className="divide-y divide-slate-800">
                {quests.map(quest => {
                  const open = Date.parse(quest.unlock_at) <= now;
                  return <tr key={quest.number} className={open ? "" : "text-slate-500"}>
                    <td className="p-3 font-semibold tabular-nums">{quest.number}</td>
                    <td className="min-w-40 p-3 text-slate-200">{quest.title}</td>
                    <td className="whitespace-nowrap p-3">{open ? "ja" : "nein"} · {formatBerlin(quest.unlock_at)}</td>
                    <td className="min-w-36 p-3"><div className="flex items-center gap-2"><span className="w-8 tabular-nums text-slate-100">{quest.solves}</span><span className="h-2 flex-1 overflow-hidden rounded-full bg-slate-800"><span className="block h-full rounded-full bg-emerald-400" style={{ width: `${Math.round((quest.solves / maxSolves) * 100)}%` }} /></span></div></td>
                    <td className="p-3 tabular-nums">{quest.attempts}</td>
                    <td className="whitespace-nowrap p-3">{formatBerlin(quest.first_solved_at)}</td>
                  </tr>;
                })}
                {quests.length === 0 && <tr><td colSpan={6} className="p-6 text-center text-slate-400">Noch keine Quests eingetragen.</td></tr>}
              </tbody>
            </table>
          </div>
          <p className="mt-2 text-xs text-slate-500">Balken: Anteil der Teilnehmenden, die die Quest gelöst haben. Datenstand: {formatBerlin(overview.data.fetched_at)}</p>
        </>}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <h3 className="font-semibold text-slate-100">Falsche Antworten</h3>
        <p className="mt-1 text-sm text-slate-400">Häufigste falsche Antworten (normalisiert) – Hinweise auf missverständliche Aufträge.</p>
        <label className="mt-4 grid max-w-xs gap-1 text-xs text-slate-400">Quest
          <select value={wrongNumber} onChange={event => setWrongNumber(event.target.value)} className="rounded-xl border border-slate-700 bg-slate-950 p-2.5 text-sm text-slate-100">
            {Array.from({ length: 29 }, (_, index) => String(index + 1)).map(number => <option key={number} value={number}>Quest {number}{quests.find(quest => String(quest.number) === number)?.title ? ` · ${quests.find(quest => String(quest.number) === number)?.title}` : ""}</option>)}
          </select>
        </label>
        {wrong?.error && <p role="alert" className="mt-4 text-sm text-rose-300">{wrong.error}</p>}
        {!wrong && <p role="status" className="mt-4 text-sm text-slate-400">Wird geladen …</p>}
        {wrong?.data && <div className="mt-4 max-h-96 overflow-auto rounded-xl border border-slate-800">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-950 text-slate-400"><tr><th scope="col" className="p-3">Antwort</th><th scope="col" className="p-3 text-right">Anzahl</th></tr></thead>
            <tbody className="divide-y divide-slate-800">
              {wrong.data.items.map(item => <tr key={item.answer_normalized}><td className="break-all p-3 font-mono text-slate-200">{item.answer_normalized}</td><td className="p-3 text-right tabular-nums">{item.count}</td></tr>)}
              {wrong.data.items.length === 0 && <tr><td colSpan={2} className="p-6 text-center text-slate-400">Keine falschen Antworten.</td></tr>}
            </tbody>
          </table>
        </div>}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <h3 className="font-semibold text-slate-100">Einladungen</h3>
        <p className="mt-1 text-sm text-slate-400">Wer hat über den persönlichen Link (<span className="font-mono">/quest?von=…</span>) andere zur Quest gebracht? Nur intern sichtbar.</p>
        {referrals?.error && <p role="alert" className="mt-4 text-sm text-rose-300">{referrals.error}</p>}
        {!referrals && <p role="status" className="mt-4 text-sm text-slate-400">Einladungen werden geladen …</p>}
        {referrals?.data && (() => {
          const inviting = referrals.data.items.filter(item => item.referred_count > 0);
          return <>
            <p className="mt-3 text-sm text-slate-300">{inviting.reduce((sum, item) => sum + item.referred_count, 0)} Teilnehmende kamen über {inviting.length} Einladungslinks.</p>
            <div className="mt-3 max-h-96 overflow-auto rounded-xl border border-slate-800">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-950 text-slate-400"><tr><th scope="col" className="p-3">E-Mail</th><th scope="col" className="p-3">Code</th><th scope="col" className="p-3 text-right">Eingeladen</th></tr></thead>
                <tbody className="divide-y divide-slate-800">
                  {inviting.map(item => <tr key={item.email}><td className="break-all p-3 text-slate-200">{item.email}</td><td className="p-3 font-mono text-xs text-slate-400">{item.referral_code ?? "—"}</td><td className="p-3 text-right font-semibold tabular-nums text-emerald-300">{item.referred_count}</td></tr>)}
                  {inviting.length === 0 && <tr><td colSpan={3} className="p-6 text-center text-slate-400">Noch niemand kam über einen Einladungslink.</td></tr>}
                </tbody>
              </table>
            </div>
          </>;
        })()}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <h3 className="font-semibold text-slate-100">Teilnehmende</h3>
        {participants?.error && <p role="alert" className="mt-4 text-sm text-rose-300">{participants.error}</p>}
        {!participants && <p role="status" className="mt-4 text-sm text-slate-400">Teilnehmende werden geladen …</p>}
        {participants?.data && <ul className="mt-4 divide-y divide-slate-800 rounded-xl border border-slate-800">
          {[...participants.data.items].sort((a, b) => b.solved_count - a.solved_count || Date.parse(a.created_at) - Date.parse(b.created_at)).map(item => (
            <li key={item.email}>
              <details className="group">
                <summary className="flex cursor-pointer list-none flex-wrap items-center gap-x-4 gap-y-1 p-3 text-sm [&::-webkit-details-marker]:hidden">
                  <ChevronDown className="size-4 shrink-0 text-slate-500 transition-transform group-open:rotate-180" aria-hidden="true" />
                  <span className="min-w-0 flex-1 break-all font-medium text-slate-100">{item.email}</span>
                  <span className="text-slate-400">angemeldet {formatBerlin(item.created_at)}</span>
                  <span className="font-semibold text-emerald-300">{item.solved_count} gelöst</span>
                  <span className="text-slate-400">zuletzt {formatBerlin(item.last_solved_at)}</span>
                </summary>
                <div className="space-y-3 px-3 pb-4 pl-10">
                  {item.solves.length > 0 ? <table className="text-left text-sm">
                    <thead className="text-slate-400"><tr><th scope="col" className="py-1 pr-4">Quest</th><th scope="col" className="py-1 pr-4">Gelöst am</th><th scope="col" className="py-1">Versuche</th></tr></thead>
                    <tbody>{[...item.solves].sort((a, b) => a.number - b.number).map(solve => <tr key={solve.number}><td className="py-1 pr-4 tabular-nums">{solve.number}</td><td className="py-1 pr-4">{formatBerlin(solve.solved_at)}</td><td className="py-1 tabular-nums">{solve.attempts}</td></tr>)}</tbody>
                  </table> : <p className="text-sm text-slate-400">Noch keine Quest gelöst.</p>}
                  <p className="text-xs text-slate-500">Zuletzt aktiv: {formatBerlin(item.last_seen_at)}</p>
                  <button type="button" onClick={() => remove(item.email)} disabled={busy} className="inline-flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-sm font-semibold text-rose-300 hover:bg-rose-500/20 disabled:opacity-50"><Trash2 className="size-4" aria-hidden="true" /> Löschen</button>
                </div>
              </details>
            </li>
          ))}
          {participants.data.items.length === 0 && <li className="p-6 text-center text-sm text-slate-400">Noch keine Teilnehmenden.</li>}
        </ul>}
      </div>
    </section>
  );
}
